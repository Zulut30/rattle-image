"""Black-box, seeded, exact comparisons against Pillow and explicit independent formulas."""
import io
import os
from pathlib import Path
import random
import shlex
import struct
import subprocess
import tempfile
import zlib
from PIL import Image, ImageOps, __version__

command = shlex.split(os.environ.get("RIMG", "bazel-bin/cli/rimg"))
calls = 0


def run(*args, status=0):
    global calls
    proc = subprocess.run([*command, *map(str, args)], capture_output=True, timeout=180)
    calls += 1
    assert proc.returncode == status, (args, proc.returncode, proc.stderr, proc.stdout)
    if status == 2:
        assert b"rimg:" in proc.stderr, args
    return proc.stdout


def exact(a, b):
    assert (a.size, a.mode) == (b.size, b.mode)
    assert a.tobytes() == b.tobytes(), (a.size, a.mode, a.getpixel((0, 0)), b.getpixel((0, 0)))


def pixel_tests(base):
    rng = random.Random(901)
    a, b = base/'a.png', base/'b.png'
    run('--help')
    assert b"0.2.0-dev" in run('--version')
    for dims in [(1, 1), (1, 100), (100, 1), (2, 2), (3, 3), (127, 255),
                 (512, 512), (1920, 1080), (3840, 2160)]:
        w, h = dims
        src, dst = base/'a.rgba', base/'b.rgba'
        src.write_bytes(rng.randbytes(4*w*h))
        raw = ['--raw', f'{w}x{h}x4']
        for ops in (['--scramble', '--restore'], ['--rotate', '90']*4,
                    ['--invert']*2 + ['--flip','h']*2 + ['--flip','v']*2):
            run(src, dst, *raw, *ops)
            assert src.read_bytes() == dst.read_bytes(), (dims, ops)
        assert b'Pixel Difference: 0' in run('verify', src, dst, *raw)
        print(f'{w}x{h} exact', flush=True)
    for mode in ('L', 'RGB', 'RGBA'):
        for _ in range(5):
            w, h = rng.randint(1, 55), rng.randint(1, 35)
            im = Image.frombytes(mode, (w,h), rng.randbytes(w*h*len(mode)))
            im.save(a)
            for op, expected in [
                (['--flip','h'], ImageOps.mirror(im)), (['--flip','v'], ImageOps.flip(im)),
                (['--rotate','90'], im.transpose(Image.Transpose.ROTATE_270)),
                (['--rotate','270'], im.transpose(Image.Transpose.ROTATE_90)),
                (['--rotate','180'], im.transpose(Image.Transpose.ROTATE_180)),
                (['--nearest', f'{w*2}x{h*2}'], im.resize((w*2,h*2), Image.Resampling.NEAREST)),
                (['--crop', f'0,0,{w},{h}'], im), (['--pixelate',1], im),
            ]:
                run(a, b, *op)
                exact(Image.open(b), expected)
            run(a,b,'--invert')
            expected = ImageOps.invert(im.convert('RGB') if mode == 'RGBA' else im)
            if mode == 'RGBA':
                expected.putalpha(im.getchannel('A'))
            exact(Image.open(b), expected)
    for value in (0,255):
        Image.new('RGBA',(3,3),(value,value,value,0)).save(a)
        for op in (['--blur',2],['--pixelate',2],['--resize','7x3']):
            run(a,b,*op)
            assert set(Image.open(b).tobytes()) == {0}
        Image.new('RGB',(3,3),(value,)*3).save(a)
        run(a,b,'--sobel')
        assert set(Image.open(b).tobytes()) == {0}
    im = Image.frombytes('RGBA',(2,1),bytes([255,0,0,0,0,0,255,255]))
    im.save(a)
    run(a,b,'--resize','3x1')
    assert Image.open(b).getpixel((1,0)) == (0,0,255,128)
    run(a,b,'--blur',1)
    assert Image.open(b).getpixel((0,0)) == (0,0,255,128)
    run(a,b,'--opacity',50)
    assert Image.open(b).getpixel((1,0)) == (0,0,255,128)
    assert b'Pixel Difference: 1' in run('verify',a,b,status=1)
    for mode in ('RGB', 'RGBA'):
        a1 = Image.frombytes(mode,(127,2),rng.randbytes(254*len(mode)))
        a1.save(a)
        q = base/'b.qoi'
        run(a,q)
        exact(Image.open(q),a1)
        run(q,b)
        exact(Image.open(b),a1)
        Image.new(mode,(129,1), (255,)*len(mode)).save(a)
        run(a,q)
        run(q,b)
        exact(Image.open(a),Image.open(b))
    q.write_bytes(b'qoif'+struct.pack('>IIBB',3,1,3,0)+bytes([0x7f,0xa1,0x88,0xc0])+bytes(7)+b'\x01')
    run(q,b)
    assert Image.open(b).tobytes() == bytes([1,1,1,2,2,2,2,2,2])
    q.write_bytes(q.read_bytes()[:-9]+bytes([0xfd])+bytes(7)+b'\x01')
    run(q,b,status=2)
    gradient = Image.linear_gradient('L').resize((15,9)).convert('RGB')
    gradient.save(a)
    for op, dims in [(['--pad',2],(19,13)), (['--thumbnail','50x50'],(15,9)),
                     (['--fit','50x50'],(50,30)), (['--crop','2,1,7,3'],(7,3))]:
        run(a,b,*op)
        assert Image.open(b).size == dims
    for op in ('--grayscale','--sepia','--contrast 120','--brightness -42','--threshold 128',
               '--saturation 0','--posterize 3','--sharpen','--effect ascii','--effect dither',
               '--effect gameboy','--effect duotone','--shift 4','--blur 3 --contrast 120'):
        run(a,b,*op.split())
        assert Image.open(b).size == gradient.size
    for n in (1,2,17):
        run(a,b,'--blur',n)
        pixels = []
        for y in range(9):
            for x in range(15):
                vals = [gradient.getpixel((u,v))[0] for v in range(max(y-n,0),min(y+n+1,9))
                        for u in range(max(x-n,0),min(x+n+1,15))]
                pixels.append((sum(vals)+len(vals)//2)//len(vals))
        assert Image.open(b).convert('L').tobytes() == bytes(pixels)
    for suffix in ('ppm','pgm'):
        p = base/('k.'+suffix)
        run(a,p)
        run(p,b)
        exact(Image.open(b),gradient.convert('L') if suffix == 'pgm' else gradient)
    p.write_bytes(b'P5\n# test\n2 1\n255\n\x0a#')
    run(p,b)
    assert Image.open(b).tobytes() == b'\x0a#'
    assert b'2x1 channels=1' in run('info',b)
    print('Pillow and reference checks passed', flush=True)


def invalid(base):
    src, dst = base/'a.png', base/'b.png'
    Image.new('RGB',(7,3),(3,4,5)).save(src)
    sentinel = b'unchanged'
    dst.write_bytes(sentinel)
    for args in ('--resize 0x7','--resize 16384x16384','--nearest 1x99999','--rotate -1',
                 '--rotate 45','--crop 5,0,4,1','--crop 18446744073709551615,1,1,1',
                 '--pixelate 0','--pad 18446744073709551615','--blur 0','--blur 257',
                 '--channels 2','--opacity 101','--brightness -256','--threshold 999',
                 '--contrast 401','--posterize 1','--saturation -2','--bad','--flip a',
                 '--effect unknown','--resize','--shift -1','--resize 18446744073709551616x1'):
        run(src,dst,*args.split(),status=2)
        assert dst.read_bytes() == sentinel
    run(status=2)
    run(src,src,status=2)
    run('info',base/'absent.png',status=2)
    raw = base/'bad.raw'
    raw.write_bytes(b'bad')
    for shape in ('1x2x4','0x0x1','18446744073709551615x2x4','1x1x2'):
        run(raw,dst,'--raw',shape,status=2)
    with raw.open('wb') as f:
        f.truncate(83886081)
    run(raw,dst,'--raw','1x1x1',status=2)
    for bad in (b'P6\n4000 3000\n255\n', b'P5 1 1 255 x!', b'P6 0 0 255 ',
                b'P6 99999999999999999999999999 1 255 ', b'P5 2 1 65535 xx'):
        p = base/'bad.ppm'
        p.write_bytes(bad)
        run(p,dst,status=2)
    good = src.read_bytes()
    for bad in [good[:i] for i in range(0,len(good),4)] + [good+b'!', good[:31]+b'bad'+good[34:]]:
        src.write_bytes(bad)
        run(src,dst,status=2)
    def chunk(tag, data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    for payload in [b'\x05'+bytes(21)+bytes(44), bytes(67), bytes(65)]:
        src.write_bytes(good[:33]+chunk(b'IDAT',zlib.compress(payload))+good[-12:])
        run(src,dst,status=2)
    assert dst.read_bytes() == sentinel


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        pixel_tests(Path(tmp))
        invalid(Path(tmp))
    print(f'{calls} CLI calls passed with Pillow {__version__}')
