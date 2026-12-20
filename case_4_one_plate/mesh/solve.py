"""Run validated meshes sequentially with staged steady convergence.

The first 5,000-step attempt (SIMPLE, second-order pressure/momentum, baseline
URFs) reached the iteration cap with a persistent small-amplitude oscillation on
G1--G3.  This driver keeps the same equations, schemes and boundary conditions,
but uses Fluent's High Order Term Relaxation and conservative URFs.  A first
stage (HOTR 1e-3, pressure 0.50, momentum 0.005) lets the pressure field settle;
once the flow is smooth and only the continuity residual is slightly above the
joint limit, the driver tightens HOTR to 5e-4 and momentum URF to 0.003.  The
joint acceptance test is checked on the final saved state, independently of the
stop flag.
"""
from pathlib import Path
import sys, os, shutil, subprocess, time, json
from generate import base, work, root, scripts
from acceptance import metrics, history, export

sys.path.insert(0, str(scripts / '.deps'))
import CoolProp
from CoolProp.CoolProp import PropsSI

# Iteration path controls (they do not change the limiting equations).
CHUNK = 100
MAX_ITERATIONS = 20000
STAGE1_HOTR, STAGE1_PRESSURE, STAGE1_MOMENTUM = 1.0e-3, 0.50, 0.005
STAGE2_PRESSURE = 0.50
# G1/G2 converged at HOTR 5e-4 / momentum 0.003.  G3 plateaued at continuity
# 1.08e-5 there, so G3 (restarted from its 6,500-step checkpoint) and the
# larger grids use the tighter final values HOTR 3e-4 / momentum 0.002.
# PLATE_FINAL_HOTR / PLATE_FINAL_MOMENTUM override either default.
STAGE1_MATURITY_LIMIT = 8000
MOMENTUM_OK = 1.0e-5
MAX_RESIDUAL_OK = 3.0e-5
STAGE1_RANGE_LIMIT = 0.005


def journal(case, tag, iterations, urf=None, interp=None, resume=False, initial_stage=1):
    """Build a restartable journal with in-process staged relaxation.

    ``urf`` is retained only for compatibility with older callers; a value
    other than None selects the original single-stage baseline branch.
    """
    mu = PropsSI('V', 'P', 480000, 'Q', 0, 'R134a')
    print(CoolProp.__version__, mu, flush=True)
    final_hotr = float(os.environ.get('PLATE_FINAL_HOTR', '5e-4' if case in ('G1', 'G2') else '3e-4'))
    final_momentum = float(os.environ.get('PLATE_FINAL_MOMENTUM', '0.003' if case in ('G1', 'G2') else '0.002'))
    if resume:
        # Continue a checkpoint/final save made by this same driver.  Models,
        # boundary conditions, reports and the hybrid-initialized field are in
        # the saved case/data pair, so only iteration controls are re-applied.
        template = ('/file/set-tui-version "24.1"\n/file/confirm-overwrite? no\n'
                    '/file/read-case-data restart.cas.h5')
    else:
        template = (scripts / 'tuned.jou').read_text().split('/solve/set/under-relaxation pressure')[0]
        template = (template.replace('0.00022214083257399646', str(mu))
                    .replace('G3_run', tag).replace('G3.msh', case + '.msh'))
    if urf is not None:
        # Original baseline path, kept for controlled comparison only.
        commands = [template, '/solve/set/under-relaxation pressure 0.25',
                    '/solve/set/under-relaxation mom ' + str(urf)]
        for step in range(100, iterations + 1, 100):
            commands.append('(if (not (file-exists? "accepted.flag")) (ti-menu-load-string "/solve/iterate 100"))')
            if step % 1000 == 0 and step < iterations:
                commands.append('(if (not (file-exists? "accepted.flag")) (ti-menu-load-string "/file/write-case-data progress.cas.h5"))')
        commands += ['/file/write-case-data ' + tag + '.cas.h5', '/exit yes']
        return '\n'.join(commands) + '\n'

    commands = [template]
    if interp and not resume:
        # Optional cell-centred warm start (PLATE_INTERP): replaces the
        # hybrid-initialized fields before iteration starts.
        commands.append('/file/interpolate/read-data ' + interp)
    commands.append('/solve/set/high-order-term-relaxation/enable yes')
    if initial_stage >= 2:
        commands += ['/solve/set/high-order-term-relaxation/options/relaxation-factor ' + str(final_hotr),
                     '/solve/set/under-relaxation pressure ' + str(STAGE2_PRESSURE),
                     '/solve/set/under-relaxation mom ' + str(final_momentum)]
    else:
        commands += ['/solve/set/high-order-term-relaxation/options/relaxation-factor ' + str(STAGE1_HOTR),
                     '/solve/set/under-relaxation pressure ' + str(STAGE1_PRESSURE),
                     '/solve/set/under-relaxation mom ' + str(STAGE1_MOMENTUM)]
    for step in range(CHUNK, iterations + 1, CHUNK):
        # Python touches tighten.flag after the first stage is mature.  The
        # settings are idempotent, so re-applying them at each boundary is safe.
        commands.append('(if (file-exists? "tighten.flag") (ti-menu-load-string "/solve/set/high-order-term-relaxation/options/relaxation-factor ' + str(final_hotr) + '"))')
        commands.append('(if (file-exists? "tighten.flag") (ti-menu-load-string "/solve/set/under-relaxation pressure ' + str(STAGE2_PRESSURE) + '"))')
        commands.append('(if (file-exists? "tighten.flag") (ti-menu-load-string "/solve/set/under-relaxation mom ' + str(final_momentum) + '"))')
        commands.append('(if (not (file-exists? "accepted.flag")) (ti-menu-load-string "/solve/iterate 100"))')
        if step % 1000 == 0 and step < iterations:
            commands.append('(if (not (file-exists? "accepted.flag")) (ti-menu-load-string "/file/write-case-data progress.cas.h5"))')
    commands += ['/file/write-case-data ' + tag + '.cas.h5', '/exit yes']
    return '\n'.join(commands) + '\n'


def _stage1_mature(data, result):
    """Whether the smooth stage has reached the point where tightening helps."""
    if len(data) < 200:
        return False
    stability_ok = (result['imbalance'] <= 0.001 and result['range_ratio'] <= STAGE1_RANGE_LIMIT
                    and result['mean_dp_Pa'] > 0)
    last = data[-200:]
    momentum_ok = float(max(last[-1, 7:])) <= MOMENTUM_OK
    residuals_small = result['max_residual'] <= MAX_RESIDUAL_OK
    # Fallback at 8000 iterations: start tightening even if a particular grid
    # takes longer for its momentum residuals to fall below 1e-5.
    return (stability_ok and momentum_ok and residuals_small) or len(data) >= STAGE1_MATURITY_LIMIT


def export_interpolation(source_case, filename, threads='1'):
    """Export a converged grid's cell-centred fields for a finer-grid warm start."""
    src = base / source_case
    status = json.loads((src / (source_case + '_status.json')).read_text())
    assert status.get('converged') and status.get('max_residual', 1.0) <= 1.0e-5
    folder = work / 'interp' / source_case
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    shutil.copyfile(src / (source_case + '.cas.h5'), folder / 'src.cas.h5')
    shutil.copyfile(src / (source_case + '.dat.h5'), folder / 'src.dat.h5')
    # filename and the binary prompt are read as successive console responses.
    (folder / 'export.jou').write_text(
        '/file/set-tui-version "24.1"\n/file/confirm-overwrite? no\n'
        '/file/read-case-data src.cas.h5\n'
        '/file/interpolate/write-data ' + filename + '\nyes\n/exit yes\n')
    with (folder / 'export.log').open('w') as f:
        proc = subprocess.Popen([root / 'fluent/ntbin/win64/fluent.exe', '3ddp', '-g',
                                 '-t' + str(threads), '-i', 'export.jou'],
                                cwd=folder, stdout=f, stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        proc.wait()
    result = folder / filename
    if proc.returncode != 0 or not result.is_file() or result.stat().st_size == 0:
        raise RuntimeError('Interpolation export failed: ' + str(folder / 'export.log'))
    return result


def solve(case, tag, urf=None, iterations=MAX_ITERATIONS):
    dest = base / case
    q = json.loads((dest / 'quality.json').read_text())
    assert q['case'] == case and q['passed']
    folder = work / 'runs' / tag
    folder.mkdir(parents=True)
    resume_dir = os.environ.get('PLATE_RESUME_DIR')
    initial_stage = int(os.environ.get('PLATE_INITIAL_STAGE', '1'))
    if resume_dir:
        old = Path(resume_dir)
        shutil.copyfile(old / (tag + '.cas.h5'), folder / 'restart.cas.h5')
        shutil.copyfile(old / (tag + '.dat.h5'), folder / 'restart.dat.h5')
    else:
        shutil.copyfile(dest / (case + '.msh.h5'), folder / (case + '.msh.h5'))
    interp = os.environ.get('PLATE_INTERP')
    if interp and not resume_dir:
        shutil.copyfile(interp, folder / 'initial.ip')
        interp = 'initial.ip'
    (folder / (tag + '.jou')).write_text(journal(case, tag, iterations, urf, interp,
                                                   resume=bool(resume_dir), initial_stage=initial_stage))
    # FLUENT_THREADS lets the scheduler share the 16 logical CPUs when several
    # independent grids run concurrently; otherwise retain the per-case baseline.
    threads = os.environ.get('FLUENT_THREADS') or ('8' if case in ('G4', 'G5') else '4')
    args = [root / 'fluent/ntbin/win64/fluent.exe', '3ddp', '-t' + threads, '-g', '-i', tag + '.jou']
    with (folder / (tag + '.log')).open('w') as f:
        proc = subprocess.Popen(args, cwd=folder, stdout=f, stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        print(case, tag, proc.pid, 'junction', folder, flush=True)
        last = 0
        tightened = initial_stage >= 2
        while proc.poll() is None:
            time.sleep(5)
            data = history(folder, tag)
            if len(data) < 200:
                continue
            result = metrics(data)
            if len(data) - last >= 200:
                state = 'ACCEPT' if result['converged'] else ('TIGHT' if tightened else 'STAGE1')
                print(case, state, 'iter', int(data[-1, 0]), 'dp', round(result['mean_dp_Pa'], 3),
                      'maxres', '%.3e' % result['max_residual'],
                      'swing', '%.4f%%' % (100 * result['range_ratio']),
                      'imbalance', '%.3e' % result['imbalance'], flush=True)
                last = len(data)
            if result['converged']:
                (folder / 'accepted.flag').touch()
            elif urf is None and not tightened and _stage1_mature(data, result):
                (folder / 'tighten.flag').touch()
                tightened = True
                print(case, 'tighten at iter', int(data[-1, 0]), flush=True)
    result = export(folder, tag)
    print(case, 'exit', proc.returncode, 'final', result, flush=True)
    for suffix in ['jou', 'log', 'out', 'csv', 'cas.h5', 'dat.h5']:
        src = folder / (tag + '.' + suffix)
        if src.is_file():
            shutil.copyfile(src, dest / src.name)
    if not (folder / (tag + '.dat.h5')).is_file() or len(history(folder, tag)) < 200:
        raise RuntimeError('Incomplete Fluent run ' + tag)
    from verify import verify
    verify(dest, tag)
    (dest / (tag + '_status.json')).write_text(json.dumps(result, indent=2))
    if not result.get('converged'):
        raise RuntimeError('Joint convergence criteria not reached: ' + tag)
    return result


if __name__ == '__main__':
    for c in sys.argv[1:]:
        solve(c, c)
        from report import report
        report(base)
