from pathlib import Path
import json, numpy as np,csv
base=Path('../../分相模型')
curves=[]
for a in ['previous','coupled','strong']:
 r=np.load(base/'G4_coupled075'/(a+'.npz'))
 z=np.r_[0,np.cumsum(r['dx_mm'])]
 m=r['balance_F'][40]*1e6
 kz=(z>=270)&(z<=460)
 first=z[np.nonzero(m<=0)[0][0]]
 curves.append(dict(x=z[kz].round(5).tolist(),f=m[kz].round(5).tolist(),deplete=round(first,2)))
steps=list(csv.DictReader((base/'six_cases/review/model_steps.csv').open(encoding='utf-8-sig')))
Path('extra.json').write_text(json.dumps(dict(curves=curves,steps=steps)))
