"""Effective hot-side liquid inventory for phase-split model. All face flows in kg/s.
Coefficients are exploratory, not fitted R134a correlations.
"""
from dataclasses import dataclass
import numpy as np
from scipy.special import expit, logit
from scipy.optimize import brentq

@dataclass(frozen=True)
class Film:
    inlet:float=.60       # fraction of incoming liquid assigned to hot-side film
    exchange_m:float=.25  # e-folding distance without evaporation
    equilibrium:float=.60 # no-boiling equilibrium fraction
    wet_limit:float=.10   # film flow / channel flow required for full coverage
    coupling:float=0.     # exponent on inlet liquid/vapour ratio, 0 recovers uniform film

def inlet_fractions(cfg,liquid,xfeed):
    """Redistribute film share inside each inlet's own liquid, not bulk flow.
    Film/other odds scale with (liquid/vapour)**coupling at header reference
    pressure. Preserve total film fraction at actual channel inlet pressures.
    """
    if not np.isfinite(cfg.coupling) or cfg.coupling<0:
        raise ValueError('invalid coupling exponent')
    fixed=np.full_like(liquid,cfg.inlet,dtype=float)
    if cfg.coupling==0 or cfg.inlet in (0.,1.) or liquid.sum()==0:
        return fixed
    if xfeed is None or np.shape(xfeed)!=liquid.shape or not np.isfinite(xfeed).all():
        raise ValueError('need one header quality per channel')
    if np.ptp(xfeed)==0:
        return fixed
    shift=cfg.coupling*logit(np.clip(xfeed,1.e-10,1-1.e-10))
    weights=liquid/liquid.sum()
    ref=logit(cfg.inlet)
    offset=brentq(lambda v:weights@expit(v-shift)-cfg.inlet,
                  ref+shift.min()-1,ref+shift.max()+1,xtol=1.e-13)
    return expit(offset-shift)

def march(cfg,dx,m,xf,xfeed=None):
    """Integrate dF/ds=(b*L-F)/ell + dL/ds with F>=0.
    L follows phase equilibrium, including flashing. At depletion, the
    balance of evaporation is taken from the other liquid. Excess vapour
    enthalpy cannot evaporate more liquid. Condensate goes to film first.
    """
    b=cfg.equilibrium
    if not (0<=cfg.inlet<=1 and 0<=b<=1 and 0<cfg.wet_limit<=1 and
            cfg.exchange_m>0 and dx.max()<2*cfg.exchange_m):
        raise ValueError('invalid film parameters or coarse exchange step')
    liquid=m[:,None]*(1-np.clip(xf,0.,1.))
    F=np.empty_like(liquid)
    f0=inlet_fractions(cfg,liquid[:,0],xfeed)
    F[:,0]=f0*liquid[:,0]
    # Trapezoidal exchange, in half steps for midpoint HTC and face budgets.
    mid,dep,ent,evap,other=np.zeros((5,len(m),len(dx)))
    for j,step in enumerate(dx/(2*cfg.exchange_m)):
        a=F[:,j]
        loss=.5*(liquid[:,j]-liquid[:,j+1])
        for k in range(2):
            L=liquid[:,j]-k*loss
            avg=L-.5*loss
            z=np.maximum(0.,((1-.5*step)*a+step*b*avg-loss)/(1+.5*step))
            fm=.5*(a+z)
            D=step*b*(avg-fm)
            E=step*(1-b)*fm
            pool=np.where(z>0.,0.,np.maximum(0.,loss-(a+D-E)))
            dep[:,j]+=D
            ent[:,j]+=E
            evap[:,j]+=loss-pool
            other[:,j]+=pool
            if k==0:mid[:,j]=z
            a=z
        F[:,j+1]=a
    return dict(liquid=liquid,F=F,f0=f0,mid=mid,dep=dep,ent=ent,evap=evap,other=other,
                coverage=np.clip(mid/(cfg.wet_limit*m[:,None]),0.,1.))
