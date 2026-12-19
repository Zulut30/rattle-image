"""Build a source-only GitHub preview from HEAD and an isolated Pages build."""
import hashlib
import os
import re
from pathlib import Path
import subprocess
import tempfile
import zipfile

root = Path(__file__).resolve().parents[1]
version = re.search(r'version = "([a-zA-Z0-9.-]+)"', (root/'MODULE.bazel').read_text())[1]
dist = root/'dist'/version
dist.mkdir(parents=True,exist_ok=True)
source = dist/f'rattle-image-{version}-source.zip'
pages = dist/f'rattle-image-{version}-pages.zip'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=root)


def inspect(archive):
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError('Damaged archive')
        for name in z.namelist():
            path = Path(name)
            if (path.is_absolute() or set(path.parts) & {'..','.git','__pycache__','.cache',
                    'node_modules','.env','campaign','dist'} or path.suffix in {'.key','.pem','.pyc'}
                    or path.name in {'rimg','rattle'} and not name.endswith('/')):
                raise ValueError(f'Unexpected file in public archive: {name}')
        print(archive.name, len(z.namelist()), 'entries')


if git('status','--porcelain','--untracked-files=no').strip():
    raise SystemExit('Commit the reviewed changes first. The source archive is built from HEAD.')
revision = git('rev-parse','HEAD').decode().strip()
git('archive', '--format=zip', '--prefix=rattle-image/', '-o', str(source), revision)
inspect(source)
with tempfile.TemporaryDirectory() as temp:
    with zipfile.ZipFile(source) as z:
        z.extractall(temp)
    project = Path(temp)/'rattle-image'
    demo = project/'demo'
    env = dict(os.environ, GITHUB_REPOSITORY='Zulut30/rattle-image')
    for cmd in (['npm','ci','--ignore-scripts','--no-fund','--no-audit'], ['npm','run','build']):
        subprocess.run(cmd, cwd=demo, env=env, check=True)
    subprocess.run(['python3','scripts/check-site.py'], cwd=project, check=True)
    subprocess.run(['python3','scripts/check-docs.py'], cwd=project, check=True)
    site = demo/'dist'
    with zipfile.ZipFile(pages, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(site.rglob('*')):
            if path.is_symlink():
                raise ValueError(f'Unexpected symlink: {path}')
            if path.is_file():
                z.write(path, path.relative_to(site).as_posix())
    inspect(pages)
with (dist/'SHA256SUMS').open('w') as f:
    for archive in (source, pages):
        print(hashlib.sha256(archive.read_bytes()).hexdigest(), archive.name, sep='  ', file=f)
print('Source revision', revision)
