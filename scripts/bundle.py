"""Assemble local source and Pages archives without publishing or staging files."""
from pathlib import Path
import hashlib
import subprocess
import zipfile

root = Path(__file__).resolve().parents[1]
dist = root/'dist'
dist.mkdir(exist_ok=True)
files = subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=root)
allowed = set('assets benchmarks cli codecs demo docs examples kernels marketing model checks scripts smoke src tests .github'.split())
paths = []
for raw in files.split(b'\0'):
    if not raw:
        continue
    f = Path(raw.decode())
    if (len(f.parts)==1 and (f.name in {'.bazelrc','.bazelversion','.gitignore','MODULE.bazel.lock','LICENSE'} or f.suffix in {'.md','.bazel'})) or f.parts[0] in allowed:
        paths.append(f)
assert Path('README.md') in paths and Path('src/lib.rt') in paths
assert not any(f.is_absolute() or '..' in f.parts or '.env' in f.parts or 'node_modules' in f.parts or 'dist' in f.parts for f in paths)

def bundle(dest,base,paths,prefix=''):
    with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(paths):
            assert not (base/path).is_symlink()
            z.write(base/path,prefix+path.as_posix())
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        print(dest.name, len(z.namelist()),'files')

bundle(dist/'rattle-image-0.1.0-source.zip',root,paths,'rattle-image/')
site = root/'demo/dist'
assert (site/'index.html').exists() and (site/'docs/CLI.html').exists()
bundle(dist/'rattle-image-0.1.0-pages.zip',site,[p.relative_to(site) for p in site.rglob('*') if p.is_file()])
with (dist/'SHA256SUMS').open('w') as f:
    for binary in sorted(dist.iterdir()):
        if binary.name.endswith(('.zip','.tar.gz')) or binary.name == 'rimg':
            print(hashlib.sha256(binary.read_bytes()).hexdigest(),binary.name,sep='  ',file=f)
