"""G4 hot-side inlet film share and wall temperatures, Cseg=.75."""
from model_paths import RESULTS
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap,Normalize

D=RESULTS/'G4_coupled075'
data=pd.read_csv(D/'points.csv')
p=data[data.case=='previous']
pr=pd.read_csv(D/'profiles.csv')
metrics=pd.read_csv(D/'metrics.csv').set_index('case')
st=p[p.row_location=='upper']
xx=st.x_from_left_mm.to_numpy()
zz=p.z_est_mm.unique()
tags=['upper','middle','lower']
names=['上排','中排','下排']
col=['#B4411C','#106AA0','#007862']
ink='#102F46'
mid='#486479'
muted='#698195'
grid='#D8E4EB'
plt.rcParams.update({'font.family':['Microsoft YaHei','DejaVu Sans'],'font.size':12,
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'axes.labelcolor':mid,'axes.edgecolor':grid,'axes.axisbelow':True,
    'xtick.major.size':0,'ytick.major.size':0,'xtick.color':mid,'ytick.color':mid,
    'text.color':ink,'axes.unicode_minus':False,'pdf.fonttype':42,'legend.frameon':False})

def sheet(title,subtitle):
    fig=plt.figure(figsize=(14.5,9.4))
    fig.text(.052,.936,title,fontsize=22,weight='bold')
    fig.text(.949,.94,'分相模型   /   G4      Cseg = 0.75',ha='right',weight='bold',color='#076C71',size=14)
    fig.text(.053,.889,subtitle,color=mid,size=12.5)
    fig.add_artist(Line2D([.052,.949],[.86,.86],color=grid,lw=1,transform=fig.transFigure))
    return fig

def bottom(fig,note):
    fig.text(.052,.027,note,color=mid,fontsize=11.5)

def stations(ax,full=False):
    ax.set_xlim(0,671.28)
    if full:
        ax.set_xticks(xx,['T1\n50','T7\n265','T14\n≈347','T21\n429','T27\n621'])
        ax.tick_params(axis='x',pad=7)
    else:ax.set_xticks(xx,[])
    ax.set_axisbelow(True)


def cloud():
    fig=sheet('集管分相与各孔入口液膜耦合','R134a   /   单板 28.55 kg/h   /   入口 480 kPa，干度 0.139   /   单侧均匀加热 1056.8 W   /   流向从左到右，重力向下')
    cm=LinearSegmentedColormap.from_list('thermal',['#223C88','#1F81B6','#61C8CC','#C1E8C2','#F6E48B','#FCB454','#EF663D','#C72634','#780B36'],512)
    norm=Normalize(10,50)
    fig.set_size_inches(14.5,13.6)
    for k,base in enumerate([.692,.512,.332,.152]):
        if k<3:
            case=['previous','coupled','strong'][k]
            f=np.load(D/(case+'.npz'))
            obs=data[(data.case==case)&(data.include_in_comparison==1)]
        ax=fig.add_axes([.121,base,.814,.138])
        fig.text(.053,base+.148,['01   上一版液膜模型    /    各孔入口液膜占比固定为 60%','02   耦合模型    /    β = 1，上排达到 30 °C 的位置提前 43 mm','03   强耦合情景    /    β = 2，上排达到 30 °C 的位置提前 84 mm','04   实验测点    /    叉号表示缺测'][k],weight='bold',size=13.5)
        ax.set_ylim(0,64.4)
        ax.set_yticks(zz,[f'{a}   {z:.1f}' for a,z in zip(names,zz)])
        ax.tick_params(axis='y',pad=10)
        stations(ax,k==3)
        if k<3:
            x=np.r_[0,f['X_mm'],671.28]
            z=np.r_[0,f['Z_mm'],64.4]
            a=np.pad(f['wall_C'],1,mode='edge')
            ax.contourf(x,z,a,levels=np.linspace(10,50,161),cmap=cm,norm=norm)
            for v in (29.49,641.79):ax.axvline(v,color='white',ls='--',lw=1,alpha=.72)
            for v in zz:ax.axhline(v,color='white',ls=(0,(3,4)),lw=.8,alpha=.55)
            for lev in [25,30,35,40]:
                ax.contour(x,z,a,levels=[lev],colors='white',linewidths=.6,alpha=.68)
            ax.scatter(obs.x_from_left_mm,obs.z_est_mm,s=63,facecolor='none',edgecolor='white',lw=1.8)
            for r in obs.itertuples():
                ax.annotate(f'{r.pred_C:.2f}',(r.x_from_left_mm,r.z_est_mm),xytext=(-10,0),
                           textcoords='offset points',ha='right',va='center',weight='bold',size=11.7,
                           color=ink,bbox=dict(boxstyle='round,pad=.22',fc='white',ec='none',alpha=.88))
        else:
            ax.set_facecolor('#F3F7FA')
            ax.grid(color=grid,ls='--',lw=.9)
            ax.scatter(xx[0]*np.ones(3),zz,s=306,facecolor='none',edgecolor='#A7B7C4')
            ax.scatter(xx[0]*np.ones(3),zz,s=65,marker='x',color=muted)
            ax.scatter(obs.x_from_left_mm,obs.z_est_mm,c=obs.observed_C,s=1430,cmap=cm,norm=norm,
                       edgecolor='white',linewidths=1.5)
            for r in obs.itertuples():
                a=np.array(cm(norm(r.observed_C))[:3])
                ax.text(r.x_from_left_mm,r.z_est_mm,f'{r.observed_C:.2f}',ha='center',va='center',
                        size=10.2,weight='bold',color='white' if a@[.2126,.7152,.0722]<.57 else ink)
    cax=fig.add_axes([.217,.074,.626,.013])
    fig.colorbar(mpl.cm.ScalarMappable(cmap=cm,norm=norm),cax=cax,orientation='horizontal',ticks=np.arange(10,51,5),drawedges=False).outline.set_visible(False)
    fig.text(.12,.073,'共用色标 / °C',size=12,weight='bold')
    bottom(fig,'横坐标为距左端距离，纵坐标为估计高度，单位 mm。板高放大显示。白圈旁标注模拟值，虚竖线标出加热边界。实验工况和时段待核实。')
    return fig


old='#526F91'
new='#CB4820'
teal='#008276'

def curves():
    fig=sheet('三排外壁温度沿程对比','蓝色虚线为上一版，橙色实线为 β = 1，绿色点划线为 β = 2，黑点为实测。浅色区间为 T7 至 T14。')
    for i,(tag,name) in enumerate(zip(tags,names)):
        base=.636-i*.255
        ax=fig.add_axes([.124,base,.807,.201])
        v=p[(p.row_location==tag)&(p.include_in_comparison==1)]
        ax.axvspan(xx[1],xx[2],color='#FDF0E1')
        ax.grid(color=grid,ls='--',lw=.8)
        stations(ax,i==2)
        ax.set_ylim(8,49)
        ax.set_yticks([10,20,30,40])
        for key,color,ls in [('coupled',new,'-'),('strong',teal,(0,(6,2,1,2))),('previous',old,(0,(4,2)))]:
            r=pr[(pr['case']==key)&(pr.row==tag)]
            ax.plot(r.X_mm,r.wall_C,color=color,lw=2.6 if key=='coupled' else 1.9,ls=ls)
        ax.scatter(v.x_from_left_mm,v.observed_C,s=77,color=ink,ec='white',lw=1.3,zorder=4)
        for row in v.itertuples():
            offset=(-10,0) if row.station=='T27' or row.observed_C<16 else (0,15)
            if i>0 and row.station=='T27':offset=(0,17)
            if i==0 and row.station=='T27':offset=(-10,6)
            ax.annotate(f'{row.observed_C:.2f}',(row.x_from_left_mm,row.observed_C),
                        xytext=offset,textcoords='offset points',ha='right' if offset[0] else 'center',
                        color=ink,size=11.2,weight='bold')
        fig.text(.053,base+.125,name,size=15,weight='bold',color=ink)
        fig.text(.053,base+.084,'壁温 / °C',size=10.5,color=mid)
        a,b,c=metrics.loc[['previous','coupled','strong'],tag+'_MAE_K']
        ax.text(.018,.79,f'平均绝对误差   {a:.2f} / {b:.2f} / {c:.2f} K',transform=ax.transAxes,color=mid,weight='bold')
        if i==0:
            for key,color in [('coupled',new),('previous',old),('strong',teal)]:
                pos=metrics.loc[key,'wall30_mm']
                ax.vlines(pos,9,30,color=color,ls=':')
                ax.text(pos,11,f'{pos:.0f}',ha='center',color=color,weight='bold',
                        bbox=dict(fc='white',ec='none',pad=1.5))
            ax.hlines(30,metrics.loc['strong','wall30_mm'],metrics.loc['previous','wall30_mm'],color=mid,ls=':')
    bottom(fig,'横坐标为距左端距离 / mm。上排标出三组首次达到 30 °C 的位置。T14 取相邻两站中点。T1 缺测，实际测点高度尚未核实。')
    return fig

def diagnostic():
    fig=sheet('入口液膜重新分配如何影响上排温升','各孔可用液体由集管分相与网络流量决定。三种情景均保持整板入口液体中 60% 分配给加热侧液膜。')
    inlet=pd.read_csv(D/'inlets.csv')
    a=fig.add_axes([.099,.532,.37,.242])
    b=fig.add_axes([.57,.532,.37,.242])
    c=fig.add_axes([.099,.134,.841,.244])
    for ax in [a,b,c]:
        ax.grid(color=grid,lw=.8,ls='--')
    for ax,title in zip([a,b,c],['入口液膜占各孔液体的比例','各孔入口液膜质量流量','上排测点高度的供液覆盖系数']):
        ax.set_title(title,loc='left',fontsize=14,weight='bold',color=ink,pad=14)
    for ax in [a,b]:
        ax.set_xticks([1,12,24,36,48])
        ax.set_xlim(1,48)
        ax.set_xlabel('通道编号    1 为底部，48 为顶部',labelpad=8)
    a.set_ylabel('比例 / %')
    a.set_ylim(0,100)
    b.set_ylabel('流量 / (mg/s)')
    stations(c,True)
    c.set_ylabel('比例 / %')
    c.set_ylim(-4,106)
    c.axvspan(xx[1],xx[2],color='#FDF0E1')
    for key,label,color,ls in [('previous','上一版',old,'--'),('coupled','耦合  β = 1',new,'-'),('strong','强耦合  β = 2',teal,'-.')]:
        v=inlet[inlet.case==key]
        a.plot(v.channel,v.f0*100,color=color,ls=ls,lw=2.3)
        b.plot(v.channel,v.film_mg_s,color=color,ls=ls,lw=2.3)
        u=pr[(pr.case==key)&(pr.row=='upper')]
        c.plot(u.X_mm,u.cover*100,color=color,ls=ls,lw=2.5,label=label)
        pos=metrics.loc[key,'half_coverage_mm']
        c.scatter(pos,50,color=color,s=42,zorder=4)
        c.annotate(f'{pos:.0f}',(pos,50),xytext=(9,3),textcoords='offset points',color=color,weight='bold')
    c.legend(loc='upper right')
    bottom(fig,'下图标注供液覆盖系数降至 50% 的位置，距离单位 mm。覆盖系数为模型估计值。β 只改变入口液膜分配，集管分相强度保持不变。')
    return fig

if __name__=='__main__':
    with PdfPages(D/'comparison.pdf') as pdf:
        for name,fn in [('01_field',cloud),('02_rows',curves),('03_inlet',diagnostic)]:
            fig=fn()
            fig.savefig(D/(name+'.png'),dpi=175)
            pdf.savefig(fig)
            plt.close(fig)
