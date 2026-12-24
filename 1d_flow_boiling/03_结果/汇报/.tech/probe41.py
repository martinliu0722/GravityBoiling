from pathlib import Path
import numpy as np, json,csv
d=json.load(open('data.json'))
a=Path('../../分相模型')
d['probe']=[]
for model in ['previous','coupled','strong']:
 r=np.load(a/'G4_coupled075'/(model+'.npz'))
 assert abs(r['X_mm'][41]-348.39625)<.00001
 row={k:float(r[k][40,41]) for k in ['x_eq','alpha','liquid_mg_s','film_mg_s','cover','wet_area','htc_W_m2K','wall_C','p_Pa','fluid_C','bond_dry_weight','Q_W_m'] if k in r}
 row['m']=r['m_kg_s'][40]*1e6
 d['probe'].append(row)
 print(row)
 print(r.files[:25])
d['inlet41']=[r for r in csv.DictReader(open(a/'G4_coupled075/inlets.csv',encoding='utf-8-sig')) if r['channel']=='41' and r['case'] in ['previous','coupled','strong']]
d['checks']=[r for r in csv.DictReader(open(a/'six_cases/checks.csv',encoding='utf-8-sig')) if r['test']=='W']
print(d['checks'][0])
Path('data.json').write_text(json.dumps(d))

