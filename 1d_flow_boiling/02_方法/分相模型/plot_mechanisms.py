"""Section 6. Post-process the original five phase-split model runs, without changing them."""
from model_paths import RESULTS
import json
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,Normalize
from matplotlib.lines import Line2D
from scipy.interpolate import RegularGridInterpolator

R=RESULTS/'results'
D=R/'mechanisms'
D.mkdir(exist_ok=True)
keys=['G0','G1','G2','G3','G4']
names=['无重力','仅静压','静压＋集管分相','静压＋截面分层','三项全开']
blue='#12344D';muted='#476479'
plt.rcParams.update({'font.family':['Microsoft YaHei','DejaVu Sans'],'font.size':11,
  'text.color':blue,'xtick.color':muted,'ytick.color':muted,'axes.labelcolor':muted,
  'axes.unicode_minus':False,'xtick.major.size':0,'ytick.major.size':0,
  'figure.facecolor':'white','axes.spines.top':False,'axes.spines.right':False,
  'axes.spines.left':False,'axes.spines.bottom':False})
cool=LinearSegmentedColormap.from_list('cool',['#F0F6F9','#97DECF','#29ADA7','#17678C','#19295D'])
temp=LinearSegmentedColormap.from_list('temp',[(0,'#283F81'),(.135,'#228AB0'),(.21,'#69CFC4'),
   (.36,'#EFF3A3'),(.58,'#FCAF4D'),(.8,'#DC4137'),(1,'#781B3F')])
qual=LinearSegmentedColormap.from_list('quality',[(0,'#143267'),(.33,'#1E94AE'),(.6,'#BDE4CF'),
    (.83,'#FFCD68'),(1,'#BD3337')])
cfg=json.loads((R/'inputs.json').read_text(encoding='utf8'))
s=pd.read_csv(R/'summary.csv').set_index('case').loc[keys]
ch=pd.read_csv(R/'channels.csv')
pts=pd.read_csv(R/'points.csv')
fields={}
def save(d,name):
    d.to_csv(D/(name+'.csv'),index=False,float_format='%.10g',encoding='utf-8-sig')

def analyze():
    rows=[]; tests=[]
    for key in keys:
        c=cfg['cases'][key]
        assert c['cseg']==1 and c['n']==80 and c['group']==key
        assert all(c[v]==cfg['cases']['G0'][v] for v in ('quality','heat','pin','flow','slip','g'))
        g=ch[ch.case==key].sort_values('channel')
        assert g.channel.tolist()==list(range(1,49))
        with np.load(R/(key+'.npz')) as data:
            a={name:data[name] for name in ('x_m','z_m','x_eq','Twall_C','flow_kg_s','Q_W')}
        fields[key]=a
        m=g.m_g_s.to_numpy()
        x=g.x_feed.to_numpy()
        vap=m*x
        liq=m-vap
        upper=slice(24,None)
        def share(q): return 100*q[upper].sum()/q.sum()
        assert np.allclose(m,1e3*a['flow_kg_s'],atol=1e-9,rtol=1e-8)
        assert abs(m.sum()-1e3*c['flow'])<1e-8
        assert abs(vap.sum()/m.sum()-c['quality'])<1e-8
        assert abs(a['Q_W'].sum()-c['heat'])<1e-5
        assert np.allclose(a['Twall_C'].max(axis=1),g.max_wall_C,rtol=1e-8)
        p=pts[(pts.case==key)&(pts.include_in_comparison==1)]
        calc=RegularGridInterpolator((a['z_m'],a['x_m']),a['Twall_C'])
        err=abs(calc((p.z_eval_mm.to_numpy()/1000,p.x_from_left_mm.to_numpy()/1000))-p.pred_C.to_numpy()).max()
        assert len(p)==12 and err<1e-6
        assert abs(share(vap)-s.loc[key,'upper_feed_vapour_pct'])<1e-6
        assert abs(share(m)-s.loc[key,'upper_flow_pct'])<1e-6
        sup=g[g.x_out_eq>1].channel.to_list()
        assert len(sup)==s.loc[key,'overheated']
        rows.append(dict(case=key,upper_flow_pct=share(m),upper_vapour_pct=share(vap),
              upper_liquid_pct=share(liq),mass_cv_pct=100*m.std()/m.mean(),
              x_feed_top_half=vap[24:].sum()/m[24:].sum(),x_feed_bottom_half=vap[:24].sum()/m[:24].sum(),
              superheated_count=len(sup),superheated_channels=' '.join(map(str,sup)),point_check_K=err,
              **s.loc[key,['dp_Pa','peak_C','T7_delta_K','T14_delta_K','T21_delta_K','T27_delta_K']].to_dict()))
    save(pd.DataFrame(rows),'groups')
    for metric in ['T7_delta_K','T14_delta_K','T21_delta_K','T27_delta_K','dp_Pa','peak_C']:
        a,b,c,d,e=s[metric].to_numpy()
        terms=np.array([b-a,c-b,d-b,e-d-c+b])
        assert abs(terms.sum()-(e-a))<1e-10
        tests.append(dict(metric=metric,static=b-a,split_without_strat=c-b,
             strat_without_split=d-b,interaction=terms[3],split_with_strat=e-d,
             strat_with_split=e-c,total=e-a))
    save(pd.DataFrame(tests),'contrasts')
    new=ch[ch.case.isin(keys)].copy()
    new['liquid_feed_g_s']=new.m_g_s*(1-new.x_feed)
    save(new,'channels')
    print('Checked all 240 channel records and 60 sampled temperatures')
    print(pd.DataFrame(tests).round(4).to_string(index=False))

def heading(fig,title,sub):
    fig.text(.047,.945,title,size=21,weight='bold')
    fig.text(.955,.948,'分相模型   /   Cseg = 1.00',size=13,weight='bold',ha='right',color='#007468')
    fig.text(.048,.905,sub,size=12,color=muted)
    fig.add_artist(Line2D([.047,.955],[.883,.883],color='#D5E3E9',lw=1,transform=fig.transFigure))

def distribution():
    fig=plt.figure(figsize=(14.4,10.8))
    heading(fig,'48 个孔如何分到制冷剂','每格代表一条通道。左端为底部 01 孔，右端为顶部 48 孔，白线分隔上下半板。右侧为上半板统计。')
    m,x,xe=[ch.pivot(index='case',columns='channel',values=col).loc[keys].to_numpy()
            for col in ['m_g_s','x_feed','x_out_eq']]
    layouts=[('单孔总流量  /  g·s⁻¹',m,cool,.12,.31,'总流量份额',[.12,.16,.20,.24,.28,.31]),
             ('集管分配干度',x,qual,0,.5,'加权干度',[0,.1,.2,.3,.4,.5]),
             ('单孔入口液量  /  g·s⁻¹',m*(1-x),cool,.06,.30,'入口液量份额',[.06,.12,.18,.24,.30]),
             ('出口平衡干度',xe,qual,0,1.2,'过热孔数',[0,.3,.6,.9,1.,1.2])]
    for i,(title,v,cm,lo,hi,label,ticks) in enumerate(layouts):
        y=.705-.206*i
        ax=fig.add_axes([.169,y,.627,.129])
        im=ax.imshow(v,cmap=cm,aspect='auto',vmin=lo,vmax=hi,interpolation='nearest',extent=(.5,48.5,4.5,-.5))
        ax.axvline(24.5,color='white',lw=1.7)
        for b in range(4):ax.axhline(b+.5,color='white',lw=1.2)
        ax.set_yticks(range(5),[k+'   '+n for k,n in zip(keys,names)])
        ax.set_xticks([1,6,12,18,24,30,36,42,48])
        ax.tick_params(axis='y',pad=8,labelsize=10.5)
        fig.text(.049,y+.143,title,size=13,weight='bold')
        fig.text(.916,y+.143,label,ha='center',weight='bold',size=11)
        for t in range(5):
            if i==1:val=f'{np.average(v[t,24:],weights=m[t,24:]):.3f}'
            elif i==3:val=str((v[t,24:]>1).sum())+' / 24'
            else:val=f'{100*v[t,24:].sum()/v[t].sum():.2f}%'
            fig.text(.916,y+.129*(.9-.2*t),val,va='center',ha='center',size=11,weight='bold')
        cb=fig.colorbar(im,cax=fig.add_axes([.81,y,.011,.129]),ticks=ticks)
        cb.outline.set_visible(False);cb.ax.tick_params(labelsize=9)
    fig.text(.048,.023,'分配干度和入口液量采用集管入口参考压力。出口平衡干度超过 1 表示过热。各图色标独立，同一图内五组共用色标。',color=muted)
    fig.savefig(D/'01_channels.png',dpi=165)
    plt.close(fig)

def maps():
    fig=plt.figure(figsize=(15.2,11))
    heading(fig,'汽化进程与外壁高温区的位置','每幅图从左往右为制冷剂流向，从下往上为 01 至 48 孔。白线分别标出平衡干度 1 和外壁 30 °C 的位置。')
    for j,(name,key,cm,low,high,level,ticks) in enumerate([
        ('沿程平衡干度','x_eq',qual,0,1.2,1,[0,.2,.4,.6,.8,1,1.2]),
        ('加热侧外壁温度  /  °C','Twall_C',temp,10,65,30,[10,20,30,40,50,60,65])]):
        left=.155+.416*j
        fig.text(left,.849,name,size=14,weight='bold')
        for i,k in enumerate(keys):
            y=.704-.14*i
            ax=fig.add_axes([left,y,.384,.127])
            a=fields[k];X=a['x_m']*1000;Z=a['z_m']*1000
            xx=np.r_[0,X,671.28];zz=np.r_[0,Z,64.4]
            v=np.pad(a[key],1,mode='edge')
            ax.contourf(xx,zz,v,levels=np.linspace(low,high,181),cmap=cm,norm=Normalize(low,high))
            if v.min()<level<v.max():
                ax.contour(xx,zz,v,levels=[level],colors='white',linewidths=1.35)
            if j==0:
                fig.text(.048,y+.071,k,weight='bold',size=16)
                fig.text(.048,y+.038,names[i],size=10.5,color=muted)
            ax.set_yticks([])
            ax.set_xticks([0,150,300,450,600,671.28],['0','150','300','450','600','671'] if i==4 else [])
        cb=fig.colorbar(mpl.cm.ScalarMappable(norm=Normalize(low,high),cmap=cm),
             orientation='horizontal',cax=fig.add_axes([left,.080,.384,.014]),ticks=ticks)
        cb.outline.set_visible(False)
    fig.text(.048,.021,'横坐标为距入口距离 / mm，板高放大显示。两列分别共用色标。白线为比较用等值线，不能据此定位液膜干涸起点。',color=muted)
    fig.savefig(D/'02_fields.png',dpi=165)
    plt.close(fig)

if __name__=='__main__':
    analyze()
    distribution()
    maps()
