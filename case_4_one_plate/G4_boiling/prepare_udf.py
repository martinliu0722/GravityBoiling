from pathlib import Path
import re,shutil
root=Path('UDF');root.mkdir(exist_ok=True)
for src in Path('../../BoilingMaster').glob('*.[ch]'):
 x=src.read_bytes()
 if src.name=='myglobal.h':
  for k,v in dict(FLUID_ID=10,LEE_Re=10.0,LEE_Rc=10.0).items():
   x,n=re.subn(rb'(?m)^#define '+k.encode()+rb' [^\r\n]*',f'#define {k} {v} /* G4 */'.encode(),x)
   assert n==1
  x=x.replace(b'0.00943477 ',b'0.009434311655499877 ')
 if src.name=='main.c':
  x=x.replace(b'real dxf_cell = C_UDMI(cell, thread, udm_dxf);',b'Thread *mix = THREAD_SUPER_THREAD(thread);\n    real dxf_cell = C_UDMI(cell, (mix ? mix : thread), udm_dxf);')
 (root/src.name).write_bytes(x)

