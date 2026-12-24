import numpy as np, csv, json, os
from pathlib import Path
os.chdir('../../分相模型')
def rows(path):
 with open(path+'.csv',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def col(t,k):return [round(float(r[k]),7) for r in t]
d={}
for key in ('G3','G4'):
 a=np.load('results/'+key+'.npz')
 d[key]=a['Twall_C'].round(4).tolist()
 d[key+'liquid']=[round(1000*float(r['liquid_feed_g_s']),5) for r in rows('results/mechanisms/channels') if r['case']==key]
 d['x']=list(a['x_m']*1000)
d['gaps']=col(rows('results/mechanisms/groups'),'T27_delta_K')
d['c1']=col([r for r in rows('results/curves') if r['case']=='G4' and r['row']=='upper'],'wall_C')
d['c075']=col([r for r in rows('G4_c075/profiles') if r['row']=='upper'],'wall_C')
d['b2']=col([r for r in rows('G4_coupled075/profiles') if r['case']=='strong' and r['row']=='upper'],'wall_C')
for key,fn in [('baseField','G4_c075/field'),('strongField','G4_coupled075/strong'),('coupledField','G4_coupled075/coupled')]:
 a=np.load(fn+'.npz');d[key]=a['wall_C'].round(4).tolist();assert np.allclose(a['X_mm'],d['x'])
a=np.load('G4_film075/film.npz')
d['film41']=a['balance_F'][40].tolist()
d['xf']=[0]+np.cumsum(a['dx_mm']).round(6).tolist()
d['inlets']=[list(np.array(col([r for r in rows('G4_coupled075/inlets') if r['case']==k],'f0'))*100) for k in ['previous','coupled','strong']]
d['dep']=[r for r in rows('G4_coupled075/review/depletion') if r['channel']=='41']
d['obs']=[[float(r[k]) if r[k] and float(r[k]) else None for k in ['T27','T21','T14','T8','T1']] for r in rows('../../01_背景/分相模型/six_cases/observations') if r['case']=='9090_510']
d['six']=[r for r in rows('six_cases/baseline') if r['test']=='W']
d['diff']=[[float(r[k]) for k in ['T14_gap_K','T8_gap_K','T1_gap_K']] for r in rows('six_cases/review/station_changes')]
pt=[r for r in rows('six_cases/points') if r['test']=='W' and r['valid11']=='1']
d['upper']=[[next(r for r in pt if r['case']==c['case'] and r['sensor']==st+'-4') for st in ['T14','T8','T1']] for c in d['six']]
assert len(pt)==66 and all(len(c)==48 for c in d['inlets'])
for key in ['c1','c075','b2']:
 y=d[key];x=d['x'];i=next(i for i,t in enumerate(y) if t>30)
 print(key,len(y),x[i-1]+(30-y[i-1])*(x[i]-x[i-1])/(y[i]-y[i-1]),np.interp(347.14,x,y))
print(len(d['film41']),len(d['xf']),len(d['six']),d['dep'],d['gaps'])
Path('../汇报/.tech/data.json').write_text(json.dumps(d,allow_nan=False),encoding='utf8')

