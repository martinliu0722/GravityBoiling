"""Section 9. Re-score the archived G4 runs, audit inlet allocation and locate film depletion."""
import json
import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
import plot_coupled as plots
from valid_points import corrected, scores, labels

D = plots.D
out = D/'review'
out.mkdir(exist_ok=True)
main = ['previous','coupled','strong']
cfg = json.loads((D/'cases.json').read_text(encoding='utf8'))
inlet = pd.read_csv(D/'inlets.csv')
plots.data = corrected(plots.data)
plots.p = plots.data[plots.data.case=='previous']
m = plots.metrics
stats = scores(plots.data)
ref = pd.read_csv(D.parent/'six_cases/representative.csv').query("archive=='G4_coupled075'").set_index('case')
np.testing.assert_allclose(stats,ref.loc[stats.index,stats.columns],atol=1e-8)
m.update(stats)
assert len(m)==10 and m.n_valid.eq(11).all()
v = plots.data[plots.data.include_in_comparison==1].copy()
v['new_sensor']=v.station.map(labels)+'-'+v.row_suffix.astype(str)
v['beta']=v.case.map(m.coupling)
v['n']=v.case.map(m.n)
v[['case','beta','n','new_sensor','x_from_left_mm','z_eval_mm','observed_C','pred_C','err_K',
   'film_mg_s','cover','htc_W_m2K']].to_csv(out/'points11.csv',index=False,float_format='%.8g')
wide=v.pivot(index='new_sensor',columns='case',values='pred_C')
print('Max sensor changes',[(k,abs(wide[k]-wide[k+'_160']).max()) for k in main])

def crossing(x,y):
    idx=np.flatnonzero((y[:-1]<0)&(y[1:]>=0))
    if not len(idx):
        return np.nan
    j=idx[0]
    return np.interp(0,y[j:j+2],x[j:j+2])

events=[]
for key,row in m.iterrows():
    b=row.coupling
    c=cfg[key]
    assert {k:a for k,a in c.items() if k not in ['film','n']} == {
        k:a for k,a in cfg['previous'].items() if k not in ['film','n']}
    assert c['film']==dict(cfg['previous']['film'],coupling=b) and c['n']==row.n
    q=inlet[inlet.case==key].sort_values('channel')
    assert len(q)==48 and q.channel.tolist()==list(range(1,49))
    x=q.xfeed.to_numpy()
    L=q.flow_mg_s*(1-np.clip(q.x0,0,1))
    np.testing.assert_allclose(q.liquid_mg_s,L,rtol=1e-9)
    np.testing.assert_allclose(q.film_mg_s+q.remaining_mg_s,L,rtol=1e-9)
    np.testing.assert_allclose(q.film_mg_s,q.f0*L,rtol=1e-9)
    assert abs(q.film_mg_s.sum()/L.sum()-.6)<1e-9
    assert abs(q.flow_mg_s@x/q.flow_mg_s.sum()-c['quality'])<1e-9
    assert abs(q.flow_mg_s.sum()*1e-6-c['flow'])<1e-12
    a=np.log(q.f0/(1-q.f0))-b*np.log((1-x)/x)
    assert np.ptp(a)<1e-7
    m.loc[key,'A']=np.exp(a.mean())
    m.loc[key,'upper_liquid_pct']=100*L.iloc[24:].sum()/L.sum()
    assert int((q.film_mg_s<.1*q.flow_mg_s).sum())==row.underfed_inlets
    for tag in plots.tags:
        u=plots.pr[(plots.pr.case==key)&(plots.pr.row==tag)]
        s=u.X_mm.to_numpy()
        for pct in [50,1]:
            m.loc[key,tag+f'_c{pct}_mm']=crossing(s,pct/100-u.cover.to_numpy())
        if tag=='upper':
            np.testing.assert_allclose([crossing(s,u.wall_C.to_numpy()-30),m.loc[key,'upper_c50_mm']],
                                       [row.wall30_mm,row.half_coverage_mm],atol=1e-5)
    if key not in main:
        continue
    f=np.load(D/(key+'.npz'))
    if key=='previous':
        np.testing.assert_allclose(f['wall_C'],np.load(D.parent/'G4_film075/film.npz')['wall_C'],rtol=0,atol=1e-5)
    g=v[v.case==key]
    field=RegularGridInterpolator((f['Z_mm'],f['X_mm']),f['wall_C'])
    np.testing.assert_allclose(field(g[['z_eval_mm','x_from_left_mm']].to_numpy()),g.pred_C,atol=1e-6)
    faces=np.r_[0,f['dx_mm'].cumsum()]
    F=f['balance_F']
    L=f['balance_liquid']
    assert np.min(F)>=0 and np.min(L-F)>-1e-15 and abs(F[:,0].sum()-.6*L[:,0].sum())<1e-18
    net=f['balance_dep']-f['balance_ent']
    assert abs(np.diff(F)-net+f['balance_evap']).max()<1e-18
    assert abs(np.diff(L-F)+net+f['balance_other']).max()<1e-18
    for j,film in enumerate(F):
        zero=np.flatnonzero(film==0)
        restart=np.flatnonzero((film[:-1]==0)&(film[1:]>0))+1
        events.append(dict(beta=b,channel=j+1,F0_mg_s=film[0]*1e6,
                           first_zero_mm=faces[zero[0]] if zero.size else np.nan,
                           first_return_mm=faces[restart[0]] if restart.size else np.nan,
                           liquid_at_zero_mg_s=L[j,zero[0]]*1e6 if zero.size else np.nan))
events=pd.DataFrame(events)
events.to_csv(out/'depletion.csv',index=False,float_format='%.7f')
scan=m[m.n==80].sort_values('coupling')
cols=['coupling','A','film_share','film_mg_s','upper_liquid_pct','upper_half_film_pct',
      'upper_feed_vapour_pct','underfed_inlets','upper_F0_mg_s','middle_F0_mg_s','lower_F0_mg_s',
      'upper_c50_mm','upper_c1_mm','middle_c1_mm','lower_c1_mm','wall30_mm',
      'upper_MAE_K','middle_MAE_K','lower_MAE_K','MAE_K','RMSE_K','n_valid','dp_Pa','peak_C']
scan[cols].to_csv(out/'scan11.csv',float_format='%.8f')
print(scan[['coupling','A','upper_liquid_pct','upper_c50_mm','upper_c1_mm','middle_c1_mm','lower_c1_mm',
            'wall30_mm','RMSE_K']].round(4).to_string())
print(events[events.channel.isin([8,41])].to_string(index=False))
print('Checked 480 inlets, 110 valid predictions, 33 interpolations, three 48-channel budgets.')


colors=[plots.old,plots.new,plots.teal]
def locations():
    fig=plots.sheet('液膜首次耗尽的位置沿孔列怎样变化',
        '按单元截面查找膜流量首次为零的位置。空白孔沿程仍有液膜。下图用相同的距离坐标比较上排三个特征位置。')
    ax=fig.add_axes([.115,.511,.83,.295])
    bx=fig.add_axes([.115,.115,.83,.253])
    for a in (ax,bx):
        a.set_xlim(200,665)
        a.set_xticks([200,265,347.14,429.28,500,560,621.28],[200,265,347,429,500,560,621])
        a.grid(color=plots.grid,lw=.8,ls='--')
    for b,col in enumerate(colors):
        q=events[events.beta==b]
        ax.scatter(q.first_zero_mm,q.channel,s=41,facecolor=col,edgecolor='white',lw=.6,label=f'β = {b}')
    ax.set(ylim=(.5,49.5),yticks=[1,8,16,21,25,32,41,48],ylabel='孔号（底部至顶部）')
    ax.axhspan(.5,20.5,color='#E5F3F2',zorder=-1)
    ax.text(208,9,'1–20 孔在三组计算中均未耗尽',color=plots.teal)
    ax.legend(loc='upper right',ncol=3)
    ax.set_title('各孔首次出现 F = 0 的网格截面',loc='left',weight='bold',size=14,pad=9)
    bx.set(ylim=(-.6,2.6),yticks=[2,1,0],yticklabels=['β = 0','β = 1','β = 2'],xlabel='距入口距离 / mm')
    bx.set_title('上排测点高度的覆盖衰减与温升',loc='left',weight='bold',size=14,pad=10)
    for b,(key,col) in enumerate(zip(main,colors)):
        y=2-b
        r=m.loc[key]
        bx.plot([r.upper_c50_mm,r.upper_c1_mm],[y,y],color=col,lw=2.2)
        for x,mark,shift,label in [(r.upper_c50_mm,'o',9,'覆盖降至 50%'),
                                   (r.wall30_mm,'D',-20,'外壁达到 30 °C'),
                                   (r.upper_c1_mm,'s',9,'覆盖降至 1%')]:
            bx.scatter(x,y,c=col,marker=mark,s=65,zorder=4,ec='white',label=label if b==0 else None)
            bx.annotate(f'{x:.0f}',(x,y),xytext=(0,shift),textcoords='offset points',
                        ha='center',color=col,weight='bold',size=11)
    bx.legend(handles=[Line2D([],[],color=plots.mid,ls='none',marker=t,label=l,markersize=8)
        for t,l in zip(['o','D','s'],['覆盖降至 50%','外壁达到 30 °C','覆盖降至 1%'])],loc='center right')
    return fig

with PdfPages(out/'coupling_review.pdf') as pdf:
    for name,draw in [('inlet',plots.diagnostic),('positions',locations),('field',plots.cloud),('rows',plots.curves)]:
        fig=draw()
        if name!='positions':
            a=fig.axes[3 if name=='field' else 2]
            a.set_xticks(plots.xx,['T27\n50','T21\n265','T14\n≈347','T8\n429','T1\n621'])
        if name=='inlet':
            a.get_legend().get_texts()[0].set_text('上一版  β = 0')
        if name=='field':
            a.scatter(265,plots.zz[0],s=306,facecolor='none',edgecolor='#A7B7C4')
            a.scatter(265,plots.zz[0],s=65,marker='x',color=plots.muted)
        for t in fig.texts:
            val=t.get_text().replace('上一版液膜模型','上一版液膜模型  β = 0')
            val=val.replace('04   实验测点','04   9090_510 实验测点')
            val=val.replace('实验工况和时段待核实。','代表点与实测边界不同。')
            val=val.replace('蓝色虚线为上一版','蓝色虚线为 β = 0').replace('浅色区间为 T7 至 T14。','浅色区间为 T21 至 T14。')
            val=val.replace('T1 缺测，实际测点高度尚未核实。','T27 全排和 T21 上排缺测。实测取自 9090_510。')
            t.set_text(val)
        fig.savefig(out/(name+'.png'),dpi=160)
        pdf.savefig(fig)
        plots.plt.close(fig)
