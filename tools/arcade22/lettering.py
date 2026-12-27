"""Typeset the signs and draw the original attract-mode graphics for hall 22.
Run with desktop Python + Pillow. The atlas is packed into both Blender and GLB.
"""
import os, json, random
from pathlib import Path
from functools import lru_cache
from math import sin,cos,pi,tau
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'work'/'arcade22'
OUT.mkdir(exist_ok=True,parents=True)
FONTS=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
CN='msyhbd.ttc'
HEAVY='impact.ttf'
NUM='arialbd.ttf'
white='#fff7da'
ice='#dcffff'
navy='#081735'
blue='#144bbf'
cyan='#20f5fa'
gold='#ffcc39'
pink='#ff4067'
mint='#35f1aa'
orange='#ff753c'
violet='#9951e8'
tiles={}
atlas=Image.new('RGB',(4096,2048),'#09204b')
@lru_cache(None)
def font(name,size):
    return ImageFont.truetype(str(FONTS/name),size)
def new(w,h,c):
    global img,d,W,H
    W,H=w,h
    img=Image.new('RGB',(w,h),c)
    d=ImageDraw.Draw(img)
def gradient(a,b):
    base=ImageOps.colorize(Image.linear_gradient('L').resize((W,H)),a,b)
    img.paste(base)
def typebox(txt,rect,col,f=CN,stroke=0,tilt=0):
    x,y,w,h=rect
    fn=font(f,max(52,int(h*1.35)))
    bb=fn.getbbox(txt,stroke_width=stroke)
    mask=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8))
    ImageDraw.Draw(mask).text((4-bb[0],4-bb[1]),txt,font=fn,fill=255,stroke_width=stroke,stroke_fill=255)
    mask=mask.crop(mask.getbbox()).resize((int(w-abs(tilt)),int(h)),Image.Resampling.LANCZOS)
    if tilt:
        mask=mask.transform((int(w),int(h)),Image.Transform.AFFINE,(1,tilt/h,-tilt,0,1,0),Image.Resampling.BICUBIC)
    img.paste(col,(int(x),int(y),int(x+w),int(y+h)),mask)
def dot(x,y,r,c,edge=None,l=2):
    d.ellipse((x-r,y-r,x+r,y+r),c,edge,l)
def star(x,y,r,c,n=4,inner=.34,rot=0):
    pts=[]
    for i in range(n*2):
        a=i*pi/n+rot
        t=r*(inner if i%2 else 1)
        pts.append((x+t*sin(a),y-t*cos(a)))
    d.polygon(pts,c)
def waves(y,h,wave,freq,col,ph=0):
    pts=[(x,y+h*sin(x*freq/W*tau+ph)) for x in range(-1,W+3,2)]
    d.line(pts,col,width=wave)
def save(key,rev=False):
    tiles[key]=ImageOps.mirror(img) if rev else img
def dots(x,y,w,h,c,step=18):
    for i in range(0,w,step):
        for j in range(0,h,step):
            dot(x+i+(j//step%2)*step/2,y+j,step*.24*(1-i/w)+1,c)
def stripes(x,y,count,sz,co):
    for i in range(count):
        u=x+sz*i*.9
        d.polygon([(u,y),(u+.46*sz,y),(u,y+sz),(u-.46*sz,y+sz)],co)

# Wide cabinet headers; silhouette, lettering and palette come from each toy.
titles=[
('surf','浪尖快艇','WAKE  RUN', '#035295','#07bdc2',gold),
('comet','彗星接力','STAR  RELAY','#23106e','#6120c9',pink),
('dial','分秒必争','HIT  THE  MARK','#a02235','#f75635',gold),
('prize','抓娃娃','PRIZE  PORT','#1550b4','#1c8ce1','#ff8c6a'),
('ball','滚珠飞道','RING  ROLL','#084985','#046b8b',mint),
('drum','鼓点浪潮','TWIN  BEAT','#621666','#cb205f',gold),
('race','海岸快线','BAY  CIRCUIT','#0c255f','#264baa',orange),
('tap','眼疾手快','FLASH  TAP','#145287','#009a87',gold),
('pair','双人对战','AIR  HOCKEY','#4c2095','#0e54b9',cyan),
('bounce','高空弹跳','SKY  HOP','#182364','#1e60bf',mint),
('vend','扭蛋','CAPSULE','#e44335','#ee6550',gold)]
for idx,(key,cn,en,a,b,tint) in enumerate(titles):
    new(640,176,a)
    gradient(b,a)
    dots(6,10,150,176,'#ffffff' if key=='vend' else b)
    for side in (0,1):
        x=65+500*side
        for i in range(3):
            y=44+32*i
            d.line((x-92,y+20,x+38,y-13),tint,width=9)
        dot(x,84,49,navy,white,4)
        if key in ('dial','ball','tap'):
            for r,c in [(34,tint),(23,a),(13,white)]:dot(x,84,r,c)
        elif key=='prize':
            d.line((x,41,x,80),white,6)
            for s in [-1,1]:d.line([(x,71),(x+s*26,89),(x+s*19,111),(x+s*10,114)],tint,6)
            dot(x,77,10,white)
        elif key=='race':
            for i in range(4):
                for j in range(4):
                    if (i+j)%2==0:d.rectangle((x-27+14*i,55+14*j,x-13+14*i,69+14*j),white)
        elif key=='drum':
            for i in range(5):
                h=[12,20,30,13,21][i]
                d.rounded_rectangle((x-29+13*i,84-h,x-21+13*i,84+h),4,tint)
        else:star(x,84,39,tint,5,.55,.22)
    n=len(cn)
    width=min(348,n*92)
    x0=(640-width)//2
    typebox(cn,(x0+3,23,width,88),navy,CN,5,16)
    typebox(cn,(x0,15,width,88),white,CN,2,16)
    typebox(en,(191,123,250,28),tint,NUM,1,5)
    for x in (145,486):d.rounded_rectangle((x-12,133,x+12,140),3,white)
    save('top_'+key)

# Mid-distance navigational signs.
for key,title,en,accent in [('books','赛书图书馆','BOOK  RACE    /   23',mint),('pin','弹珠博物馆','PINBALL    /   21',gold)]:
    new(960,210,navy)
    gradient('#13377e','#062056')
    for x in range(15,942,24):
        d.rectangle((x,5,x+14,10),accent)
        d.rectangle((x,199,x+14,204),accent)
    for side in [0,1]:
        x=106+748*side
        dot(x,104,68,blue,accent,6)
        if key=='books':
            for s in [-1,1]:
                d.polygon([(x+4*s,82),(x+42*s,68),(x+42*s,124),(x+4*s,138)],white)
                for j in range(3):d.line((x+12*s,95+j*10,x+36*s,87+j*10),blue,3)
        else:
            dot(x,96,31,white)
            dot(x-7,87,13,gold)
            for s in [-1,1]:d.line((x+s*43,121,x+s*13,137),accent,10)
    typebox(title,(225,29,510,101),white,CN,2,12)
    typebox(en,(300,151,361,28),accent,NUM)
    save(key)
new(1536,256,blue)
gradient('#1251c0','#071f6d')
for i in range(12):
    waves(134+i*14,40,9,1.7,'#1773d0',i*.09)
for side in [0,1]:
    x=209+1118*side
    for n in range(3):
        d.arc((x-193+n*16,9+n*15,x+193-n*16,288-n*15),202,337,[pink,gold,cyan][n],12)
    star(x,143,81,gold,5,.52,.21)
    star(x-86,156,26,white)
    star(x+109,119,41,white)
typebox('快乐不限时',(406,33,742,143),navy,CN,8,29)
typebox('快乐不限时',(400,23,742,143),white,CN,4,29)
typebox('O P E N    •    2 4    H O U R S',(519,196,500,31),cyan,NUM,1,5)
save('main')
for k,(nm,en) in enumerate([('技巧','SKILL'),('节奏','BEAT'),('竞速','RACE'),('对战','DUO')]):
    new(640,188,blue)
    gradient('#115ac9','#063282')
    dots(452,0,210,190,'#2070df',16)
    typebox('0'+str(k+1),(30,25,134,129),[gold,pink,cyan,mint][k],HEAVY,0,18)
    d.polygon([(191,162),(236,23),(244,23),(199,162)],cyan)
    typebox(nm,(264,41,215,101),white,CN,1,10)
    typebox(en,(496,105,110,32),ice,HEAVY,0,4)
    save('zone'+str(k))
new(480,120,white)
d.rounded_rectangle((3,3,476,116),14,None,'#e03132',7)
typebox('请勿拍打玻璃',(23,21,434,76),'#a91e31',CN,1)
save('notice',True)
for k,txt in [('coin','投币'),('exit','下楼  ↓  售币亭'),('out','取物口'),('play','开始'),('again','再来一局'),('tick','对准亮区按下'),('go','进球后自动回球'),('twins','双人合作'),('wait','请稍候'),('replay','游戏币专用')]:
    new(400,96,navy)
    w=min(len(txt)*81,354)
    typebox(txt,((400-w)//2,15,w,64),ice,CN,1)
    save(k)

# Rasterized vector playfields, designed to be legible at the player camera distance.
for idx in range(6):
    new(576,432,navy)
    rng=random.Random(15+idx)
    gradient(['#183d9b','#0d063e','#2b268a','#541146','#08318e','#09155b'][idx],['#26cdeb','#153c99','#fb6475','#09175e','#009dc5','#4bd4f3'][idx])
    for i in range(82):
        x,y=rng.randrange(W),rng.randrange(271)
        s=rng.randint(1,4)
        star(x,y,s*2,white if idx==1 else ice)
    if idx in (0,2,4):
        dot(350,142,91,gold)
        for i in range(6):d.rectangle((256,146+i*16,444,150+i*16),['#80e7fa',pink,orange][idx//2])
        for i,h in enumerate([211,232]):
            for x in range(-15,588,28):
                y=rng.randint(130,200)+i*23
                d.rectangle((x,y,x+28,244),['#316bc0','#0e3074'][i])
                if x%3:
                    for a in range(y+6,219,11):d.line((x+4,a,x+11,a),gold,width=4)
        if idx in (0,4):
            d.rectangle((0,227,W,H),'#076ebc')
            for i in range(75):
                x,y=rng.randrange(W),rng.randrange(229,431)
                d.line((x,y,x+rng.randrange(8,71),y),rng.choice([ice,cyan,'#14a9de']),rng.randrange(2,5))
            for x,y,s in [(267,355,1.4),(460,271,.51),(66,260,.4)]:
                for a in [-1,1]:
                    d.line((x,y-26*s,x+a*146*s,y+78*s),white,int(11*s))
                    d.polygon([(x,y-81*s),(x+a*52*s,y),(x+a*28*s,y+6*s),(x,y-4*s)],white)
                    d.polygon([(x,y-84*s),(x+a*26*s,y-10*s),(x,y+2*s)],pink)
                    d.line((x+a*17*s,y-33*s,x+a*21*s,y-8*s),navy,int(6*s))
        else:
            d.rectangle((0,225,W,H),'#1a1454')
            for i in range(13):
                v=(i/13)**2
                w=20+v*453
                y=229+v*231
                d.line((W/2-w,y,W/2+w,y),'#653890',3)
                for a in [-1,1]:
                    d.line((W/2+a*w,y,W/2+a*w*1.22,y+10+i*1.6),pink if i%2 else white,4+i)
                    d.line((W/2+a*w*.32,y,W/2+a*w*.35,y+5+i*.4),gold,2+i//2)
            for x,y,s,c in [(184,292,.38,cyan),(403,269,.28,gold),(289,395,1.18,pink)]:
                for a in (-1,1):
                    d.rounded_rectangle((x+a*80*s-16*s,y-30*s,x+a*80*s+16*s,y+4*s),5,navy)
                d.polygon([(x-96*s,y-14*s),(x-55*s,y-76*s),(x+55*s,y-76*s),(x+96*s,y-14*s)],c)
                d.polygon([(x-51*s,y-43*s),(x-41*s,y-68*s),(x+41*s,y-68*s),(x+51*s,y-43*s)],navy)
                d.rectangle((x-92*s,y-21*s,x+92*s,y-6*s),orange)
                for a in (-1,1):dot(x+a*66*s,y-24*s,9*s,white)
    elif idx==1:
        for i in range(3):
            for j in range(7):
                x,y=67+j*73+(i%2)*18,91+i*54
                star(x,y,21,[gold,pink,cyan][i],5,.59,.3)
                dot(x-4,y-5,5,white)
        for x in [191,313,447]:d.rectangle((x,216,x+6,265),pink)
        for x,y in [(252,303),(278,209),(303,151)]:
            d.rounded_rectangle((x,y,x+7,y+26),4,cyan)
        star(289,345,62,white,4,.42)
        d.polygon([(245,374),(288,309),(335,374),(290,359)],cyan)
        d.polygon([(271,354),(289,385),(306,354)],orange)
    elif idx==3:
        for j in range(5):
            x=48+j*101
            d.rounded_rectangle((x,41,x+80,402),20,navy,blue,5)
            for i in range(3):
                y=(j*37+i*105)%280+60
                d.rounded_rectangle((x+8,y,x+72,y+24),10,[cyan,gold,pink,mint,orange][j])
            dot(x+40,358,32,navy,white,5)
        d.line((19,315,557,315),white,5)
    else:
        for i in range(7):
            x=(i*173)%452+10
            y=392-i*51
            d.rounded_rectangle((x,y,x+108,y+22),10,blue,white,4)
            dot(x+55,y-21,13,gold,orange,4)
        d.arc((99,129,393,451),182,354,pink,9)
        dot(265,133,35,pink,white,6)
        dot(254,118,9,white)
    d.rounded_rectangle((12,12,564,53),16,navy)
    typebox(['WAKE RUN','STAR RELAY','BAY CIRCUIT','TWIN BEAT','WAKE RUN','SKY HOP'][idx],(30,20,165,25),white,NUM,0,5)
    for j in range(3):star(462+33*j,32,14,gold,5,.5)
    for y in range(3,432,5):d.line((0,y,W,y),fill=navy if y%10==3 else '#113569',width=1)
    save('screen'+str(idx))
new(512,768,blue)
# Keep the back panel quiet behind the scratches and the empty claw.
gradient('#0b2c64','#087cb0')
for k,c in enumerate(('#1169aa','#1196bd','#175eb2')):
    waves(651+k*39,29,10,.85,c,k*.47)
save('foil')
new(352,160,navy)
for i in range(6):
    d.rounded_rectangle((14,10+24*i,338,23+24*i),5,blue)
    for j in range((i+2)%5+3):d.rounded_rectangle((17+38*j,13+24*i,50+38*j,20+24*i),3,[gold,cyan,pink][i%3])
save('eq')
x=y=row=8
uv={}
for key,t in sorted(tiles.items(),key=lambda q:-q[1].height):
    w,h=t.size
    if x+w+8>4096:
        x=8
        y+=row+16
        row=0
    assert y+h+8<=2048, (key,y,h)
    atlas.paste(t,(x,y))
    for i in (1,2,3,4,5,6):
        atlas.paste(t.crop((0,0,w,1)),(x,y-i))
        atlas.paste(t.crop((0,h-1,w,h)),(x,y+h-1+i))
        atlas.paste(t.crop((0,0,1,h)),(x-i,y))
        atlas.paste(t.crop((w-1,0,w,h)),(x+w-1+i,y))
    uv[key]=[(x+.5)/4096,1-(y+h-.5)/2048,(x+w-.5)/4096,1-(y+.5)/2048]
    row=max(h,row)
    x+=w+16
atlas.save(OUT/'A22.png',compress_level=5)
(OUT/'uv.json').write_text(json.dumps(uv),'utf-8')
print(len(uv),'signs and playfields, used height',y+row)
if __name__=='__main__' and 'TEMP' in os.environ:
    atlas.resize((960,480),Image.Resampling.LANCZOS).save(Path(os.environ['TEMP'])/'arcade22-atlas-preview.jpg',quality=80)
