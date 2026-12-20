"""Reproduce the public PNGs via the same Rattle helper used by Codex."""
import argparse
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

from PIL import Image
import check

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--neural',action='store_true',help='Also run inference with both prepared models')
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
art = root/'assets/gallery/art'
source = art/'panda.png'
plan = art/'plan.json'
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    subprocess.run([sys.executable,root/'scripts/art.py',source,folder,'--plan',plan],
                   cwd=root,env=dict(os.environ,RIMG=shlex.join(check.command)),check=True)
    check.run(source,folder/'before.png','--crop','150,100,150,75','--nearest','512x256')
    check.run(folder/'panda-2k.png',folder/'after.png','--crop','512,341,512,256')
    for name in [*json.loads(plan.read_text()),'before.png','after.png']:
        with Image.open(art/name) as original, Image.open(folder/name) as rendered:
            check.exact(original,rendered)
            if rendered.mode == 'RGBA':
                assert rendered.getextrema()[3] == (0,255),name
    check.run(folder/'panda-3x.png',folder/'back.png','--nearest','600x400')
    assert check.run('verify',source,folder/'back.png').strip() == b'Pixel Difference: 0'
print('Nine art outputs, both README details and 3x source samples match.')

# Always check the published comparison geometry without downloading weights.
sr = art/'sr'
regions = json.loads((sr/'regions.json').read_text())
for model in ('2k','general','weak'):
    full = art/'panda-2k.png' if model=='2k' else sr/f'panda-{model}.png'
    for name,box in regions.items():
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'crop.png'
            subprocess.run([sys.executable,root/'scripts/art.py',full,out,
                            '--crop',','.join(map(str,box))],
                           cwd=root,env=dict(os.environ,RIMG=shlex.join(check.command)),check=True)
            with Image.open(sr/f'{model}-{name}.png') as expected, Image.open(out) as crop:
                check.exact(expected,crop)
    if args.neural and model!='2k':
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/full.name
            subprocess.run([sys.executable,root/'scripts/art.py',source,out,
                            '--sr4x',root/'.cache'/f'sr-{model}.bin','--long-edge','2048'],
                           cwd=root,env=dict(os.environ,RIMG=shlex.join(check.command)),check=True)
            with Image.open(full) as expected, Image.open(out) as rendered:
                check.exact(expected,rendered)
            print(f'Reproduced Real-ESRGAN {model} at 2048 × 1365.',flush=True)
print('All six matched comparison crops passed.')
