import sys,subprocess as sp,os
from pathlib import Path
exe=os.environ.get('FLUENT_EXE',r'D:/ANSYS Inc/v241/fluent/ntbin/win64/fluent.exe')
for job in sys.argv[1:]:
 with open(job+'.log','wb') as log:
  p=sp.run([exe,'3ddp','-g','-t4','-i',job+'.jou'],stdout=log,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW,timeout=1200)
 s=Path(job+'.log').read_text(errors='replace')
 if p.returncode or 'Error:' in s or 'Error Object:' in s or 'G4_JOB_OK' not in s:sys.exit('Check '+job+'.log')

