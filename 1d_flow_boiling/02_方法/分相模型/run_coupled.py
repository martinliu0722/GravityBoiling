"""G4 inlet-film coupling study. Main cases beta=0,1,2. Cseg stays at 0.75."""
from model_paths import RESULTS
import json
from dataclasses import asdict,replace
import pandas as pd
import numpy as np
from run_film import verify,tests
from liquid_film import Film,inlet_fractions
from run_c075 import BASE,profiles,crossing,positions,observations,report,compare,solve,Z,PropsSI

ROOT=RESULTS
OUT=ROOT/'G4_coupled075'
MAIN=['previous','coupled','strong']

def save(data,name):
    pd.DataFrame(data).to_csv(OUT/(name+'.csv'),encoding='utf-8-sig',index=False,float_format='%.11g')

def check():
    tests()
    L=np.array([.1,.2,.15,.5,.03])
    x=np.array([0.,.1,.2,.5,1.])
    for b in [0.,.5,1.,2.,3.]:
        cfg=Film(coupling=b)
        assert np.all(inlet_fractions(cfg,L,x*0+.139)==.60)
        f=inlet_fractions(cfg,L,x)
        assert (f>=0).all() and (f<=1).all() and (np.diff(f)<=0).all()
        assert abs(L@f-.6*L.sum())<1.e-12
        assert np.allclose(f[::-1],inlet_fractions(cfg,L[::-1],x[::-1]))
        if not b:assert np.all(f==.60)

def main():
    check()
    OUT.mkdir(exist_ok=True)
    obs=observations()
    model=replace(BASE,film=Film())
    cases={k:replace(model,film=Film(coupling=b)) for k,b in
           zip(MAIN+['weak','beta15','beta25','beta30'],[0.,1.,2.,.5,1.5,2.5,3.])}
    for k in MAIN:cases[k+'_160']=replace(cases[k],n=160)
    rows=[];pts=[];channels=[];curves=[];height=[]
    for k,c in cases.items():
        assert c.group=='G4' and c.cseg==.75
        s=solve(c)
        d,_,r=compare(k,s,obs)
        r.update(report(s))
        r.update(asdict(c.film))
        a=s['film']
        r['film_error_kg_s']=verify(a)
        L=a['liquid'][:,0];F=a['F'][:,0]
        r['inlet_error_kg_s']=abs(F.sum()-.60*L.sum())
        assert r['inlet_error_kg_s']<1.e-14
        assert np.all(np.diff(a['f0'][np.argsort(s['xfeed'])])<=1e-12)
        r.update(film_share=F.sum()/L.sum(),film_mg_s=F.sum()*1e6,
                 upper_half_film_pct=100*F[24:].sum()/F.sum(),
                 min_inlet=a['f0'].min(),max_inlet=a['f0'].max(),
                 underfed_inlets=int((F<s['m']*c.film.wet_limit).sum()))
        fields,pr=profiles(s)
        fields.update(film_mg_s=a['mid']*1e6,cover=a['coverage'],wet_area=s['wet_area'],
                      liquid_mg_s=1e6*.5*(a['liquid'][:,1:]+a['liquid'][:,:-1]))
        for row,z in positions().items():
            mask=pr.row==row
            for name in ['film_mg_s','cover','wet_area','liquid_mg_s']:
                pr.loc[mask,name]=[np.interp(z,Z,t) for t in fields[name].T]
            q=pr[mask]
            for name in ['film_mg_s','cover','wet_area','liquid_mg_s','x_eq','htc_W_m2K','fluid_C']:
                ix=d.row_location==row
                d.loc[ix,name]=np.interp(d.loc[ix,'x_from_left_mm'],q.X_mm,q[name])
            r[row+'_f0']=np.interp(z,Z,a['f0'])
            r[row+'_F0_mg_s']=1e6*np.interp(z,Z,F)
            r[row+'_feed_x']=np.interp(z,Z,s['xfeed'])
            r[row+'_peak_C']=q.wall_C.max()
        u=pr[pr.row=='upper']
        for label,vals in [('wall25',u.wall_C-25),('wall30',u.wall_C-30),
                           ('half_coverage',.50-u.cover)]:
            r[label+'_mm']=crossing(u.X_mm.to_numpy(),vals.to_numpy())
        r['early_upper_max_C']=u.loc[u.X_mm<265,'wall_C'].max()
        r['upper_30_crossings']=np.sum(np.diff((u.wall_C.to_numpy()>=30).astype(int))==1)
        assert np.isfinite(r['wall30_mm'])
        for i in range(len(Z)):
            channels.append(dict(case=k,channel=i+1,z_mm=Z[i]*1000,xfeed=s['xfeed'][i],
                         x0=s['xf'][i,0],flow_mg_s=s['m'][i]*1e6,liquid_mg_s=L[i]*1e6,
                         f0=a['f0'][i],film_mg_s=F[i]*1e6,remaining_mg_s=1e6*(L[i]-F[i]),
                         inlet_cover=min(1,F[i]/(c.film.wet_limit*s['m'][i])),
                         peak_C=fields['wall_C'][i].max()))
        if k in MAIN:
            if k=='previous':
                ref=pd.read_csv(ROOT/'G4_film075'/'points.csv').query("case=='film'").set_index('sensor')
                assert abs(ref.pred_C-d.set_index('sensor').pred_C).max()<1.e-5
                with np.load(ROOT/'G4_film075'/'film.npz') as prev:
                    assert np.max(abs(prev['wall_C']-fields['wall_C']))<1.e-5
            ts=PropsSI('T','P',s['p'].ravel(),'H',s['h'].ravel(),'R134a')
            r['lookup_error_K']=abs(ts-s['T'].ravel()).max()
            assert r['lookup_error_K']<.006
            for shift in (-1,0,1):
                height.append(compare(k,s,obs,shift)[2])
            np.savez_compressed(OUT/(k+'.npz'),X_mm=s['xx']*1000,Z_mm=Z*1000,
                    dx_mm=s['dx']*1000,m_kg_s=s['m'],x_face=s['xf'],xfeed=s['xfeed'],
                    **fields,**{'balance_'+name:value for name,value in a.items()})
        rows.append(r)
        pts.append(d)
        pr.insert(0,'case',k);curves.append(pr)
        print(k,*(f'{j}={r[j]:.4f}' for j in ['wall30_mm','T7_upper_C','T14_upper_C','T21_upper_C',
                  'T27_lower_C','lower_peak_C','upper_f0','lower_f0','RMSE_K','underfed_inlets']),flush=True)
    v=pd.concat(pts).query('include_in_comparison==1')
    w=v.pivot(index='sensor',columns='case',values='pred_C')
    for k in MAIN:
        print(k,'max grid change K',abs(w[k]-w[k+'_160']).max())
    save(rows,'metrics');save(pd.concat(pts),'points');save(channels,'inlets')
    save(height,'heights');save(pd.concat(curves),'profiles')
    (OUT/'cases.json').write_text(json.dumps({k:asdict(c) for k,c in cases.items()},indent=2),encoding='utf8')
    print('PASS',len(rows),'runs')
if __name__=='__main__':main()
