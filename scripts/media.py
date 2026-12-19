"""Typeset the release art. All effect plates and pixel counts come from gallery.py."""
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

A = Path('assets')
G = A/'gallery'
F = Path('.cache/frames')
diff = json.loads((G/'index.json').read_text())['comparisons']['fullHD']
ink, paper, coral, gray = '#15161b','#fff5e6','#ff714d','#a9a9b5'
fonts = Path('/System/Library/Fonts/Supplemental')
linux = Path('/usr/share/fonts/truetype/dejavu')


def face(size, mono=False):
    f = fonts/('Andale Mono.ttf' if mono else 'Arial Bold.ttf')
    if not f.exists():
        f = linux/('DejaVuSansMono.ttf' if mono else 'DejaVuSans-Bold.ttf')
    return ImageFont.truetype(str(f),size)


def text(canvas,xy,label,size,color=paper,mono=False):
    ImageDraw.Draw(canvas).text(xy,label,font=face(size,mono),fill=color,anchor='lt')


def logo(canvas,x,y,s):
    d = ImageDraw.Draw(canvas)
    for i,line in enumerate(['xxxxxx..','xxxxxxx.','.....xxx','xx...xxx','xxxxxxx.','xxxxx..o','xx.xxx..','xx..xxx.']):
        for j,c in enumerate(line):
            if c != '.':
                fill = paper if c=='o' else '#ffce96' if i<2 and j<2 else coral
                d.rectangle((x+j*s,y+i*s,x+(j+1)*s-1,y+(i+1)*s-1),fill)


def plate(key=''):
    return Image.open(G/('summit'+('-'+key if key else '')+'.png')).convert('RGB')


def mount(canvas,p,box):
    # The display frame sets the scale. Never produce an effect plate here.
    x,y,w,h = box
    canvas.paste(p.resize((w,h),Image.Resampling.NEAREST),(x,y))


def header(canvas,title,meta):
    logo(canvas,64,58,8)
    text(canvas,(158,59),title,70)
    draw = ImageDraw.Draw(canvas)
    draw.text((1856,76),meta,fill=coral,font=face(28,True),anchor='rt')
    draw.line((64,165,1856,165),'#3f3f49',2)


for filename,size in [('social-preview',(1280,640)),('banner',(1600,480))]:
    w,h = size
    canvas = Image.new('RGB',size,ink)
    logo(canvas,54,60,10)
    text(canvas,(50,h//2-67),'Rattle Image',78)
    text(canvas,(55,h//2+39),'Image processing in Rattle',28,gray,True)
    text(canvas,(55,h-80),'rimg   /   v0.1.0',24,coral,True)
    # Three vertical samples from identical coordinates.
    start = 620 if w==1280 else 633
    for i,(l,r,key) in enumerate([(0,.51,''),(.51,.76,'duotone'),(.76,1,'dither')]):
        x0,x1 = int((w-start)*l),int((w-start)*r)
        scale = max(h/360,(w-start)/640)
        pw,ph = round(640*scale),round(360*scale)
        ox = (pw-w+start)//2
        oy = (ph-h)//2
        img = plate(key).resize((pw,ph),Image.Resampling.NEAREST)
        canvas.paste(img.crop((ox+x0,oy,ox+x1,oy+h)),(start+x0,0))
    canvas.save(A/(filename+'.png'))

canvas = Image.new('RGB',(1920,1080),ink)
header(canvas,'Rattle Image','WRITTEN IN RATTLE   /   REVERSIBLE PIXEL SCRAMBLE')
text(canvas,(60,225),'There and back again.',96)
text(canvas,(65,353),'2,073,600 pixels    /    6 forward passes    /    6 inverse passes',32,gray,True)
for i,(step,label) in enumerate([(0,'Original'),(6,'Scrambled'),(12,'Restored')]):
    x = 64+i*604
    mount(canvas,Image.open(F/f'{step}.png'),(x,454,584,329))
    text(canvas,(x,815),f'0{i+1}',27,coral,True)
    text(canvas,(x+64,808),label,38)
ImageDraw.Draw(canvas).line((64,907,1856,907),'#3f3f49',2)
text(canvas,(64,964),'$ rimg verify original.png restored.png',32,gray,True)
ImageDraw.Draw(canvas).text((1856,953),diff,font=face(54),anchor='rt',fill=coral)
canvas.save(A/'showcase.png')

canvas = Image.new('RGB',(1920,1390),ink)
header(canvas,'Filter gallery','RATTLE IMAGE   /   WRITTEN IN RATTLE')
for i,(key,label) in enumerate([('','Original'),('pixelate','Pixelate'),('sobel','Sobel'),
                              ('dither','Dither'),('ascii','ASCII'),('gameboy','Four greens'),
                              ('duotone','Duotone'),('shift','RGB shift'),('posterize','Posterize')]):
    x,y = 64+i%3*604,210+i//3*390
    mount(canvas,plate(key),(x,y,584,328))
    text(canvas,(x,y+342),f'0{i+1}',22,coral,True)
    text(canvas,(x+50,y+339),label,28)
canvas.save(A/'filter-gallery.png')

# A 24 fps edit with exact frame boundaries. FFmpeg handles only multiplexing,
# presentation scale and palette conversion. Keep each Rattle output intact.
timing = [(48,0,'Original','WRITTEN IN RATTLE')]
for key,label in [('pixelate','Pixel art'),('sobel','Sobel edges'),('dither','Ordered dithering'),
                  ('ascii','ASCII'),('gameboy','Four greens'),('shift','RGB shift')]:
    timing.append((16,key,label,'FILTERS'))
for i in range(1,7):
    timing.append((16,i,f'Scramble   /   0{i}','PERMUTE'))
for i in range(7,13):
    timing.append((12,i,f'Restore   /   0{i-6}','INVERSE'))
timing.append((72,12,diff,'Rattle Image'))
assert sum(i[0] for i in timing)==384
cmd = ['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24',
       '-i','-','-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','17',
       '-pix_fmt','yuv420p','-movflags','+faststart',str(A/'demo.mp4')]
proc = subprocess.Popen(cmd,stdin=subprocess.PIPE)
gif = []
for number,(duration,key,label,stage) in enumerate(timing):
    canvas = Image.new('RGB',(1920,1080),ink)
    art = Image.open(F/f'{key}.png') if isinstance(key,int) else plate(key)
    mount(canvas,art,(120,0,1680,945))
    logo(canvas,120,986,7)
    text(canvas,(208,986),label,54,coral if stage=='Rattle Image' else paper)
    d = ImageDraw.Draw(canvas)
    caption = 'Rattle Image  /  Written in Rattle' if stage=='Rattle Image' else stage
    d.text((1800,993),caption,fill=paper if stage=='Rattle Image' else gray,
           font=face(43 if stage=='Rattle Image' else 34,stage!='Rattle Image'),anchor='rt')
    d.rectangle((120,940,120+1680*(number+1)//len(timing),945),coral)
    raw = canvas.tobytes()
    for _ in range(duration): proc.stdin.write(raw)
    gif.append(canvas.resize((800,450),Image.Resampling.NEAREST))
proc.stdin.close()
if proc.wait(): raise SystemExit('FFmpeg failed')
durations = [2000]+[670,670,660]*4+[500]*6+[3000]
assert sum(durations)==16000
gif[0].save(A/'demo.gif',save_all=True,append_images=gif[1:],duration=durations,loop=0,disposal=2)
