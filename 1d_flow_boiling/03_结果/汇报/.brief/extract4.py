import numpy as np, json, csv
from pathlib import Path
from scipy.interpolate import RegularGridInterpolator
phase_results=Path('../../分相模型')
def read(f):return list(csv.DictReader(Path(f).open(encoding='utf-8-sig')))
rows=read('../.review/pairs.csv')
keys=['8595_440','8595_510','9090_440','9090_510']
pts=read(phase_results/'six_cases/points.csv')
out=[]
for k in keys:
 r=[i for i in rows if i['case']==k]
 a=np.array([[i[c] for i in r] for c in ('obs','old','film')],dtype=float)
 assert a.shape==(3,11)
 f=np.load(phase_results/f'six_cases/fields/{k}_W.npz')
 m=RegularGridInterpolator((f['Z'],f['X']),f['wall'])
 p={i['sensor']:i for i in pts if i['test']=='W' and i['case']==k and int(i['valid11'])==1}
 coord=[[float(p[i['sensor']]['z_mm']),float(p[i['sensor']]['x_mm'])] for i in r]
 assert np.max(abs(m(coord)-a[2]))<1e-6
 rec=dict(name=k,var=a.var(axis=1).round(5).tolist(),rmse=np.mean((a[1:]-a[0])**2,axis=1)**.5,wall=f['wall'].round(5).tolist(),x=f['X'].round(6).tolist(),z=f['Z'].round(6).tolist(),pos=coord,temp=a.round(5).tolist(),tags=[i['sensor'] for i in r])
 rec['rmse']=rec['rmse'].round(5).tolist()
 print(k, rec['var'],rec['rmse'],a.max(1),f['wall'].min(),f['wall'].max(),[rec['tags'][j] for j in a.argmax(1)])
 out.append(rec)
print(out[0]['tags'],out[0]['pos'])
Path('four.json').write_text(json.dumps(out))

