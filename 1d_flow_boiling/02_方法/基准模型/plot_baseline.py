"""Rebuild the comparison figures from the CSV outputs only."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.colors import TwoSlopeNorm
from matplotlib.ticker import MaxNLocator,FuncFormatter

ROOT=Path(__file__).resolve().parents[2]/'03_结果'/'基准模型'/'results'
navy='#142F46';muted='#486477';blue='#0066A0';orange='#D14A18';teal='#007A75';purple='#734998'
from matplotlib.font_manager import fontManager
available={f.name for f in fontManager.ttflist}
plt.rcParams.update({'font.family':[k for k in ('Microsoft YaHei','Noto Sans CJK SC','DejaVu Sans') if k in available],
    'font.size':11,'text.color':navy,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#AAC0CC',
    'xtick.major.size':0,'ytick.major.size':0,'axes.unicode_minus':False,'axes.titleweight':'bold',
    'axes.titlecolor':navy,'axes.titlepad':9,'axes.labelpad':5,'axes.axisbelow':True,
    'legend.frameon':False,'figure.facecolor':'white'})
table=pd.read_csv(ROOT/'channels.csv')
summary=pd.read_csv(ROOT/'summary.csv').set_index('case')
def ch(k):
    return table[table.case==k].set_index('channel').sort_index()
a,b=ch('A'),ch('B')
def export_pair():
    pair=a[['Z_mm']].copy()
    for k in ['flow_g_s','inlet_x','inlet_liquid_g_s','exit_xeq','exit_vapor_fraction_mass',
              'mean_wall_C','max_wall_C','dp_straight_Pa','dry_from_start_mm','superheat_from_start_mm']:
        pair['0g_'+k]=a[k]
        pair['1g_'+k]=b[k]
        pair['1g_minus_0g_'+k]=b[k]-a[k]
    pair.to_csv(ROOT/'paired_48.csv',encoding='utf-8-sig',float_format='%.10g')
chans=a.index.to_numpy()
def header(fig,title,sub):
    fig.text(.062,.954,title,size=21,weight='bold',va='center')
    fig.text(.062,.908,sub,size=11.6,color=muted,va='center')
    fig.add_artist(Line2D([.061,.96],[.882,.882],transform=fig.transFigure,color='#C4D6DD',lw=1))
def finish(fig,name):
    fig.savefig(ROOT/(name+'.png'),dpi=164)
    fig.savefig(ROOT/(name+'.pdf'))
    plt.close(fig)
def channel_axis(ax):
    ax.set_xticks([1,8,16,24,32,40,48])
    ax.set_xlim(.5,48.5)
    ax.grid(axis='y',color='#DFE9ED',lw=.8)
    ax.axvspan(22.5,29.5,color='#EEF3F6',zorder=-1)
    ax.yaxis.set_major_locator(MaxNLocator(5))
    ax.tick_params(pad=6,labelsize=10)
def line(ax,y,color,label,style='-',width=2.3):
    ax.plot(chans,y,c=color,ls=style,lw=width,label=label)
def profiles():
    fig,axs=plt.subplots(4,2,figsize=(13.6,12.2),gridspec_kw={'width_ratios':[1.45,1]})
    fig.subplots_adjust(left=.083,right=.962,top=.805,bottom=.115,hspace=.54,wspace=.21)
    header(fig,'重力对 48 条微通道的影响','R134a    /    入口 480 kPa、28.55 kg/h、干度 0.139    /    单板 1056.8 W    /    两组均采用随流取相')
    spec=[('flow_g_s','单孔质量流量','g/s',1,1000,'mg/s'),('exit_xeq','直段出口平衡干度','',1,1,''),
          ('max_wall_C','各孔对应的外壁最高温度','°C',1,1,'K'),('dp_straight_Pa','微通道直段压降','kPa',.001,1,'Pa')]
    for row,(key,label,unit,k,scale,du) in enumerate(spec):
        ax,d=axs[row]
        for j in (ax,d):
            channel_axis(j)
            if row<3:j.tick_params(labelbottom=False)
            else:j.set_xlabel('孔号     01 在下，48 在上')
        line(ax,a[key]*k,blue,'0g   无重力','-',3.1)
        line(ax,b[key]*k,orange,'1g   沿 −Z','--',2.1)
        ax.set_title(label+('  /  '+unit if unit else ''),loc='left',fontsize=12)
        if row==1:
            ax.axhline(1,color=muted,ls=':',lw=1)
            ax.text(25,1.007,'饱和气',fontsize=9,color=muted,ha='center',va='bottom')
        diff=(b[key]-a[key])*scale
        d.axhline(0,color=muted,lw=.9)
        d.fill_between(chans,0,diff,color='#DCF1EE')
        line(d,diff,teal,'1g − 0g','-',2)
        d.set_title('变化量'+('  /  '+du if du else ''),loc='left',fontsize=12)
        d.margins(y=.12)
        ax.margins(y=.13)
        if row==1:d.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:.3f}'))
    axs[0,0].legend(loc='lower left',bbox_to_anchor=(-.02,1.22),ncol=2,handlelength=3,fontsize=12)
    axs[0,1].legend(loc='lower left',bbox_to_anchor=(-.03,1.22),handlelength=3,fontsize=12)
    fig.text(.062,.041,'灰带为接管投影覆盖的孔中心。平衡干度超过 1 表示过热。右列按同一孔号相减，干涸后壁温为模型估算。',size=11,color=muted)
    finish(fig,'01_profiles')

def fields():
    f,g=[pd.read_csv(ROOT/(k+'_field.csv')) for k in 'AB']
    n=int(summary.loc['A','n'])
    fig,axes=plt.subplots(3,3,figsize=(15.8,10.4))
    fig.subplots_adjust(left=.064,right=.966,top=.795,bottom=.12,wspace=.29,hspace=.39)
    header(fig,'沿流向的相变、外壁温度和压降','每行从左到右依次为无重力、沿 −Z 的 1g、同一位置的差值。纵轴上方为第 48 孔，下方为第 01 孔。')
    for j,title in enumerate(['0g   无重力','1g   沿 −Z','变化量   1g − 0g']):
        fig.text(axes[0,j].get_position().x0,.832,title,size=14,weight='bold',color=[blue,orange,teal][j])
    for i,(key,label,unit,du,cmap) in enumerate([('xeq','平衡干度','', '', 'viridis'),
          ('wall_C','外壁温度','°C','K','inferno'),('pressure_abs_Pa','沿程累计压降','kPa','Pa','Blues')]):
        data=[]
        for fld,cc in zip([f,g],[a,b]):
            arr=fld[key].to_numpy().reshape(48,n+2)[:,1:-1]
            if i==2:arr=(cc.pin_abs_Pa.values[:,None]-arr)/1000
            data.append(arr)
        lo,hi=np.min(data),np.max(data)
        delta=(data[1]-data[0])*(1000 if i==2 else 1)
        for j,v in enumerate(data+[delta]):
            ax=axes[i,j]
            norm=plt.Normalize(lo,hi) if j<2 else TwoSlopeNorm(0,-abs(v).max(),abs(v).max())
            im=ax.imshow(v,origin='lower',extent=[0,671,.5,48.5],aspect='auto',interpolation='nearest',
                         cmap=cmap if j<2 else 'RdBu_r',norm=norm)
            if i==0 and j<2:
                for key2,style in [('dry_from_start_mm','-'),('superheat_from_start_mm','--')]:
                    ax.plot([a,b][j][key2],chans,style,color=('white' if style=='-' else '#14273A'),lw=1.6)
            ax.set_xlim(0,671);ax.set_yticks([1,12,24,36,48]);ax.set_xticks([0,200,400,600,671])
            ax.tick_params(labelsize=9,pad=4)
            if i==2:ax.set_xlabel('距直段入口 / mm',fontsize=10)
            if j==0:ax.set_ylabel(label+'  ·  孔号',weight='bold',fontsize=11,color=navy)
            cb=fig.colorbar(im,ax=ax,fraction=.046,pad=.027,aspect=21)
            cb.outline.set_visible(False);cb.ax.tick_params(labelsize=9)
            cb.ax.set_title(unit if j<2 else du,size=9,color=muted)
    fig.text(.063,.036,'上排白实线为预测液膜干涸起点，深色虚线为过热起点。热图仅覆盖 671 mm 直段，色标按每行前两幅共享，右列单独缩放。',color=muted,size=11)
    finish(fig,'02_fields')

def sensitivity():
    if 'down_-10_even' not in set(table.case):return
    fig,axs=plt.subplots(2,2,figsize=(13.4,8.9))
    fig.subplots_adjust(left=.083,right=.956,top=.745,bottom=.145,hspace=.43,wspace=.20)
    header(fig,'入口分相假设会改变热点判断','固定重力为 −Z 方向 1g。偏置是上半区额外获得的全板入口汽量份额，组内按流量分摊。')
    for i,(ax,k,title) in enumerate(zip(axs.flat,['inlet_x','inlet_liquid_g_s','exit_xeq','max_wall_C'],
        ['直段入口干度','直段入口液相流量  /  g/s','直段出口平衡干度','各孔对应的外壁最高温度  /  °C'])):
        channel_axis(ax)
        for case,color,style,label in [('down_-10_even',purple,'-.','反向偏置  −10 个百分点'),
                        ('B',teal,'-','随流取相  0'),('C',orange,'--','向上偏置  +10 个百分点')]:
            line(ax,ch(case)[k],color,label,style)
        ax.set_title(title,loc='left',fontsize=12)
        if i>1:ax.set_xlabel('孔号     01 在下，48 在上')
        ax.margins(y=.12)
    handles,labels=axs.flat[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='center',bbox_to_anchor=(.48,.831),ncol=3,handlelength=3)
    fig.text(.064,.044,'三条曲线都是假设情景，不能从实验汇总判断哪一条更接近实际。干涸后的壁温还取决于换热衰减和集流区模型。',color=muted)
    finish(fig,'03_split')
if __name__=='__main__':
    export_pair();profiles();fields();sensitivity()
