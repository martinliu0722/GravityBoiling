"""Independently verify saved Fluent fields against the boundary monitors."""
from pathlib import Path
import sys,json,re
import numpy as np
from acceptance import history,metrics
sys.path.insert(0,str(Path(__file__).resolve().parent/'.deps'))
import h5py

def verify(folder,tag):
    data=history(folder,tag)
    results=metrics(data)
    # A resumed run keeps Fluent's absolute iteration numbering; its history
    # file starts at the checkpoint, so verify contiguity relative to its first row.
    assert int(data[-1,0])-int(data[0,0])+1==len(data) and np.all(np.diff(data[:,0])==1)
    assert np.isfinite(data).all()
    q=json.loads((folder/'quality.json').read_text())
    assert q['passed']
    with h5py.File(folder/(tag+'.dat.h5')) as dat,h5py.File(folder/(tag+'.cas.h5')) as cas:
        settings=cas['settings/Rampant Variables'][0].decode(errors='replace')
        for entry in ['(rp-unsteady? #f)','(flow/scheme 20)','(pressure/scheme 12)','(mom/scheme 1)','(gravity? #f)','(operating-pressure 480000.)','(material . r134a-liquid)']:
            assert entry in settings,entry
        cells=dat['results/1/phase-1/cells']
        for name,value in [('SV_MU_LAM',0.00022214083257399646),('SV_DENSITY',1245.306401341535)]:
            assert sum(a.size for a in cells[name].values())==q['cells']
            for array in cells[name].values():
                assert np.allclose(array[:],value,rtol=1e-9,atol=0)
        z=cas['meshes/1/faces/zoneTopology']
        names=z['name'][0].decode().split(';')
        fluxes=dat['results/1/phase-1/faces/SV_FLUX']
        for name,column in [('inlet',4),('outlet',5)]:
            i=names.index(name)
            first=int(z['minId'][i])
            last=int(z['maxId'][i])
            values=[]
            for array in fluxes.values():
                lo=int(array.attrs['minId'][0])
                hi=int(array.attrs['maxId'][0])
                if lo<=last and hi>=first:
                    values.extend(array[max(first-lo,0):min(hi,last)-lo+1])
            assert len(values)==last-first+1
            flux=np.array(values)
            assert abs(flux.sum()+data[-1,column])<1e-8
            results[name+'_kg_s']=float(flux.sum())
        results['outlet_reverse_kg_s']=float(np.abs(flux[flux<0]).sum())
        results['outlet_reverse_faces']=int((flux<0).sum())
    (folder/(tag+'_verified.json')).write_text(json.dumps(results,indent=2))
    return results

if __name__=='__main__':
    for tag in sys.argv[1:]:
        print(tag,verify(Path(__file__).resolve().parent/tag[:2],tag))
