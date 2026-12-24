"""Run the baseline model at the downstream representative point. Outputs are SI unless labelled."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from dataclasses import asdict,replace
import csv,json,time
from pathlib import Path
import numpy as np
from baseline_model import Case,solve,N,Z,L,END,WIDTH,A,thermal_grid,props
from physics import PropsSI
import argparse

OUT=Path(__file__).resolve().parents[2]/'03_结果'/'基准模型'/'results'

def write_table(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

def first(x,margin):
    # Positive means still wet; interpolate first sign reversal.
    hits=margin<=0
    j=np.argmax(hits,axis=1)
    i=np.arange(N)
    k=np.maximum(j-1,0)
    d=margin[i,k]-margin[i,j]
    ratio=np.divide(margin[i,k],d,out=np.zeros(N),where=d>0)
    return np.where(np.any(hits,axis=1),x[k]+(x[j]-x[k])*ratio,np.nan)

def extract(s):
    c=s['c']
    dx,area,_=thermal_grid(c.n)
    xpos=np.cumsum(dx)-dx/2-END
    face=np.linspace(0,L,c.n+1)
    tw=s['tw']-273.15
    xf=s['xf']
    # Evaluate dryout margin at both ends and at cell centres.
    xc=np.r_[0,xpos[1:-1],L]
    di=s['di'][:,1:-1]
    margin=np.c_[xf[:,0],s['x'][:,1:-1],xf[:,-1]]
    margin=np.c_[di[:,0],di,di[:,-1]]-margin
    dry=first(xc,margin) if c.heat else np.full(N,np.nan)
    sup=first(face,1-xf)
    friction=s['fric'][:,-1]
    acceleration=s['accel'][:,-1]
    m=s['m']
    dp=s['pf'][:,0]-s['pf'][:,-1]
    hot=np.unravel_index(tw.argmax(),tw.shape)
    dpt=c.inlet-s['pout']
    hsat=props(s['pout'])
    bo=s['bo'][:,1:-1]
    G=m/A
    mis=(s['pinloss']+(s['pin']-s['pi'])+s['local_in']+dp+s['local_out']+s['po']+s['lossout'])-dpt
    summary=dict(n=c.n,g_m_s2=c.g,delta=c.delta,edge=c.edge,Q_W=c.heat,iterations=s['iterations'],
        dp_plate_Pa=dpt,pout_abs_Pa=s['pout'],outlet_mixed_xeq=(s['hmix']-hsat[1])/(hsat[7]-hsat[1]),
        flow_cv_pct=100*m.std()/m.mean(),min_flow_g_s=m.min()*1e3,max_flow_g_s=m.max()*1e3,
        lower24_share_pct=100*m[:24].sum()/m.sum(),max_wall_C=tw.max(),mean_wall_C=np.average(tw,weights=area),
        hot_channel=hot[0]+1,hot_X_mm=(xpos[hot[1]]+.0055)*1e3,
        dry_channels=np.isfinite(dry).sum(),superheated_channels=np.isfinite(sup).sum(),
        first_dry_mm=np.nanmin(dry)*1e3 if np.isfinite(dry).any() else None,
        first_dry_channel=np.nanargmin(dry)+1 if np.isfinite(dry).any() else None,
        min_margin=margin.min() if c.heat else None,pressure_residual_Pa=s['pres'],path_error_Pa=np.max(abs(mis)),
        heat_cell_residual_W=s['heaterr'],energy_error_W=s['energy'],mass_error_kg_s=m.sum()-c.flow,
        min_G=G.min(),max_G=G.max(),min_Bo_wet=bo.min(),max_Bo_wet=bo.max(),
        min_xdi=di.min(),max_xdi=di.max(),min_xout=xf[:,-1].min(),max_xout=xf[:,-1].max(),
        **{k:getattr(c,k) for k in ['slip','power','friction','boiling','loss']})
    channel=dict(channel=np.arange(1,N+1),Z_mm=Z*1000,flow_g_s=m*1e3,flux_kg_m2s=G,
        inlet_liquid_g_s=m*(1-xf[:,0])*1e3,inlet_vapor_g_s=m*xf[:,0]*1e3,
        inlet_x=xf[:,0],exit_xeq=xf[:,-1],exit_vapor_fraction_mass=np.clip(xf[:,-1],0,1),
        max_wall_C=tw.max(axis=1),mean_wall_C=np.average(tw,weights=dx,axis=1),heat_W=s['Q'].sum(axis=1),
        pin_abs_Pa=s['pf'][:,0],pout_abs_Pa=s['pf'][:,-1],dp_straight_Pa=dp,
        dp_friction_Pa=friction,dp_acceleration_Pa=acceleration,
        dp_in_port_Pa=np.full(N,s['pinloss']),dp_in_header_Pa=s['pin']-s['pi'],
        dp_entrance_Pa=s['local_in'],dp_exit_Pa=s['local_out'],dp_out_header_Pa=s['po'],
        dp_out_port_Pa=np.full(N,s['lossout']),dry_from_start_mm=dry*1e3,superheat_from_start_mm=sup*1e3)
    field=dict(channel=np.repeat(np.arange(1,N+1),c.n+2),X_mm=np.tile((xpos+.0055)*1e3,N),
        section=np.tile(['inlet_strip']+['straight']*c.n+['outlet_strip'],N),
        pressure_abs_Pa=s['p'].ravel(),enthalpy_J_kg=s['h'].ravel(),xeq=s['x'].ravel(),
        fluid_C=s['T'].ravel()-273.15,wall_C=tw.ravel(),heat_W=s['Q'].ravel(),htc_W_m2K=s['ht'].ravel(),
        xdi=np.pad(di,((0,0),(1,1)),constant_values=np.nan).ravel())
    return summary,channel,field

def records(d):
    return [dict(zip(d,row)) for row in zip(*d.values())]

def onset(c):
    """Coarse upward continuation, then bracket the first dryout."""
    sat=props(c.inlet)
    base=c.flow*(1-c.quality)*(sat[7]-sat[1])
    steps=[]
    def test(q,guess):
        case=replace(c,heat=q)
        s=solve(case,guess)
        a,_,_=extract(s)
        steps.append(dict(n=c.n,g=c.g,Q_W=q,margin=a['min_margin'],iterations=a['iterations'],
                          first_dry_channel=a['first_dry_channel'],max_wall_C=a['max_wall_C'],
                          residual_Pa=a['pressure_residual_Pa'],energy_error_W=a['energy_error_W']))
        return a['min_margin'],s['y']
    low=0.
    guess=None
    for high in base*np.arange(1,13)/10:
        margin,y=test(high,guess)
        if margin<=0:
            break
        low,guess=high,y
    else:
        raise RuntimeError('Dryout not bracketed')
    if low==0:
        raise RuntimeError('Initial point already dry')
    while high-low>base*.0005:
        q=.5*(high+low)
        margin,y=test(q,guess)
        if margin>0:
            low,guess=q,y
        else:
            high=q
    return dict(n=c.n,g=c.g,wet_W=low,dry_W=high),steps

def main(extended):
    OUT.mkdir(exist_ok=True)
    cases={}
    ref=Case(n=80)
    for key,g in [('A',0.),('B',ref.g)]:
        cases[key]=replace(ref,g=g)
    cases['C']=replace(ref,delta=.10)
    if extended:
        cases['flip']=replace(ref,g=-ref.g)
        for g,tag in [(ref.g,'down'),(-ref.g,'up')]:
            for b in [-.1,-.05,.05,.1]:
                for edge in (False,True):
                    if tag=='down' and b==.1 and not edge:
                        continue
                    cases[f'{tag}_{int(100*b):+d}_'+('edge' if edge else 'even')]=replace(ref,g=g,delta=b,edge=edge)
        for key in ('A','B'):
            for n in (40,160):
                cases[f'{key}_{n}']=replace(cases[key],n=n)
            for name,changes in [('fast',dict(power=.5)),('slow',dict(power=2.)),
                                 ('slip2',dict(slip=2.)),('C12',dict(friction='C12')),
                                 ('lowK',dict(loss=.8)),('highK',dict(loss=1.2)),
                                 ('KB',dict(boiling='KB')),('KB_C12',dict(boiling='KB',friction='C12'))]:
                cases[key+'_'+name]=replace(cases[key],**changes)
    summaries=[]
    channels=[]
    start=time.monotonic()
    for name,c in cases.items():
        s=solve(c)
        a,b,f=extract(s)
        summaries.append(dict(case=name,**a))
        channels.extend(dict(case=name,**r) for r in records(b))
        if name in ('A','B','C'):
            write_table(OUT/(name+'_field.csv'),records(f))
        print(name,round(a['dp_plate_Pa'],3),round(a['max_wall_C'],3),a['hot_channel'],
              a['dry_channels'],a['superheated_channels'],round(time.monotonic()-start,1),flush=True)
        write_table(OUT/'summary.csv',summaries)
        write_table(OUT/'channels.csv',channels)
    (OUT/'cases.json').write_text(json.dumps({k:asdict(v) for k,v in cases.items()},indent=2),encoding='utf8')
    if extended:
        bounds=[]; history=[]
        for n in (40,80,160):
            for key in ('A','B'):
                bracket,steps=onset(replace(cases[key],n=n))
                bounds.append(bracket);history.extend(steps)
                print(bracket,flush=True)
                write_table(OUT/'onset.csv',bounds)
                write_table(OUT/'continuation.csv',history)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--quick',action='store_true',help='A/B/C only, stored in quick/')
    args=parser.parse_args()
    if args.quick:
        OUT=OUT.parent/'quick'
    main(not args.quick)
