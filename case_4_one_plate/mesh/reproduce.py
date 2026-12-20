"""Rebuild five meshes in a new local directory and solve them sequentially."""
import os,tempfile,time,shutil,sys
from pathlib import Path

def run():
    scripts=Path(__file__).resolve().parent
    output=scripts/('study_'+time.strftime('%Y%m%d_%H%M%S'))
    output.mkdir()
    workspace=Path(tempfile.mkdtemp(prefix='plate241_'))
    os.environ['PLATE_WORK']=str(workspace)
    os.environ['PLATE_RESULTS']=str(output)
    from generate import build,execute,root
    from qualify import qualify
    from solve import solve, export_interpolation
    from mesh_view import render
    from report import report
    source=scripts.parents[1]/'geom/fluid_one_plate.scdoc'
    shutil.copyfile(source,workspace/'plate.scdoc')
    script=workspace/'partition.py'
    script.write_text((scripts/'partition.scscript').read_text().replace('@WORK@',workspace.as_posix()))
    for coarse in [False,True]:
        if coarse: (workspace/'coarse.flag').touch()
        execute([root/'scdm/SpaceClaim.exe','/Headless=True','/Splash=False','/Welcome=False',
                 '/ScriptAPI=V241','/RunScript='+str(script),'/ExitAfterScript=True'],workspace,'scdm.log')
        assert (workspace/('coarse.scdoc' if coarse else 'partition.scdoc')).exists()
    shutil.copyfile(workspace/'partition.txt',output/'partition.txt')
    # G1--G3 start from their own hybrid initialization.  The two largest
    # grids use a converged finer-neighbour cell field as the initial guess:
    # G3 -> G4 -> G5.  This only accelerates the same steady equations and is
    # recorded in ADR 0003; each result is still verified against all criteria.
    for case in ['G3','G1','G2','G4','G5']:
        build(case)
        qualify(case)
        render(case,output)
        if '--mesh-only' not in sys.argv:
            os.environ.pop('PLATE_INTERP', None)
            if case == 'G4':
                os.environ['PLATE_INTERP'] = str(export_interpolation('G3', 'g3_to_g4.ip'))
            elif case == 'G5':
                os.environ['PLATE_INTERP'] = str(export_interpolation('G4', 'g4_to_g5.ip'))
            solve(case,case)
            os.environ.pop('PLATE_INTERP', None)
        report(output)
    print(output)

if __name__=='__main__':
    run()
