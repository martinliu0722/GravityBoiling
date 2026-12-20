from pathlib import Path
import h5py, numpy as np, json, re
a=h5py.File("G4_steady.dat.h5")
b=h5py.File("G4_boiling.dat.h5")
c=h5py.File("G4_boiling.cas.h5")
m=c["meshes/1"]
assert m.attrs["cellCount"][0]==352372 and list(m["cells/zoneTopology/id"][:])==[10]
def field(f,k,i=1):
 return f[f'results/1/phase-{i}/cells/SV_{k}/1'][:]
diff={k:float(abs(field(a,k)-field(b,k)).max()) for k in "PUVW"}
assert all(v==0 for v in diff.values()),diff
for k,i,v in [('T',1,287.14),('VOF',2,1),('VOF',3,0),('UDM_I',1,0),('UDS_0',1,0),('UDS_1',1,0)]:
 assert np.all(field(b,k,i)==v),k
assert b['user/mydata'].attrs['physical_time'][0]==0
assert b['user/mydata'].attrs['current_dt'][0]<0
r,t=[c['settings/'+s+' Variables'][0].decode(errors='replace') for s in ['Rampant','Thread']]
for text in ['(uds/n-uds 2)','(udm/n-udm 10)','(flow-time 0)','(gravity/z -9.81)','(operating-pressure 480000.', '(sfc-modeling? . #t)','(wall-adhesion? . #f)','(piso/coupling? #t)','(pressure/scheme 14)','(temperature/scheme 1)','(mom/scheme 1)','(uds/inlet-diffusion? #t)','(time/adaptive/controlled? #t)']:
 assert text in r,text
for name in ['patch','adjust','mydeltat','run_at_end','write_structs_data','read_structs_data']:
 assert name+'::libudf' in r
assert r.count('(uds-diffusivity (user-defined "smear_diff::libudf")')==2
for k in ['flux','unsteady']:assert r.count('('+k+'-fcn . "none")')>=2
for k in ['liq_src','vap_src','liq_enrg_src','smear_src_evap','smear_src_cond']:assert k+'::libudf' in t
flux=a['results/1/phase-1/faces/SV_FLUX/1'][:]
z=m['faces/zoneTopology']
def zone(i):
 n=list(z['id'][:]).index(i)
 return slice(int(z['minId'][n])-1,int(z['maxId'][n]))
mi,mo=-flux[zone(17)].sum(),flux[zone(18)].sum()
assert abs(mi-.015)<1e-10 and len(flux[zone(24)])==107424
assert '(q (constant . 89694.7618259)' in t
result=dict(max_field_change=diff,cells=len(field(a,'P')),mass_in=float(mi),mass_out=float(mo),imbalance_pct=float(abs(mi-mo)/mi*100),heater_faces=107424,heater_area_m2=.0289872,heat_W=.0289872*89694.7618259,temperature_K=287.14,vapor_fraction=0,flow_time_s=0)
print(json.dumps(result,indent=2))
Path('verification.json').write_text(json.dumps(result,indent=2))
