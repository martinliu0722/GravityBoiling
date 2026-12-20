from pathlib import Path
import sys, json, re
import numpy as np
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'.deps'))
import h5py

def blocks(mesh):
    faces=mesh['faces']
    for key,group in faces['nodes'].items():
        assert np.all(group['nnodes'][:]==4)
        first=faces['c0'][key][:]
        second=faces['c1'][key][:] if key in faces['c1'] else np.zeros_like(first)
        nodes=group['nodes'][:].reshape(-1,4)
        for start in range(0,len(first),150000):
            sl=slice(start,start+150000)
            yield nodes[sl],first[sl],second[sl]

def coords(mesh):
    groups=mesh['nodes/coords']
    return np.vstack([np.zeros((1,3))]+[groups[str(i+1)][:] for i in range(len(groups))])

def audit(path):
    case=path.name[:2]
    expected=dict(G1=53760,G2=64416,G3=161088,G4=322272,G5=1932768)
    with h5py.File(path) as f:
        mesh=f['meshes/1']
        zones=mesh['cells/zoneTopology']
        names=zones['name'][0].decode().split(';')
        assert np.all(zones['cellType'][:]==4)
        counts=dict(zip(names,map(int,zones['maxId'][:]-zones['minId'][:]+1)))
        assert counts['fluid_channel']==expected[case]
        nf=mesh['faces/zoneTopology/name'][0].decode().split(';')
        assert {'inlet','outlet'}<=set(nf) and not any('interface' in s for s in nf)
        n=sum(counts.values())
        xyz=coords(mesh)*1000
        center=np.zeros((n+1,3))
        degree=np.zeros(n+1,dtype=int)
        for nodes,a,b in blocks(mesh):
            mid=xyz[nodes].mean(axis=1)
            for cells in (a,b):
                np.add.at(center,cells,mid)
                np.add.at(degree,cells,1)
        assert np.all(degree[1:]==6)
        center/=6
        center[0]=0
        # Four tetrahedra per quadrilateral pyramid give volume centroids.
        moment=np.zeros_like(center)
        volume=np.zeros(n+1)
        for nodes,a,b in blocks(mesh):
            face=xyz[nodes]
            middle=face.mean(axis=1)
            for cells in (a,b):
                if not cells.any(): continue
                ref=center[cells]
                v=np.zeros(len(cells))
                mv=np.zeros_like(ref)
                for i in range(4):
                    p,q=face[:,i-1],face[:,i]
                    vol=np.abs(np.einsum('ij,ij->i',middle-ref,np.cross(p-ref,q-ref)))/6
                    v+=vol
                    mv+=(ref+middle+p+q)*(vol/4)[:,None]
                np.add.at(moment,cells,mv)
                np.add.at(volume,cells,v)
        assert np.all(volume[1:]>0)
        center[1:]=moment[1:]/volume[1:,None]
        worst=0
        violations=0
        for nodes,a,b in blocks(mesh):
            mask=b>0
            if not mask.any(): continue
            face=xyz[nodes[mask]]
            normal=np.cross(face[:,2]-face[:,0],face[:,3]-face[:,1])
            origin=face.mean(axis=1)
            d0=np.einsum('ij,ij->i',center[a[mask]]-origin,normal)
            d1=np.einsum('ij,ij->i',center[b[mask]]-origin,normal)
            assert np.all(d0*d1<0)
            ratios=np.maximum(-d0/d1,-d1/d0)
            violations+=int((ratios>2.0000001).sum())
            if ratios.max()>worst:
                worst=float(ratios.max())
                location=origin[ratios.argmax()].tolist()
        result=dict(case=case,cells=n,hex=counts,volume_mm3=float(volume[1:].sum()),max_ratio=worst,worst_mm=location,violations=violations)
        assert abs(result['volume_mm3']-50582.352)<0.01
        print(result,flush=True)
        path.with_name(case+'_audit.json').write_text(json.dumps(result,indent=2))
        return result

if __name__=='__main__':
    for arg in sys.argv[1:]:
        audit(Path(arg))
