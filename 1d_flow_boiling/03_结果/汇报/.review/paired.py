"""Paired wall-temperature diagnostic for the presentation. No changes to original W3 runs."""
from pathlib import Path
import sys, csv, json
here=Path(__file__).resolve().parent
W=here.parents[1]/'分相模型'
project=here.parents[2]
sys.path.insert(0,str(project/'02_方法'/'分相模型'))
from phase_split_model import Case,Film,solve,Z,np
from scipy.interpolate import RegularGridInterpolator
def read(f):return list(csv.DictReader((W/'six_cases'/f).open(encoding="utf-8-sig")))
p=read('points.csv')
pairs=[];res=[];out=[]
for b in csv.DictReader((project/'01_背景/分相模型/six_cases/boundaries.csv').read_text(encoding='utf-8-sig').splitlines()):
 key=b['case']
 pt=[r for r in p if r['case']==key and r['test']=='W' and int(r['valid11'])==1]
 assert len(pt)==11
 data={k:float(b[k]) for k in ('flow_W_kgh','heat_W','p_kPa','x_in')}
 rows=[dict(case=key,sensor=r['sensor'],obs=float(r['observed_C'])) for r in pt]
 for name,film in [('old',None),('film',Film(coupling=1.))]:
  c=Case(pin=data['p_kPa']*1000,quality=data['x_in'],heat=data['heat_W'],flow=data['flow_W_kgh']/3600,cseg=.75,film=film)
  s=solve(c)
  field=RegularGridInterpolator((Z*1000,s['xx']*1000),s['tw']-273.15)
  vals=field([[float(r['z_mm']),float(r['x_mm'])] for r in pt])
  if film: np.testing.assert_allclose(vals,[float(r['pred_C']) for r in pt],rtol=0,atol=1e-6)
  for r,v in zip(rows,vals):r[name]=float(v)
  res.append(dict(case=key,model=name,**data,Cseg=.75,iterations=s['iterations'],dp_Pa=s['dp_err'],dQ_W=s['dq_err'],balance_W=s['balance']))
 pairs.extend(rows)
 a={r['sensor']:r for r in rows}
 record=dict(case=key)
 for k in ['obs','old','film']:
  record[k]=[round(a[t+'-4'][k]-a[t+'-6'][k],4) for t in ['T14','T8','T1']]
  record[k+'top']=[round(a[t+'-4'][k],4) for t in ['T14','T8','T1']]
  record[k+'rmse']=round(np.mean([(r['obs']-r[k])**2 for r in rows])**.5,4)
 print(record,flush=True);out.append(record)
for label,rows in [('pairs',pairs),('residuals',res)]:
 with (here/(label+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
  wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
for k in ['old','film']:
 for key in ['595','normal','all']:
  selected=[r for r in pairs if key=='all' or r['case'].endswith('595')==(key=='595')]
  print(k,key,len(selected),np.mean([(r['obs']-r[k])**2 for r in selected])**.5)
(here/'paired.json').write_text(json.dumps(out))

