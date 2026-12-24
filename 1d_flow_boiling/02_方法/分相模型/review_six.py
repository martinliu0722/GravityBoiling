"""Section 10. Independent rescoring of archived fields, energy bounds and grouped errors."""
from model_paths import INPUTS, RESULTS
import sys
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from scipy.interpolate import RegularGridInterpolator

root=RESULTS
sys.path.insert(0,str(RESULTS.parents[2]/'case_4_one_plate/mesh/.deps'))
from CoolProp.CoolProp import PropsSI
d=root/'six_cases'
out=d/'review'
out.mkdir(exist_ok=True)
def read(name):
    return pd.read_csv(d/(name+'.csv'))
b=pd.read_csv(INPUTS/'six_cases/boundaries.csv').set_index('case')
obs=pd.read_csv(INPUTS/'six_cases/observations.csv').set_index(['case','row'])
checks=read('checks').set_index(['case','test'])
scores=read('metrics').set_index(['case','test'])
p=read('points')
assert len(checks)==229 and checks.status.eq('ok').all() and checks.index.is_unique
assert set(checks.index)==set(scores.index)==set(p.groupby(['case','test']).groups)
for (k,t),g in p.groupby(['case','test']):
    r=checks.loc[(k,t)]
    if t in ['W','L','grid']:
        v=b.loc[k]
        np.testing.assert_allclose([r.pin,r.quality,r.flow*3600,r.heat,r.cseg,r.coupling,r.inlet,r.equilibrium,r.exchange_m,r.wet_limit,r.n],
            [v.p_kPa*1000,v.x_in,v.flow_L_kgh if t=='L' else v.flow_W_kgh,v.heat_W,.75,1,.6,.6,.25,.1,160 if t=='grid' else 80])
    assert set(g.loc[g.valid11==0,'sensor'])=={'T21-4','T27-4','T27-5','T27-6'}
    q=g[g.valid11==1]
    assert len(q)==q.sensor.nunique()==11
    real=np.array([obs.loc[(k,int(tag[-1])),tag[:-2]] for tag in q.sensor])
    np.testing.assert_allclose(real,q.observed_C)
    with np.load(d/'fields'/f'{k}_{t}.npz') as a:
        y=RegularGridInterpolator((a['Z'],a['X']),a['wall'])(q[['z_mm','x_mm']].to_numpy())
    np.testing.assert_allclose(y,q.pred_C,atol=1e-6,rtol=0)
    np.testing.assert_allclose(y-real,q.err_K,atol=1e-6,rtol=0)
    z=scores.loc[(k,t)]
    np.testing.assert_allclose([np.sqrt(np.mean((y-real)**2)),abs(y-real).mean()],[z.RMSE11,z.MAE11],atol=1e-6)
    assert q.sensor.iloc[y.argmax()]==z.peak_pred and q.sensor.iloc[real.argmax()]==z.peak_obs
print('Verified 229 fields and 2519 valid interpolations')
energy=read('energy')
for r in energy.itertuples():
    h0=PropsSI('H','P',r.p_in_kPa*1000,'Q',r.x_in,'R134a')
    hg=PropsSI('H','P',r.pout_meas_kPa*1000,'Q',1,'R134a')
    temp=PropsSI('T','P',r.pout_meas_kPa*1000,'H',h0+r.heat_W*3600/r.flow_kgh,'R134a')-273.15
    np.testing.assert_allclose([(hg-h0)*r.flow_kgh/3600,temp],[r.P_sat_W,r.mixed_out_C],atol=1e-4)
hot=energy[energy.case=='9090_595'].copy()
dh=PropsSI('H','P',599900,'T',306.15,'R134a')-PropsSI('H','P',604100,'Q',.178,'R134a')
hot['Q_at_33C_W']=dh*hot.flow_kgh/3600
hot['flow_at_33C_and_936W_kgh']=3600*hot.heat_W/dh
hot.to_csv(out/'energy_9090_595.csv',index=False,float_format='%.7g')
tests=['W','L','beta0','b1.5_c0.75','beta2','b2.5_c0.75','exchange500','seg50','seg100','inlet50','limit15','grid']
p=p[p.valid11==1].copy()
p['row']=p.sensor.str[-1].map({'4':'upper','5':'middle','6':'lower'})
p['sq']=p.err_K**2
def report(g):
    ret=dict(n=len(g),RMSE_K=np.sqrt(g.sq.mean()),MAE_K=g.err_K.abs().mean(),bias_K=g.err_K.mean())
    for row,h in g.groupby('row'):
        ret[row+'_MAE_K']=h.err_K.abs().mean()
    return ret
groups=[]
for t in tests:
    q=p[p.test==t]
    assert len(q)==66
    low=~q.case.str.endswith('595')
    prior=q.case=='9090_510'
    for name,g in [('all6',q),('prior',q[prior]),('other5',q[~prior]),('440_510',q[low]),
                   ('440_510_other3',q[low & ~prior]),('595',q[~low])]:
        groups.append(dict(test=t,subset=name,**report(g)))
groups=pd.DataFrame(groups)
groups.to_csv(out/'groups.csv',index=False,float_format='%.7f')
print(groups.pivot(index='test',columns='subset',values='RMSE_K').round(3).to_string())
w=p[p.test=='W']
v=w.pivot(index='case',columns='sensor',values='err_K')
res=read('baseline').set_index('case')
res['RMSE_L']=scores.xs('L',level='test').RMSE11
res['SSE_pct']=100*w.groupby('case').sq.sum()/w.sq.sum()
for key in ['T14-4','T8-5','T1-6']:
    res[key+'_error_K']=v[key]
res['upper_rise_meas_K']=res.T1_obs-res.T14_obs
res['upper_rise_calc_K']=res.T1_pred-res.T14_pred
res.to_csv(out/'case_results.csv',float_format='%.7f')
print('L worsens',sum(res.RMSE_L>res.RMSE11),'of 6. Max grid change',res.grid_delta_K.max())
print(groups.query("test=='W'").round(3).to_string(index=False))
print('grid change and mirror shift',res.grid_delta_K.max(),abs(res.RMSE11_mirror-res.RMSE11).max())
print('595 energy limits',hot.Q_at_33C_W.to_list(),hot.flow_at_33C_and_936W_kgh.iloc[0])


ink,mid,teal,rust,blue,edge='#102F46','#486479','#007D72','#B74420','#44669B','#D9E2EA'
plt.rcParams.update({'font.family':['Microsoft YaHei','DejaVu Sans'],'font.size':12,
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'axes.labelcolor':mid,'axes.edgecolor':edge,'axes.axisbelow':True,
    'xtick.major.size':0,'ytick.major.size':0,'xtick.color':mid,'ytick.color':mid,
    'text.color':ink,'axes.unicode_minus':False,'legend.frameon':False})
def page(title,subtitle):
    f=plt.figure(figsize=(14.5,8.3))
    f.text(.058,.926,title,fontsize=22,weight='bold')
    f.text(.059,.872,subtitle,color=mid,fontsize=13)
    return f
def finish(f,tag,note):
    f.text(.058,.032,note,fontsize=11,color=mid)
    f.savefig(out/(tag+'.png'),dpi=165)
    pdf.savefig(f)
    plt.close(f)
def axis(f,pos,title):
    a=f.add_axes(pos)
    a.set_title(title,loc='left',size=14,color=ink,pad=18,weight='bold')
    a.grid(axis='x',ls=':',color=edge)
    return a
def review():
    f=page('换用末段流量后，六组中有五组误差增大',
           '各工况采用同一组模型参数。W 取整窗平均流量的一半，L 取末段流量中位数的一半，入口状态和单板估算功率不变。')
    a=axis(f,[.148,.215,.36,.55],'各组 11 点 RMSE  /  K')
    y=np.arange(6)[::-1]
    a.set_yticks(y,res.index)
    for yy,(_,r) in zip(y,res.iterrows()):
        a.plot([r.RMSE11,r.RMSE_L],[yy,yy],lw=2,color='#B3C4D0')
        for val,color,sg in [(r.RMSE11,teal,1),(r.RMSE_L,rust,-1)]:
            a.scatter(val,yy,color=color,s=70,zorder=3)
            a.annotate(f'{val:.2f}',(val,yy),xytext=(0,10 if sg==1 else -17),
                       textcoords='offset points',color=color,ha='center',weight='bold',fontsize=10.5)
    a.set(xlim=(0,50),ylim=(-.53,5.53),xlabel='温度误差 / K')
    f.text(.148,.117,'●  W   整窗流量',color=teal,weight='bold')
    f.text(.31,.117,'●  L   末段流量',color=rust,weight='bold')
    a=axis(f,[.61,.215,.345,.55],'W 基线中各工况占总误差平方和的比例')
    a.barh(y,res.SSE_pct,color=[blue,blue,rust,blue,blue,rust],height=.44)
    a.set(yticks=y,yticklabels=res.index,xlim=(0,102),ylim=(-.53,5.53),xlabel='占比 / %')
    for yy,val in zip(y,res.SSE_pct):
        a.text(val+1,yy,f'{val:.1f}%',color=ink,va='center',weight='bold')
    f.text(.61,.117,'9090_595 一组占 W 基线误差平方和的 89.6%',color=rust,weight='bold')
    finish(f,'flow','每组均按相同的 11 个位置计分。W 与 L 均为合成边界。六组合并 RMSE 由 20.20 K 降至 14.89 K，不能据此统一采用 L。')
def diagnostic():
    f=page('同为 595 kPa 档，一组沿程趋势反向，另一组能量收支不符',
           '左图比较上排有效站的外壁温度，右图按给定入口状态、流量和实测平均出口压力核算制冷剂吸热量。')
    a=axis(f,[.078,.225,.399,.53],'8595_595   /   固定 643 W，改变热流分布')
    a.grid(axis='y',color=edge,ls=':')
    for t,color,tag in [('W',rust,'均匀加热'),('front0.8',teal,'热源前移'),('observed',ink,'实测')]:
        q=p[(p.case=='8595_595')&(p.test==('W' if t=='observed' else t))&(p.row=='upper')]
        temp=q.observed_C if t=='observed' else q.pred_C
        a.plot(q.x_mm,temp,color=color,lw=2.3,marker='o',ms=8,label=tag,ls='--' if t=='observed' else '-')
        if t!='front0.8':
            for x,z in zip(q.x_mm,temp):
                offset=(23,-16) if t=='W' and x<400 else (0,10 if (t=='W')==(x>400) else -20)
                a.annotate(f'{z:.2f}',(x,z),xytext=offset,
                           textcoords='offset points',ha='center',color=color,weight='bold',size=10.5)
    a.set(ylim=(15,64),xlim=(321,648),ylabel='上排外壁温度 / °C')
    a.set_xticks([347.14,429.28,621.28],['T14   347 mm','T8   429 mm','T1   621 mm'])
    a.legend(ncol=3,loc='upper left',fontsize=11,columnspacing=1)
    f.text(.078,.115,'T14 至 T1 上排实测下降 17.02 K，均匀热流下预测上升 19.50 K。',color=mid,fontsize=11)
    a=axis(f,[.602,.225,.351,.53],'9090_595   /   固定 936 W，核查混合出口温度')
    for y,r in zip([1,0],hot.itertuples()):
        a.barh(y,r.P_sat_W,color=blue,height=.24)
        a.barh(y,r.Q_at_33C_W-r.P_sat_W,left=r.P_sat_W,color=teal,height=.24)
        a.barh(y,936-r.Q_at_33C_W,left=r.Q_at_33C_W,color='#F9D6C7',height=.24)
        a.text(22,y,f'至饱和汽  {r.P_sat_W:.0f} W',color='white',weight='bold',va='center')
        a.text(r.Q_at_33C_W,y+.17,f'至 33 °C  {r.Q_at_33C_W:.0f} W',color=teal,ha='right',weight='bold',size=11)
        a.text(22,y-.26,f'若 936 W 全部吸收，混合出口为 {r.mixed_out_C:.2f} °C',color=rust,size=11)
    a.axvline(936,color=rust,ls='--',lw=1.7)
    a.text(929,1.39,'936 W',ha='right',color=rust,weight='bold')
    a.set_yticks([1,0],['W\n15.5 kg/h','L\n19.5 kg/h'])
    a.set(xlim=(0,1000),ylim=(-.56,1.54),xlabel='单板吸热量 / W')
    f.text(.602,.115,'浅橙色表示超出混合出口升至 33 °C 所需的功率。',color=mid,fontsize=11)
    finish(f,'diagnostic','左图仅连接同一排三个有效测点，热源前移取前后半段热流各为均匀值的 1.8 和 0.2 倍。右图 33 °C 取自实验出口温度记录上限。')
def sensitivity():
    f=page('增大入口耦合指数或延长交换长度，能否消除中段偏冷？',
           '四组均使用 W 边界。每次只改变一个参数。正值表示模型高估，负值表示模型低估。')
    a=axis(f,[.15,.205,.795,.55],'距入口约 347 mm 的上排测点 T14-4    /    模拟减实测')
    order=[k for k in b.index if not k.endswith('595')]
    y=np.arange(4)[::-1]
    a.axvline(0,color=ink,lw=1.2)
    for i,(t,tag,c) in enumerate([('W','基线',blue),('beta2','β = 2',mid),('b2.5_c0.75','β = 2.5',teal),('exchange500','交换长度 0.50 m',rust)]):
        v=p[(p.test==t)&(p.sensor=='T14-4')].set_index('case').loc[order,'err_K']
        level=y+.30-.20*i
        pooled=groups[(groups.test==t)&(groups.subset=='440_510')].RMSE_K.iloc[0]
        a.scatter(v,level,color=c,s=52,label=f'{tag}    {pooled:.2f} K')
        for yy,val in zip(level,v):
            a.annotate(f'{val:+.2f}',(val,yy),xytext=(8 if val>0 else -8,0),textcoords='offset points',
                       va='center',ha='left' if val>0 else 'right',color=c,weight='bold',size=10)
    a.set_yticks(y,order)
    a.set(xlim=(-10,6),ylim=(-.55,3.55),xlabel='上排温度偏差 / K')
    a.grid(axis='y',color=edge,ls=':')
    a.legend(ncol=4,loc='upper center',bbox_to_anchor=(.5,-.15),fontsize=11,columnspacing=1.5)
    finish(f,'sensitivity','图例中的误差为四组合计 44 点 RMSE。β = 2.5 与交换长度 0.50 m 分属两次独立试算，后者保持 β = 1。')
with PdfPages(out/'validation.pdf') as pdf:
    f=plt.figure(figsize=(15,13.8))
    a=f.add_axes([0,0,1,1])
    a.imshow(plt.imread(d/'comparison.png'))
    a.axis('off')
    pdf.savefig(f,dpi=160)
    plt.close(f)
    review()
    sensitivity()
    diagnostic()
