"""R134a boundary audit. Run in 分相模型 with python -B audit_595.py. SI in CoolProp."""
from run_six import B,OUT,Case,Film,solve,positions,Z,PropsSI,verify,np,pd,ProcessPoolExecutor
from scipy.interpolate import RegularGridInterpolator
from model_paths import INPUTS
import re
import CoolProp
D=OUT/'thermo595'
D.mkdir(exist_ok=True)
src=(INPUTS.parent/'1D两相流模型对标实验工况汇总.txt').read_text(encoding='utf-8-sig').replace('−','-')
def from_table(n,key):
    part=src.split('表 '+str(n)+'  ')[1]
    line=next(l for l in part.splitlines() if l.startswith(key+' '))
    return [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?',line[len(key):].replace('–',' '))]
def prop(out,p,kind,x):
    return PropsSI(out,'P',p,kind,x,'R134a')
def ts(p):return prop('T',p,'Q',0)-273.15
def h(p,x):return prop('H',p,'Q',x)
def pt(p,t):return prop('H',p,'T',t+273.15)
def ph(p,e):return prop('T',p,'H',e)-273.15
def ps(t):return PropsSI('P','T',t+273.15,'Q',0,'R134a')
def save(a,name):
    pd.DataFrame(a).to_csv(D/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.10g')
def audit():
    states=[]; flows=[]
    for k,r in B.iterrows():
        mw,ms,mmin,mmax,pi,pis,pimin,pimax,po,pos,pomin,pomax=from_table(1,k)
        ti,tis,timin,timax,to,tos,tomin,tomax,tsmean,tssd,sh,shsd,x=from_table(2,k)
        start,end,n,ml,tp,tf,qtable,hr,hfix,cv=from_table(3,k)
        np.testing.assert_allclose([pi,po,x,mw/2,ml/2,qtable/2],[r.p_kPa,r.pout_kPa,r.x_in,r.flow_W_kgh,r.flow_L_kgh,r.heat_W])
        pi*=1000;po*=1000
        hi=h(pi,x);fg=h(pi,1)-h(pi,0);hv=h(po,1);hl=h(po,0)
        states.append(dict(case=k,pin_kPa=pi/1000,pout_kPa=po/1000,Tin_C=ti,Tin_sd=tis,Ts_in_C=ts(pi),Tin_minus_Ts_K=ti-ts(pi),
            Tout_C=to,Tout_sd=tos,Ts_out_C=ts(po),Ts_out_reported_C=tsmean,SH_reported_K=sh,SH_sd=shsd,SH_from_means_K=to-ts(po),
            xin=x,hf_in_kJkg=h(pi,0)/1000,hg_in_kJkg=h(pi,1)/1000,hin_kJkg=hi/1000,hf_out_kJkg=hl/1000,hg_out_kJkg=hv/1000,
            dh_to_vap_kJkg=(hv-hi)/1000,psat_Tin_kPa=ps(ti)/1000,psat_Tout_kPa=ps(to)/1000,
            pmin_in_kPa=pimin,pmin_out_kPa=pomin,Ts_min_in_C=ts(pimin*1000),Ts_min_out_C=ts(pomin*1000),
            max_total_flow_kgh=mmax,hraw_CV_pct=cv,Tout_max_C=tomax))
        for tag,m in [('W',mw/7200),('L',ml/7200)]:
            q=r.heat_W
            ho=hi+q/m
            rec=dict(case=k,flow_tag=tag,flow_kgh=m*3600,Q_W=q,q_over_m_kJkg=q/m/1000,Qsat_W=m*(hv-hi),Q_minus_Qsat_W=q-m*(hv-hi),
                 h_out_balance_kJkg=ho/1000,xeq_out=(ho-hl)/(hv-hl),Tmix_at_pout_C=ph(po,ho),SH_balance_K=ph(po,ho)-ts(po))
            if k=='9090_595':
                href=pt(po,to)
                rec.update(hout_if_PT_kJkg=href/1000,Q_at_Tout_W=m*(href-hi),excess_W=q-m*(href-hi),
                    m_at_Tout_kgh=q/(href-hi)*3600,hin_at_Tout_kJkg=(href-q/m)/1000,
                    xin_at_Tout=(href-q/m-h(pi,0))/fg,Q_at_maxTout_W=m*(pt(po,tomax)-hi),
                    Q_superheat_W=m*(href-hv),Qsat_liquid_in_to_Tout_W=m*(href-h(pi,0)))
            if k=='8595_595':
                rec.update(hin_if_liquid_PT_kJkg=pt(pi,ti)/1000,hout_if_liquid_PT_kJkg=pt(po,to)/1000,
                    Q_if_liquid_both_W=m*(pt(po,to)-pt(pi,ti)),Q_if_liquid_out_given_xin_W=m*(pt(po,to)-hi))
            flows.append(rec)
    save(states,'states');save(flows,'balance')
    print(pd.DataFrame(states).round(3).to_string(index=False))
    print(pd.DataFrame(flows).round(3).to_string(index=False))
    return pd.DataFrame(flows)
def network(item):
    k,tag,name,m,q,p,x,seg,front=item
    c=Case(pin=p,flow=m/3600,quality=x,heat=q,cseg=seg,film=Film(coupling=1.),front_bias=front)
    s=solve(c)
    z=np.array(list(positions().values()))
    xx=np.array([50.,265.,347.14,429.28,621.28])/1000
    def sample(a):
        return RegularGridInterpolator((Z,s['xx']),a)((z[:,None],xx[None,:]))
    obs=pd.read_csv(INPUTS/'six_cases/observations.csv').query('case==@k').sort_values('row')[['T27','T21','T14','T8','T1']].to_numpy()
    obs[:,0]=np.nan
    valid=np.isfinite(obs)
    assert valid.sum()==11 and not valid[0,1]
    wall=sample(s['tw']-273.15);fluid=sample(s['T']-273.15);cov=sample(s['film']['coverage'])
    err=wall-obs
    hm=s['hm'];po=s['pout']
    assert abs(hm-h(p,x)-q/c.flow)<.01
    if name=='base':
        with np.load(OUT/'fields'/f'{k}_{tag}.npz') as a:
            np.testing.assert_allclose(a['wall'],s['tw']-273.15,atol=1e-6,rtol=0)
    row=dict(case=k,flow_tag=tag,test=name,m_kgh=m,Q_W=q,pin_kPa=p/1000,xin=x,hin_kJkg=h(p,x)/1000,cseg=seg,front_bias=front,
         dp_kPa=(p-po)/1000,hm_kJkg=hm/1000,Tmix_C=ph(po,hm),SH_mix_K=ph(po,hm)-ts(po),
         gamma=s['gamma'],upper_half_vap_pct=100*(s['xfeed'][24:]@s['m'][24:])/(c.flow*x),
         superheated_channels=int((s['xf'][:,-1]>1).sum()),T14upper_C=wall[0,2],T8upper_C=wall[0,3],
         T1upper_C=wall[0,4],T1middle_C=wall[1,4],T1lower_C=wall[2,4],T1upper_fluid_C=fluid[0,4],
         T1upper_wall_minus_fluid_K=wall[0,4]-fluid[0,4],T1upper_cover=cov[0,4],
         RMSE11_K=np.sqrt(np.mean(err[valid]**2)),dp_res_Pa=s['dp_err'],energy_res_W=s['balance'],film_res_kgs=verify(s['film']))
    pts=[dict(case=k,flow_tag=tag,test=name,sensor=['T27','T21','T14','T8','T1'][j]+'-'+str(i+4),
         obs_C=obs[i,j],wall_C=wall[i,j],fluid_C=fluid[i,j],cover=cov[i,j],err_K=err[i,j]) for i,j in zip(*np.where(valid))]
    return row,pts
def jobs(df):
    tasks=[]
    for r in df[df.case.str.endswith('595')].itertuples():
        b=B.loc[r.case];pi=b.p_kPa*1000;po=b.pout_kPa*1000
        def add(name,m=r.flow_kgh,q=r.Q_W,p=pi,x=b.x_in,seg=.75,front=0.):
            tasks.append((r.case,r.flow_tag,name,m,q,p,x,seg,front))
        add('base')
        if r.case=='9090_595':
            add('match_heat',q=r.Q_at_Tout_W)
            add('match_heat_weak_seg',q=r.Q_at_Tout_W,seg=.375)
            add('match_heat_no_seg',q=r.Q_at_Tout_W,seg=0.)
            if r.flow_tag=='L':
                add('match_x',x=r.xin_at_Tout)
                add('match_flow',m=r.m_at_Tout_kgh)
                add('trial_x060',x=.060)
        if r.case=='8595_595':
            p=po+1000.
            add('pressure_only',p=p,x=(h(pi,b.x_in)-h(p,0))/(h(p,1)-h(p,0)))
            add('no_seg',seg=0.)
            add('front80',front=.8)
    return tasks
if __name__=='__main__':
    print('CoolProp',CoolProp.__version__)
    df=audit()
    with ProcessPoolExecutor(max_workers=3) as pool:
        result=list(pool.map(network,jobs(df)))
    save([r for r,p in result],'network')
    save([v for r,p in result for v in p],'points')
    print(pd.DataFrame([r for r,p in result]).round(4).to_string(index=False))
