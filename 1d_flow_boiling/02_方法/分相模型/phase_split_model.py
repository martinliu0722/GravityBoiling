"""Phase-split model, geometry A. SI units. Each channel is indexed from bottom to top."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import sys
from pathlib import Path
from functools import lru_cache
from dataclasses import dataclass
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.optimize import brentq
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'基准模型'))
from physics import props, state, km, fanning
from liquid_film import Film, march

N=48
W,H,RIB,COVER=.0016,.00095,.0004,.0002
L,HEATED,HEIGHT,HEATWIDTH=.67128,.6123,.0644,.0636
AD=(L-HEATED)/2
DH=2*W*H/(W+H)
PER=2*(W+H)
A=W*H
AH=142.3e-6
HH=.0647
PORT=.534*HH
KAL=202.4
Z=H/2+np.arange(N)*(H+RIB)
ZH=Z+(HH-HEIGHT)/2
WIDTH=np.full(N,H+RIB)
WIDTH[[0,-1]]-=RIB/2
EXPOSED=WIDTH.copy()
EXPOSED[[0,-1]]-=(HEIGHT-HEATWIDTH)/2
assert np.isclose(WIDTH.sum(),HEIGHT) and np.isclose(EXPOSED.sum(),HEATWIDTH)
SWITCH={'G0':(0,0,0),'G1':(1,0,0),'G2':(1,1,0),'G3':(1,0,1),'G4':(1,1,1)}

@dataclass(frozen=True)
class Case:
    group:str='G4'
    n:int=80
    pin:float=480000.
    flow:float=28.55/3600
    quality:float=.139
    heat:float=1056.8
    g:float=9.81
    cseg:float=1.
    exponent:float=1.
    hdiam:float=AH**.5
    slip:str='chisholm'
    velocity:str='volume'
    front_bias:float=0.   # relative excess in first heated half, deficit in second
    film:Film|None=None

def ratio(c,x,r):
    if c.slip=='chisholm':
        return np.sqrt(1+np.clip(x,0,1)*(r-1))
    if c.slip=='homogeneous':
        return 1.
    if c.slip=='zivi':
        return r**(1/3)
    raise ValueError('bad slip model')

def local(c,p,h):
    f=props(p)
    x=(h-f[1])/(f[7]-f[1])
    slip=ratio(c,x,f[2]/f[8])
    return state(p,h,slip)

@lru_cache(maxsize=64)
def split_shape(c):
    _,_,rl,_,_,_,sig,_,rv,*_=props(c.pin)
    r=rl/rv
    s=ratio(c,c.quality,r)
    a=1/(1+(1-c.quality)/c.quality*s/r)
    rho=rl*(1-a)+rv*a
    j=c.flow/AH*((1-c.quality)/rl+c.quality/rv)
    if c.velocity=='mass':
        j=c.flow/AH/rho
    vd=1.41*(sig*c.g*(rl-rv)/rl**2)**.25
    gamma=c.cseg*vd/(j+vd) if SWITCH[c.group][1] else 0.
    if not gamma:
        return np.full(N,c.quality),0.,0
    raw=a*(1+gamma*(2*ZH/HH-1))
    alpha=np.clip(raw,.02,.98)
    # Invert alpha with local x-dependent slip, then rescale the quality
    # profile to conserve vapour at inlet reference pressure.
    x=np.full(N,c.quality)
    for _ in range(60):
        x=1/(1+(1-alpha)/alpha*r/ratio(c,x,r))
    return x,gamma,int(np.count_nonzero(raw!=alpha))

def split(c,m):
    x,gamma,nclip=split_shape(c)
    k=c.flow*c.quality/(m@x)
    if k*x.max()>1:
        k=brentq(lambda v:m@np.minimum(v*x,1)-c.flow*c.quality,0,1/x.min())
    return np.minimum(k*x,1),gamma,nclip

def header(c,m,h,p0,entry):
    """Signed static offsets from common manifold node. Outward traversal
    reverses friction for collector. Flow-weighted mixing along each arm."""
    g=SWITCH[c.group][0]*c.g
    ph=np.zeros(N)
    for sign in (-1,1):
        ids=np.where(sign*(ZH-PORT)>0)[0][::sign]
        if not len(ids):continue
        def tail(v):return np.cumsum(v[::-1])[::-1]
        M=tail(m[ids])
        hm=tail(m[ids]*h[ids])/M
        ds=np.diff(np.r_[0.,abs(ZH[ids]-PORT)])
        x,_,rho,mom,fl=local(c,np.full(len(ids),p0),hm)
        ml,mv=fl[2:4]
        x=np.clip(x,0,1)
        mu=1/((1-x)/ml+x/mv)
        G=M/AH
        q=.5*G**2*mom
        loss=np.cumsum(4*fanning(G*c.hdiam/mu,1)*q*ds/c.hdiam)
        static=-sign*g*np.cumsum(rho*ds)
        if entry:
            ph[ids]=static-(1+.35)*q[0]+.8*(q[0]-q)-loss
        else:
            ph[ids]=static+1.6*(q[0]-q)+loss
    return ph

@lru_cache(maxsize=8)
def grid(n):
    # Split at both heating edges. Conduction can extend into unheated strips.
    ne=max(1,round(n*AD/L))
    nh=n-2*ne
    dx=np.r_[np.full(ne,AD/ne),np.full(nh,HEATED/nh),np.full(ne,AD/ne)]
    xx=np.cumsum(dx)-.5*dx
    exposed=EXPOSED[:,None]*dx
    exposed[:,:ne]=0
    exposed[:,-ne:]=0
    assert np.isclose(exposed.sum(),HEATED*HEATWIDTH)
    area=WIDTH[:,None]*dx
    idx=np.arange(N*n).reshape(N,n)
    cross=WIDTH*COVER+(WIDTH-H)*W
    gx=KAL*cross[:,None]/np.diff(xx)
    gz=KAL*COVER*dx[None,:]/(H+RIB)*np.ones((N-1,1))
    i=np.r_[idx[:,:-1].ravel(),idx[:-1].ravel()]
    j=np.r_[idx[:,1:].ravel(),idx[1:].ravel()]
    v=np.r_[gx.ravel(),gz.ravel()]
    M=coo_matrix((np.r_[v,v,-v,-v],(np.r_[i,j,i,j],np.r_[i,j,j,i])),
                 shape=(N*n,N*n)).tocsc()
    return dx,xx,exposed,area,M

def wall_source(c):
    dx,xx,exposed,_,_=grid(c.n)
    source=c.heat*exposed/exposed.sum()
    if c.front_bias:
        if abs(c.front_bias)>1:
            raise ValueError('negative external heat flux')
        # Exact overlap even when the centre falls inside a cell.
        front=np.clip((L/2-xx)/dx+.5,0,1)
        source*=1+c.front_bias*(2*front-1)
    return source

def solve_plate(c,ht,T):
    dx,xx,exposed,area,M=grid(c.n)
    b=np.sqrt(2*ht/(KAL*RIB))*W
    fin=np.tanh(b)/b
    sides=np.full((N,1),2.)
    sides[[0,-1]]=1.
    eff=(H+W*sides*fin)*dx
    ua=1/(1/(ht*eff)+COVER/(KAL*area))
    source=wall_source(c)
    tw=spsolve(M+diags(ua.ravel(),format='csc'),(source+ua*T).ravel()).reshape(area.shape)
    return tw,ua*(tw-T)

def evaluate(c,y):
    dx,xx,exposed,area,_=grid(c.n)
    r=y.reshape(N,-1)
    m=r[:,0]*c.flow/N
    pf=c.pin-r[:,1:c.n+2]*5000
    ref=c.heat*area/(HEATED*HEATWIDTH)
    Q=r[:,c.n+2:]*ref
    s=props(c.pin)
    hin=s[1]+c.quality*(s[7]-s[1])
    xfeed,gamma,nclip=split(c,m)
    h0=s[1]+xfeed*(s[7]-s[1])
    hf=h0[:,None]+np.column_stack([np.zeros(N),np.cumsum(Q,axis=1)/m[:,None]])
    hm=np.average(hf[:,-1],weights=m)
    # Lump common port turns using phase-split model manifold area, not legacy square ports.
    def head(p,h):
        return .5*(c.flow/AH)**2*local(c,np.array([p]),np.array([h]))[3][0]
    pin=c.pin-head(c.pin,hin)
    pi=pin+header(c,m,h0,pin,True)
    po=header(c,m,hf[:,-1],np.average(pf[:,-1],weights=m),False)
    p=.5*(pf[:,:-1]+pf[:,1:])
    h=.5*(hf[:,:-1]+hf[:,1:])
    x,T,rho,mom,fluid=local(c,p,h)
    G=m[:,None]/A
    grad,ht,di,bo=km(p,x,G,Q/(PER*dx),fluid,d=DH,aspect=H/W,power=c.exponent,
                     wet_only=c.film is not None)
    rl,rv,ml,mv,kl,kv,prl,prv,sig,hfg=fluid
    alpha=np.clip((rl-rho)/(rl-rv),0,1)
    dry_weight=np.zeros_like(x)
    if SWITCH[c.group][2]:
        bond=(rl-rv)*c.g*DH**2/sig
        dry_weight=np.where((x>0)&(x<1),bond/(1+bond)*(1-(W+2*H*(1-alpha))/PER),0.)
        gas=kv/DH*np.maximum(3.61,.023*(G*DH/mv)**.8*prv**.4)
        if c.film is None:
            ht=ht*(1-dry_weight)+gas*dry_weight
    xf,_,_,vf,_=local(c,pf,hf)
    if c.film is not None:
        if c.group!='G4':
            raise ValueError('Film option implemented only for G4')
        film=march(c.film,dx,m,xf,xfeed=xfeed)
        wet_area=(1-dry_weight)*film['coverage']
        ht=np.where((x>0)&(x<1),gas+wet_area*(ht-gas),ht)
    tw,qnew=solve_plate(c,ht,T)
    friction=np.cumsum(grad*dx,axis=1)
    accel=G**2*(vf-vf[:,0:1])
    ent=.25*G[:,0]**2*vf[:,0]
    ext=.50*G[:,0]**2*vf[:,-1]
    pred=(pi-ent)[:,None]-np.column_stack((np.zeros(N),friction))-accel
    common=pred[:,-1]-ext-po
    pnode=common.mean()
    pout=pnode-.8*head(pnode,hm)
    err=common-pnode
    w=m/np.maximum(1500.,1.6*friction[:,-1]+accel[:,-1])
    mnew=m+w*(err-np.average(err,weights=w))
    mnew*=c.flow/mnew.sum()
    target=np.column_stack([mnew*N/c.flow,(c.pin-pred)/5000,qnew/ref]).ravel()
    dp_err=max(abs(err).max(),abs(pred-pf).max())
    dq_err=abs(qnew-Q).max()
    balance=m@(hf[:,-1]-hin)-c.heat
    return target,locals()

def solve(c,guess=None,verbose=False):
    if guess is None:
        dx,xx,exposed,area,M=grid(c.n)
        y=np.column_stack([np.ones(N),np.tile(np.linspace(.01,1,c.n+1),(N,1)),exposed/area]).ravel()
    else:y=guess.copy()
    ys=[];rs=[]
    for it in range(350):
        target,d=evaluate(c,y)
        res=target-y
        if verbose and (it%15==0 or it<3):
            print(it,d['dp_err'],d['dq_err'],d['tw'].max()-273.15,d['xf'][:,-1].max(),flush=True)
        if d['dp_err']<.002 and d['dq_err']<1.e-7 and abs(d['balance'])<1.e-5:
            d['iterations']=it+1
            return d
        ys.append(y);rs.append(res)
        if len(ys)>22:ys.pop(0);rs.pop(0)
        step=.3*res
        if len(ys)>1:
            dr=np.diff(np.array(rs),axis=0)
            dy=np.diff(np.array(ys),axis=0)
            mat=dr@dr.T
            coeff=np.linalg.solve(mat+np.eye(len(dr))*max(1e-22,1e-11*np.trace(mat)),dr@res)
            step-=(dy+.3*dr).T@coeff
        for _ in range(16):
            t=(y+step).reshape(N,-1)
            if t[:,0].min()>.05 and t[:,0].max()<4 and abs(t[:,c.n+2:]).max()<6:break
            step*=.5
        else:raise RuntimeError('forward-flow bounds')
        y=y+step
        if it%100==99:ys.clear();rs.clear()
    raise RuntimeError(f'not converged: {c}, dp={d["dp_err"]} dQ={d["dq_err"]}')
