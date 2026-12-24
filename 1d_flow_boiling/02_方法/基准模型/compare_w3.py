"""Audit supplied W3 formulae in isolation, then vary ONLY power in the B100 solver."""
from run_baseline import Case, replace, solve, extract, props, OUT, write_table
import numpy as np

def audit():
    c=Case(n=80)
    _,hf,rl,_,_,_,sig,hg,rv,*_=props(c.inlet)
    m,x,g=c.flow,c.quality,9.81
    w,h=.0016,.00095
    d=2*w*h/(w+h)
    area=48*2*(w+h)*.6123
    Q=m*(hg-hf)*(1-x)
    G=m/(48*w*h)
    def S(z):
        return np.sqrt(1+z*(rl/rv-1))
    def alpha(z):
        return 1/(1+(1-z)/z*rv/rl*S(z))
    def rho(z):
        return alpha(z)*rv+(1-alpha(z))*rl
    ud=1.41*(sig*g*(rl-rv)/rl**2)**.25
    b=(rl-rv)*g*d*d/sig
    print('D15 nominal wall area m2, G kg/m2/s, Q W, q_wall W/m2:',area,G,Q,Q/area)
    print('S, alpha_in, drift m/s, Bond, weight:',S(x),alpha(x),ud,b,b/(1+b))
    for z in [x,.5,.85]:
        frac=b/(1+b)*(1-(w+2*h*(1-alpha(z)))/(2*(w+h)))
        mom=G**2*((1-z)**2/(rl*(1-alpha(z)))+z**2/(rv*alpha(z)))
        print('quality, dry perimeter fraction, G^2/rho Pa, separated momentum Pa:',z,frac,G**2/rho(z),mom)
    rows=[]
    zrel=(np.arange(48)+.5)/24-1
    for A_mm2 in [142.3,8.8]:
        mass_flux=m/(A_mm2*1e-6)
        for basis,u in [('G_over_rhom',mass_flux/rho(x)),('volumetric_flux',mass_flux*((1-x)/rl+x/rv))]:
            gamma=ud/(u+ud)
            raw=alpha(x)*(1+gamma*zrel)
            a=np.clip(raw,.02,.98)
            for count in [1,50]:
                xi=x
                for _ in range(count):
                    xi=1/(1+(1-a)/a*rl/(rv*S(xi)))
                pre=xi*x/xi.mean()
                xi=np.clip(pre,0,1)
                rows.append(dict(area_mm2=A_mm2,velocity_basis=basis,u_m_s=u,gamma=gamma,
                    slip_inverse='fixed_at_inlet' if count==1 else 'implicit_before_rescaling',
                    alpha_clipped=int((raw!=a).sum()),x_min=xi.min(),x_max=xi.max(),
                    upper_vapor_pct=100*xi[24:].sum()/xi.sum(),vapor_balance_error=xi.mean()-x))
    write_table(OUT/'w3_split_audit.csv',rows)
    return Q

if __name__=='__main__':
    q=audit()
    rows=[]
    for g in [0.,-9.80665]:
        y=None
        for power in [1056.8,1150.,1220.,q]:
            s=solve(Case(n=80,g=g,heat=power),y)
            y=s['y']
            a,_,_=extract(s)
            assert a['path_error_Pa']<.005 and abs(a['energy_error_W'])<1e-5
            rows.append(a)
    write_table(OUT/'b100_power_audit.csv',rows)
