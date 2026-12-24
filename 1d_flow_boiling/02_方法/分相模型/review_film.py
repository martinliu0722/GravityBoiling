"""Section 8. Check the archived 12 G4 runs and render plots with revised tags."""
import json
import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator
from matplotlib.backends.backend_pdf import PdfPages
import plot_film as plots

D = plots.D
out = D / 'review'
out.mkdir(exist_ok=True)
m = plots.metrics
from valid_points import corrected, labels, scores
p = plots.data = corrected(plots.data)
plots.p = p[p.case=='original']
m.update(scores(p))
cfg = json.loads((D/'cases.json').read_text(encoding='utf8'))
assert set(cfg) == set(m.index) and len(cfg) == 12
for key,c in cfg.items():
    assert c['cseg'] == .75 and c['group'] == 'G4'
    assert all(c[a] == cfg['film'][a] for a in c if a not in ('n','film'))
    assert c['n'] == (160 if key=='fine' else 80)
    if key not in ('original','film','fine'):
        assert sum(v != cfg['film']['film'][k] for k,v in c['film'].items()) == 1
    g = p[p.case == key]
    g = g[g.include_in_comparison==1]
    assert len(g)==11 and not g.sensor.duplicated().any()
    e = g.pred_C - g.observed_C
    np.testing.assert_allclose([e.abs().mean(),np.sqrt((e**2).mean())],
                               m.loc[key,['MAE_K','RMSE_K']].to_numpy(float),atol=1e-7)
    u = plots.pr.query("case==@key and row=='upper'")
    i = np.flatnonzero(u.wall_C.to_numpy()>=30)[0]
    assert i>0
    x30 = np.interp(30,u.wall_C.iloc[i-1:i+1],u.X_mm.iloc[i-1:i+1])
    assert abs(x30-m.loc[key,'wall30_mm']) < .001
    if key in ('original','film'):
        f = np.load(D/(key+'.npz'))
        wall = RegularGridInterpolator((f['Z_mm'],f['X_mm']),f['wall_C'])
        np.testing.assert_allclose(wall(g[['z_eval_mm','x_from_left_mm']].to_numpy()),g.pred_C,atol=1e-6)
f = np.load(D/'film.npz')
L, F = f['balance_liquid'], f['balance_F']
dep,ent,ev,other = (f['balance_'+k] for k in ['dep','ent','evap','other'])
np.testing.assert_allclose(L,f['m_kg_s'][:,None]*(1-np.clip(f['x_face'],0,1)),atol=1e-16)
np.testing.assert_allclose(F[:,0],.6*L[:,0],atol=1e-16)
assert min(F.min(),(L-F).min())>=-1e-16
err = max(abs(np.diff(F)-dep+ent+ev).max(),abs(np.diff(L-F)+dep-ent+other).max())
assert err<1.e-18
np.testing.assert_allclose(f['cover'],np.clip(f['balance_mid']/(.1*f['m_kg_s'][:,None]),0,1))
np.testing.assert_allclose(f['wet_area'],(1-f['bond_dry_weight'])*f['cover'])
# Sum over whole cells bounded by the faces nearest to 347 and 429 mm.
faces = np.r_[0,f['dx_mm'].cumsum()]
a,b = (np.argmin(abs(faces-x)) for x in [347.14,429.28])
budget = pd.DataFrame({'channel':np.arange(1,len(F)+1),'start_mm':faces[a],'end_mm':faces[b],
    'F_in_mg_s':F[:,a]*1e6,'F_out_mg_s':F[:,b]*1e6})
for name,arr in [('dep',dep),('ent',ent),('evap',ev),('other',other)]:
    budget[name+'_mg_s']=arr[:,a:b].sum(axis=1)*1e6
budget.to_csv(out/'budget.csv',index=False,float_format='%.8f')
print(budget.iloc[[39,40]].to_string(index=False))
d = p[p.include_in_comparison==1].pivot(index='sensor',columns='case',values='pred_C')
t = p[(p.include_in_comparison==1)&(p.case=='film')].set_index('sensor')
t = t[['station','row_suffix','x_from_left_mm','z_eval_mm','observed_C']].copy()
t['updated_sensor'] = t.station.map(labels)+'-'+t.row_suffix.astype(str)
for key in ['original','film']:
    t[key+'_C']=d[key]
    t[key+'_err_K']=d[key]-t.observed_C
t['sse_reduction_K2']=t.original_err_K**2-t.film_err_K**2
t.rename_axis('legacy_sensor').to_csv(out/'comparison.csv',float_format='%.7f')
print('Two largest contributions to SSE reduction',t.sse_reduction_K2.nlargest(2).sum()/t.sse_reduction_K2.sum())
print('Max balance residual',err,'max fine-grid change',abs(d.fine-d.film).max())
print('Max T14 wall',max(np.interp(347.14,f['X_mm'],row) for row in f['wall_C']))
print('Checked 12 cases, 132 predictions, 22 field samples and 12 crossings.')
# Reuse the original plot layouts. Keep the source files and historical labels intact.
with PdfPages(out/'film_review.pdf') as pdf:
    for name,draw in [('film',plots.mechanism),('field',plots.cloud),('rows',plots.curves)]:
        fig=draw()
        fig.axes[2].set_xticks(plots.xx,['T27\n50','T21\n265','T14\n≈347','T8\n429','T1\n621'])
        if name=='field':
            fig.axes[2].scatter(plots.xx[1],plots.zz[0],s=65,marker='x',color=plots.muted)
        for text in fig.texts:
            s=text.get_text().replace('T7 至 T14','T21 至 T14')
            s=s.replace('实验测点     /     缺测位置用叉号标记','9090_510 实测点     /     缺测位置用叉号标记')
            s=s.replace('实验工况和时段待核实。','代表点计算与实测边界不同。')
            s=s.replace('T1 缺测，实际测点高度尚未核实。','T27 缺测。黑点来自 9090_510，曲线为代表点。')
            s=s.replace('浅色区间标出实验上排升温 21.03 K 的两站。','T21-4 缺测，浅色区间为 T21 至 T14。')
            text.set_text(s)
        for text in fig.axes[2].texts:
            text.set_text(text.get_text().replace('T21   1560','T8   1560'))
        fig.savefig(out/(name+'.png'),dpi=165)
        pdf.savefig(fig)
        plots.plt.close(fig)
