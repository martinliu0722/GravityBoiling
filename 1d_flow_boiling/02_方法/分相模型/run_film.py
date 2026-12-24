"""Compare phase-split model G4 with and without the hot-side film, all at Cseg=.75."""
from model_paths import RESULTS
from dataclasses import replace,asdict
import json
import numpy as np
import pandas as pd
from run_c075 import BASE,profiles,crossing,positions,observations,report,compare,solve,Z,PropsSI
from liquid_film import Film,march

HERE=RESULTS
OUT=HERE/'G4_film075'
def save(d,name):
    pd.DataFrame(d).to_csv(OUT/(name+'.csv'),encoding='utf-8-sig',index=False,float_format='%.10g')

def verify(f):
    F,L=f['F'],f['liquid']
    dF=np.diff(F)
    dR=np.diff(L-F)
    balance=max(np.abs(dF-f['dep']+f['ent']+f['evap']).max(),
                np.abs(dR+f['dep']-f['ent']+f['other']).max())
    assert balance<1e-14
    assert min(F.min(),(L-F).min(),f['dep'].min(),f['ent'].min(),
               f['other'].min(),f['mid'].min(),(.5*(L[:,1:]+L[:,:-1])-f['mid']).min())>=-1e-15
    assert np.all((f['coverage']>=0)&(f['coverage']<=1))
    return balance

def tests():
    # Equilibrium without heating, depletion followed by rewetting, vapour only.
    m=np.full(3,.00015)
    dx=np.full(80,.008)
    x=np.array([np.full(81,.25),np.r_[.1,np.full(80,.8)],np.full(81,1.1)])
    f=march(Film(),dx,m,x)
    verify(f)
    assert np.allclose(f['F'][0],.6*m[0]*.75,atol=1e-15)
    assert f['F'][1,1]==0 and f['F'][1,-1]>0 and f['other'][1,0]>0
    assert not f['F'][2].any() and not f['coverage'][2].any()
    # Condensation, then re-evaporation with an excess enthalpy region.
    verify(march(Film(),dx,m,np.tile(np.r_[np.linspace(1.1,.4,41),np.linspace(.4,1.2,40)],(3,1))))

def main():
    tests()
    OUT.mkdir(exist_ok=True)
    obs=observations()
    model=replace(BASE,film=Film())
    cases=dict(original=BASE,film=model,fine=replace(model,n=160))
    for attr,values in dict(inlet=[.3,.45,.75],equilibrium=[.45,.75],
                            exchange_m=[.125,.50],wet_limit=[.05,.15]).items():
        for val in values:
            cases[f'{attr}_{val}']=replace(model,film=replace(model.film,**{attr:val}))
    metrics=[];samples=[];curves=[];sensitivity=[]
    for key,c in cases.items():
        assert c.cseg==.75 and c.group=='G4'
        s=solve(c)
        d,_,r=compare(key,s,obs)
        r.update(report(s))
        fields,pr=profiles(s)
        if c.film:
            a=s['film']
            r['film_error_kg_s']=verify(a)
            extra=dict(film_mg_s=1e6*a['mid'],cover=a['coverage'],wet_area=s['wet_area'],
                       liquid_mg_s=1e6*.5*(a['liquid'][:,:-1]+a['liquid'][:,1:]))
            for name,arr in extra.items():
                pr[name]=np.concatenate([[np.interp(z,Z,t) for t in arr.T] for z in positions().values()])
            fields.update(extra)
            fields.update({'balance_'+name:v for name,v in a.items()})
            # 99% and 1% are operational thresholds, not measured dryout locations.
            u=pr[pr.row=='upper']
            for target in (.99,.50,.01):
                r[f'coverage{int(100*target)}_mm']=crossing(s['xx']*1000,target-u.cover.to_numpy())
            r.update(asdict(c.film))
        u=pr[pr.row=='upper']
        for T in (25,30):
            r[f'wall{T}_mm']=crossing(s['xx']*1000,u.wall_C.to_numpy()-T)
        for row in positions():
            mask=d.row_location==row
            part=pr[pr.row==row]
            for col in ['x_eq','htc_W_m2K','fluid_C','film_mg_s','cover','liquid_mg_s','wet_area']:
                if col in part:
                    d.loc[mask,col]=np.interp(d.loc[mask,'x_from_left_mm'],part.X_mm,part[col])
        assert np.isfinite(r['wall30_mm'])
        metrics.append(r)
        samples.append(d)
        pr.insert(0,'case',key)
        curves.append(pr)
        print(key,*(f'{k}={r[k]:.4f}' for k in ['wall30_mm','T7_upper_C','T14_upper_C','T21_upper_C',
              'T27_upper_C','T27_middle_C','T27_lower_C','RMSE_K','peak_C']),flush=True)
        if key in ['film','original']:
            if key=='original':
                old=pd.read_csv(HERE/'G4_c075'/'points.csv').set_index('sensor')
                assert abs(old.pred_C-d.set_index('sensor').pred_C).max()<1e-5
            ts=PropsSI('T','P',s['p'].ravel(),'H',s['h'].ravel(),'R134a')
            r['table_error_K']=abs(ts-s['T'].ravel()).max()
            assert r['table_error_K']<.006
            for shift in (-1,0,1):
                sensitivity.append(compare(key,s,obs,shift)[2])
            np.savez_compressed(OUT/(key+'.npz'),X_mm=s['xx']*1000,Z_mm=Z*1000,
                dx_mm=s['dx']*1000,m_kg_s=s['m'],x_face=s['xf'],**fields)
    wide=pd.concat(samples).query('include_in_comparison==1').pivot(index='sensor',columns='case',values='pred_C')
    diff=(wide.fine-wide.film).abs().max()
    print('PASS. Max 80 to 160 cell change K',diff)
    save(metrics,'metrics')
    save(pd.concat(samples),'points')
    save(pd.concat(curves),'profiles')
    save(sensitivity,'heights')
    (OUT/'cases.json').write_text(json.dumps({k:asdict(c) for k,c in cases.items()},indent=2),encoding='utf8')
if __name__=='__main__':main()
