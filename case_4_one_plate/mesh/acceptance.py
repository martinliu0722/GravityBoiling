"""Convergence checks on actual Fluent report files and scaled residual logs."""
from pathlib import Path
import numpy as np
import re
import csv

residual=re.compile(r'^\s*(\d+)\s+'+r'\s+'.join([r'([\d.]+e[+-]\d+)']*4)+r'\s+\d+:\d+:\d+',re.M|re.I)

def history(folder,tag):
    text=(folder/(tag+'.log')).read_text(errors='replace')
    residuals={int(row[0]):list(map(float,row[1:])) for row in residual.findall(text)}
    monitor=folder/(tag+'.out')
    if not monitor.exists(): return np.empty((0,10))
    data=[]
    for line in monitor.read_text().splitlines()[3:]:
        row=line.split()
        if len(row)!=5 or not row[0].isdigit(): continue
        iteration=int(row[0])
        if iteration in residuals:
            pin,pout,mi,mo=map(float,row[1:])
            data.append([iteration,pin,pout,pin-pout,mi,mo,*residuals[iteration]])
    return np.array(data)

def metrics(data):
    if len(data)<200: return {'converged':False,'iterations':len(data)}
    last=data[-200:]
    dp=float(last[:,3].mean())
    imbalance=abs(last[-1,4]+last[-1,5])/0.015
    swing=float(np.ptp(last[:,3])/abs(dp)) if dp else float('inf')
    maximum=float(max(last[-1,6:]))
    ok=(np.all(np.diff(last[:,0])==1) and np.isfinite(last).all() and
        abs(last[-1,4]-0.015)<1e-8 and imbalance<=0.001 and swing<=0.002
        and maximum<=1e-5 and dp>0)
    return dict(iterations=int(last[-1,0]),mean_dp_Pa=dp,imbalance=float(imbalance),
                range_ratio=swing,max_residual=maximum,converged=bool(ok))

def export(folder,tag):
    data=history(folder,tag)
    with (folder/(tag+'.csv')).open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['iteration','pin_Pa','pout_Pa','dp_Pa','in_kg_s','out_kg_s','continuity','x','y','z'])
        writer.writerows(data)
    return metrics(data)
