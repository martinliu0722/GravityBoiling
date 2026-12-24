"""Cross-case tests of unmodified phase-split model G4. Run from 分相模型 with python -B run_six.py."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from run_phase_split import Case,solve,props,positions,Z,PropsSI
from run_film import verify,Film
from model_paths import INPUTS, RESULTS
from dataclasses import asdict,replace
from concurrent.futures import ProcessPoolExecutor
import json
import numpy as np
import pandas as pd
OUT=RESULTS/'six_cases'
B=pd.read_csv(INPUTS/'six_cases/boundaries.csv').set_index('case')
tests={'W':{},'L':{},'grid':dict(n=160),
       'heat90':dict(q=.9),'heat80':dict(q=.8),'heat110':dict(q=1.1),
       'flow110':dict(m=1.1),'flow90':dict(m=.9),'xin_minus':dict(x=-.02),'xin_plus':dict(x=.02),
       'seg50':dict(cseg=.50),'seg100':dict(cseg=1.),
       'beta0':dict(coupling=0.),'beta2':dict(coupling=2.),
       'exchange125':dict(exchange_m=.125),'exchange500':dict(exchange_m=.5),
       'inlet50':dict(inlet=.5),'inlet70':dict(inlet=.7),
       'limit05':dict(wet_limit=.05),'limit15':dict(wet_limit=.15),
       'front20':dict(front_bias=.2),'rear20':dict(front_bias=-.2)}
def run(pair):
    key,name=pair
    r=B.loc[key]
    v=tests[name].copy()
    m=r.flow_L_kgh if name=='L' else r.flow_W_kgh
    f=replace(Film(coupling=1.),**{k:v.pop(k) for k in list(v) if k in Film.__annotations__})
    c=replace(Case(pin=r.p_kPa*1000,flow=m*v.pop('m',1.)/3600,quality=r.x_in+v.pop('x',0.),
                   heat=r.heat_W*v.pop('q',1.),cseg=.75,film=f),**v)
    record=dict(case=key,test=name,**asdict(c))
    record.update(record.pop('film'))
    try:
        s=solve(c)
    except (ValueError,RuntimeError) as exc:
        record.update(status=str(exc))
        print(key,name,'FAILED',exc,flush=True)
        return record
    a=s['film']
    record.update(status='ok',iterations=s['iterations'],dp_res_Pa=s['dp_err'],dq_res_W=s['dq_err'],
        energy_res_W=s['balance'],film_res_kgs=verify(a),mass_res_kgs=s['m'].sum()-c.flow,
        vap_res_kgs=s['m']@s['xfeed']-c.flow*c.quality,dp_kPa=(c.pin-s['pout'])/1000,
        gamma=s['gamma'],nclip=s['nclip'],field_peak_C=s['tw'].max()-273.15,
        upper_vap_pct=(s['m'][24:]@s['xfeed'][24:])/(c.flow*c.quality)*100,
        inlet_res_kgs=a['F'][:,0].sum()-f.inlet*a['liquid'][:,0].sum())
    assert max(abs(record[k]) for k in ['mass_res_kgs','vap_res_kgs','inlet_res_kgs'])<1e-12
    if name in ['W','L']:
        direct=PropsSI('T','P',s['p'].ravel(),'H',s['h'].ravel(),'R134a')
        record['lookup_K']=np.max(abs(direct-s['T'].ravel()))
    np.savez_compressed(OUT/'fields'/f'{key}_{name}.npz',wall=s['tw']-273.15,X=s['xx']*1000,
        Z=Z*1000,fluid=s['T']-273.15,cover=a['coverage'],quality=s['x'],m=s['m'],xfeed=s['xfeed'])
    print(key,name,round(record['field_peak_C'],2),flush=True)
    return record
if __name__=='__main__':
    (OUT/'fields').mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs=[(k,t) for t in tests for k in B.index]
        with (OUT/'runs.jsonl').open('w',encoding='utf8') as log:
            for rec in pool.map(run,jobs):
                print(json.dumps(rec,default=float),file=log,flush=True)
