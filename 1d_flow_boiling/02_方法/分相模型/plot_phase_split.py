"""Draw from CSV. No smoothing or fit; same time-independent reference in all panels."""
from model_paths import RESULTS
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.font_manager import fontManager
from matplotlib.patches import Rectangle
from matplotlib.backends.backend_pdf import PdfPages
root=RESULTS/'results'
series=pd.read_csv(root/'curves.csv')
pts=pd.read_csv(root/'points.csv').query('include_in_comparison==1')
info=pd.read_csv(root/'summary.csv').set_index('case')
delta=pd.read_csv(root/'contrast.csv')
navy='#12334C';muted='#53697A';teal='#006F72';line='#D5E1E9'
colors=['#C0451D','#1768A4','#008166']
names=['上排','中排','下排']
tags=['upper','middle','lower']
markers=['o','s','D']
styles=['-',(0,(5,2)),(0,(1.5,1.5))]
group=['G0','G1','G2','G3','G4']
labels=['无重力','仅静压','静压＋集管分相','静压＋截面分层','静压＋分相＋分层']
fonts={f.name for f in fontManager.ttflist}
plt.rcParams.update({'font.family':[k for k in ['Microsoft YaHei','Noto Sans CJK SC','DejaVu Sans'] if k in fonts],
    'font.size':12,'text.color':navy,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':line,
    'xtick.major.size':0,'ytick.major.size':0,'axes.unicode_minus':False,'axes.titleweight':'bold',
    'axes.titlecolor':navy,'axes.titlepad':13,'axes.labelpad':4,'axes.axisbelow':True,
    'legend.frameon':False,'figure.facecolor':'white','pdf.fonttype':42})
def heading(fig,title,sub):
    fig.text(.056,.949,title,size=22,weight='bold')
    fig.text(.057,.897,sub,size=12.5,color=muted)
    fig.add_artist(Line2D([.056,.956],[.871,.871],transform=fig.transFigure,color=line,lw=1))
def style(ax,ylim=(8,61),stations=False):
    ax.set_xlim(0,671.28)
    ax.set_ylim(*ylim)
    ax.set_yticks([10,20,30,40,50,60])
    ax.grid(axis='y',color=line,lw=.75)
    for ends in [(0,29.49),(641.79,671.28)]:ax.axvspan(*ends,color='#EFF3F6',zorder=-2)
    for x in [265,347.14,429.28,621.28]:
        ax.axvline(x,ls=(0,(3,4)),color='#C4D4DD',lw=1,zorder=-1)
    if stations:
        ax.set_xticks([0,265,347.14,429.28,621.28],['0','T7','T14','T21','T27'])
    else:ax.set_xticks([0,150,300,450,600,671])
    ax.tick_params(pad=5,labelsize=10)
def draw(ax,g,i,ms=7,lw=2.3):
    ln=series[(series.case==g)&(series.row==tags[i])]
    d=pts[(pts.case==g)&(pts.row_location==tags[i])]
    ax.plot(ln.x_mm,ln.wall_C,ls=styles[i],color=colors[i],lw=lw)
    ax.plot(d.x_from_left_mm,d.observed_C,ls='none',marker=markers[i],ms=ms,
            color=colors[i],mec='white',mew=1.15,zorder=5)
def finish(fig,name,pdf):
    fig.savefig(root/(name+'.png'),dpi=165)
    pdf.savefig(fig)
    plt.close(fig)
def allfig(pdf):
    fig,axs=plt.subplots(2,3,figsize=(16,9.8))
    fig.subplots_adjust(left=.067,right=.961,top=.757,bottom=.125,wspace=.20,hspace=.49)
    heading(fig,'五组模拟与实验对比   /   上下温差主要出现在开启集管分相后',
            '分相模型     ·     R134a     ·     单板 28.55 kg/h     ·     480 kPa     ·     入口干度 0.139     ·     单侧加热 1056.8 W')
    handles=[Line2D([],[],color=colors[i],ls=styles[i],lw=2.5,label=names[i]+'模拟') for i in range(3)]
    handles += [Line2D([],[],color=colors[i],ls='none',marker=markers[i],ms=8,label=names[i]+'实测') for i in range(3)]
    fig.legend(handles=handles,loc='center',bbox_to_anchor=(.5,.83),ncol=6,handlelength=2.5,fontsize=11.5)
    for j,g in enumerate(group):
        ax=axs.flat[j];style(ax)
        ax.set_title(g+'   '+labels[j],fontsize=13,loc='left',pad=10)
        for i in range(3):draw(ax,g,i,8 if i==1 else 6.6)
        ax.text(.075,.88,'RMSE   %.2f K'%info.loc[g,'RMSE_K'],transform=ax.transAxes,color=muted,size=10)
        if j in (0,3):ax.set_ylabel('外壁温度 / °C',size=11)
        if j>=3:ax.set_xlabel('距左端 / mm',size=11)
    ax=axs.flat[-1]
    ax.set_title('T27    上排减下排 / K',fontsize=13,loc='left',pad=10)
    vals=[delta[delta.station=='T27'].measured_K.iloc[0]]+[info.loc[g,'T27_delta_K'] for g in group]
    vals=np.array(vals)
    ax.set_ylim(-.6,5.65)
    ax.barh(np.arange(6),vals,height=.56,color=[navy,'#8FA6B3','#8FA6B3',teal,'#8FA6B3',teal])
    ax.set_yticks(np.arange(6),['实测']+group);ax.invert_yaxis()
    ax.set_xlim(-.5,46);ax.set_xticks([0,10,20,30,40])
    ax.grid(axis='x',color=line,lw=.7)
    for i,v in enumerate(vals):ax.text(max(v,0)+.65,i,f'{v:.2f}',va='center',fontsize=10,weight='bold')
    ax.tick_params(labelsize=10)
    fig.text(.056,.038,'灰带为两端未施加热流的区域。竖虚线为 T7、T14、T21、T27。三排高度按示意图估算，T1 缺测。实验工况未核实，RMSE 仅供对比。',color=muted,size=11)
    finish(fig,'01_G0-G4',pdf)
def detail(pdf):
    fig=plt.figure(figsize=(14.8,9.4))
    heading(fig,'G4 复现了出口上热下冷，但上排升温偏晚','实线、虚线为模拟，符号为 12 个实测值。下方按相同位置计算温差，未将 T1 的零值用作测温数据。')
    ax=fig.add_axes([.079,.48,.575,.32])
    style(ax,stations=True)
    ax.set_title('换热侧外壁温度 / °C',fontsize=13,loc='left')
    for i in range(3):draw(ax,'G4',i,10 if i==1 else 8,2.7)
    ax.legend(handles=[Line2D([],[],color=colors[i],marker=markers[i],lw=2.2,ls=styles[i],label=names[i]) for i in range(3)],loc='upper left',ncol=3,fontsize=11)
    for x,y,v,off in [(347.14,33.39,'33.39',(-15,11)),(621.28,43.38,'43.38',(-46,-2)),(621.28,54.65,'54.65',(-48,-1))]:
        ax.annotate(v,(x,y),xytext=off,textcoords='offset points',color=colors[0],size=10.5,weight='bold')
    ax2=fig.add_axes([.079,.12,.575,.246])
    ax2.set_xlim(0,671.28);ax2.set_ylim(-8,41)
    ax2.axhline(0,lw=1,color=muted)
    ax2.set_title('上排温度 − 下排温度 / K',fontsize=13,loc='left')
    ax2.grid(axis='y',color=line,lw=.7)
    for ends in [(0,29.49),(641.79,671.28)]:ax2.axvspan(*ends,color='#EFF3F6')
    p=series[series.case=='G4'].pivot(index='x_mm',columns='row',values='wall_C')
    ax2.plot(p.index,p.upper-p.lower,color=teal,lw=2.7,label='G4 模拟')
    y=delta[delta.case=='G4'].measured_K
    stat=[265,347.14,429.28,621.28]
    ax2.scatter(stat,y,color=navy,s=60,edgecolor='white',zorder=4,label='实测')
    for x,v in zip(stat,y):
        ax2.axvline(x,ls=(0,(3,4)),color='#C4D4DD',lw=1,zorder=0)
        ax2.annotate(f'{v:+.2f}',(x,v),xytext=(-47 if x==621.28 else -19,7),textcoords='offset points',fontsize=10,weight='bold')
    ax2.set_xticks([0,100,200,300,400,500,600,671]);ax2.set_xlabel('距左端 / mm',size=11)
    ax2.legend(ncol=2,loc='upper left',fontsize=11)
    ax2.tick_params(labelsize=10)
    tab=fig.add_axes([.69,.115,.275,.703]);tab.set_axis_off()
    tab.add_patch(Rectangle((0,0),1,1,fc='#F1F6F8',ec='none'))
    tab.text(.06,.928,'上下温差对比 / K',size=14,weight='bold')
    for col,xx in zip(['站位','实测','G4','偏差'],[.06,.425,.66,.93]):
        tab.text(xx,.84,col,color=muted,ha='left' if xx==.06 else 'right',size=11)
    for j,r in enumerate(delta[delta.case=='G4'].itertuples()):
        yy=.75-j*.09
        tab.text(.06,yy,r.station,size=11.5)
        for xx,v in zip([.425,.66,.93],[r.measured_K,r.simulated_K,r.error_K]):
            tab.text(xx,yy,f'{v:+.2f}',ha='right',size=11.5,color=colors[0] if xx>.8 else navy)
    tab.plot([.06,.94],[.425,.425],color=line)
    tab.text(.06,.36,'T7 至 T14  上排升温',size=12,weight='bold')
    tab.text(.06,.285,'实测 21.03 K     模拟 %.2f K'%info.loc['G4','upper_T7_to_T14_K'],size=11.5)
    tab.text(.06,.174,'T27  三排温度 / °C',size=12,weight='bold')
    tab.text(.06,.106,'实测   43.38    30.10    19.07',size=11.5)
    tab.text(.06,.042,'模拟   '+'    '.join(f"{info.loc['G4','T27_'+k+'_C']:.2f}" for k in tags),size=11.5)
    tab.set_xlim(0,1);tab.set_ylim(0,1)
    fig.text(.061,.032,'三排估计位置距孔列底部 54.24、32.20、10.16 mm。T14 暂取 347.14 mm。模拟使用代表工况，实验记录对应工况尚未核实。',size=11,color=muted)
    finish(fig,'02_G4_detail',pdf)
def by_row(pdf):
    fig,axs=plt.subplots(3,1,figsize=(12.6,10.4))
    fig.subplots_adjust(left=.09,right=.942,top=.787,bottom=.10,hspace=.41)
    heading(fig,'同一测点排的五组预测与实测','上、中、下三排分别作图，纵轴范围随排变化。黑色圆点为实验温度，T1 三个零值不参与对比。')
    cols=['#667A85','#9E673E','#DC6324','#7864BF','#006971']
    ls=['-',(0,(3,2)),(0,(5,2)),(0,(1,2)),'-']
    for i,ax in enumerate(axs):
        style(ax)
        if i>0:
            ax.set_ylim(13,33 if i==1 else 24)
            ax.set_yticks([15,20,25,30] if i==1 else [14,16,18,20,22,24])
        for j in [0,2,4,1,3]:
            ln=series[(series.case==group[j])&(series.row==tags[i])]
            ax.plot(ln.x_mm,ln.wall_C,ls=ls[j],color=cols[j],lw=[3,2.1,2.4,2.4,2.6][j])
        d=pts[(pts.case=='G4')&(pts.row_location==tags[i])]
        ax.scatter(d.x_from_left_mm,d.observed_C,marker='o',s=62,fc='#172735',ec='white',lw=1.1,zorder=8)
        for r in d.itertuples():
            ax.annotate(f'{r.observed_C:.2f}',(r.x_from_left_mm,r.observed_C),xytext=(-6 if r.station=='T27' else 0,8),
                        textcoords='offset points',ha='right' if r.station=='T27' else 'center',fontsize=10.5,
                        bbox=dict(fc='white',ec='none',alpha=.85,pad=.4),weight='bold',zorder=9)
        ax.set_ylabel('外壁温度 / °C',fontsize=11)
        ax.set_title(names[i]+'   ·   距底部 %.2f mm'%d.z_est_mm.iloc[0],loc='left',fontsize=12)
        if i==2:ax.set_xlabel('距左端 / mm',fontsize=11)
    handles=[Line2D([],[],color=cols[k],ls=ls[k],lw=2.3,label=group[k]) for k in range(5)]
    handles.append(Line2D([],[],color='#172735',ls='none',marker='o',label='实测'))
    fig.legend(handles=handles,loc='center',bbox_to_anchor=(.50,.842),ncol=6,handlelength=2.4,fontsize=11)
    fig.text(.06,.027,'G0 无重力    /    G1 仅静压    /    G2 静压与集管分相    /    G3 静压与截面分层    /    G4 三项均开启。灰带为未加热区域。',size=10.8,color=muted)
    finish(fig,'03_by_row',pdf)
with PdfPages(root/'wall_comparison.pdf') as pdf:
    detail(pdf)
    allfig(pdf)
    by_row(pdf)
