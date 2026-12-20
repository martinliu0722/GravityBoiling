from pathlib import Path
import os,subprocess,shutil,sys
scripts=Path(__file__).resolve().parent
base=Path(os.environ.get('PLATE_RESULTS',scripts))
root=Path(os.environ['AWP_ROOT241'])
work=Path(os.environ['PLATE_WORK']) if 'PLATE_WORK' in os.environ else Path((scripts/'work.txt').read_text().strip())
def execute(cmd,dest,log):
    with (dest/log).open('w') as stream:
        process=subprocess.Popen(cmd,cwd=dest,stdout=stream,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        print(dest.name,log,process.pid,flush=True)
        process.wait(timeout=1200)

def build(case):
    coarse=case in ('G1','G2')
    dest=work/('refined' if coarse else 'standard')/case
    dest.parent.mkdir(exist_ok=True)
    dest.mkdir()
    for script in ['generate.wbjn','mesh_act.py']:
        (dest/script).write_text((scripts/script).read_text().replace('@WORK@',dest.as_posix()))
    shutil.copyfile(scripts/('grid.txt' if case=='G3' else case+'.txt'),dest/'grid.txt')
    shutil.copyfile(work/('coarse.scdoc' if coarse else 'partition.scdoc'),dest/'partition.scdoc')
    execute([root/'Framework/bin/Win64/RunWB2.exe','-B','-R',dest/'generate.wbjn'],dest,'wb.log')
    assert 'exported' in (dest/'workbench.txt').read_text()
    source,=(dest/'plate_files/dp0/FFF/MECH').glob('*.msh')
    assert b'interface' not in source.read_bytes()
    shutil.copyfile(source,dest/(case+'.msh'))
    (dest/'convert.jou').write_text((scripts/'convert_mesh.jou').read_text().replace('G3',case))
    execute([root/'fluent/ntbin/win64/fluent.exe','3ddp','-meshing','-g','-t2','-i','convert.jou'],dest,'convert.log')
    assert (dest/(case+'.msh.h5')).is_file()
    output=base/case
    output.mkdir()
    shutil.copytree(dest/'plate_files',output/'plate_files')
    for name in ['plate.wbpj','partition.scdoc','meshlog.txt','convert.log',case+'.msh.h5']:
        shutil.copyfile(dest/name,output/name)
    print(case,'ready',flush=True)

if __name__=='__main__':
    for case in sys.argv[1:]:
        build(case)
