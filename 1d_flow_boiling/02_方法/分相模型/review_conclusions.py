"""Chapter 11: compare spatial differences and the historical representative-point models."""
from model_paths import INPUTS, RESULTS
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,Normalize

root=RESULTS
out=root/'six_cases'/'review'
out.mkdir(exist_ok=True)
raw=pd.read_csv(INPUTS/'six_cases/observations.csv')
cases=raw.case.unique()
assert len(cases)==6 and raw.T27.eq(0).all() and raw[raw.row==4].T21.isna().all()
stations=['T14','T8','T1']
rows=['upper','middle','lower']
obs=raw.set_index(['case','row'])
paired=[]
for key in cases:
    t=obs.loc[key].loc[[4,5,6],stations].to_numpy()
    assert np.isfinite(t).all() and (np.diff(t,axis=0)<0).all()
    d=t[0]-t[2]
    change=t[:,-1]-t[:,0]
    np.testing.assert_allclose(d[-1]-d[0],change[0]-change[2])
    paired.append(dict(case=key,**dict(zip([s+'_gap_K' for s in stations],d)),
                       **dict(zip([r+'_rise_K' for r in rows],change)),gap_change_K=d[-1]-d[0]))
paired=pd.DataFrame(paired).set_index('case')
summary=pd.read_csv(out/'case_results.csv').set_index('case').loc[cases]
np.testing.assert_allclose(paired.upper_rise_K,summary.upper_rise_meas_K,atol=1e-6)
np.testing.assert_allclose(paired.T1_gap_K,summary.gap1_obs,atol=1e-6)
paired.to_csv(out/'station_changes.csv',float_format='%.2f')
print(paired.round(2).to_string())

# Historical metrics use T7, T14, T21, T27, respectively, for the four active stations.
ref=pd.read_csv(root/'six_cases/representative.csv').set_index(['archive','case'])
records=[]
for folder,keys in [('G4_c075',['stronger','base']),('G4_coupled075',['previous','coupled','strong'])]:
    metrics=pd.read_csv(root/folder/'metrics.csv').set_index('case')
    for k in keys:
        a=metrics.loc[k]
        r=ref.loc[(folder,k)]
        assert r.n_valid==11 and a.n==80
        errors=[]
        for old,new in zip(['T7','T14','T21','T27'],['T21','T14','T8','T1']):
            for n,name in enumerate(rows,4):
                observed=obs.loc[('9090_510',n),new]
                if np.isfinite(observed):
                    errors.append(a[old+'_'+name+'_C']-observed)
        assert len(errors)==11
        np.testing.assert_allclose(np.sqrt(np.mean(np.square(errors))),r.RMSE_K,atol=1e-6)
        records.append(dict(archive=folder,case=k,Cseg=a.cseg,beta=a.get('coupling',np.nan),
                       X30_mm=a.wall30_mm,T14_gap_K=a.T14_delta_K,T8_gap_K=a.T21_delta_K,
                       T1_gap_K=a.T27_delta_K,T14_upper_C=a.T14_upper_C,T8_middle_C=a.T21_middle_C,
                       peak_C=a.peak_C,dp_kPa=a.dp_Pa/1000,RMSE11_K=r.RMSE_K))
pd.DataFrame(records).to_csv(out/'model_steps.csv',index=False,float_format='%.8f')

ink,muted='#132E41','#456279'
plt.rcParams.update({'font.family':['Microsoft YaHei','DejaVu Sans'],'axes.unicode_minus':False})
f=plt.figure(figsize=(14.6,7.45),facecolor='white')
def txt(x,y,s,size=12,color=ink,bold=False,ha='left'):
    f.text(x,y,s,ha=ha,va='center',fontsize=size,color=color,weight='bold' if bold else 'normal')
txt(.05,.93,'六组实测的上排均较热，沿程温差却有增有减',23,bold=True)
txt(.05,.854,'组件 2 换热侧外壁    /    只取三排均有读数的站位    /    同一工况的空间温差，单位 K',13,muted)
txt(.05,.721,'工况',13,bold=True)
txt(.17,.755,'同一站的上排减下排',14,bold=True)
txt(.557,.755,'从中段到出口，各排温度如何变化',14,bold=True)
yy=np.linspace(.621,.205,len(cases))
for key,y in zip(cases,yy):
    txt(.05,y,key,13,bold=True)
for start,cols,headers,palette,limits in [
    (.17,list(paired.columns[:3]),['T14   347 mm','T8   429 mm','T1   621 mm'],
     ['#F4F5F1','#F9D896','#E98943','#962536'],(0,25)),
    (.557,list(paired.columns[3:6]),['上排','中排','下排'],
     ['#21598E','#92C5DE','#F4F6F5','#F3B079','#AD3C25'],(-18,18))]:
    cm=LinearSegmentedColormap.from_list('map',palette)
    norm=Normalize(*limits)
    for j,(col,h) in enumerate(zip(cols,headers)):
        x=start+.116*j
        txt(x+.055,.693,h,11.5,muted,ha='center')
        for y,value in zip(yy,paired[col]):
            bg=cm(norm(value))
            f.add_artist(mpl.patches.Rectangle((x,y-.038),.11,.076,fc=bg,ec='none',transform=f.transFigure))
            c='white' if np.dot(bg[:3],[.21,.72,.07])<.53 else ink
            txt(x+.055,y,f'{value:+.2f}' if start>.5 else f'{value:.2f}',14,c,True,'center')
txt(.17,.115,'颜色越深，上下温差越大。',11.5,muted)
txt(.557,.115,'T1 减 T14，橙色表示升温，蓝色表示降温。',11.5,muted)
txt(.05,.043,'站号采用组件 2 修订编号，轴向位置为估计值。T27 全排和 T21 上排缺测，未补值。',11.5,muted)
f.savefig(out/'station_changes.png',dpi=160)
plt.close(f)
