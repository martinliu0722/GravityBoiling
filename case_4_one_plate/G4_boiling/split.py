import h5py,numpy as np,shutil
shutil.copyfile('../mesh/G4/G4.msh.h5','split.msh.h5')
with h5py.File('split.msh.h5','r+') as f:
 m=f['meshes/1']; z=m['faces/zoneTopology']; assert z['id'][8]==19
 xyz=np.vstack(sorted(m['nodes/coords'].values(),key=lambda a:a.attrs['minId'][0]))
 a=m['faces/nodes/9/nodes']; v=xyz[a[:].reshape(-1,4)-1]
 h=(abs(v[:,:,1]-.0016)<1e-9).all(axis=1)
 p=v[h];area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,3]-p[:,0]),axis=1).sum()
 print(len(p),area,p.min((0,1)),p.max((0,1)))
 assert len(p)==107424 and abs(area-.0289872)<1e-10
 idx=np.argsort(h,kind='stable')
 a[:]=a[:].reshape(-1,4)[idx].ravel()
 for k in ['c0','c1']:
  d=m['faces/'+k+'/9'];d[:]=d[:][idx]
 def put(g,k,x):
  del g[k];g[k]=np.asarray(x)
 for k in list(z):
  if k=='fields':continue
  if k=='name':
   put(z,k,[z[k][0].replace(b'wall-fluid_channel;',b'wall-fluid_channel;heater;')]);continue
  x=np.insert(z[k][:],9,z[k][8])
  if k=='id':x[9]=24
  if k=='maxId':x[8]-=len(p)
  if k=='minId':x[9]=550429-len(p)
  put(z,k,x)
 z.attrs.modify('nZones',[17])
 g=f['settings'];k='Thread Variables'
 put(g,k,[g[k][0]+b'\n(39 (24 wall heater)(\n))\n'])
