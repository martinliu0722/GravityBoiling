"""Render phase-split model outer-wall field, measured dots and mechanism diagnostics."""
from model_paths import RESULTS
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap,Normalize

D=RESULTS/'G4_c075'
f=np.load(D/'field.npz')
p=pd.read_csv(D/'points.csv')
obs=p[p.include_in_comparison==1]
pr=pd.read_csv(D/'profiles.csv')
met=pd.read_csv(D/'metrics.csv').iloc[0]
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
    fig=sheet('冷板外壁温度场与实验测点','R134a   /   单板 28.55 kg/h   /   入口 480 kPa，干度 0.139   /   单侧均匀加热 1056.8 W   /   流向从左到右，重力向下')
    cm=LinearSegmentedColormap.from_list('thermal',['#223C88','#1F81B6','#61C8CC','#C1E8C2','#F6E48B','#FCB454','#EF663D','#C72634','#780B36'],512)
    norm=Normalize(10,50)
    for k,base in enumerate([.548,.195]):
        ax=fig.add_axes([.121,base,.814,.235])
        fig.text(.053,base+.26,['01   模拟外壁温度     /     白圈为测点位置，数字为插值结果','02   实验温度点阵     /     仅显示实测值，空心叉号表示缺测'][k],weight='bold',size=14)
        ax.set_ylim(0,64.4)
        ax.set_yticks(zz,[f'{a}   {z:.1f}' for a,z in zip(names,zz)])
        ax.tick_params(axis='y',pad=10)
        stations(ax,True)
        if k==0:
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
            ax.scatter(obs.x_from_left_mm,obs.z_est_mm,c=obs.observed_C,s=1800,cmap=cm,norm=norm,
                       edgecolor='white',linewidths=1.5)
            for r in obs.itertuples():
                a=np.array(cm(norm(r.observed_C))[:3])
                ax.text(r.x_from_left_mm,r.z_est_mm,f'{r.observed_C:.2f}',ha='center',va='center',
                        size=10.8,weight='bold',color='white' if a@[.2126,.7152,.0722]<.57 else ink)
    cax=fig.add_axes([.217,.093,.626,.018])
    fig.colorbar(mpl.cm.ScalarMappable(cmap=cm,norm=norm),cax=cax,orientation='horizontal',ticks=np.arange(10,51,5),drawedges=False).outline.set_visible(False)
    fig.text(.12,.092,'共用色标 / °C',size=12,weight='bold')
    bottom(fig,'横坐标为距左端距离，纵坐标为距下缘估计高度，单位 mm。板高放大显示。上图虚竖线标出加热边界，实验工况及时间窗尚未核实。')
    return fig

def curves():
    fig=sheet('三排沿程壁温对比','实线为模型沿测点高度的外壁温度，圆点为实验。三排使用相同纵轴范围，浅色区域为受热段。')
    for i,(tag,name,color) in enumerate(zip(tags,names,col)):
        base=.633-i*.256
        ax=fig.add_axes([.124,base,.807,.203])
        r=pr[pr.row==tag]
        v=obs[obs.row_location==tag]
        ax.axvspan(29.49,641.79,color='#F4F8FA')
        ax.grid(color=grid,ls='--',lw=.8)
        stations(ax,i==2)
        ax.set_ylim(9,49)
        ax.set_yticks([10,20,30,40])
        ax.plot(r.X_mm,r.wall_C,color=color,lw=2.6)
        ax.scatter(v.x_from_left_mm,v.observed_C,s=92,color=color,ec='white',lw=1.4,zorder=4)
        for row in v.itertuples():
            offset=(-9,2) if row.station=='T27' or row.observed_C<16 else (0,9)
            if i>0 and row.observed_C<21:offset=(0,16)
            ax.annotate(f'{row.observed_C:.2f}',(row.x_from_left_mm,row.observed_C),
                        xytext=offset,
                        textcoords='offset points',ha='right' if row.station=='T27' or row.observed_C<16 else 'center',
                        color=ink,size=11.5,weight='bold')
        fig.text(.053,base+.125,name,size=15,weight='bold',color=color)
        fig.text(.053,base+.084,'壁温 / °C',size=10.5,color=mid)
        ax.text(.025,.80,f'平均绝对误差   {v.err_K.abs().mean():.2f} K',transform=ax.transAxes,color=color,weight='bold')
        if i==0:
            ax.axvline(met.wall30_mm,ls=':',color=color,lw=1.2)
            ax.annotate('模拟首次达到 30 °C',(met.wall30_mm,30),xytext=(-12,0),textcoords='offset points',
                         ha='right',va='center',color=color,size=11)
    bottom(fig,'横坐标为距左端距离 / mm。T1 缺测。T14 取相邻两站中点。上、中、下三排的估计高度为 54.24、32.20、10.16 mm。')
    return fig

def diagnose():
    fig=sheet('上排为什么升温偏晚','橙色区间为实验上排从 12.36 升至 33.39 °C 的相邻两站。蓝色区间为模型达到干涸判据后、升至 30 °C 前的区段。')
    u=pr[pr.row=='upper']
    v=obs[obs.row_location=='upper']
    for i in range(3):
        ax=fig.add_axes([.125,.632-i*.255,.808,.193])
        stations(ax,i==2)
        ax.grid(color=grid,ls='--',lw=.8)
        ax.axvspan(xx[1],xx[2],color='#FCE6D4',alpha=.85)
        ax.axvspan(met.di_mm,met.wall30_mm,color='#DEF1F7',alpha=.9)
        ax.axvline(met.di_mm,color='#007698',ls='--',lw=1.2)
        ax.axvline(met.wall30_mm,color='#007698',ls='--',lw=1.2)
        if i==0:
            ax.plot(u.X_mm,u.wall_C,color=col[0],lw=2.5,label='模拟外壁')
            ax.scatter(v.x_from_left_mm,v.observed_C,s=85,color=col[0],ec='white',lw=1,zorder=4,label='实验外壁')
            ax.plot(u.X_mm,u.fluid_C,color=mid,lw=1.8,label='模拟流体')
            ax.set_ylim(9,49)
            ax.set_ylabel('温度 / °C')
            ax.text(met.di_mm-6,46,'干涸判据 406 mm',ha='right',va='top',color='#007698',size=11)
            ax.text(met.wall30_mm-6,46,'壁温 30 °C  ·  551 mm',ha='right',va='top',color='#007698',size=11)
        if i==1:
            ax.plot(u.X_mm,u.x_eq,lw=2.4,color=col[1],label='平衡干度')
            active=(u.X_mm>=29.49)&(u.X_mm<=641.79)&(u.x_eq<1)
            ax.plot(u.X_mm[active],u.x_di[active],lw=2,ls='--',color=col[0],label='干涸起始干度')
            ax.axhline(1,color=muted,ls=':',lw=1.2)
            ax.set_ylim(.1,1.17)
            ax.set_yticks([.2,.4,.6,.8,1])
            ax.set_ylabel('干度')
            ax.text(607,.48,'平衡干度达到 1\n约 574 mm',ha='center',color=mid,size=11)
        if i==2:
            ax.plot(u.X_mm,u.htc_W_m2K,color=col[2],lw=2.5,label='局部有效换热系数')
            ax.set_ylim(0,2050)
            ax.set_ylabel('换热系数 / [W/(m²·K)]')
            ax.scatter(v.x_from_left_mm,v.htc_W_m2K,marker='s',color=col[2],s=35,zorder=4)
            for b in v.itertuples():
                ax.annotate(f'{b.htc_W_m2K:.0f}',(b.x_from_left_mm,b.htc_W_m2K),xytext=(0,10),
                            textcoords='offset points',ha='center',size=11,weight='bold')
        ax.legend(loc='upper left' if i<2 else 'lower left',fontsize=11,ncol=2 if i==1 else 1)
    bottom(fig,'距离单位 mm。按上排估计高度在第 40、41 孔之间插值。平衡干度超过 1 表示过热。30 °C 是对比用的温度阈值，实验未直接测量干涸点。')
    return fig

if __name__=='__main__':
    with PdfPages(D/'G4_c075.pdf') as pdf:
        for name,fn in [('01_field',cloud),('02_rows',curves),('03_delay',diagnose)]:
            fig=fn()
            fig.savefig(D/(name+'.png'),dpi=175)
            pdf.savefig(fig)
            plt.close(fig)
