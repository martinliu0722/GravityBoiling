"""Apply component 2 validity to archived representative simulations, keeping legacy names."""
from model_paths import INPUTS, RESULTS
import numpy as np
import pandas as pd

ROOT = RESULTS
labels = dict(zip(['T1','T7','T14','T21','T27'],['T27','T21','T14','T8','T1']))

def corrected(points):
    ref = pd.read_csv(INPUTS/'six_cases/observations.csv')
    ref = ref[ref.case=='9090_510'].set_index('row')
    p = points.copy()
    p['observed_C'] = [ref.loc[r.row_suffix,labels[r.station]] if r.station!='T1' else np.nan
                       for r in p.itertuples()]
    valid = p.observed_C.notna()
    assert valid.equals(~p.sensor.isin(['T1-4','T1-5','T1-6','T7-4']))
    assert valid.groupby(p.case).sum().eq(11).all()
    np.testing.assert_allclose(p.loc[valid,'observed_C'],p.loc[valid,'raw_C'])
    p['include_in_comparison'] = valid.astype(int)
    p['err_K'] = p.pred_C-p.observed_C
    p.loc[~valid,'status'] = 'missing'
    return p

def scores(points):
    p = points[points.include_in_comparison==1]
    e = p.groupby('case').err_K
    s = pd.DataFrame({'n_valid':e.count(), 'MAE_K':e.apply(lambda a:a.abs().mean()),
                      'RMSE_K':e.apply(lambda a:np.sqrt((a*a).mean()))})
    for row in ['upper','middle','lower']:
        s[row+'_MAE_K'] = p[p.row_location==row].groupby('case').err_K.apply(lambda a:a.abs().mean())
    return s

if __name__=='__main__':
    results=[]
    for folder in ['results','G4_c075','G4_film075','G4_coupled075']:
        if folder in ('results','G4_c075'):
            table=pd.read_csv(ROOT/folder/('summary.csv' if folder=='results' else 'metrics.csv')).set_index('case')
            layout=pd.read_csv(INPUTS/'wall_sensors.csv')
            frames=[]
            for key,r in table.iterrows():
                p=layout.copy()
                p['case']=key
                p['pred_C']=[r.get(f'{i.station}_{i.row_location}_C',np.nan) for i in p.itertuples()]
                frames.append(p)
            points=pd.concat(frames,ignore_index=True)
        else:
            points=pd.read_csv(ROOT/folder/'points.csv')
        s = scores(corrected(points))
        assert s.n_valid.eq(11).all()
        s.insert(0,'archive',folder)
        results.append(s)
    pd.concat(results).to_csv(ROOT/'six_cases/representative.csv',float_format='%.8f')
