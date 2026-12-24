"""Compare the five phase-split model mechanisms with measured outer-wall points. Run in Python 3."""
from phase_split_model import (Case, solve, props, grid, N, Z, H, RIB, WIDTH, HEIGHT, HEATED,
                      HEATWIDTH, L, AD, SWITCH, DH, A, AH, PORT, HH, KAL, COVER, W)
from phase_split_model import wall_source
from physics import PropsSI
from dataclasses import asdict,replace
from model_paths import INPUTS, RESULTS
from scipy.interpolate import RegularGridInterpolator
import xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
import json

HERE=RESULTS
OUT=HERE/'results'
ROWS=['upper','middle','lower']
XST=['T1','T7','T14','T21','T27']

def positions():
    # Read the drawing coordinates, not measured mounting heights.
    root=ET.parse(INPUTS/'geometry-03.svg').getroot()
    r=next(t for t in root.iter() if t.tag.endswith('rect') and t.get('width')=='1132')
    centers=sorted({float(t.get('cy')) for t in root.iter() if t.tag.endswith('circle') and t.get('r')=='13'})
    assert len(centers)==3
    y0,dy=map(float,[r.get('y'),r.get('height')])
    return dict(zip(ROWS,[(y0+dy-v)/dy*HEIGHT for v in centers]))

def observations():
    z=positions()
    obs=pd.read_csv(INPUTS/'wall_sensors.csv')
    obs['z_est_mm']=obs.row_location.map(z)*1000
    assert obs.sensor.is_unique and len(obs)==15 and obs.include_in_comparison.sum()==12
    assert obs.loc[obs.station=='T1','observed_C'].isna().all()
    return obs

def compare(name,s,obs,shift=0.):
    # shift > 0 moves the outer rows toward the two edges by shift pitches.
    c=s['c']
    zz=obs.z_est_mm.to_numpy()/1000+shift*(H+RIB)*obs.row_location.map(
        {'upper':1.,'lower':-1.,'middle':0.}).to_numpy()
    xx=obs.x_from_left_mm.to_numpy()/1000
    sample=RegularGridInterpolator((Z,s['xx']),s['tw']-273.15)
    d=obs.copy()
    d.insert(0,'case',name)
    d['z_eval_mm']=zz*1000
    d['pred_C']=sample((zz,xx))
    d['err_K']=d.pred_C-d.observed_C
    valid=d[d.include_in_comparison==1]
    assert len(valid)==12 and np.isfinite(valid.err_K).all()
    out={'case':name,'n':c.n,'shift_pitch':shift,'cseg':c.cseg,'n_valid':len(valid),
         'MAE_K':valid.err_K.abs().mean(),'RMSE_K':np.sqrt((valid.err_K**2).mean()),
         'MAE_without_T14_K':valid[valid.station!='T14'].err_K.abs().mean(),
         'bias_K':valid.err_K.mean(),'peak_sensor':valid.loc[valid.pred_C.idxmax(),'sensor']}
    for row in ROWS:
        out[row+'_MAE_K']=valid[valid.row_location==row].err_K.abs().mean()
    pairs=[]
    for st in XST[1:]:
        z=valid[valid.station==st].set_index('row_location')
        dt=z.loc['upper',['pred_C','observed_C']].astype(float)-z.loc['lower',['pred_C','observed_C']].astype(float)
        out[st+'_delta_K']=dt.pred_C
        for row in ROWS:out[st+'_'+row+'_C']=z.loc[row,'pred_C']
        pairs.append({'case':name,'station':st,'measured_K':dt.observed_C,'simulated_K':dt.pred_C,
                      'error_K':dt.pred_C-dt.observed_C})
    out['delta_MAE_K']=np.mean([abs(r['error_K']) for r in pairs])
    out['upper_T7_to_T14_K']=out['T14_upper_C']-out['T7_upper_C']
    out['T7_to_T14_reversal']=bool(out['T7_delta_K']<0<out['T14_delta_K'])
    out['T27_sorted']=bool(out['T27_upper_C']>out['T27_middle_C']>out['T27_lower_C'])
    return d,pairs,out

def validate(s):
    c=s['c']
    dx,xx,exposed,area,M=grid(c.n)
    source=wall_source(c)
    assert abs(source.sum()-c.heat)<1.e-8 and source.min()>=0
    wall=M@s['tw'].ravel()+s['Q'].ravel()-source.ravel()
    m=s['m']
    p=s['pf']
    path=s['pi']-s['ent']-s['friction'][:,-1]-s['accel'][:,-1]-s['ext']-s['po']-s['pnode']
    x=s['xfeed']
    assert (m>0).all() and np.all((x>=0)&(x<=1))
    assert np.isclose(exposed.sum(),.03894228) and np.isclose(dx.sum(),L)
    assert abs(dx[exposed[0]>0].sum()-HEATED)<1.e-10
    assert np.isfinite(s['tw']).all() and np.min(p)>0
    check=dict(mass_error_kg_s=abs(m.sum()-c.flow),vapour_feed_error_kg_s=abs(m@x-c.flow*c.quality),
               path_error_Pa=max(abs(path).max(),s['dp_err']),energy_error_W=abs(s['balance']),
               wall_residual_W=abs(wall).max(),
               enthalpy_residual_W=abs(np.diff(s['hf'])*m[:,None]-s['Q']).max())
    limits=[1e-10,1e-10,.005,1e-5,1e-6,1e-8]
    for k,limit in zip(check,limits):
        assert check[k]<limit,(k,check[k])
    return check

def report(s):
    c=s['c']
    i,j=np.unravel_index(s['tw'].argmax(),s['tw'].shape)
    m=s['m']
    wet=(s['x']>0)&(s['x']<1)&(s['exposed']>0)
    sup=s['xf'][:,-1]>1
    return dict(iterations=s['iterations'],gamma=s['gamma'],inlet_alpha_clipped=s['nclip'],
                upper_feed_vapour_pct=100*m[24:]@s['xfeed'][24:]/(c.flow*c.quality),
                upper_flow_pct=100*m[24:].sum()/c.flow,flow_cv_pct=100*m.std()/m.mean(),
                dp_Pa=c.pin-s['pout'],peak_C=s['tw'][i,j]-273.15,peak_ch=i+1,
                peak_X_mm=s['xx'][j]*1000,overheated=int(sup.sum()),
                q_negative_cells=int((s['Q']<0).sum()),q_reverse_W=-s['Q'][s['Q']<0].sum(),
                min_G=(m/A).min(),max_G=(m/A).max(),heated_twophase_min_Bo=s['bo'][wet].min(),
                heated_twophase_max_Bo=s['bo'][wet].max(),
                **validate(s))

def save(rows,name):
    pd.DataFrame(rows).to_csv(OUT/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.10g')

def main():
    OUT.mkdir(exist_ok=True)
    obs=observations()
    cases={g:Case(group=g) for g in SWITCH}
    for g in SWITCH:
        for n in (40,160):cases[g+'_'+str(n)]=replace(cases[g],n=n)
    for k in (0.,.25,.50,.75):
        cases['G4_cseg_'+str(k)]=replace(cases['G4'],cseg=k)
    for modifier,params in [('S1',dict(slip='homogeneous')),('Zivi',dict(slip='zivi')),
                       ('sqrt',dict(exponent=.5)),('square',dict(exponent=2.)),
                       ('halfDh',dict(hdiam=np.sqrt(AH)/2))]:
        cases['G4_'+modifier]=replace(cases['G4'],**params)
    summaries=[];sampling=[];agreement=[];deltas=[];curves=[];all_ch=[]
    for k,c in cases.items():
        s=solve(c)
        d,pairs,r=compare(k,s,obs)
        r.update(report(s))
        summaries.append(r)
        print(k, 'RMSE',round(r['RMSE_K'],3),'T27 diff',round(r['T27_delta_K'],3),
              'T14 diff',round(r['T14_delta_K'],3),'peak',round(r['peak_C'],2),flush=True)
        if k in SWITCH:
            test=PropsSI('T','P',s['p'].ravel(),'H',s['h'].ravel(),'R134a')
            r['T_lookup_error_K']=np.max(abs(test-s['T'].ravel()))
            assert r['T_lookup_error_K']<.006
            agreement.append(d)
            deltas.extend(pairs)
            for shift in (-2,-1,0,1,2):
                sampling.append(compare(k,s,obs,shift)[2])
            for row,z in positions().items():
                tw=[np.interp(z,Z,t)-273.15 for t in s['tw'].T]
                curves.extend(dict(case=k,row=row,x_mm=xx*1000,wall_C=t) for xx,t in zip(s['xx'],tw))
            for i in range(N):
                all_ch.append(dict(case=k,channel=i+1,z_mm=Z[i]*1000,m_g_s=s['m'][i]*1000,
                     x_feed=s['xfeed'][i],x_in=s['xf'][i,0],x_out_eq=s['xf'][i,-1],
                     max_wall_C=s['tw'][i].max()-273.15,heat_W=s['Q'][i].sum(),
                     dp_Pa=s['pf'][i,0]-s['pf'][i,-1]))
            np.savez_compressed(OUT/(k+'.npz'),x_m=s['xx'],z_m=Z,Twall_C=s['tw']-273.15,
                     fluid_C=s['T']-273.15,x_eq=s['x'],x_di=s['di'],alpha=s['alpha'],p_Pa=s['p'],
                     htc=s['ht'],Q_W=s['Q'],dry_weight=s['dry_weight'],flow_kg_s=s['m'])
        save(summaries,'summary')
        if k=='G4':
            save(pd.concat(agreement,ignore_index=True),'points')
            save(curves,'curves');save(deltas,'contrast');save(all_ch,'channels');save(sampling,'height_sensitivity')
    tab=pd.DataFrame(summaries).set_index('case')
    assert abs(tab.loc['G3','T27_delta_K']-tab.loc['G4_cseg_0.0','T27_delta_K'])<1e-6
    (OUT/'inputs.json').write_text(json.dumps(dict(cases={k:asdict(c) for k,c in cases.items()},
        z_from_bottom_m=positions(),width_m=W,height_m=H,rib_m=RIB,cover_m=COVER,al_k=KAL,
        channels=N,Dh_m=DH,header_m2=AH,header_height_m=HH,port_m=PORT,heated_width_m=HEATWIDTH,
        heated_length_m=HEATED,adiabatic_end_m=AD),indent=2),encoding='utf-8')
    print('PASS',len(summaries),'cases')
if __name__=='__main__':main()
