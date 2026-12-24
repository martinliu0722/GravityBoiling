"""R134a property interpolation and local constitutive equations. SI throughout."""
from pathlib import Path
import sys
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.interpolate import RegularGridInterpolator
from functools import lru_cache
sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'case_4_one_plate/mesh/.deps'))
from CoolProp.CoolProp import PropsSI

D = .001152
A = 1.44e-6
L = .671
WET = .005
PC = PropsSI('Pcrit','R134a')
P = np.arange(150000., 901000., 2500.)
def sat(q, names):
    return PropsSI(names,'P',P,'Q',np.full_like(P,q),'R134a')
sat_table = CubicSpline(P,np.column_stack([sat(0,['T','H','D','V','L','PRANDTL','I']),
                                           sat(1,['H','D','V','L','PRANDTL'])]))
def props(p):
    if np.min(p)<P[0] or np.max(p)>P[-1]:
        raise ValueError('Absolute pressure outside R134a lookup table')
    return np.moveaxis(sat_table(p),-1,0)

@lru_cache(maxsize=1)
def vap_table():
    # Excess enthalpy over saturated vapour avoids smearing the dome boundary.
    pp=P[::4]
    dh=np.arange(0.,104000.,2000.)
    hh=sat_table(pp)[:,7,None]+dh+0.01
    values=PropsSI(['T','D','V','L','PRANDTL'],'P',np.repeat(pp,len(dh)),
                   'H',hh.ravel(),'R134a').reshape(len(pp),len(dh),5)
    if not np.isfinite(values).all():
        raise ValueError('Invalid R134a lookup nodes')
    return RegularGridInterpolator((pp,dh),values)

def state(p,h,slip=1.):
    ts,hf,rl,ml,kl,prl,sig,hg,rg,mg,kg,prg=props(p)
    x=(h-hf)/(hg-hf)
    temp=np.array(ts)
    # Preserve enthalpy outside the dome. Saturation transport coefficients
    # are replaced on superheated cells, including in momentum calculations.
    mask=(x>1)|(x<0)
    if np.any(mask):
        pp=np.broadcast_to(p,x.shape)[mask]
        hh=np.broadcast_to(h,x.shape)[mask]
        dh=hh-hg[mask]
        ok=(dh>=0)&(dh<=102000.)
        v=np.empty((len(pp),5))
        if ok.any():
            v[ok]=vap_table()((pp[ok],dh[ok]))
        if (~ok).any():
            v[~ok]=PropsSI(['T','D','V','L','PRANDTL'],'P',pp[~ok],
                           'H',hh[~ok],'R134a').reshape(-1,5)
        if not np.isfinite(v).all():
            raise ValueError('R134a state out of range')
        temp[mask]=v[:,0]
        for j,(li,va) in enumerate([(rl,rg),(ml,mg),(kl,kg),(prl,prg)],1):
            li[x<0]=v[x[mask]<0,j]
            va[x>1]=v[x[mask]>1,j]
    z=np.clip(x,0,1)
    alpha=z*rl/(z*rl+(1-z)*slip*rg)
    rho=alpha*rg+(1-alpha)*rl
    # Momentum flux / G^2, algebraically finite at x=0 and x=1.
    mom=(z/rg+(1-z)*slip/rl)*(z+(1-z)/slip)
    return x,temp,rho,mom,(rl,rg,ml,mg,kl,kg,prl,prg,sig,hg-hf)

def laminar(ar):
    return 24*(1-1.3553*ar+1.9467*ar**2-1.7012*ar**3+.9564*ar**4-.2537*ar**5)

def fanning(re,ar):
    re=np.maximum(re,1e-8)
    turbulent=np.where(re<20000,.079*re**(-.25),.046*re**(-.2))
    blend=np.clip((re-1800)/400,0,1)
    return (1-blend)*laminar(ar)/re+blend*turbulent

def km(p,x,G,q,fluid,d=D,aspect=.9/1.6,power=1.,friction='KM',boiling='KM',wet_only=False):
    """Kim & Mudawar (2013). q is heat per WETTED area, i.e. qH*PH/PF."""
    rl,rg,ml,mg,kl,kg,prl,prg,sig,hfg=fluid
    z=np.clip(x,0,1)
    we=G**2*d/(rl*sig)
    bo=np.maximum(q,0)/(G*hfg)
    re=G*d/ml
    rf=re*(1-z)
    rv=G*d/mg*z
    fl=2*fanning(rf,aspect)*(G*(1-z))**2/(rl*d)
    fv=2*fanning(rv,aspect)*(G*z)**2/(rg*d)
    su=rg*sig*d/mg**2
    r=rl/rg
    # Blend phase transition over Re 1800..2200 to avoid discrete hydraulic jumps.
    tl=np.clip((rf-1800)/400,0,1)
    tv=np.clip((rv-1800)/400,0,1)
    cvv=3.5e-5*re**.44*su**.50*r**.48
    cvt=.0015*re**.59*su**.19*r**.36
    ctv=.00087*re**.17*su**.50*r**.14
    ctt=.39*re**.03*su**.10*r**.35
    C=((1-tl)*((1-tv)*cvv+tv*cvt)*(1+530*we**.52*bo**1.09)
       +tl*((1-tv)*ctv+tv*ctt)*(1+60*we**.32*bo**.78))
    if friction=='C12':
        C=12.
    grad=fl+fv+C*np.sqrt(fl*fv)
    # Part I eq. 5. Keep unbounded predictions for applicability diagnostics.
    di=1.4*we**.03*(p/PC)**.08-15*bo**.15*(ml*G/(rl*sig))**.35*r**(-.06)
    u=np.clip(np.minimum(z,di),1e-6,.999999)
    xtt=((1-u)/u)**.9*(ml/mg)**.1/r**.5
    db=.023*(re*(1-u))**.8*prl**.4*kl/d
    nb=2345*bo**.70*(p/PC)**.38*(1-u)**(-.51)
    cb=5.2*bo**.08*we**(-.54)+3.5*xtt**(-.94)*r**(-.25)
    wet=db*np.hypot(nb,cb)
    if boiling=='KB':
        # Kandlikar & Balasubramanian, laminar minichannel variant.
        # Sensitivity only: R134a F_fl=1.63 and uniform-flux rectangular Nu.
        co=((1-u)/u)**.8/r**.5
        nu=8.235*np.polyval([-.1861,1.0578,-2.4765,3.0853,-2.0421,1.],aspect)
        hl=nu*kl/d
        nbd=.6683*co**(-.2)+1058*bo**.7*1.63
        cbd=1.136*co**(-.9)+667.2*bo**.7*1.63
        wet=hl*(1-u)**.8*np.where(re<=100,nbd,np.maximum(nbd,cbd))
    vap=kg/d*np.maximum(3.61,.023*(G*d/mg)**.8*prg**.4)
    liq=kl/d*np.maximum(3.61,.023*re**.8*prl**.4)
    t=np.clip((z-di)/np.maximum(1-di,1e-8),0,1)**power
    # A separate film balance can replace the empirical post-onset blend.
    htc=np.where(x>=1,vap,np.where(x<=0,liq,wet if wet_only else (1-t)*wet+t*vap))
    return grad,htc,di,bo
