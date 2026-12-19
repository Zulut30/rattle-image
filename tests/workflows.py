"""Independent pixel references and filesystem checks for rimg workflows."""
from collections import deque
from fractions import Fraction
from pathlib import Path
import random
import tempfile

from PIL import Image, ImageOps
import check
from check import exact, run


def kernel(distance):
    """Cardinal cubic convolution, a = -1/2, as an exact rational spline."""
    r = abs(distance)
    if r <= 1:
        return (3*r**3 - 5*r**2 + 2)/2
    if r < 2:
        return (-r**3 + 5*r**2 - 8*r + 4)/2
    return 0


def taps(size, factor):
    for i in range(size*factor):
        c = Fraction(2*i+1, 2*factor) - Fraction(1, 2)
        yield [(min(size-1, max(0, p)), kernel(c-p)) for p in range(c//1-1, c//1+3)]


def byte(value):
    return min(255, max(0, (value + Fraction(1, 2)) // 1))


def cubic(original, factor):
    # Direct 2D convolution independent of the streaming integer implementation.
    src = original.convert('RGBA')
    dst = Image.new('RGBA', (src.width*factor, src.height*factor))
    for y, rows in enumerate(taps(src.height, factor)):
        for x, cols in enumerate(taps(src.width, factor)):
            samples = [(src.getpixel((u,v)), wx*wy) for v,wy in rows for u,wx in cols]
            a = sum(p[3]*w for p,w in samples)
            if byte(a):
                rgb = [byte(sum(p[c]*p[3]*w for p,w in samples)/a) for c in range(3)]
                dst.putpixel((x,y), (*rgb,byte(a)))
    return dst.convert(original.mode)


def scaling(root):
    rng = random.Random(4813)
    a, b = root/'input.png', root/'out.png'
    for mode, size in [('L',(1,1)), ('RGB',(7,1)), ('RGBA',(1,6)), ('L',(4,5)),
                       ('RGB',(5,7)), ('RGBA',(5,6))]:
        w,h = size
        image = Image.frombytes(mode, size, rng.randbytes(w*h*len(mode)))
        if mode == 'RGBA':
            image.putpixel((0,0), (255,0,0,0))
            image.putpixel((0,1), (0,0,220,255))
        image.save(a)
        for factor in (2,3,4):
            run(a,b,'--upscale',factor)
            exact(Image.open(b),cubic(image,factor))
            run(a,b,'--upscale-pixel',f'{factor}x')
            exact(Image.open(b),image.resize((w*factor,h*factor),Image.Resampling.NEAREST))

    Image.new('L',(4097,1)).save(a)
    run(a,b,'--upscale',4,status=2)
    Image.new('L',(1025,1024)).save(a)
    run(a,b,'--upscale-pixel',4,status=2)


def cleanup(root):
    a,b = root/'input.png',root/'out.png'
    im = Image.new('RGB',(11,9),'white')
    im.paste((30,70,90),(2,1,8,6))
    im.paste('white',(3,2,7,5))
    im.putpixel((0,4),(243,255,255))
    im.save(a)
    for args,box in [
        (['--shave',2],(2,2,9,7)), (['--shave','2,1,3,3'],(2,1,8,6)),
        (['--trim',11],(0,1,8,6)), (['--trim',12],(2,1,8,6))
    ]:
        run(a,b,*args)
        exact(Image.open(b), im.crop(box))
    # White details inside the blue ring must survive removing the white backdrop.
    run(a,b,'--cutout',12,'--trim',0)
    obj = im.crop((2,1,8,6)).convert('RGBA')
    exact(Image.open(b),obj)
    run(a,b,'--cutout',12,'--trim',0,'--pad',1,'--upscale','2x','--detail',0)
    exact(Image.open(b),cubic(ImageOps.expand(obj,1),2))
    run(a,root/'bad.ppm','--cutout',0,status=2)

    # One corner is foreground. The other three must win the vote.
    im.putpixel((0,0),(20,20,20))
    im.save(a)
    run(a,b,'--trim',12)
    exact(Image.open(b),im.crop((0,0,8,6)))
    im = Image.new('RGBA',(5,4),(99,123,17,0))
    im.putpixel((4,0),(1,2,3,0))
    im.putpixel((3,2),(20,40,60,1))
    im.save(a)
    run(a,b,'--trim',0)
    exact(Image.open(b),im.crop((3,2,4,3)))
    for w,h in [(1,1),(1,8),(9,1),(4,3)]:
        blank = Image.new('L',(w,h),200)
        blank.save(a)
        run(a,b,'--trim',0)
        exact(Image.open(b),blank)
        run(a,b,'--cutout',0)
        exact(Image.open(b),Image.new('RGBA',(w,h)))

    # Random white paths with guaranteed background corners and enclosed pockets.
    rng = random.Random(637)
    for w,h in [(3,3),(14,23),(32,19)]:
        im = Image.frombytes('L',(w,h),bytes(rng.choice([0,255,255]) for _ in range(w*h)))
        for x,y in [(0,0),(0,h-1),(w-1,0),(w-1,h-1)]:
            im.putpixel((x,y),255)
        im.save(a)
        expected = im.convert('RGBA')
        pending = deque((x,y) for y in range(h) for x in range(w) if x in (0,w-1) or y in (0,h-1))
        while pending:
            x,y = pending.popleft()
            if 0 <= x < w and 0 <= y < h and expected.getpixel((x,y)) == (255,255,255,255):
                expected.putpixel((x,y),(0,0,0,0))
                pending.extend([(x-1,y),(x+1,y),(x,y-1),(x,y+1)])
        run(a,b,'--cutout',0)
        exact(Image.open(b),expected)

    im = Image.frombytes('L',(3,1),bytes([10,100,130]))
    im.save(a)
    run(a,b,'--detail',100)
    assert list(Image.open(b).tobytes()) == [0,120,145]
    im = Image.frombytes('RGBA',(2,1),bytes([255,1,2,0,0,0,150,160]))
    im.save(a)
    run(a,b,'--detail',200)
    exact(Image.open(b),im)
    saved = b.read_bytes()
    for op,arg in [('--shave','2,0,0,0'),('--shave','0,1,0,0'),('--shave','1,2'),
                   ('--shave',2**64-1),('--detail',201),('--trim',256),('--cutout',256),
                   ('--upscale',1),('--upscale','2xx'),('--upscale',5),('--upscale-pixel',0)]:
        run(a,b,op,arg,status=2)
        assert b.read_bytes() == saved


def folders(root):
    src = root/'photos'
    dst = root/'products'/'large'
    src.mkdir()
    run('batch',src,dst,status=2)
    run('batch',src,dst,'--format','jpg',status=2)
    assert not dst.exists()
    obj = Image.new('RGB',(3,2),(10,20,30))
    im = ImageOps.expand(obj,2,'white')
    im.save(src/'a.1.png')
    im.save(src/'Фото 2.ppm')
    (src/'file.txt').write_text('skipped')
    (src/'sub').mkdir()
    (src/'sub/inner.png').write_bytes(b'broken')
    (src/'link.png').symlink_to(src/'a.1.png')
    same = root/'alias'
    same.symlink_to(src)
    run('batch',src,same,'--format','qoi',status=2)
    assert not list(src.glob('*.qoi'))
    opts = ['--format','png','--cutout',0,'--trim',0,'--upscale',3]
    assert run('batch',src,dst,*opts).strip() == b'processed=2 skipped=3 failed=0'
    assert sorted(p.name for p in dst.iterdir()) == ['a.1.png','Фото 2.png']
    for p in dst.iterdir():
        exact(Image.open(p),obj.convert('RGBA').resize((9,6)))
    (dst/'a.1.png').write_bytes(b'keep')
    assert b'failed=2' in run('batch',src,dst,*opts,status=2)
    assert (dst/'a.1.png').read_bytes() == b'keep'
    exact(Image.open(src/'a.1.png'),im)

    (src/'bad.png').write_bytes(b'bad data')
    (src/'a.1.ppm').write_bytes((src/'Фото 2.ppm').read_bytes())
    mixed = root/'mixed'
    summary = run('batch',src,mixed,*opts,status=2)
    assert summary.strip() == b'processed=1 skipped=3 failed=3'
    assert [p.name for p in mixed.iterdir()] == ['Фото 2.png']
    unchanged = root/'same formats'
    unchanged.mkdir()
    (unchanged/'a.1.png').symlink_to(root/'never-create')
    summary = run('batch',src,unchanged,'--shave',2,status=2)
    assert summary.strip() == b'processed=2 skipped=3 failed=2'
    assert not (root/'never-create').exists()
    exact(Image.open(unchanged/'a.1.ppm'),obj)
    exact(Image.open(unchanged/'Фото 2.ppm'),obj)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        for suite in (scaling,cleanup,folders):
            suite(Path(tmp))
            print(f'{suite.__name__} passed',flush=True)
    print(f'{check.calls} workflow CLI calls passed')
