"""Small independent golden cases for formulas, container parsing and alpha."""
from pathlib import Path
from tempfile import TemporaryDirectory
import struct
import zlib
import check
from PIL import Image

def chunk(tag, b):
    return struct.pack('>I',len(b))+tag+b+struct.pack('>I',zlib.crc32(tag+b))

def png_filters(folder):
    # Hand-built predictor rows including Sub, Up, Average and Paeth.
    raw = bytes([20,40,60, 25,50,75, 35,60,80, 55,70,95, 55,61,97])
    stream = bytearray()
    for y in range(5):
        stream.append(y)
        for x in range(3):
            i = y*3+x
            a = raw[i-1] if x else 0
            b = raw[i-3] if y else 0
            c = raw[i-4] if x and y else 0
            p = a+b-c
            paeth = min([a,b,c],key=lambda v:abs(v-p))
            stream.append((raw[i]-[0,a,b,(a+b)//2,paeth][y])%256)
    header = chunk(b'IHDR',struct.pack('>IIBBBBB',3,5,8,0,0,0,0))
    data = zlib.compress(stream)
    blocks = b''.join(chunk(b'IDAT',bytes([n])) for n in data)
    src = folder/'filters.png'
    src.write_bytes(b'\x89PNG\r\n\x1a\n'+header+chunk(b'tEXt',b'Note\x00test')+blocks+chunk(b'IEND',b''))
    check.run(src,folder/'out.raw')
    assert (folder/'out.raw').read_bytes() == raw == Image.open(src).tobytes()

def formulas(folder):
    sample = folder/'p.rgba'
    sample.write_bytes(bytes([31,131,231,127]))
    out = folder/'out.raw'
    expected = {
        '--brightness 80':(111,211,255,127),
        '--brightness -80':(0,51,151,127),
        '--contrast 150':(0,132,255,127),
        '--grayscale':(113,113,113,127),
        '--threshold 113':(255,255,255,127),
        '--threshold 114':(0,0,0,127),
        '--posterize 3':(0,128,255,127),
        '--saturation 0':(113,113,113,127),
        '--opacity 50':(31,131,231,64),
        '--invert':(224,124,24,127),
        '--effect gameboy':(48,98,48,127),
        '--channels 1':(113,),
        '--invert --brightness 100':(255,224,124,127),
        '--brightness 100 --invert':(124,24,0,127),
    }
    for args,values in expected.items():
        check.run(sample,out,'--raw','1x1x4',*args.split())
        assert tuple(out.read_bytes())==values,(args,list(out.read_bytes()),values)
    for args in ('--sharpen','--shift 9','--flip h','--flip v','--rotate 90','--blur 255','--pixelate 16384'):
        check.run(sample,out,'--raw','1x1x4',*args.split())
        assert out.read_bytes()==sample.read_bytes(),args
    for op in ('--pixelate 2','--blur 1'):
        sample.write_bytes(bytes([255,0,0,0,0,0,255,255]))
        check.run(sample,out,'--raw','2x1x4',*op.split())
        assert out.read_bytes()==bytes([0,0,255,128])*2
    sample.write_bytes(bytes([0,0,0,255, 255,255,255,255]))
    check.run(sample,out,'--raw','2x1x4','--resize','4x1')
    assert out.read_bytes()==b''.join(bytes([x,x,x,255]) for x in [0,64,191,255])

def inverse(folder):
    src = folder/'a.rgba'
    tmp = folder/'b.rgba'
    dst = folder/'c.rgba'
    for w,h in [(1,1),(1,37),(34,1),(2,3),(29,41),(80,65)]:
        src.write_bytes(b''.join(struct.pack('<I',i) for i in range(w*h)))
        raw = ['--raw',f'{w}x{h}x4']
        check.run(src,tmp,*raw,'--scramble')
        order = list(struct.unpack(f'<{w*h}I',tmp.read_bytes()))
        assert sorted(order)==list(range(w*h))
        expected = []
        for y in range(h):
            for x in range(w):
                u = (x+13*y*y+73*y+19)%w
                v = (y+7*u*u+151*u+31)%h
                expected.append(v*w+u)
        assert order==expected
        check.run(tmp,dst,*raw,'--restore')
        assert src.read_bytes()==dst.read_bytes()

def visual_effects(folder):
    src, dst = folder/'effects.raw', folder/'result.raw'
    def golden(layout, values, op, expected):
        src.write_bytes(bytes(values))
        check.run(src, dst, '--raw', layout, *op.split())
        assert dst.read_bytes() == bytes(expected), (op, dst.read_bytes())

    golden('3x1x1', [10,20,40], '--sobel', [40,120,80])
    golden('3x1x1', [10,20,40], '--sharpen', [0,10,60])
    golden('3x1x1', [10,20,40], '--pixelate 2', [15,15,40])
    golden('3x1x3', range(1,10), '--shift 1', [1,2,6,1,5,9,4,8,9])
    golden('1x1x4', [255,0,0,32], '--sepia', [100,89,69,32])
    golden('2x1x1', [0,255], '--effect duotone', [25,15,66,255,134,74])
    golden('4x4x1', [128]*16, '--effect dither', [255,0,255,0,0,255,0,255]*2)
    dark, light = [20,21,30], [255,208,156]
    golden('6x8x1', [110]*48, '--effect ascii', dark*18+light*5+dark*25)
    golden('2x2x1', [10,20,30,40], '--pad 1', [0]*5+[10,20,0,0,30,40]+[0]*5)
    golden('3x2x1', range(6), '--crop 1,0,2,2', [1,2,4,5])
    golden('2x1x1', [0,255], '--fit 4x4', [0,64,191,255]*2)
    golden('2x1x1', [0,255], '--thumbnail 4x4', [0,255])

with TemporaryDirectory() as t:
    for test in (png_filters,formulas,inverse,visual_effects):
        test(Path(t))
print(f'{check.calls} exact CLI vector checks passed')
