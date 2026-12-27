"""Rooftops authored in the coordinate frame of each lot (+Z towards the shopfront).
Rebuilt by build_city_blocks.py. No extra collision, no copy of the legacy signs.
"""
from math import cos, sin, pi, tau, ceil
from random import Random

import numpy as np

from block_geometry import Geometry, Export
from matchmaking_rink import disk, arc, stroke, tube, ribbon_beam

CREAM, IVORY, OCHRE, RED = 'ef6dfac','efff6dc','ee5a03a','ece4837'
PINE, IRON, BRONZE, DEEP = 'e24696d','b254957','bac7951','e143b49'
OAK, LINEN, MILK, SOIL = 'w9c5c36','pf6ebcf','lfff1bf','p4d3a2e'
TERRA, MINT, SUN, BLUE = 'sb86c49','e68c3b5','effc654','e39789c'


def planter(g,x,y,z,w,seed):
    rng=Random(seed)
    g.box(x,y,z,w,.32,.64,TERRA,r=.095)
    g.box(x,y+.282,z,w+.08,.096,.72,'sdf9a6a',r=.09)
    g.box(x,y+.36,z,w-.12,.04,.54,SOIL,r=.07)
    for j in range(int(w*2.7)):
        u=x-w*.42+w*.84*(j+.5)/int(w*2.7)
        v=z+rng.uniform(-.14,.14)
        lift=rng.uniform(.65,1.18)
        for k in range(9):
            a=k*2.4+u
            h=lift*rng.uniform(.31,.77)
            d=rng.uniform(.22,.46)
            t=rng.uniform(.08,.154)
            mid=(u+d*.53*cos(a),y+.39+h*.74,v+d*.53*sin(a))
            tip=(u+d*cos(a),y+.39+h*.88,v+d*sin(a))
            for s in (-1,1):
                p=(mid[0]+s*t*sin(a),mid[1]-.083,mid[2]-s*t*cos(a))
                col=('p275c3f','p40764c','p70a14d','p95ae54')[rng.randrange(4)]
                g.face([(u,y+.365,v),mid,p],col)
                g.face([mid,tip,p],col)
        if j%2:
            g.post(u,v,.107,y+.39+lift*.34,.129,'pff8466' if seed%2 else 'pffbc36',sides=6,top=.144)


def guard(g,x,y,z,w,d,trim):
    for side in (-1,1):
        for a,b in [((x-w/2,z+side*d/2),(x+w/2,z+side*d/2)),
                    ((x+side*w/2,z-d/2),(x+side*w/2,z+d/2))]:
            length=abs(b[0]-a[0])+abs(b[1]-a[1])
            g.span(a,b,y,.15,.155,trim)
            g.span(a,b,y+.84,.076,.097,IRON)
            g.span(a,b,y+.64,.039,.05,BRONZE)
            count=ceil(length/1.55)
            for i in range(count+1):
                if a[0]==b[0] and i in (0,count):
                    continue
                g.post(a[0]+i*(b[0]-a[0])/count,a[1]+i*(b[1]-a[1])/count,
                       .044,y+.138,.757,IRON,sides=6)


def terrace(g,x,y,z,w,d,color,canvas):
    g.box(x,y,z,w,.105,d,OAK,r=.08)
    for j in range(1,round(d/.23)):
        g.box(x,y+.103,z+d*(j/round(d/.23)-.5),w-.04,.009,.015,'w614934')
    y+=.106
    for s in (-1,1):
        u=x+s*(w/2-.21)
        for v in (z-d/2+.25,z+d/2-.25):
            g.box(u,y,v,.118,2.39,.118,PINE)
            g.box(u,y,v,.206,.27,.206,BRONZE)
            g.box(u,y+2.13,v,.202,.214,.202,CREAM)
            tube(g,(u,y+1.84,v),(u-.53*s,y+2.35,v),.052,IRON,6)
        g.box(x,y+2.28,z+s*(d/2-.25),w+.23,.164,.162,PINE)
        g.box(u,y+2.39,z,.14,.145,d+.24,OAK)
    for j in range(11):
        g.box(x+(j-5)*w*.10,y+2.506,z,.117,.109,d+.36,CREAM)
    if canvas:
        # Soft striped canvas, rolled over the front bar with a scalloped valance.
        for i in range(13):
            k=w/13
            u=x+k*(i-6)
            cloth=LINEN if i%2 else color
            path=[(z+d*(j/8-.5),y+2.676-.053*sin(j*pi/8)) for j in range(9)]
            ribbon_beam(g,u,k,path,.035,cloth)
            outline=[(u+k*.5*cos(j*pi/8),y+2.555-.127*sin(j*pi/8)) for j in range(8,-1,-1)]
            g.profile(outline+[(u+k*.5,y+2.66),(u-k*.5,y+2.66)],z+d/2,.058,cloth)
    # Bistrot table and two bentwood chairs.
    g.post(x,z,.266,y,.076,IRON)
    g.post(x,z,.069,y+.068,.694,IRON)
    g.post(x,z,.61,y+.738,.086,CREAM,sides=20)
    g.post(x,z,.066,y+.821,.22,color,top=.091)
    for s in (-1,1):
        u=x+s*1.15
        for t in (-1,1):
            v=z+t*.213
            g.box(u-.202*s,y,v,.067,.46,.063,IRON)
            g.box(u+.212*s,y,v,.061,.936,.063,IRON)
        g.box(u,y+.431,z,.59,.078,.55,color,r=.085)
        for h in (.69,.893):
            g.box(u+.212*s,y+h,z,.081,.107,.567,OAK,r=.039)


def lantern(g,x,y,z,w,d,trim,tall=False):
    """A glazed winter garden or a low north-light, complete all round."""
    h=1.62 if tall else .28
    rise=.42+d*.121
    spring=y+h+.205
    g.box(x,y,z,w+.18,.196,d+.18,IRON)
    g.box(x,y+.172,z,w+.27,.103,d+.27,trim)
    g.box(x,y+.259,z,w-.114,.062,d-.114,'p355259')
    if tall:
        planter(g,x,y+.319,z,w-.7,23)
    for s in (-1,1):
        v=z+s*d*.5
        u=x+s*w*.5
        g.box(x,spring-.079,v,w+.17,.129,.128,trim)
        g.box(u,spring-.079,z,.129,.129,d+.15,trim)
        g.face([(x-w*.5,y+.239,v),(x+w*.5,y+.239,v),
                (x+w*.5,spring,v),(x-w*.5,spring,v)],'t8fbdbf')
        g.face([(u,y+.239,z-d*.5),(u,y+.239,z+d*.5),(u,spring,z+d*.5),
                (u,spring+rise,z),(u,spring,z-d*.5)],'t91bfcf')
        g.face([(x-w*.5,spring,v),(x+w*.5,spring,v),
                (x+w*.5,spring+rise,z),(x-w*.5,spring+rise,z)],'t76c5d6')
        for i in (-1,0,1):
            g.box(u,y+.242,z+i*d*.25,.075,h-.029+rise*(1-abs(i)*.5),.066,IRON)
        count=ceil(w/.97)
        for j in range(count+1):
            a=x+w*(j/count-.5)
            g.box(a,y+.236,v,.082,h-.009,.078,IRON)
            tube(g,(a,spring,v),(a,spring+rise,z),.061 if j in (0,count) else .039,trim,6)
    g.box(x,spring+rise-.039,z,w+.19,.112,.155,BRONZE)


def rotunda(g,x,y,z,r,trim):
    # The curved end of a corner room is structural, including its parapet.
    # No second opaque white disk sitting on top.
    g.post(x,z,r+.397,y-.228,.309,trim,sides=40)
    g.post(x,z,r+.442,y+.075,.068,IVORY,sides=40)
    g.post(x,z,r+.368,y+.14,.085,IRON,sides=40)
    g.post(x,z,r+.258,y+.218,.051,'rabafa4',sides=40)
    for j in range(24):
        a,b=tau*j/24,tau*(j+1)/24
        p=(x+(r+.09)*cos(a),z+(r+.09)*sin(a))
        q=(x+(r+.09)*cos(b),z+(r+.09)*sin(b))
        g.post(*p,.043,y+.26,.635,IRON,sides=6)
        g.span(p,q,y+.838,.067,.096,BRONZE)
        g.span(p,q,y+.585,.043,.039,trim)
    # Radiating slats converge on a small weather cap.
    for j in range(12):
        a=tau*j/12
        g.span((x+.27*cos(a),z+.27*sin(a)),(x+(r-.29)*cos(a),z+(r-.29)*sin(a)),
               y+.266,.021,.077,'sdfd2b7')
    g.post(x,z,.46,y+.26,.09,BRONZE,sides=16,top=.27)


# Except for the colour and actual dimensions, the designs are authored per address.
AWNING = {13,16,31,37,47,53,101,105}
PERGOLA = {11,27,34,43,48,102}
GLASSHOUSE = {18,32,38,49,58,104}
BEARINGS = {9,12,15,33,45}


def furnish(i,w,d,color,bend=0):
    g=Geometry()
    side=-1 if bend>0 else 1 if bend<0 else (1 if i%2 else -1)
    # Anchor on the straight half of the parapet, outside the round bay.
    x=side*(w*.241 if bend else w*.143)
    z=-d*.107
    if i in AWNING or i in PERGOLA:
        if not bend:
            guard(g,0,0,0,w-1.43,d-1.43,color)
        width=min(6.9,w*(.38 if bend else .50))
        depth=min(4.43,d*.42)
        terrace(g,x,0,z,width,depth,color,i in AWNING)
        planter(g,x,0,z+depth*.5+.69,width*.82,i)
        if not bend:
            planter(g,-side*w*.313,0,d*.29,min(3.5,w*.22),i+4)
            if w>13:
                lantern(g,-side*w*.31,0,-d*.171,w*.21,min(d*.33,3.63),PINE)
    elif i in GLASSHOUSE:
        if i==104:
            guard(g,0,0,0,w-1.43,d-1.43,IRON)
        lantern(g,x,0,z,min(w*(.39 if bend else .48),7.9),min(d*.38,4.58),color,True)
        planter(g,x,0,z+min(d*.19,2.29)+.69,min(w*.33,4.7),i)
    elif i in BEARINGS:
        # The live bearing positions come from build_festa_rails.py. Keep
        # the centre clear, put only a low service light at the rear.
        lantern(g,side*w*.264,0,-d*.313,w*.216,min(2.5,d*.18),IRON)
    else:
        z=-d*.19
        lantern(g,x,0,z,min(7.,w*.40),min(3.15,d*.29),PINE)
        if not bend and d>10:
            lantern(g,x,0,-z,min(7.,w*.4),min(3.15,d*.29),PINE)
    return g


class Rooftops:
    def __init__(self,zones):
        self.model=Export(zones/'zone_apartments.glb')
        self.dest=zones.parent/'modules/roof_gardens.glb'

    def add(self,n,center,w,d,i,color,bend=0):
        g=furnish(i,w,d,color,bend)
        doc=self.model
        prims=[]
        for kind,s in g.surfaces.items():
            p=np.asarray(s.xyz)
            assert np.max(abs(p[:,0]))<w/2 and np.max(abs(p[:,2]))<d/2,(i,w,d)
            prims.append(doc.primitive(p,s.normals,s.indices,doc.mats[kind],s.colors))
        mesh=doc.add('meshes',{'name':n['name'],'primitives':prims})
        rot=n.get('rotation',[0,0,0,1])
        c,s=1-2*rot[1]**2,2*rot[1]*rot[3]
        pos=np.array(n.get('translation',[0]*3))+np.array(center)@np.array([[c,0,-s],[0,1,0],[s,0,c]])
        obj=doc.add('nodes',{'name':'Roof · '+n['name'],'translation':pos.tolist(),'rotation':rot,'mesh':mesh})
        doc.out['scenes'][0]['nodes'].append(obj)

    def save(self):
        # Take the highest actual roof surface from each apartment mesh.
        doc=self.model
        for i,(name,mat,color) in enumerate([
            ("小巷 · 柠檬黄 · 街屋","HButter",PINE),("岸上 · 8 号住宅","HIvory",BLUE),
            ("水阶北 · 青瓷 · 街屋","HSky",PINE),("岸上 · 7 号住宅","HIvory",RED),
            ("水阶南 · 冰橙 · 街屋","HPeach",RED)],101):
            n=doc.nodes[name]
            parts=doc.old["meshes"][n["mesh"]]["primitives"]
            p=next(p for p in parts if doc.old["materials"][p["material"]]["name"]==mat)
            a=doc.read(p['attributes']['POSITION'])
            roof=a[a[:,1]>a[:,1].max()-.003]
            w,_,d=np.ptp(roof,axis=0)
            self.add(n,(roof.min(0)+roof.max(0))*.5,float(w),float(d),i,color)
        doc.save(self.dest)
