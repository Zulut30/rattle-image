"""Bundle an existing Linux binary and the pinned dependency notices for local review."""
import hashlib
import re
from pathlib import Path
import subprocess
import sys
import tarfile

root = Path(__file__).resolve().parents[1]
upstream = root.parent/'rattle'
assert subprocess.check_output(['git','-C',upstream,'rev-parse','HEAD'],text=True).strip() == '3237c1496bb7566637d2bacf51c67d8c984d4e56'
exe = (root/sys.argv[1]).resolve()
kind = 'dev' if sys.argv[1] == 'dist/rimg' else 'candidate'
assert sys.argv[1] in ('dist/rimg','bazel-bin/cli/rimg')
head = exe.read_bytes()[:20]
assert head[:6] == b'\x7fELF\x02\x01' and head[18:20] == b'\x3e\x00'
version = re.search(r'version = "([a-zA-Z0-9.-]+)"', (root/'MODULE.bazel').read_text())[1]
base = f'rimg-{version.removesuffix("-dev")}-{kind}-linux-x86_64'
dest = root/'dist'
dest.mkdir(exist_ok=True)
archive = dest/(base+'.tar.gz')
with tarfile.open(archive, 'w:gz', dereference=True) as tar:
    tar.add(exe, base+'/bin/rimg')
    for f in ('README.md','LICENSE','NOTICE.md','SECURITY.md','docs/CLI.md','docs/VERIFICATION.md'):
        tar.add(root/f,base+'/'+f)
    files = subprocess.check_output(['git','-C',upstream,'ls-files','-z','LICENSE','NOTICE','rattle']).decode().split('\0')
    for path in files:
        if path and Path(path).name.upper().startswith(('LICENSE','LICENCE','COPYING','NOTICE','COPYRIGHT','AUTHORS')):
            if (upstream/path).is_file() and not path.endswith(('.rt','.antt','.rs')):
                tar.add(upstream/path,base+'/notices/'+path)
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix('.gz.sha256').write_text(f'{digest}  {archive.name}\n')
print(archive)
