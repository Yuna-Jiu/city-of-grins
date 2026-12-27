"""Festival fair, built from the same palette as the city's arcades.
Units: metres. Plots use (east,north), local +Z is the open side of each stand.
Rebuild with Python and NumPy, then let Godot import festival_streets.glb.
"""
from pathlib import Path
from math import sin,cos,pi,tau,radians,sqrt
from block_geometry import Geometry,Export
from build_river_terrace import rod

ASSETS=Path(__file__).resolve().parents[1]/'godot/assets'
IV='pfff0ce'
RED='edc4940'
PEACH='pf78b64'
TEAL='e14948e'
INK='e124855'
GOLD='ef6ac28'
BRASS='bc49454'
OAK='wbc7240'
LEMON='pffd25c'
JADE='p66c6ad'
ROSE='ef97979'
MILK='efff7df'
OPAL='lfff2c0'
BERRY='eb13641'
CLOTH=['pd7483d','p1c9996','pf3af2c']


def oval(g,p,r,dye,steps=9,layers=6):
    x,y,z=p
    u,v,w=r
    rings=[]
    for j in range(layers+1):
        a=pi*(j/layers-.5)
        rr=max(.013,cos(a))
        rings.append([(x+u*rr*cos(tau*i/steps),y+v*sin(a),z+w*rr*sin(tau*i/steps)) for i in range(steps)])
    # Taper to a point, with single triangles at the poles.
    for j in range(steps):
        g.face([(x,y-v,z),rings[1][j-1],rings[1][j]],dye)
        g.face([(x,y+v,z),rings[-2][j],rings[-2][j-1]],dye)
    for l,h in zip(rings[1:-1],rings[2:-1]):
        g.loft(l,h,dye,caps=False)


def disc(g,x,y,z,r,t,dye,sides=24):
    g.profile([(x+r*cos(tau*i/sides),y+r*sin(tau*i/sides)) for i in range(sides)],z,t,dye)


def flower(g,x,y,z,r):
    disc(g,x,y,z,r,.12,BRASS)
    disc(g,x,y,z+.066,r*.91,.053,RED)
    for i in range(10):
        a=tau*i/10
        pts=[(x+r*(b*cos(a)-c*sin(a)),y+r*(b*sin(a)+c*cos(a)))
             for b,c in ((.13,0),(.46,-.106),(.74,-.112),(.8,0),(.74,.112),(.46,.106))]
        g.profile(pts,z+.103,.04,MILK)
    disc(g,x,y,z+.133,.205*r,.065,GOLD,14)


def canopy(g,w,d,y,dye,count,heft):
    # Bent canvas over arched ribs. A scallop per stripe with gold tape.
    half=d*.5
    for j in range(count):
        l,r=w*(j/count-.5),w*((j+1)/count-.5)
        color=IV if j%2 else dye
        def line(x,t):
            return (x,y+heft*(1.0-t*t),t*half)
        for i in range(10):
            t=-1+i*.2
            g.face([line(l,t),line(l,t+.2),line(r,t+.2),line(r,t)],color)
        for side in (-1,1):
            def hem(i):
                u=i/6
                return (l+u*(r-l),y-.158-.143*sin(pi*u),side*half)
            for i in range(6):
                a,b=hem(i),hem(i+1)
                c=(a[0],a[1]+.04,a[2])
                e=(b[0],b[1]+.04,b[2])
                g.face([a,b,e,c],GOLD)
                g.face([c,e,(e[0],y,e[2]),(c[0],y,c[2])],color)
    for sign in (-1,1):
        x=sign*w*.5
        for i in range(10):
            a=i*.2-1
            p,q=line(x,a),line(x,a+.2)
            g.face([(x,y-.11,p[2]),p,q,(x,y-.11,q[2])],dye)
            rod(g,p,q,.031,BRASS)
        g.box(0,y-.15,sign*(half-.08),w-.06,.127,.12,INK)
        for j in range(count):
            oval(g,((j+.5-count*.5)*w/count,y-.244,sign*(half-.108)),(.066,.076,.066),OPAL,6,4)


def balloons(g,x,y,z,scale):
    for i,(dx,h,dz,color) in enumerate([(-.43,1.56,.09,RED),(.41,1.7,-.08,TEAL),(.02,2.13,-.21,GOLD),
                                         (.02,1.49,.34,ROSE),(-.29,1.21,-.32,JADE),(.4,1.18,.22,LEMON)]):
        a,b,c=x+dx*scale+.87,y+h*scale,z+dz*scale+.21
        rod(g,(x,y,z),(a,b-.33*scale,c),.011,IV,4)
        oval(g,(a,b,c),(.297*scale,.375*scale,.297*scale),color,10)
        g.post(a,c,.05*scale,b-.421*scale,.075*scale,color,sides=6,top=.021)
        oval(g,(a-.088*scale,b+.19*scale,c+.218*scale),(.049*scale,.054*scale,.036*scale),MILK,6,4)


def cart(kind):
    g=Geometry()
    tone=[RED,TEAL,GOLD][kind]
    g.box(0,.35,0,2.76,.74,1.39,tone,r=.14)
    g.box(0,.428,0,2.79,.072,1.41,BRASS,r=.14)
    g.box(0,1.055,0,3.06,.108,1.68,IV,r=.125)
    g.box(0,1.072,0,3.084,.042,1.705,BRASS,r=.133)
    g.box(0,0,0,2.84,1.16,1.6,None,True,r=.14)
    for s in (-1,1):
        x=s*1.18
        for f in (-1,1):
            g.post(x,.56*f,.038,1.14,1.58,BRASS,sides=8)
            g.post(x,.56*f,.074,1.15,.16,INK,sides=8)
            z=f*.756
            disc(g,x,.399,z,.398,.111,INK)
            disc(g,x,.399,z+.069*f,.334,.045,IV)
            disc(g,x,.399,z+.095*f,.27,.024,tone)
            for i in range(5):
                a=pi*i/5
                dx,dy=.283*cos(a),.283*sin(a)
                rod(g,(x-dx,.399-dy,z+f*.117),(x+dx,.399+dy,z+f*.117),.012,IV,5)
            disc(g,x,.399,z+.132*f,.08,.047,BRASS,12)
        if s==1:
            flower(g,0,.754,.715,.297)
        else:
            disc(g,0,.754,-.715,.285,.06,IV)
    canopy(g,3.48,2.29,2.71,CLOTH[kind],9,.539)
    g.box(0,1.16,-.367,2.16,.315,.538,OAK,r=.031)
    g.box(0,1.17,.291,2.25,.102,.567,INK,r=.04)
    for i in range(9):
        x=(i-4)*.235
        color=[RED,TEAL,GOLD,ROSE,JADE][(i+kind)%5]
        if kind==0:
            top=1.83+.13*(i%2)
            rod(g,(x,1.467,-.36),(x,top,-.36),.015,IV)
            disc(g,x,top,-.36,.135,.07,color,14)
            disc(g,x,top,-.318,.089,.019,MILK,12)
            disc(g,x,top,-.3,.048,.031,color,10)
        elif kind==1:
            g.post(x,-.354,.086,1.475,.282,color,sides=9)
            g.post(x,-.354,.064,1.75,.084,BRASS,sides=8,top=.039)
            g.post(x,-.354,.09,1.56,.086,IV,sides=9)
        else:
            g.box(x,1.475,-.37,.194,.235+.12*(i%2),.241,color)
            g.box(x,1.48,-.37,.048,.242+.12*(i%2),.254,IV)
        for j in (0,1):
            oval(g,(x,1.33,.18+.234*j),(.107,.091,.102),[GOLD,PEACH,RED,LEMON][(i//3+j)%4],6,3)
    # Curved rim and upright glass shield over the front trays.
    for edge in (-1,1):
        g.post(1.074*edge,.607,.019,1.25,.339,BRASS,sides=6)
    g.box(0,1.582,.605,2.202,.031,.048,BRASS)
    g.box(0,1.27,.605,2.13,.312,.012,'tbbf8f0')
    if kind!=1:
        balloons(g,1.59,1.173,.55,1.23)
    return g

def stand():
    g=Geometry()
    canopy(g,9.54,4.52,3.64,CLOTH[0],15,.93)
    for s in (-1,1):
        for j in (-1,1):
            x,z=4.24*s,1.85*j
            g.post(x,z,.086,0,3.84,INK,sides=10)
            g.post(x,z,.147,.18,.15,BRASS)
            g.post(x,z,.192,0,.197,TEAL)
            g.post(x,z,.156,3.3,.368,BRASS,top=.253)
            g.post(x,z,.141,0,3.6,None,True,8)
            rod(g,(x,2.65,z),(x-s*.763,3.54,z),.045,BRASS)
            rod(g,(x,2.65,z),(x,3.81,z-j*.87),.045,BRASS)
        g.box(0,3.33,2.284*s,9.46,.125,.103,BRASS)
    flower(g,0,3.576,2.32,.666)
    for x in (-3.44,-2.32,2.32,3.44):
        disc(g,x,3.34,2.351,.096,.04,OPAL,10)
    for j in range(2):
        y=.12+j*.337
        z=.686-j*1.746
        g.box(0,0,z,8.072,y,1.744,TEAL,r=.06)
        g.box(0,y-.048,z,8.108,.055,1.742,OAK,r=.05)
        g.box(0,0,z,8.1,y+1.006,1.57,None,True,r=.07)
        for k in range(9):
            x=(k-4)*.865
            color=[RED,JADE,GOLD,JADE,RED][(k+j)%5]
            for s in (-1,1):
                for a in (-1,1):
                    rod(g,(x+.288*s,y,z+.268*a),(x+.288*s,y+.472,z-.206*a),.026,INK)
                rod(g,(x+.29*s,y+.392,z-.215),(x+.29*s,y+1.014,z-.338),.023,INK)
                g.box(x+.322*s,y+.642,z,.071,.045,.48,OAK)
                rod(g,(x+.322*s,y+.356,z+.157),(x+.322*s,y+.653,z+.157),.023,INK)
            g.box(x,y+.439,z,.579,.086,.484,color,r=.039)
            g.box(x,y+.681,z-.294,.576,.349,.087,color,r=.043)
            g.box(x,y+.978,z-.294,.588,.047,.098,IV,r=.047)
            if j==0:
                g.post(x+.322,z+.143,.051,y+.687,.178,RED if k%2 else TEAL,top=.069)
                g.post(x+.322,z+.143,.073,y+.865,.019,MILK)
                rod(g,(x+.322,y+.88,z+.143),(x+.36,y+.994,z+.142),.009,INK)
    return g


def grove(tops):
    g=Geometry()
    # An island of cut stone, planting, and short wooden seats at two ends.
    for y,h,w,d,c in [(0,.39,6.32,2.64,'sf2dfbf'),(.08,.076,6.37,2.69,TEAL),
                       (.37,.097,6.46,2.78,IV),(.46,.035,6.1,2.47,'p67452f')]:
        g.box(0,y,0,w,h,d,c,r=d*.488)
    g.box(0,0,0,6.36,.62,2.79,None,True,r=1.3)
    for k in (-1,1):
        for i in range(4):
            g.box(0,.483,k*(1.12+.129*i),2.34,.081,.113,OAK,r=.027)
        for x in (-.84,.84):
            g.box(x,.15,k*1.32,.124,.347,.366,INK)
    # Tree visuals live in the nursery; only retain the original trunk proxies.
    for x,top in zip((-1.643,1.643),tops):
        g.post(x,0,.158,.47,top-.47,None,True,7)
    return g


def arcade():
    """An open-sided span in the tradition of seaside festival illuminations."""
    g=Geometry()
    def curve(t,lower=0):
        return (4.58*t,4.8+2.38*(1.0-t*t)-lower,0)
    for s in (-1,1):
        x=s*4.58
        for r,y,h,tone in [(.39,0,.277,INK),(.288,.277,.642,TEAL),(.317,.919,.092,BRASS),
                           (.123,1.011,3.71,INK),(.226,4.405,.374,TEAL),(.269,4.779,.111,BRASS)]:
            g.post(x,0,r,y,h,tone,sides=10)
        g.post(x,0,.344,0,4.83,None,True,9)
        oval(g,(x,5.04,0),(.21,.224,.21),OPAL)
        rod(g,(x,3.15,0),(x-1.84*s,5.774,0),.053,BRASS,6)
        g.box(x+.43*s,2.28,0,.624,1.9,.066,RED if s==1 else TEAL)
        g.box(x+.432*s,4.223,0,1,.091,.087,BRASS)
        for d in [-1,1]:
            g.box(x+.43*s,2.459,d*.041,.642,.042,.017,IV)
            disc(g,x+.43*s,3.596,d*.039,.216,.031,MILK,12)
            disc(g,x+.43*s,3.596,d*.068,.123,.034,GOLD,10)
    for i in range(24):
        t=i/12.0-1
        u=t+1/12
        a,b,c,d=curve(t),curve(u),curve(u,.39),curve(t,.39)
        g.profile([p[:2] for p in (d,c,b,a)],0,.162,TEAL if i%4<2 else INK)
        rod(g,a,b,.062,BRASS,6)
        rod(g,d,c,.052,BRASS,6)
        v,y,z=curve((t+u)*.5,.195)
        disc(g,v,y,0,.084,.235,OPAL,8)
        if i%2==0 and 2<i<21:
            h=.55 if i%4==0 else .831
            rod(g,(v,y-.205,0),(v,y-h,0),.017,INK,5)
            oval(g,(v,y-h-.157,0),(.196,.269,.196),[RED,GOLD,TEAL,IV][(i//2)%4],8,5)
    flower(g,0,7.025,.14,.77)
    disc(g,0,7.025,-.123,.731,.102,RED)
    disc(g,0,7.025,-.191,.396,.084,IV)
    return g

def build():
    out=Export(ASSETS/'zones/zone_houses_base.glb')
    parts={}
    def register(name,g):
        items=[out.primitive(s.xyz,s.normals,s.indices,out.mats[k],s.colors)
               for k,s in g.surfaces.items()]
        display=out.add("meshes",{"name":name,"primitives":items})
        collision=None
        body=g.body
        if body.indices:
            collision=out.add("meshes",{"name":name+" solid","primitives":[
                out.primitive(body.xyz,body.normals,body.indices,out.mats["c"])]})
        parts[name]=(display,collision)

    def place(name,x,n,angle=0):
        a=radians(angle)*.5
        number=len(out.out["scenes"][0]["nodes"])
        pose=dict(translation=[x,2,-n],rotation=[0,sin(a),0,cos(a)])
        for mesh,suffix in zip(parts[name],["","-colonly"]):
            if mesh is None: continue
            node=out.add("nodes",dict(pose,name=f"{name} {number:02}{suffix}",mesh=mesh))
            out.out["scenes"][0]["nodes"].append(node)

    for i,name in enumerate(['Candy','Soda','Gifts']):
        register(name,cart(i))
    register('Tribune',stand())
    register('Laurel',grove((4.0200667,4.17746)))
    register('Citrus',grove((4.4684677,4.0601754)))
    register('Roses',grove((1.21,1.21)))

    register('Lanterns',arcade())
    for x,n,angle in [(56.91,451.19,6),(59.96,482.18,5),(-64.71,435.0,1),(-63.1,456.05,0),
                      (18.21,248.05,0),(65.24,321.93,-2)]:
        place('Lanterns',x,n,angle)

    # Both banks face the sky show; keep the bus and east-west crossings open.
    place('Tribune',-31.82,416.87,114)
    place('Tribune',-32.19,466.93,94)
    place('Laurel',-32.4,406.88,3)
    place('Roses',-30.6,425.91,-13)
    place('Citrus',-30.14,434.95,-12)
    place('Candy',-39.1,466.93,168)
    place('Soda',-44.13,466.98,180)
    place('Roses',-29.55,476.65,88)
    # Candy windows and the line of street carts around the corner.
    place('Candy',38.48,450.28,-52)
    place('Soda',42.15,447.56,-20)
    place('Gifts',29.81,471.54,-62)
    place('Roses',30.67,475.94,-24)
    place('Laurel',47.79,450.12,18)
    place('Candy',62.67,461.63,-80)
    place('Gifts',63.09,466.62,-83)
    place('Soda',63.41,471.38,-88)
    place('Laurel',63.28,477.59,92)
    # West service lane, east arcade and southeast approach.
    for x,n,a in [(-57.85,437.88,-5),(-57,450,83),(-57,462,88),(-73,441,60),
                  (-74,420,88),(-67.64,413,18),(-96,448,15),
                  (-94,414,90),(-60.06,396,84),(-96.8,391,88),
                  (69.51,429,79),(68.22,440,79),(66.41,451,76),(71.11,415,76),
                  (105.43,443,72),(108,431,51),(109,409,77),(105,394,19),
                  (100,371,80),(102,360,-11),(87,323,5),
                  (62.1,316.16,-76),(59.4,306,-65),(58.95,294,-16),
                  (102,308,68),(112,315,35),(108,288,86),(110,249,90)]:
        place('Laurel' if int(n)%2 else 'Citrus',x,n,a)
    for name,x,n,a in [('Candy',-67.45,442.5,86),('Gifts',-67.04,447.5,92),('Soda',-66.67,452.5,97),
                       ('Soda',-78,447,120),('Soda',72.7,434,100),('Gifts',72.15,441,105),
                       ('Soda',97.75,364.2,91),('Candy',97.6,383,78),('Gifts',61.13,299,-65),
                       ('Soda',63.4,305,-71),('Roses',61.85,372,85),('Roses',62.9,363,83)]:
        place(name,x,n,a)
    # Island music court. Avoid all replay and tracking-camera positions.
    place('Laurel',26.23,397.9,66)
    place('Soda',24.08,403.56,-68)
    place('Gifts',22.34,407.93,-73)
    place('Roses',16.43,413.12,7)
    place('Roses',4.64,412.51,2)
    place('Citrus',28.21,381.46,3)
    place('Laurel',13.0,382.85,1)
    # Pier blocks; room for shop doors, crossings and the skating rink.
    for x,n,a in [(-45.8,247.9,88),
                  (-109,247,-9),(-92,249,8),(-88,285,0),(-114,281,0),
                  (-79.4,225,86),(-78.55,233,81),(-45.4,211,7),
                  (5.72,212.5,5),(12.83,253,83),(15.3,269.1,0),
                  (26.3,294.63,78),
                  (58.81,212,8),(72.3,228,90)]:
        place('Citrus' if int(n)%2 else 'Laurel',x,n,a)
    for name,x,n,a in [('Roses',-43.5,292,89),
                       ('Candy',13.75,258.73,93),('Soda',14.1,263.86,94),
                       ('Soda',69.64,216,0),('Gifts',74.2,215.91,5),('Candy',-83.07,248,5)]:
        place(name,x,n,a)
    out.save(ASSETS/'modules/festival_streets.glb')


if __name__=='__main__':
    build()
