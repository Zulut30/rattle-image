"""Fresh standalone Rattle theorem and MIR typing checks, conditional on core contracts.

Bazel supplies the compiler logic, interfaces and core contracts. Neither a trial nor
a binary verdict is used here. Pass --negative to also check rejection of a mutation.
"""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
os.chdir(root)
p = argparse.ArgumentParser()
p.add_argument('--negative', action='store_true')
args = p.parse_args()
if os.environ.get('RATTLE_BAZEL_BIN'):
    output = Path(os.environ['RATTLE_BAZEL_BIN']).resolve()
else:
    subprocess.run(['bazel','build','//kernels:kernels.dev'],check=True)
    output = Path(subprocess.check_output(['bazel','info','bazel-bin'],text=True).strip())
base = output/'external/rattle+'
execroot = output.parents[2]
core = base/'library/core/core'
compiler = Path(os.environ.get('RATTLE_ROOT','../rattle/rattle')).resolve()/'build/rattle'
common = ['--crate-name','kernels','--threads','2','--logic-hashes',base/'bazel/logic.hashes']
for line in Path('scripts/logic-paths.txt').read_text().splitlines():
    common.extend(['--logic',line])
common.extend(['--checked-logic',base/'bazel/checked_logic','--contracts',core.with_suffix('.contracts')])
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    target = folder/'kernels.theorem'
    src = root/'kernels/src/lib.rt'
    def prove(source, dest):
        return subprocess.run([compiler,'theorem',*common,'--output',dest,
            '--interface',core.with_suffix('.rti'),'--codegen-interface',core.with_suffix('.rtc'),
            '--antt',f"Lib.antt={root}/kernels/proofs/Lib.antt",'--untracked',source],
            cwd=execroot,capture_output=True,text=True)
    check = prove(src,target)
    if check.returncode:
        raise SystemExit(check.stdout+check.stderr)
    assert target.stat().st_size
    subprocess.run([compiler,'typing',*common,'--output',folder/'kernels.typing',target],
                   check=True,cwd=execroot)
    assert (folder/'kernels.typing').stat().st_size
    print('Kernels: theorem and typing checked.',flush=True)
    if args.negative:
        changed = folder/'lib.rt'
        changed.write_text(src.read_text().replace('    255 - c\n','    c\n'))
        failure = prove(changed,folder/'bad.theorem')
        report = failure.stdout+failure.stderr
        if failure.returncode != 1 or 'invert' not in report or 'goal' not in report:
            raise SystemExit('Unexpected mutation result: '+report)
        print('Rejected a false inversion implementation.')
