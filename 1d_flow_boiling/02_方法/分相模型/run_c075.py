"""Reproduce the phase-split model G4 Cseg=0.75 case, with independent diagnostic perturbations."""
from dataclasses import asdict,replace
from model_paths import RESULTS
import json
import numpy as np
import pandas as pd
from run_phase_split import observations,positions,compare,report,ROWS,OUT,PropsSI
from phase_split_model import Case,solve,wall_source,props,Z,AD,L,HEATED,H,RIB

DEST=RESULTS/'G4_c075'
BASE=Case(group='G4',cseg=.75)

def crossing(xx,v):
    hits=np.flatnonzero(v>=0)
    if not hits.size:return np.nan
    j=hits[0]
    if not j:return xx[j]
    return np.interp(0,v[j-1:j+1],xx[j-1:j+1])

def save(data,name):
    pd.DataFrame(data).to_csv(DEST/(name+'.csv'),encoding='utf-8-sig',index=False,float_format='%.10g')

def profiles(s):
    m=s['m']
    X=s['xx']*1000
    fields=dict(wall_C=s['tw']-273.15,fluid_C=s['T']-273.15,
                Tsat_C=props(s['p'])[0]-273.15,x_eq=s['x'],x_di=s['di'],
                htc_W_m2K=s['ht'],Q_W_m=s['Q']/s['dx'],p_kPa=s['p']*.001,
                alpha=s['alpha'],bond_dry_weight=s['dry_weight'])
    rows=[]
    for row,z in positions().items():
        def interp(a):
            return np.array([np.interp(z,Z,t) for t in a.T])
        r=pd.DataFrame(dict(row=row,z_mm=z*1000,X_mm=X,**{k:interp(a) for k,a in fields.items()}))
        r['feed_x']=np.interp(z,Z,s['xfeed'])
        r['feed_g_s']=1000*np.interp(z,Z,m)
        r['feed_liquid_g_s']=1000*np.interp(z,Z,m*(1-s['xfeed']))
        rows.append(r)
    return fields,pd.concat(rows,ignore_index=True)

def main():
    DEST.mkdir(exist_ok=True)
    obs=observations()
    cases=dict(base=BASE,fine=replace(BASE,n=160),stronger=replace(BASE,cseg=1.),
               faster_decay=replace(BASE,exponent=.5),less_flow=replace(BASE,flow=.85*BASE.flow),
               more_heat=replace(BASE,heat=1.15*BASE.heat),front20=replace(BASE,front_bias=.2))
    metrics=[]
    for key,c in cases.items():
        s=solve(c)
        pts,_,detail=compare(key,s,obs)
        detail.update(report(s))
        fields,pr=profiles(s)
        u=pr[pr.row=='upper']
        for label,value in [('di',u.x_eq-u.x_di),('sat_vapour',u.x_eq-1),
                            ('wall25',u.wall_C-25),('wall30',u.wall_C-30)]:
            detail[label+'_mm']=crossing(u.X_mm.to_numpy(),value.to_numpy())
        detail['top_liquid_pct']=100*s['m'][24:]@(1-s['xfeed'][24:])/(c.flow*(1-c.quality))
        detail['upper_inlet_x']=u.feed_x.iloc[0]
        detail['upper_liquid_g_s']=u.feed_liquid_g_s.iloc[0]
        detail['max_T14_C']=max(np.interp(347.14,s['xx']*1000,t) for t in fields['wall_C'])
        detail['max_T21_C']=max(np.interp(429.28,s['xx']*1000,t) for t in fields['wall_C'])
        metrics.append(detail)
        print(key,*(f'{k}={detail[k]:.3f}' for k in ['di_mm','wall30_mm','T14_upper_C',
                'T21_upper_C','T27_upper_C','T27_middle_C','peak_C','RMSE_K']),flush=True)
        if key=='front20':
            front=wall_source(c)[:,s['xx']<L/2].sum()
            assert np.isclose(front,.60*c.heat)
        if key!='base':continue
        test=PropsSI('T','P',s['p'].ravel(),'H',s['h'].ravel(),'R134a')
        detail['T_lookup_error_K']=abs(test-s['T'].ravel()).max()
        assert detail['T_lookup_error_K']<.006
        save(pr,'profiles')
        for row in ROWS:
            r=pr[pr.row==row]
            b=pts.row_location==row
            for col in r.columns[4:]:
                pts.loc[b,col]=np.interp(pts.loc[b,'x_from_left_mm'],r.X_mm,r[col])
            assert np.allclose(pts.loc[b,'pred_C'],np.interp(pts.loc[b,'x_from_left_mm'],r.X_mm,r.wall_C))
        save(pts,'points')
        save([compare(key,s,obs,shift)[2] for shift in [-2,-1,0,1,2]],'heights')
        save([dict(channel=i+1,z_mm=z*1000,feed_x=s['xfeed'][i],m_g_s=1000*s['m'][i],
                   liquid_g_s=1000*s['m'][i]*(1-s['xfeed'][i]),
                   dryout_mm=crossing(1000*s['xx'],s['x'][i]-s['di'][i]),
                   wall30_mm=crossing(1000*s['xx'],fields['wall_C'][i]-30),
                   outlet_xeq=s['xf'][i,-1]) for i,z in enumerate(Z)],'channels')
        np.savez_compressed(DEST/'field.npz',X_mm=1000*s['xx'],Z_mm=1000*Z,
                            dx_mm=1000*s['dx'],source_W=wall_source(c),**fields)
    tab=pd.DataFrame(metrics).set_index('case')
    old=pd.read_csv(OUT/'summary.csv').set_index('case')
    cols=[k for k in tab if k.endswith(('_upper_C','_middle_C','_lower_C'))]
    assert len(cols)==12
    for k,prev in [('base','G4_cseg_0.75'),('stronger','G4')]:
        assert (tab.loc[k,cols]-old.loc[prev,cols]).abs().max()<1e-5
    delta=(tab.loc['base',cols]-tab.loc['fine',cols]).abs().max()
    print('PASS. 80 vs 160 cells, max 12-point difference K',delta)
    save(metrics,'metrics')
    (DEST/'cases.json').write_text(json.dumps({k:asdict(c) for k,c in cases.items()},indent=2),encoding='utf8')

if __name__=='__main__':main()
