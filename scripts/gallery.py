"""Render every transformation with rimg and retain the actual comparison output."""
from pathlib import Path
import json
import os
import shlex
import subprocess

root = Path(__file__).resolve().parents[1]
os.chdir(root)
exe = shlex.split(os.environ.get('RIMG','bazel-bin/cli/rimg'))
dest = Path('assets/gallery')
ops = {
    'pixelate':'--pixelate 8', 'sobel':'--sobel', 'dither':'--effect dither',
    'ascii':'--effect ascii', 'gameboy':'--effect gameboy', 'duotone':'--effect duotone',
    'shift':'--shift 9', 'blur':'--blur 5', 'sharpen':'--sharpen',
    'invert':'--invert','sepia':'--sepia','grayscale':'--grayscale',
    'brightness':'--brightness 35','contrast':'--contrast 140','threshold':'--threshold 110',
    'saturation':'--saturation 160','opacity':'--opacity 50','posterize':'--posterize 4',
    'flip-h':'--flip h','flip-v':'--flip v','rotate90':'--rotate 90','rotate180':'--rotate 180',
    'rotate270':'--rotate 270','pad':'--pad 32','crop':'--crop 200,32,320,180',
    'nearest':'--nearest 240x135','bilinear':'--resize 240x135','fit':'--fit 720x720',
    'thumbnail':'--thumbnail 160x160','scramble':'--scramble'
}
def run(*words):
    return subprocess.check_output([*exe,*words],text=True).strip()

records = {}
for name in ['summit','harbor']:
    original = dest/f'{name}.png'
    for key, args in ops.items():
        run(original,dest/f'{name}-{key}.png',*args.split())
    restored = dest/f'{name}-restored.png'
    run(dest/f'{name}-scramble.png',restored,'--restore')
    records[name] = run('verify',original,restored)
    print(name,records[name],flush=True)

# The video uses six successive permutations at full HD, then six inverse steps.
frames = Path('.cache/frames')
frames.mkdir(parents=True,exist_ok=True)
run(dest/'summit.png',frames/'0.png','--nearest','1920x1080')
for i in range(1,13):
    run(frames/f'{i-1}.png',frames/f'{i}.png','--scramble' if i<=6 else '--restore')
records['fullHD'] = run('verify',frames/'0.png',frames/'12.png')
print(records,flush=True)
(dest/'index.json').write_text(json.dumps(dict(operations=ops,comparisons=records),indent=2)+'\n')
