"""Plots and independent consistency checks on audit_595 outputs."""
from model_paths import RESULTS
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
D=RESULTS/'six_cases'/'thermo595'
s=pd.read_csv(D/'states.csv').set_index('case')
a=pd.read_csv(D/'network.csv')
p=pd.read_csv(D/'points.csv')
b=pd.read_csv(D/'balance.csv')
m=pd.read_csv(D.parent/'metrics.csv')
assert len(a)==19 and len(p)==209 and not p.sensor.isin(['T21-4','T27-4','T27-5','T27-6']).any()
assert np.allclose(s.hin_kJkg,s.hf_in_kJkg+s.xin*(s.hg_in_kJkg-s.hf_in_kJkg))
assert np.max(abs(s.SH_reported_K-s.SH_from_means_K))<.05
for r in a.itertuples():
    data=p[(p.case==r.case)&(p.flow_tag==r.flow_tag)&(p.test==r.test)]
    assert len(data)==11 and data.sensor.is_unique
    assert np.isclose(((data.obs_C-data.wall_C)**2).mean()**.5,r.RMSE11_K)
    assert abs((r.hm_kJkg-r.hin_kJkg)*r.m_kgh/3.6-r.Q_W)<1e-5
    if r.test=='base':
        old=m[(m.case==r.case)&(m.test==r.flow_tag)].iloc[0]
        np.testing.assert_allclose([r.RMSE11_K,r.T1upper_C],[old.RMSE11,old.T1_pred],atol=1.e-6)
ink='#142F44';grey='#506778';red='#C14C26';blue='#1169A0';green='#007766'
plt.rcParams.update({'font.family':['Microsoft YaHei','DejaVu Sans'],'axes.unicode_minus':False,
 'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
 'axes.edgecolor':'#bdced5','text.color':ink,'axes.labelcolor':grey,'xtick.color':grey,'ytick.color':grey,
 'xtick.major.size':0,'ytick.major.size':0,'axes.axisbelow':True})
fig=plt.figure(figsize=(13.5,8.4))
def txt(x,y,t,size=11,c=ink,bold=False):
    fig.text(x,y,t,size=size,color=c,weight='bold' if bold else 'normal')
txt(.045,.934,'595 档的两类偏差',21,ink,True)
txt(.045,.887,'基线采用各组整窗平均流量的一半和末段估算功率。上排仅有 3 个有效测点，连线用于比较站间趋势。',12,grey)
for j,k in enumerate(['8595_595','9090_595']):
    x=.045+j*.49
    r=s.loc[k]
    txt(x,.811,k+('    上排沿程趋势相反' if not j else '    出口过热被明显高估'),15,ink,True)
    txt(x,.767,f'入口实测 / 饱和   {r.Tin_C:.1f} / {r.Ts_in_C:.2f} °C       入口比焓   {r.hin_kJkg:.2f} kJ/kg',11,grey)
    txt(x,.731,f'出口实测 / 饱和   {r.Tout_C:.1f} / {r.Ts_out_C:.2f} °C       平均过热度   {r.SH_reported_K:+.2f} K',11,grey)
    ax=fig.add_axes([x+.028,.265,.384,.408])
    xx=[347.14,429.28,621.28]
    ax.set_xticks(xx,['T14-4','T8-4','T1-4'])
    ax.set_xlim(310,673)
    ax.set_ylim((10,70) if j==0 else (10,170))
    ax.set_yticks(np.arange(10,71,10) if not j else np.arange(20,161,20))
    ax.grid(axis='y',color='#dce6eb')
    ax.set_ylabel('上排外壁温度 / °C')
    q=p[(p.case==k)&(p.flow_tag=='W')&p.sensor.str.endswith('-4')]
    def values(test,col='wall_C'):
        return q[q.test==test].set_index('sensor').loc[['T14-4','T8-4','T1-4'],col].to_numpy()
    curves=[('实测',values('base','obs_C'),ink),('原边界',values('base'),red)]
    if j==0:curves+=[('热量前移',values('front80'),green)]
    else:curves+=[('按出口焓差估算吸热量',values('match_heat'),blue)]
    for i,(name,y,c) in enumerate(curves):
        ax.plot(xx,y,marker=['o','s','D'][i],lw=2.3,color=c,ls=['-','--','-.'][i],ms=6,label=name)
        for n,(xp,yp) in enumerate(zip(xx,y)):
            if n==0 and not j and i!=0:continue
            offset=9
            if (i==0 and (j or n==2)) or (i==2 and not j and n==1): offset=-17
            ax.annotate(f'{yp:.1f}',(xp,yp),xytext=(0,offset),textcoords='offset points',ha='center',weight='bold',color=c,fontsize=10)
    ax.legend(frameon=False,ncol=3,loc='upper center',bbox_to_anchor=(.5,-.094),fontsize=10,handlelength=1.7,columnspacing=1.2)
txt(.045,.135,'热量前移试算保持 643 W 总量，前后半段各占 90% 和 10%。',10.5,green)
txt(.045,.096,'出口上排仍高估 12.53 K，实测三排均接近或低于出口饱和温度。',10.5)
txt(.535,.135,'按出口焓差将 936 W 调至 662 W，混合出口降到约 27 °C。',10.5,blue)
txt(.535,.096,'此时出口上排局部流体仍约 75 °C，超过实测外壁温度。',10.5)
txt(.045,.034,'两图纵轴范围不同。入口比焓由整窗压力与干度反算，热量试算仅用于诊断。测温时刻与流体统计窗口尚未同步。',10,grey)
fig.savefig(D/'profiles.png',dpi=175)
fig.savefig(D/'preview.png',dpi=78)
print('Checked 6 states, 19 runs, 209 valid samples and 4 baseline regressions.')
