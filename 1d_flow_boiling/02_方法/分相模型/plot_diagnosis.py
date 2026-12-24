"""Section 7. Compare archived representative G4 fields with 9090_510 by position."""
from model_paths import RESULTS

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

root = RESULTS
folder = root / 'G4_c075'
out = folder / 'diagnosis'
out.mkdir(exist_ok=True)
from valid_points import corrected, labels as stations, scores
old = pd.read_csv(root / 'results/curves.csv')
old = old[old.case == 'G4']
pr = pd.read_csv(folder / 'profiles.csv')
pts = corrected(pd.read_csv(folder / 'points.csv'))
stats = scores(pts)
stats.loc['stronger'] = scores(corrected(pd.read_csv(root/'results/points.csv'))).loc['G4']
pts = pts.rename(columns={'station':'legacy'})
pts['station'] = pts.legacy.map(stations)
assert len(pts) == 15 and pts.station.notna().all()
p = pts.loc[pts.include_in_comparison == 1].copy()
met = pd.read_csv(folder / 'metrics.csv').set_index('case')
scan = pd.read_csv(root / 'results/summary.csv').set_index('case')
scan = scan.loc[['G4_cseg_0.0','G4_cseg_0.25','G4_cseg_0.5','G4_cseg_0.75','G4']]
assert len(p) == 11 and len(scan) == 5 and len(met) == 7
names = {'upper':'上排', 'middle':'中排', 'lower':'下排'}
for row in names:
    a, b = old[old.row == row], pr[pr.row == row]
    mask = p.row_location == row
    x = p.loc[mask,'x_from_left_mm']
    p.loc[mask, 'C100_C'] = np.interp(x,a.x_mm,a.wall_C)
    np.testing.assert_allclose(np.interp(x,b.X_mm,b.wall_C),p.loc[mask,'pred_C'],atol=1e-6)
    for r in p.loc[mask].itertuples():
        key = f'{r.legacy}_{row}_C'
        np.testing.assert_allclose([r.C100_C,r.pred_C],scan.loc[['G4','G4_cseg_0.75'],key],atol=1e-6)
for key, col in [('base','pred_C'), ('stronger','C100_C')]:
    err = p[col]-p.observed_C
    np.testing.assert_allclose([np.sqrt(np.mean(err**2)),err.abs().mean()],stats.loc[key,['RMSE_K','MAE_K']].to_numpy(float),atol=1e-6)
u = pr[pr.row=='upper']
for key,y in [('di_mm',u.x_eq-u.x_di), ('wall30_mm',u.wall_C-30), ('sat_vapour_mm',u.x_eq-1)]:
    i = np.flatnonzero(y.to_numpy() >= 0)[0]
    assert i > 0
    assert abs(np.interp(0,y.iloc[i-1:i+1],u.X_mm.iloc[i-1:i+1])-met.loc['base',key]) < 0.001
p.rename(columns={'pred_C':'C075_C','err_K':'C075_error_K'})[
    ['legacy','station','row_suffix','x_from_left_mm','z_eval_mm','observed_C','C100_C','C075_C','C075_error_K']
].to_csv(out/'by_position.csv',index=False,float_format='%.5f')
ink,muted,teal,amber,red = '#152F43','#48677D','#007C77','#AD5716','#AF3844'
plt.rcParams.update({'font.family':['Microsoft YaHei','DejaVu Sans'],'font.size':12,
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'axes.labelcolor':ink,'axes.edgecolor':'#CCD9DF','axes.axisbelow':True,
    'xtick.major.size':0,'ytick.major.size':0,'xtick.color':muted,'ytick.color':muted,
    'text.color':ink,'axes.unicode_minus':False,'legend.frameon':False})
def page(title,note):
    f = plt.figure(figsize=(13,8))
    f.text(.075,.936,title,fontsize=21,weight='bold')
    f.text(.075,.884,note,color=muted,fontsize=12)
    return f
def save(f,tag):
    f.savefig(out/tag,dpi=165,facecolor='white')
    plt.close(f)
top = p[p.row_location=='upper']
ticks = p[p.row_location=='middle']
fig = page('减弱集管分相后，出口上排降温，中段仍然偏冷',
           'G4 代表点计算曲线与 9090_510 实测点对照    /    加热侧外壁温度（°C）    /    各排纵轴范围不同')
axes = fig.subplots(3,1,sharex=True,gridspec_kw={'height_ratios':[2,1.1,1]})
fig.subplots_adjust(left=.092,right=.96,top=.795,bottom=.125,hspace=.17)
for ax,row,yl in zip(axes,names,[(8,61),(12,34),(12,24)]):
    a,b,q = old[old.row==row],pr[pr.row==row],p[p.row_location==row]
    ax.set(xlim=(0,671.28),ylim=yl)
    ax.grid(axis='y',color='#DFE7EB')
    ax.axvspan(265,429.28,color='#FDF1DE',alpha=.75)
    for x in q.x_from_left_mm:
        ax.axvline(x,color='#BAC9D1',lw=.8,ls=':')
    ax.plot(a.x_mm,a.wall_C,color=muted,ls='--',lw=2,label='原 G4   Cseg = 1.00')
    ax.plot(b.X_mm,b.wall_C,color=teal,lw=2.5,label='调整后   Cseg = 0.75')
    ax.scatter(q.x_from_left_mm,q.observed_C,s=67,color=red,edgecolor='white',zorder=5,label='实测')
    for r in q.itertuples():
        ax.annotate(f'{r.observed_C:.2f}',(r.x_from_left_mm,r.observed_C),
                    xytext=(-8,5 if r.station!='T21' else -3),ha='right',
                    textcoords='offset points',fontsize=11,color=red,weight='bold')
    ax.text(.02,.80,names[row],transform=ax.transAxes,weight='bold',fontsize=14)
axes[0].legend(ncol=3,loc='lower left',bbox_to_anchor=(-.01,1.01),borderaxespad=0)
axes[-1].set_xticks([0,*ticks.x_from_left_mm],['0']+[f'{r.x_from_left_mm:.0f}  {r.station}' for r in ticks.itertuples()])
fig.text(.5,.036,'距入口距离（mm）与组件 2 修订站号     /     浅色区为 265–429 mm',ha='center',color=muted)
save(fig,'rows.png')

fig = page('上排达到干涸判据后，又经过约 145 mm 才升至 30 °C',
           'G4 代表点  ·  Cseg = 0.75    /    上排估计高度 54.24 mm    /    位置按相邻计算点线性插值')
axes = fig.subplots(3,1,sharex=True)
fig.subplots_adjust(left=.105,right=.95,top=.82,bottom=.135,hspace=.20)
for ax in axes:
    ax.set_xlim(200,640)
    ax.grid(axis='y',color='#DFE7EB')
    ax.axvspan(406.114,551.354,color='#F9E8CD',alpha=.72)
    for x in [406.114,551.354]:
        ax.axvline(x,color=amber,lw=1.2,ls='--')
axes[0].plot(u.X_mm,u.x_eq,color=teal,lw=2.6,label='平衡干度')
axes[0].plot(u.X_mm,u.x_di,color=muted,ls='--',lw=2.2,label='起始干度')
axes[0].set(ylim=(.38,1.14),ylabel='干度')
axes[0].legend(loc='upper left',ncol=2)
axes[0].text(406.114,1.18,'406 mm   达到判据',ha='center',color=amber)
axes[0].text(551.354,1.18,'551 mm   壁温达 30 °C',ha='center',color=amber)
axes[1].plot(u.X_mm,u.htc_W_m2K,color=teal,lw=2.6)
axes[1].set(ylim=(0,2150),ylabel='有效换热系数\nW/(m²·K)')
axes[1].scatter(top.x_from_left_mm,top.htc_W_m2K,color=teal)
for r in top.itertuples():
    axes[1].annotate(f'{r.htc_W_m2K:.0f}',(r.x_from_left_mm,r.htc_W_m2K),xytext=(0,6),
                     textcoords='offset points',ha='center',color=ink)
axes[2].plot(u.X_mm,u.wall_C,color=teal,lw=2.6,label='模拟外壁')
axes[2].plot(u.X_mm,u.fluid_C,color=muted,ls='--',lw=2,label='模拟流体')
axes[2].scatter(top.x_from_left_mm,top.observed_C,s=62,color=red,edgecolor='white',zorder=5,label='实测外壁')
axes[2].set(ylabel='温度（°C）',ylim=(9,51))
axes[2].axhline(30,ls=':',color=amber)
axes[2].legend(loc='upper left',ncol=3,fontsize=10,handlelength=1.5,columnspacing=1)
axes[2].set_xticks(ticks.x_from_left_mm,[f'{r.x_from_left_mm:.0f}  {r.station}' for r in ticks.itertuples()])
fig.text(.5,.042,'距入口距离（mm）与修订站号    /    30 °C 仅用于比较温升位置    /    红点取自 9090_510',ha='center',color=muted)
save(fig,'delay.png')
print('Checked 11 valid values, 22 predictions, 2 error pairs and 3 crossings.')
