"""Reproduce the public PNGs via the same Rattle helper used by Codex."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

from PIL import Image
import check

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
