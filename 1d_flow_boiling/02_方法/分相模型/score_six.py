"""Score at the same physical positions. Never substitute wall maxima for sensor temperatures."""
from model_paths import INPUTS
from run_six import OUT,B,props,positions,pd,np,json,PropsSI
from scipy.interpolate import RegularGridInterpolator
raw=pd.read_csv(INPUTS/'six_cases/observations.csv')
assert len(raw)==18 and raw.T27.eq(0).all() and raw.groupby('case').size().eq(3).all()
tags=['T27','T21','T14','T8','T1']
names=np.array([[f'{st}-{i}' for st in tags] for i in (4,5,6)])
xx=np.array([50.,265.,347.14,429.28,621.28])
zz=np.array(list(positions().values()))*1000
old=pd.read_csv(INPUTS/'wall_sensors.csv')
core=~np.char.startswith(names,'T27-') & (names!='T21-4')
assert core.sum()==11 and raw.loc[raw.row==4,'T21'].isna().all()
assert np.allclose(old.raw_C.to_numpy().reshape(3,5)[core],raw.loc[raw.case=='9090_510',tags].to_numpy()[core])
assert np.allclose(old.x_from_left_mm.to_numpy(),np.tile(xx,3))
runs=pd.DataFrame([json.loads(line) for file in ['runs','extra'] for line in (OUT/(file+'.jsonl')).read_text().splitlines()])
assert not runs.duplicated(['case','test']).any()
assert len(runs)==229 and runs.status.eq('ok').all()
def save(rows,name):
    pd.DataFrame(rows).to_csv(OUT/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.10g')
save(runs,'checks')
def rmse(a):
    return np.sqrt(np.mean(a*a))
def peak(a,mask):
    return names.flat[np.where(mask,a,-np.inf).argmax()]
summary=[];points=[];energy=[]
for k,b in B.iterrows():
    obs=raw[raw.case==k].sort_values('row')[tags].to_numpy()
    obs=np.where(core,obs,np.nan)
    assert np.array_equal(np.isfinite(obs),core)
    f=props(b.p_kPa*1000)
    h0=f[1]+b.x_in*(f[7]-f[1])
    g=props(b.pout_kPa*1000)
    dh=g[7]-h0
    for t in ['W','L']:
        m=b['flow_'+t+'_kgh']/3600
        sat=m*dh
        energy.append(dict(case=k,test=t,p_in_kPa=b.p_kPa,pout_meas_kPa=b.pout_kPa,
            x_in=b.x_in,flow_kgh=m*3600,heat_W=b.heat_W,Tsat_in_C=f[0]-273.15,Tsat_out_C=g[0]-273.15,
            P_sat_W=sat,load=b.heat_W/sat,double_load=2*b.heat_W/sat,
            mixed_out_C=PropsSI('T','P',b.pout_kPa*1000,'H',h0+b.heat_W/m,'R134a')-273.15,
            mass_sat_kgh=b.heat_W/dh*3600))
    for r in runs[runs.case==k].itertuples():
        t=r.test
        if t in ['W','L','grid']:
            assert np.allclose([r.pin,r.quality,r.heat,r.flow*3600,r.cseg,r.coupling,r.exchange_m,r.inlet,r.wet_limit],
                               [b.p_kPa*1000,b.x_in,b.heat_W,b.flow_L_kgh if t=='L' else b.flow_W_kgh,.75,1,.25,.6,.1])
        with np.load(OUT/'fields'/f'{k}_{t}.npz') as z:
            def sample(var,X=xx,Z=zz):
                return RegularGridInterpolator((z['Z'],z['X']),z[var])((Z[:,None],X[None,:]))
            pred=sample('wall')
            fluid=sample('fluid')
            cover=sample('cover')
            alt=sample('wall',671.28-xx[::-1])
            heights=[sample('wall',Z=zz+np.array([i,0,-i])*1.35) for i in (1,-1)]
        e=pred-obs
        delta=pred[0]-pred[2]
        actual=obs[0]-obs[2]
        d=dict(case=k,test=t,m_kgh=r.flow*3600,Q_W=r.heat,load=r.heat/(r.flow*dh),
               n_valid=int(core.sum()),
               MAE11=abs(e[core]).mean(),RMSE11=rmse(e[core]),bias11=e[core].mean(),
               RMSE8_noT14=rmse(e[core & ~np.char.startswith(names,'T14')]),
               RMSE11_mirror=rmse((alt-obs)[core]),RMSE11_out=rmse((heights[0]-obs)[core]),
               RMSE11_in=rmse((heights[1]-obs)[core]),
               gap_MAE3=abs(delta[2:]-actual[2:]).mean(),
               gap1_obs=actual[-1],gap1_pred=delta[-1],T1_obs=obs[0,-1],T1_pred=pred[0,-1],
               T14_obs=obs[0,2],T14_pred=pred[0,2],T8_pred=pred[0,3],
               peak_obs=peak(obs,core),peak_pred=peak(pred,core),
               peak11_obs_C=obs[core].max(),peak11_pred_C=pred[core].max(),wall_max_C=r.field_peak_C)
        for i,row in enumerate(['upper','middle','lower']):
            d[row+'_MAE']=abs(e[i,core[i]]).mean()
        summary.append(d)
        for i,j in np.ndindex(pred.shape):
            points.append(dict(case=k,test=t,sensor=names[i,j],x_mm=xx[j],z_mm=zz[i],observed_C=obs[i,j],
                     valid11=int(core[i,j]),pred_C=pred[i,j],
                     err_K=e[i,j],fluid_C=fluid[i,j],coverage=cover[i,j]))
save(energy,'energy')
save(points,'points')
save(summary,'metrics')
s=pd.DataFrame(summary)
p=pd.DataFrame(points)
assert p.groupby(['case','test']).err_K.count().eq(11).all()
assert p.loc[p.sensor=='T21-4',['observed_C','err_K']].isna().all().all()
assert not s[['peak_obs','peak_pred']].isin(['T21-4']).any().any()
w=s[s.test=='W'].copy()
diff=p[p.valid11==1].pivot(index=['case','sensor'],columns='test',values='pred_C')
w['grid_delta_K']=abs(diff.W-diff.grid).groupby('case').max().reindex(w.case).to_numpy()
save(w,'baseline')
print(w.round(2).to_string(index=False))
print(pd.DataFrame(energy).round(3).to_string(index=False))
for mask in [s.case.str.endswith(('440','510')),s.case.str.endswith('595'),s.case.notna()]:
    u=s.loc[mask].pivot(index='test',columns='case',values='RMSE11').dropna()
    u['pooled']=np.sqrt((u**2).mean(axis=1))
    if u.shape[1]==5:
        save(u.reset_index(),'four_cases')
        print(u.sort_values('pooled').round(2).to_string())
    print(u.loc[['W','L']])
print(s[s.case.str.endswith('595')].pivot(index='test',columns='case',values=['T14_pred','T1_pred','RMSE11']).round(2).to_string())
print(runs[['dp_res_Pa','energy_res_W','film_res_kgs','lookup_K','mass_res_kgs','vap_res_kgs']].abs().max())
