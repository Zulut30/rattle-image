"""Draw two original pixel landscapes from geometry and seeded noise. No input files."""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageColor

root = Path(__file__).resolve().parents[1] / 'assets/gallery'
root.mkdir(parents=True, exist_ok=True)
W,H = 640,360


def rgb(code):
    return ImageColor.getrgb('#'+code)


def grad(y0, y1, a, b):
    for y in range(y0,y1):
        t = (y-y0)/(y1-y0)
        d.line((0,y,W,y),tuple(round(i+(j-i)*t) for i,j in zip(rgb(a),rgb(b))))


def tree(x,y,h,col):
    d.rectangle((x-1,y-h,x+1,y),col)
    for i in range(1,h):
        spread = int(i*.21*(.38+.62*(i%max(3,h//8))/(max(3,h//8)-1)))
        yy = y-h+i
        for sign in (-1,1):
            d.line((x,yy,x+sign*int(spread*r.uniform(.8,1.3)),yy+spread//2),col)


def ridge(y,amp,phase,color,trees=False):
    for x in range(W):
        top = int(y+amp*(math.sin(x/110+phase)+.36*math.sin(x/32+phase)+.08*math.sin(x/8))+r.uniform(-2,2))
        d.line((x,top,x,H),color)
        if trees and r.random()<.35:
            tree(x,top,r.randint(6,23),color)


def sky(night):
    if night:
        grad(0,164,'161b40','7356a9')
        grad(164,270,'7356a9','ff9388')
    else:
        grad(0,100,'5e4d92','f68882')
        grad(100,230,'f68882','ffce8b')
    for _ in range(175):
        x,y = r.randrange(W),r.randrange(110)
        d.point((x,y),'#ffd9ba')
        if r.random()<.07:
            d.line((x-1,y,x+1,y),'#fff4d2')
            d.line((x,y-2,x,y+2),'#fff4d2')
    if night:
        d.ellipse((118,47,193,122),'#fff1c4')
        d.ellipse((134,37,202,105),'#40356e')
    else:
        d.ellipse((343,45,489,191),'#fff1b1')
        for _ in range(31):
            x,y = r.randrange(-80,610),r.randrange(17,154)
            if x<470 and x>270 and y<102: continue
            for j in range(12):
                z = x+r.randrange(65)
                yy = y+r.randrange(5)
                d.rectangle((z,yy,z+r.randint(12,65),yy+r.randrange(3)),r.choice(['#ffab8b','#ffbc90','#fc9588']))
        for x,y,s in [(310,88,5),(331,81,3),(298,74,3),(394,102,3),(405,97,2)]:
            d.line((x-s,y-2,x,y,x+s,y-3),'#542c56',1)


def peak():
    # Snow cap and long broken ridges.
    for x in range(W):
        dist = abs(x-255)
        y = int(96+dist**.82*1.35+r.uniform(-1,1)+2*math.sin(x*.31))
        c = '#58457c' if x<255 else '#a45b83'
        d.line((x,y,x,250),c)
        if dist < 60:
            d.line((x,y,x,int(y+(60-dist)*r.uniform(.35,.8))), '#e7999f' if x<255 else '#ffe0ba')
    for _ in range(104):
        sign = r.choice([-1,1])
        x = r.randint(238,273)
        y = r.randint(118,157)
        c = r.choice(['#564478','#6e5086','#814f7c'] if sign<0 else ['#92547d','#cd7086','#f88b86'])
        d.polygon([(x,y),(x+sign*r.randint(50,150),205),(x+sign*r.randint(20,88),197)],c)


def city():
    for layer,col in enumerate(('#80558e','#513f7d','#25274e')):
        x = -2
        while x < W:
            width = r.randrange(8,38)
            y = r.randrange(106,202)+layer*14
            d.rectangle((x,y,x+width,256),col)
            d.rectangle((x+3,y-5,x+width-2,y),col)
            d.line((x+3,y-18,x+3,y),col)
            d.point((x+3,y-18),'#ff876c')
            for j in range(x+3,x+width-2,4):
                for i in range(y+5,245,6):
                    if r.random()<.35:
                        d.rectangle((j,i,j+1,i+2),r.choice(['#ffbd91','#a479ae','#f37e97','#78bfd0']))
            x += width+r.randint(0,5)
    for i in range(160):
        y = 55+i
        x = 432
        w = int(3+33*(i/160)**2)
        d.rectangle((x-w,y,x+w,y),'#151f40')
        if i%7 < 2: d.line((x-w,y,x+w,y),'#ff8277')
    d.rectangle((430,15,433,102),'#23264b')
    for y in (18,29,53): d.rectangle((431,y,433,y+2),'#ff9673')
    for y in (92,107,153):
        d.rectangle((412,y,452,y+10),'#151f40')
        d.rectangle((415,y+2,449,y+4),'#ffb498')
    for i in range(3):
        y = 193+i*17
        d.line((0,y,640,y-21),'#34254c',2)
        for x in range(640):
            if x%14 == 1: d.point((x,y-21*x//640),'#fff0bd')


def lake(night):
    top = 238 if night else 225
    grad(top,360,'fd8b8b' if night else 'ffb084','232451' if night else '624883')
    for _ in range(4000):
        x,y = r.randrange(W),r.randrange(top,H)
        col = r.choice(['#473a78','#ff9171','#db7191','#925a98','#6b5388'])
        if night:
            col = r.choice(['#2c3457','#65488d','#9862ab','#ff8876','#685b9e'])
        if abs(x-420)<r.randint(5,35+(y-top)//2):
            col = r.choice(['#ffcc83','#fff0ad','#ff9678'])
        d.line((x,y,x+r.randint(1,24),y),col)


def gate():
    for x in (119,202):
        d.polygon([(x-6,181),(x+6,181),(x+9,301),(x-10,301)],'#431936')
        d.rectangle((x-6,185,x,289),'#bb3941')
        d.rectangle((x,185,x+3,289),'#f66745')
        d.rectangle((x-8,277,x+7,304),'#291831')
        d.line((x+7,184,x+8,273),'#ffbd68',2)
    d.rectangle((92,204,229,212),'#50172f')
    d.rectangle((92,205,229,209),'#e24b36')
    d.rectangle((155,179,166,209),'#692034')
    d.polygon([(67,163),(109,171),(205,171),(257,163),(243,177),(211,185),(108,185),(78,176)],'#241933')
    d.polygon([(79,174),(122,179),(213,179),(244,174),(238,181),(203,188),(114,188),(83,181)],'#db4430')
    d.line((67,163,109,170,205,170,257,163),'#ffbb7a',2)
    d.rectangle((151,185,170,202),'#251730')
    d.rectangle((154,187,167,200),'#ffac53')
    d.rectangle((156,188,165,199),'#80323e')
    for x in (100,223):
        d.line((x,211,x,226),'#341936')
        d.ellipse((x-5,221,x+5,235),'#ff5b37')
        d.rectangle((x-3,223,x+3,232),'#ffd06a')
        d.rectangle((x-3,234,x+3,236),'#20192d')


for night, name in [(False,'summit'),(True,'harbor')]:
    r = random.Random(1837+int(night))
    canvas = Image.new('RGB',(W,H))
    d = ImageDraw.Draw(canvas)
    sky(night)
    if night:
        city()
    else:
        peak()
        ridge(193,22,3.8,'#774374')
        ridge(201,19,4.2,'#483867')
        ridge(224,12,4.9,'#362f5c',True)
    lake(night)
    if not night: gate()
    for x in range(W):
        y = int(324-42*math.cos(x/103)+8*math.sin(x/31)+r.uniform(-2,3))
        d.line((x,y,x,360),'#211d37')
        if (x<73 or x>524) and r.random()<.18:
            tree(x,y,int((abs(x-320)-80)*r.uniform(.27,1.1)), '#211d37')
    if night:
        for x in (44,291,580):
            d.rectangle((x-3,135,x+3,360),'#161631')
            d.rectangle((x-24,148,x+24,152),'#161631')
        for x in range(W):
            y = 141+int(37*abs(math.sin((x-44)/247*math.pi)))
            for dy in (0,7,30): d.point((x,y+dy),'#161631')
    for _ in range(900):
        x,y = r.randrange(W),r.randrange(270,H)
        if canvas.getpixel((x,y)) == rgb('211d37'):
            d.line((x,y,x+r.randint(-4,4),y-r.randint(2,13)),r.choice(['#331d40','#492246','#702c49']))
            if r.random()<.18: d.point((x,y-8),'#ff7954')
    canvas.save(root/f'{name}.png')
