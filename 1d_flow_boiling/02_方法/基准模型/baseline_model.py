"""Baseline model. Steady, forward-flow 48-branch R134a network, X right and Z up."""
from dataclasses import dataclass
from functools import lru_cache
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from physics import L,D,A,WET,props,state,fanning,km

N=48
Z=np.arange(N)*.0013-.06155
PORT=-.0288
B=.00886
AP=B**2
AH=.0055*.0016
DH=2*.0055*.0016/(.0055+.0016)
COVER=.0002
RIB=.0004
KAL=202.4
WIDTH=np.full(N,.0013)
WIDTH[[0,-1]]-=.0002
END=.0045

@dataclass(frozen=True)
class Case:
    n:int=40
    inlet:float=480000.
    flow:float=28.55/3600
    quality:float=.139
    heat:float=1056.8
    g:float=-9.80665
    delta:float=0.
    edge:bool=False
    slip:float=1.
    power:float=1.
    friction:str='KM'
    boiling:str='KM'
    loss:float=1.

def bias(c,m):
    if c.g==0 and c.delta!=0:
        raise ValueError('no gravity-induced phase bias at 0g')
    up=(Z>-.031) if c.g<=0 else (Z<-.031)
    w=m*((Z+.031)/.031)**2 if c.edge else m
    return c.delta*c.quality*c.flow*np.where(up,w/w[up].sum(),-w/w[~up].sum())

def tail(a):
    return np.cumsum(a[::-1])[::-1]

def header(c,m,h,p0,inlet):
    """Pressure offset at each takeoff from the central port mixing node.
    Port footprint is an isobaric plenum apart from hydrostatics. Side arms
    exchange axial momentum at each lateral withdrawal/addition.
    """
    x,T,rho,mom,fluid=state(np.full(N,p0),h,c.slip)
    rl,rg,ml,mg,*_=fluid
    z=np.clip(x,0,1)
    mu=1/((1-z)/ml+z/mg)
    ph=-rho*c.g*(Z-PORT)
    for sign in (-1,1):
        ids=np.flatnonzero((Z-PORT)*sign>B/2)[::sign]
        dist=abs(Z[ids]-PORT)
        ds=np.diff(np.r_[B/2,dist])
        M=tail(m[ids])
        G=M/AH
        # Flux-weighted specific volume in each segment. For S=1 and
        # common pressure this recovers the homogeneous mixed volume.
        vol=tail(m[ids]*mom[ids])/M
        rh=M/tail(m[ids]/rho[ids])
        mixmu=M/tail(m[ids]/mu[ids])
        dyn=.5*G**2*vol
        fr=np.cumsum(4*fanning(G*DH/mixmu,.0016/.0055)*dyn*ds/DH)
        hydro=-sign*c.g*(np.cumsum(rh*ds)+rh[0]*B/2)
        # Divide: turning into the arm, then partial pressure recovery.
        # Collect: increasing axial momentum, then discharge into the plenum.
        if inlet:
            ph[ids]=hydro-(1+.35*c.loss)*dyn[0]+.8*(dyn[0]-dyn)-fr
        else:
            ph[ids]=hydro+(1.0*c.loss-1)*dyn[0]+1.6*(dyn[0]-dyn)+fr
    return ph

@lru_cache(maxsize=12)
def thermal_grid(n):
    dx=np.r_[END,np.full(n,L/n),END]
    area=WIDTH[:,None]*dx
    ids=np.arange(area.size).reshape(area.shape)
    # Nearest-neighbour conduction along the cover and along the Al ribs.
    rib_area=(WIDTH-.0009)*.0016
    ax=KAL*(WIDTH*COVER)[:,None]+KAL*rib_area[:,None]*(np.arange(n+1)[None,:]>0)*(np.arange(n+1)[None,:]<n)
    gx=ax/((dx[1:]+dx[:-1])/2)
    gz=KAL*COVER*dx[None,:]/.0013*np.ones((N-1,1))
    i=np.r_[ids[:,:-1].ravel(),ids[:-1].ravel()]
    j=np.r_[ids[:,1:].ravel(),ids[1:].ravel()]
    v=np.r_[gx.ravel(),gz.ravel()]
    mat=coo_matrix((np.r_[v,v,-v,-v],(np.r_[i,j,i,j],np.r_[i,j,j,i])),
                   shape=(area.size,area.size)).tocsc()
    return dx,area,mat

def wall(n,ht,T,heat):
    dx,area,mat=thermal_grid(n)
    # Adiabatic fin tips; half of each shared rib belongs to each neighbour.
    b=np.sqrt(2*ht/(KAL*RIB))*.0016
    fin=np.tanh(b)/b
    sides=np.full((N,1),2.)
    sides[[0,-1]]=1
    effective=(.0009+.0016*sides*fin)*dx
    effective[:,[0,-1]]=area[:,[0,-1]]
    ua=1/(1/(ht*effective)+COVER/(KAL*area))
    source=heat*area/area.sum()
    tw=spsolve(mat+diags(ua.ravel(),format='csc'),(source+ua*T).ravel()).reshape(area.shape)
    return tw,ua*(tw-T)

def port(c,p,h,enter):
    _,_,_,v,fluid=state(np.array([p]),np.array([h]),c.slip)
    rl,rg,ml,mg,*_=fluid
    s=props(p)
    x=np.clip((h-s[1])/(s[7]-s[1]),0,1)
    Re=c.flow/AP*B*((1-x)/ml+x/mg)
    k=1.0 if enter else .8
    return float(((k*c.loss+4*fanning(Re,1)*.0284/B)*.5*(c.flow/AP)**2*v)[0])

def evaluate(c,y):
    n=c.n
    # Dimensionless iteration variables: relative m, p deficit, local heat.
    rows=y.reshape(N,-1)
    m=rows[:,0]*c.flow/N
    pf=c.inlet-rows[:,1:n+2]*5000
    dx,area,_=thermal_grid(n)
    source=area/area.sum()*max(c.heat,1.)
    Q=source*rows[:,n+2:]
    s=props(c.inlet)
    hin=s[1]+c.quality*(s[7]-s[1])
    transfer=bias(c,m)
    hfeed=hin+(s[7]-s[1])*transfer/m
    hf=hfeed[:,None]+np.cumsum(Q[:,:-1],axis=1)/m[:,None]
    hreturn=hf[:,-1]+Q[:,-1]/m
    poutmix=np.average(pf[:,-1],weights=m)
    hmix=np.average(hreturn,weights=m)
    pinloss=port(c,c.inlet,hin,True)
    pin=c.inlet-pinloss
    pi=pin+header(c,m,hfeed,pin,True)
    po=header(c,m,hreturn,poutmix,False)
    # Fluid cells include a heated entrance and exit header strip.
    p=np.column_stack([pi,.5*(pf[:,:-1]+pf[:,1:]),pf[:,-1]])
    h=np.column_stack([hfeed+.5*Q[:,0]/m,.5*(hf[:,:-1]+hf[:,1:]),hf[:,-1]+.5*Q[:,-1]/m])
    x,T,rho,mom,fluid=state(p,h,c.slip)
    G=m[:,None]/A
    grad,ht,di,bo=km(p,x,G,Q/(WET*dx),fluid,power=c.power,friction=c.friction,boiling=c.boiling)
    # Header heat transfer is lumped over the local cover footprint.
    ht[:,[0,-1]]=3500.
    if c.heat:
        tw,newQ=wall(n,ht,T,c.heat)
    else:
        # Adiabatic hydraulic reference: no wall coupling or redistribution.
        tw,newQ=T.copy(),np.zeros_like(T)
    xf,_,_,vf,_=state(pf,hf,c.slip)
    fric=np.cumsum(grad[:,1:-1]*L/n,axis=1)
    accel=G**2*(vf-vf[:,0:1])
    local_in=.5*c.loss*.5*G[:,0]**2*vf[:,0]
    local_out=1.*c.loss*.5*G[:,0]**2*vf[:,-1]
    newpf=(pi-local_in)[:,None]-np.column_stack((np.zeros(N),fric))-accel
    common=newpf[:,-1]-local_out-po
    target=np.mean(common)
    err=common-target
    # Update mass toward common pressure and enforce exact total flow.
    scale=np.maximum(2500.,1.6*fric[:,-1]+accel[:,-1])
    w=m/scale
    newm=m+w*(err-np.average(err,weights=w))
    newm*=c.flow/newm.sum()
    newy=np.column_stack((newm*N/c.flow,(c.inlet-newpf)/5000,newQ/source)).ravel()
    lossout=port(c,target,hmix,False)
    pout=target-lossout
    pres=max(abs(err).max(),abs(newpf-pf).max())
    heaterr=abs(newQ-Q).max()
    energy=float(np.dot(m,hreturn-hin)-c.heat)
    return newy,locals()

def solve(c,guess=None,verbose=False,maxiter=450):
    """Type-II Anderson mixing with restart and positive-flow safeguard."""
    if c.boiling not in ('KB','KM') or c.friction not in ('KM','C12'):
        raise ValueError('Unknown closure')
    if c.quality<=0 or c.quality>=1 or c.flow<=0 or c.heat<0 or c.n<2:
        raise ValueError('Requires wet inlet, positive flow, nonnegative heat and n>=2')
    if guess is None:
        rows=np.ones((N,2*c.n+4))
        rows[:,1:c.n+2]=np.linspace(.15,1,c.n+1)
        if not c.heat: rows[:,c.n+2:]=0
        y=rows.ravel()
    else:
        y=guess.copy()
    ys=[];rs=[]
    for it in range(maxiter):
        new,s=evaluate(c,y)
        res=new-y
        if verbose and (it<5 or it%20==0):
            print(it, *(round(float(z),6) for z in (s['pres'],s['heaterr'],s['m'].min()*1e3,
                  s['m'].max()*1e3,s['xf'][:,-1].max(),s['tw'].max()-273.15)),flush=True)
        if s['pres']<.002 and s['heaterr']<1.e-7 and abs(s['energy'])<1.e-5:
            feed=c.quality+s['transfer']/s['m']
            if np.min(feed)<0 or np.max(feed)>1:
                raise ValueError('Infeasible split: negative liquid or vapour feed')
            if c.boiling=='KB' and (s['G']*D/s['fluid'][2]).max()>=1600:
                raise ValueError('KB option limited to the laminar representative-point regime')
            if np.min(s['m'])<=0 or abs(sum(s['m'])/c.flow-1)>1e-7:
                raise RuntimeError('Mass balance failed')
            s['iterations']=it+1
            return s
        ys.append(y);rs.append(res)
        if len(ys)>18:
            ys.pop(0);rs.pop(0)
        relax=.30
        step=relax*res
        if len(ys)>1:
            dr=np.diff(np.array(rs),axis=0)
            dy=np.diff(np.array(ys),axis=0)
            mat=dr@dr.T
            coeff=np.linalg.solve(mat+np.eye(len(dr))*max(1e-22,1e-11*np.trace(mat)),dr@res)
            step-=(dy+relax*dr).T@coeff
        for _ in range(15):
            trial=(y+step).reshape(N,-1)
            if trial[:,0].min()>.04 and trial[:,0].max()<5 and trial[:,c.n+2:].min()>-1.:
                break
            step*=.5
        else:
            raise RuntimeError('Outside forward-flow iteration bounds')
        y=y+step
        if (it+1)%100==0:
            ys=[];rs=[]
    raise RuntimeError(f'No convergence for {c}, pressure {s["pres"]:.5g} Pa, heat {s["heaterr"]:.5g} W')
