"""Rebuild in a fresh folder, without overwriting the delivered files."""
from pathlib import Path
from datetime import datetime
import shutil,sys,subprocess
root=Path(__file__).resolve().parent
target=root/('run_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
target.mkdir()
jobs=['01_prepare_mesh','02_steady','03_boiling','04_verify']
for name in ['batch.py','verify.py','split.msh.h5']+[job+'.jou' for job in jobs]:
 shutil.copy2(root/name,target/name)
for src in (root/'UDF').glob('*.[ch]'):
 shutil.copy2(src,target/src.name)
print(target,flush=True)
subprocess.run([sys.executable,'batch.py',*jobs],cwd=target,check=True)
subprocess.run([sys.executable,'verify.py'],cwd=target,check=True)

