from generate import root, work, base, scripts, execute
from pathlib import Path
import sys,re,shutil,json
from audit import audit
def qualify(case):
    folder=base/case
    path=folder/(case+'.msh.h5')
    result=audit(path)
    target=work/'solve'/case
    target.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(path,target/path.name)
    jou=target/'quality.jou'
    jou.write_text((scripts/'quality.jou').read_text().replace('G1',case))
    execute([root/'fluent/ntbin/win64/fluent.exe','3ddp','-t4','-g','-i',jou.name],target,'quality.log')
    for name in ['quality.log','quality.jou']:
        shutil.copyfile(target/name,folder/name)
    text=(folder/'quality.log').read_text(errors='replace')
    result['orthogonal']=float(re.search(r'Minimum Orthogonal Quality =\s*(\S+)',text)[1])
    result['min_volume']=float(re.search(r'minimum volume \(m3\):\s*(\S+)',text)[1])
    result['passed']=(result['orthogonal']>0.7 and result['min_volume']>0 and
        result['violations']==0 and 'interface faces' not in text and 'Checking mesh' in text)
    (folder/'quality.json').write_text(json.dumps(result,indent=2))
    print(result,flush=True)
    assert result['passed']
if __name__=='__main__':
    for case in sys.argv[1:]: qualify(case)
