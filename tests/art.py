"""Independent references for resampling, shaped alpha and the skill launcher."""
import json
import math
import os
from pathlib import Path
import random
import shlex
import subprocess
import sys
import tempfile

from PIL import Image
import check
from check import exact, run


def sinc(x):
    return 1 if x == 0 else math.sin(math.pi*x)/(math.pi*x)


def weights(src,dst,i):
    scale = max(1,src/dst)
    center = (i+0.5)*src/dst-0.5
    result = []
    for x in range(src):
        r = (x-center)/scale
        if abs(r) < 3:
            result.append((x,sinc(r)*sinc(r/3)))
    total = sum(t for _,t in result)
    return [(x,t/total) for x,t in result]


def sampling(root):
    a,b = root/'input.png',root/'out.png'
    rng = random.Random(210)
    for src,dst in [((3,4),(13,7)), ((11,8),(4,3)), ((1,9),(7,2)), ((9,1),(2,7))]:
        w,h = src
        ow,oh = dst
        im = Image.frombytes('RGB',src,rng.randbytes(3*w*h))
        im.save(a)
        run(a,b,'--lanczos',f'{ow}x{oh}')
        with Image.open(b) as result:
            assert result.size == dst
            for y in range(oh):
                for x in range(ow):
                    samples = [(im.getpixel((u,v)),wx*wy)
                               for u,wx in weights(w,ow,x) for v,wy in weights(h,oh,y)]
                    ref = [max(0,min(255,round(sum(p[c]*t for p,t in samples)))) for c in range(3)]
                    assert all(abs(i-j) <= 1 for i,j in zip(result.getpixel((x,y)),ref))
        run(a,b,'--long-edge',3*max(src))
        with Image.open(b) as large:
            assert large.size == (3*w,3*h)
            exact(large.resize(src,Image.Resampling.NEAREST),im)
    solid = Image.new('RGBA',(3,7),(23,74,200,141))
    solid.save(a)
    run(a,b,'--long-edge',18)
    exact(Image.open(b),Image.new('RGBA',(8,18),solid.getpixel((0,0))))
    image = Image.new('RGBA',(2,1),(255,0,0,0))
    image.putpixel((1,0),(0,0,170,255))
    image.save(a)
    run(a,b,'--lanczos','31x9')
    with Image.open(b) as result:
        for x in range(31):
            r,g,blue,alpha = result.getpixel((x,4))
            assert (r,g,blue) == ((0,0,170) if alpha else (0,0,0))

    for src in [(8,4),(4,8)]:
        im = Image.frombytes('L',src,bytes(range(32)))
        im.save(a)
        for focus,start in [('@0,0',0),('',2),('@100,100',4)]:
            run(a,b,'--cover','4x4'+focus)
            x,y = (start,0) if src[0] > src[1] else (0,start)
            exact(Image.open(b),im.crop((x,y,x+4,y+4)))
    for op,value in [('--long-edge',0),('--long-edge',16385),('--long-edge',12000),
                     ('--lanczos','0x4'),('--cover','4x4@0,101'),('--cover','4x4@2')]:
        run(a,b,op,value,status=2)


def shapes(root):
    a,b,m = root/'input.png',root/'out.png',root/'mask.png'
    w,h = 15,10
    im = Image.new('RGBA',(w,h),(40,80,160,181))
    im.save(a)
    def inside(key,x,y):
        x,y = abs(x-w/2),abs(y-h/2)
        if key == 'circle':
            return x*x+y*y <= (min(w,h)/2)**2
        if key == 'ellipse':
            return (x/(w/2))**2+(y/(h/2))**2 <= 1+1e-12
        if key == 'diamond':
            return 2*x/w+2*y/h <= 1+1e-12
        if key == 'hexagon':
            return 2*x/w+y/h <= 1+1e-12
        return max(0,x-w/2+3)**2+max(0,y-h/2+3)**2 <= 9
    for key in ('circle','ellipse','diamond','hexagon','rounded:3'):
        run(a,b,'--shape',key)
        with Image.open(b) as result:
            assert result.mode == 'RGBA' and result.size == (w,h)
            for y in range(h):
                for x in range(w):
                    hits = sum(inside(key,x+(i+.5)/8,y+(j+.5)/8) for i in range(8) for j in range(8))
                    alpha = (181*hits+32)//64
                    assert result.getpixel((x,y)) == ((40,80,160,alpha) if alpha else (0,0,0,0))
    for mode,val,expected in [('L',128,91),('RGB',(255,0,0),54),('RGBA',(255,255,255,17),12)]:
        Image.new(mode,(w,h),val).save(m)
        run(a,b,'--mask',m)
        exact(Image.open(b),Image.new('RGBA',(w,h),(40,80,160,expected)))
    Image.new('L',(1,1),100).save(m)
    run(a,b,'--mask',m,status=2)
    run(a,b,'--shape','rounded:6',status=2)
    run(a,b,'--shape','unknown',status=2)
    run(a,root/'opaque.ppm','--shape','ellipse',status=2)


def launcher(root):
    host = Path(__file__).resolve().parents[1]/'scripts/art.py'
    def launch(*args,success=True):
        proc = subprocess.run([sys.executable,host,*args],env=dict(os.environ,RIMG=shlex.join(check.command)),
                              capture_output=True,timeout=60)
        assert (proc.returncode == 0) == success,(args,proc.stderr)
    a = root/'original artwork.png'
    im = Image.frombytes('L',(7,5),bytes(range(35)))
    im.save(a)
    folder = root/'tiles'
    launch(a,folder,'--grid','3x2')
    assert len(list(folder.iterdir())) == 6
    for y in range(2):
        for x in range(3):
            tile = folder/f'row-{y+1:03d}-col-{x+1:03d}.png'
            exact(Image.open(tile),im.crop((7*x//3,5*y//2,7*(x+1)//3,5*(y+1)//2)))
    plan = root/'plan.json'
    Image.new('L',(7,5),153).save(root/'custom.png')
    plan.write_text(json.dumps({'badge.png':['--mask','custom.png'],'icon.png':['--cover','3x3','--shape','circle']}))
    launch(a,folder,'--plan',plan)
    assert Image.open(folder/'badge.png').getpixel((2,1)) == (9,9,9,153)
    assert Image.open(folder/'icon.png').size == (3,3)
    launch(a,folder,'--plan',plan,success=False)
    plan.write_text('{"../outside.png": []}')
    launch(a,folder,'--plan',plan,success=False)
    assert not (root/'outside.png').exists()
    launch(a,a,'--long-edge','42',success=False)
    exact(Image.open(a),im)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        for suite in (sampling,shapes,launcher):
            suite(Path(tmp))
            print(f'{suite.__name__} passed',flush=True)
    print(f'{check.calls} direct CLI checks and launcher integration passed')
