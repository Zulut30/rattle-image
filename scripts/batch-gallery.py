"""Draw a synthetic camera fixture and run each documented folder job with rimg."""
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
os.chdir(root)
exe = shlex.split(os.environ.get("RIMG", "bazel-bin/cli/rimg"))
folder = Path('assets/gallery/batch')
source = folder/'input'
source.mkdir(exist_ok=True, parents=True)

# Original small sprite with an enclosed highlight in the exact backdrop color.
paper, ink, steel, cream = '#fff5df', '#191b30', '#39435f', '#ffe5ba'
im = Image.new('RGB',(160,100),paper)
d = ImageDraw.Draw(im)
def box(x,y,w,h,c):
    d.rectangle((x,y,x+w-1,y+h-1),c)

def panel(x,y,w,h,r,c):
    box(x+r,y,w-2*r,h,c)
    box(x,y+r,w,h-2*r,c)
    if r >= 3:
        box(x+1,y+1,w-2,h-2,c)

def ring(radius,c):
    d.ellipse((87-radius,53-radius,87+radius,53+radius),c)

# Shutter, recessed viewfinder and winding wheel.
panel(39,22,19,8,2,ink)
box(42,24,13,4,'#fb623d')
box(42,24,8,1,cream)
d.polygon([(65,29),(70,18),(72,16),(100,16),(103,18),(109,29)],fill=ink)
d.polygon([(69,28),(73,19),(99,19),(105,28)],fill='#ffb864')
box(77,20,19,7,ink)
box(79,22,15,3,steel)
box(80,22,5,2,'#9be5d6')
panel(112,23,12,7,1,ink)
for x in range(114,123,2):
    box(x,25,1,3,'#79868b')
# Enamel housing, trim strips, handgrip and lettering.
panel(28,27,104,56,5,ink)
panel(31,30,98,50,4,'#d9413b')
panel(31,30,98,43,3,'#ff7341')
box(33,30,93,2,'#ffce78')
box(33,78,93,2,'#9e3042')
box(31,42,98,3,ink)
box(31,45,98,28,steel)
box(31,70,98,4,ink)
for y in range(47,70,3):
    for x in range(33+y%2,128,3):
        box(x,y,1,1,'#56617c')
panel(35,40,18,35,2,ink)
box(38,43,10,29,steel)
for y in range(45,72,4):
    box(38,y,10,2,ink)
box(38,43,2,28,'#73778a')
box(36,35,15,3,ink)
box(53,35,4,3,cream)
panel(111,33,13,7,1,ink)
box(113,35,9,3,paper)
box(119,35,3,3,'#ffc469')
box(117,49,6,6,ink)
box(118,50,4,4,'#ff7552')
# Glass reflections.
for radius,color in [(27,ink),(24,cream),(22,'#b2a7a5'),(21,ink),(18,steel),
                     (16,ink),(13,'#326180'),(11,'#48aeae'),(9,'#18405d'),(7,ink)]:
    ring(radius,color)
panel(78,43,8,7,2,paper)
box(86,48,3,3,'#8ef0d4')
box(92,57,5,3,'#56cabc')
box(90,60,3,2,'#8ef0d4')
box(65,47,1,8,paper)
im.save(source/'camera.png')

recipes = {
    'catalog': '--cutout 12 --trim 0 --pad 6 --upscale 3 --detail 40',
    'sprite': '--cutout 0 --trim 0 --pad 6 --upscale-pixel 4',
    'edges': '--shave 16,8,16,8 --sobel --threshold 120',
}
data = {}
with tempfile.TemporaryDirectory() as tmp:
    for key,flags in recipes.items():
        dest = Path(tmp)/key
        subprocess.run([*exe,'batch',source,dest,'--format','png',*flags.split()],check=True)
        shutil.copyfile(dest/'camera.png',folder/(key+'.png'))
        with Image.open(dest/'camera.png') as result:
            data[key] = dict(flags=flags,width=result.width,height=result.height)
(folder/'recipes.json').write_text(json.dumps(data,indent=2)+'\n')
