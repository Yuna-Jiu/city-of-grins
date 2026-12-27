"""Fittings shared by the four public rooms. Local xyz = right, front, up.
Use child() for an individually movable object, at() to batch small details.
"""
from contextlib import contextmanager
from math import cos,sin,pi,tau,sqrt,atan2,hypot
from pathlib import Path
from mathutils import Vector
import bpy, random
import blender_parts as bp
from blender_parts import (
    B, add, face, box, plate, cyl, disc, torus, lathe, ball, pipe, rod, star, loft,
    angles, strip, arch, sides, part, child, decal, grid, fixture, lerp, profile_x,
)
from central_banks import from_arcade, BOOK_SPAN, BOOK_SHIFT, CLINIC_N, MUSEUM_X, MUSEUM_N, MUSEUM_FLOOR, MUSEUM_INSET

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'work/central'
ZONE=ROOT/'godot/assets/zones'
rooms={
    'Clinic':(-86,CLINIC_N,2,0,'24a    门诊 ｜ 快乐物质'),
    'Ward':(-103.5,534.5,2,0,'24b    病案 ｜ 家庭辅导'),
    'Parlour':(-106,549,3.48,pi,'26b    侧厅 ｜ 观察席'),
    'Club':(-93,579,9.58,pi/4,'26a    主厅 ｜ 牌桌与轮盘'),
    'Stacks':(*from_arcade(-6.6-BOOK_SHIFT,-8.7-BOOK_SPAN),2,-pi/4,'23      赛书图书馆'),
    'Marbles':(MUSEUM_X,MUSEUM_N+MUSEUM_INSET,MUSEUM_FLOOR,0,'21      弹珠博物馆')
}
# Pigment prefixes follow blender_parts. The game shares one material per finish.
ivory='fff5d8'
milk='fdfbf0'
ink='153443'
rubber='232731'
opal='!fff4cf'
ice='!eafffb'
amber='!ffb851'
brass='^df9d46'
gold='^ffcf69'
copper='^a66539'
chrome='^c4d6dc'
steel='^64818a'
glass='@a9dcde'
oak='bf7740'
nut='743d2d'
tan='edb866'
green='0c6866'
teal='0e9389'
mint='57c5af'
mist='bce7d8'
coral='ef593a'
apricot='ff9858'
wine='611a30'
velvet='992d40'
bark='421e23'
claret='b53a30'
blue='096da1'
sun='ffbd32'
rng=random.Random(24103)
cameras=[]
receivers=[]

def world(p):
    x,d,h=p
    X,N,Y,a,_=anchor
    return (X+cos(a)*x+sin(a)*d,-N+cos(a)*d-sin(a)*x,Y+h)

@contextmanager
def room(tag,watch):
    global anchor
    anchor=rooms[tag]
    x,n,y,a,col=anchor
    with part(tag,col,(x,-n,y),a) as root:
        root['reach']=watch
        yield

def view(tag,p,q,mm=22):
    cameras.append(bp.cam(tag,world(p),world(q),mm))

def lamp(p,w,energy,dye='fff0cd',depth=None,target=None):
    x,d,z=p
    ob=bp.light('柔光 / '+anchor[-1][:3],world(p),world(target or (x,d,z-2)),
                energy,dye,w,depth or 0)
    if not target:ob.rotation_euler.z=anchor[3]

@contextmanager
def at(x,d,h=0,yaw=0):
    """Apply a local rigid transform directly to the new vertices in a batch."""
    vertices=bp.current.v
    start=len(vertices)
    yield
    c,s=cos(yaw),sin(yaw)
    for i in range(start,len(vertices)):
        u,v,w=vertices[i]
        vertices[i]=(x+c*u-s*v,-d+s*u+c*v,h+w)

def block(x,d,w,b,height=1.08,base=0,yaw=0):
    """Simple box footprint. These are carried in glTF extras, never triangulated."""
    ob=bp.current.obj
    boxes=list(ob.get('blocks',[]))
    boxes.extend(float(v) for v in (x,base+height*.5,d,w,height,b,yaw))
    ob['blocks']=boxes

def surface(x,d,z,w,b,dye,yaw=0,tilt=pi/2):
    """A floor or wall panel with an independent UV rectangle for diffuse baking."""
    p=[(x+i*w*cos(yaw)/2-j*b*sin(tilt)*sin(yaw)/2,
        d-i*w*sin(yaw)/2-j*b*sin(tilt)*cos(yaw)/2,z+j*b*cos(tilt)/2)
        for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    key=bp.current.name
    receivers.append((key,len(bp.current.f),w,b))
    add(p,[(3,2,1,0)],'='+dye,[(0.,0.),(1.,0.),(1.,1.),(0.,1.)])

def panel(key,x,d,h,w,t,paint,edge=brass,depth=.082,lit=False,r=.057):
    plate(x,d-depth*.5,h,w+.116,t+.107,depth,edge,r,.008)
    plate(x,d-.006,h,w+.045,t+.037,.037,paint,r*.66,.006)
    decal(key,x,d+.014,h,w,t,lit=lit)

def print_flat(key,x,d,h,w,b,a=0):
    with at(x,d,h,a):
        decal(key,0,0,0,w,b,pi/2,False)

def turn_clock(x,d,h,r,paint=green):
    with at(x,d,h):
        disc(0,0,0,r,.112,paint,48,.012)
        torus(0,.056,0,r*.91,.024,brass,'d',48)
        disc(0,.059,0,r*.87,.007,ivory,48)
        for i,a in enumerate(angles(60)):
            lo=r*(.68 if i%5==0 else .78)
            rod((lo*sin(a),.067,lo*cos(a)),(r*.83*sin(a),.067,r*.83*cos(a)),r*(.032 if i%5==0 else .008),paint,5)
        for a,m,t,col in ((-.95,.56,.027,ink),(1.29,.73,.02,ink),(3.5,.75,.012,coral)):
            rod((-.12*r*sin(a),.078,-.12*r*cos(a)),(r*m*sin(a),.078,r*m*cos(a)),t*r,col)
        disc(0,.089,0,r*.083,.04,brass)

def cabinet(x,d,y,w,b,count,paint,pull=brass):
    with at(x,d,y):
        box(0,0,.091,w-.072,b-.089,.16,ink,.032)
        box(0,0,.48,w,b,.77,paint,.046,.011)
        box(0,0,.889,w+.04,b+.038,.056,milk,.043,.009)
        for i in range(count):
            u=w*((i+.5)/count-.5)
            plate(u,b*.5,.475,w/count-.026,.689,.049,paint,.025,.007)
            for k in sides:rod((u+k*.092,b*.5+.024,.722),(u+k*.092,b*.5+.077,.722),.012,pull)
            rod((u-.104,b*.5+.077,.722),(u+.104,b*.5+.077,.722),.014,pull)

def plant(x,d,y,s=1,col=ivory):
    with at(x,d,y):
        lathe((0,0,0),[(r*s,t*s) for r,t in ((.22,0),(.23,.068),(.27,.092),(.36,.60),(.372,.65),(.33,.68))],col)
        cyl(0,0,.68*s,.307*s,.018*s,nut)
        torus(0,0,.61*s,.364*s,.015*s,brass,'h')
        for i in range(15):
            a=i*2.4
            r=(.26+i*.034)*s
            top=(1.78-.054*i)*s
            rows=[]
            for j in range(9):
                t=j/8
                q=r*t**1.33
                z=s*.67+(top-s*.67)*t+.31*s*sin(t*pi)
                w=.156*s*sin(pi*(.002+t*.99))**.65
                rows.append([(q*cos(a)-u*w*sin(a),q*sin(a)+u*w*cos(a),z-w*.24*abs(u)) for u in (-1,0,1)])
            pts=[p for row in rows for p in row]
            fs=[(j,j+1,j+4,j+3) for j in range(24) if j%3!=2]
            leaf=('296646','30845b','60a657','82b95d')[i%4]
            add(pts,fs,leaf)
            add(pts,[f[::-1] for f in fs],leaf)
    block(x,d,.61*s,.61*s,.8*s,y)

def cup(x,d,h,tint=ivory):
    lathe((x,d,h),[(.037,0),(.048,.114),(.045,.117),(.041,.11),(.037,.017)],tint,n=16)
    torus(x,d,h+.083,.045,.003,teal,'h',16,5)
    cyl(x,d,h+.025,.035,.003,'97624b')

def skirting(x,d,length,yaw,paint,trim,top=.98,y=0):
    with at(x,d,y,yaw):
        box(0,0,top/2,length-.012,.064,top-.02,paint)
        box(0,.019,.073,length,.087,.146,trim)
        box(0,.018,top,length,.085,.056,trim)
        box(0,.067,top+.042,length-.008,.066,.028,ivory)
