"""Measured, predicted and residual matrices at the five stations. No interpolation of experiments."""
from model_paths import RESULTS
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,Normalize
from matplotlib.patches import Rectangle
D=RESULTS/'six_cases'
p=pd.read_csv(D/'points.csv').query("test=='W'")
b=pd.read_csv(D/'energy.csv').query("test=='W'").set_index('case')
m=pd.read_csv(D/'baseline.csv').set_index('case')
ink='#142f45'; muted='#4d6676'
plt.rcParams.update({'font.family':['Microsoft YaHei','DejaVu Sans'],'axes.unicode_minus':False})
fig=plt.figure(figsize=(15,13.8),facecolor='white')
def label(x,y,s,size=11,color=ink,bold=False,ha='left'):
    fig.text(x,y,s,fontsize=size,color=color,weight='bold' if bold else 'normal',ha=ha,va='center')
label(.03,.965,'口琴管组件 2    /    六组最高温时刻的测点对照',23,bold=True)
label(.03,.927,'流向  T27 → T1     ·     分相模型  G4     ·     各组使用整窗入口状态和均分流量，功率按末段表值的一半估算     ·     未与峰值时刻同步',12,muted)
cm1=LinearSegmentedColormap.from_list('wall',['#315381','#70b7cf','#e6f3ed','#ffe3aa','#eb9651','#aa3728'])
cm2=LinearSegmentedColormap.from_list('error',['#225790','#91c1da','#f5f6f2','#f6b489','#a52c27'])
coords=[.205,.475,.745]; width=.233
label(.03,.877,'工况与单板输入',13,bold=True)
for x,s in zip(coords,['实测壁温  /  °C','模型壁温  /  °C','偏差（模型 − 实测） /  K']):
    label(x+width/2,.877,s,13,bold=True,ha='center')
for i,(key,r) in enumerate(b.iterrows()):
    y=.763-i*.122
    sub=p[p.case==key]
    assert list(sub.sensor)==[f'{st}-{j}' for j in (4,5,6) for st in ['T27','T21','T14','T8','T1']]
    label(.03,y+.072,key,15,bold=True)
    label(.03,y+.048,f'{r.p_in_kPa:.1f} kPa   /   x = {r.x_in:.3f}',10.5,muted)
    label(.03,y+.027,f'{r.flow_kgh:.2f} kg/h   /   {r.heat_W:g} W',10.5,muted)
    label(.03,y+.006,f'11 点 RMSE   {m.loc[key,"RMSE11"]:.2f} K',10.5,ink,True)
    for j,(x,col) in enumerate(zip(coords,['observed_C','pred_C','err_K'])):
        ax=fig.add_axes([x,y,width,.085])
        a=sub[col].to_numpy().reshape(3,5).copy()
        a[~sub.valid11.to_numpy(bool).reshape(3,5)]=np.nan
        cmap,norm=(cm1,Normalize(10,50)) if j!=2 else (cm2,Normalize(-12,12))
        ax.set_facecolor('#edf0f2')
        ax.imshow(a,aspect='auto',cmap=cmap,norm=norm,interpolation='nearest')
        ax.set_xticks(range(5),['T27','T21','T14','T8','T1'])
        ax.set_yticks(range(3),['-4','-5','-6'])
        ax.tick_params(length=0,labelsize=9.5,colors=muted,pad=3)
        ax.spines[:].set_visible(False)
        for u,v in np.ndindex(a.shape):
            n=a[u,v]
            bright=sum(np.array(cmap(norm(n))[:3])*[.25,.65,.10])
            if j==2 and abs(n)<.05:n=0.
            val='—' if np.isnan(n) else (f'{n:+.1f}' if j==2 and abs(n)>=.05 else f'{n:.1f}')
            c=muted if np.isnan(n) else ('white' if bright<.52 else ink)
            ax.text(v,u,val,ha='center',va='center',color=c,fontsize=10.8)
            ax.add_patch(Rectangle((v-.5,u-.5),1,1,fill=False,ec='white',lw=1.2))

for x,w,cm,n,t in [(.22,.47,cm1,Normalize(10,50),[10,20,30,40,50]),(.757,.21,cm2,Normalize(-12,12),[-12,-6,0,6,12])]:
    cb=fig.colorbar(mpl.cm.ScalarMappable(norm=n,cmap=cm),cax=fig.add_axes([x,.093,w,.012]),orientation='horizontal',extend='both',ticks=t)
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=0,colors=muted,labelsize=10)
label(.03,.099,'色标范围',11,bold=True)
label(.03,.049,'各组 T21-4 均缺测，T27 三排零值按缺测处理。灰格不参与对标，每组共 11 点。色标外的数值按端色显示，数字保留一位小数。',11,muted)
label(.03,.025,'列按站位等距排版，排高和轴向坐标沿用原示意图估计。计算值取加热侧外壁同位置插值，未用全板极值替代。',11,muted)
fig.savefig(D/'comparison.png',dpi=175)
fig.savefig(D/'preview.png',dpi=75)
