"""Additional diagnostic runs, independent of the reported W/L scores."""
import run_six as base
from run_six import OUT,B,props,ProcessPoolExecutor,json
extra={}
for key,r in B.iterrows():
    f=props(r.p_kPa*1000)
    dh=props(r.pout_kPa*1000)[7]-(f[1]+r.x_in*(f[7]-f[1]))
    qsat=dh*r.flow_W_kgh/3600
    for pct in [70,75,80,85,90,95]:
        extra[key,'load'+str(pct)]=dict(q=qsat*pct/100/r.heat_W)
    for beta in [1.5,2.,2.5]:
        for seg in [.60,.75,.90]:
            extra[key,f'b{beta}_c{seg}']=dict(coupling=beta,cseg=seg)
    if key=='8595_595':
        for fb in [.4,.6,.8,1.]:
            extra[key,f'front{fb}']=dict(front_bias=fb)
    if key=='9090_595':
        for scale in [.95,1.,1.05]:
            extra[key,f'flowmax{scale}']=dict(m=22.8/r.flow_W_kgh,q=scale)
def worker(pair):
    key,name=pair
    base.tests[name]=extra[pair]
    return base.run(pair)
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:
        with (OUT/'extra.jsonl').open('w',encoding='utf8') as log:
            for rec in pool.map(worker,extra):
                print(json.dumps(rec,default=float),file=log,flush=True)
