"""Build the little riverside terrace in lot 17's local space. Run with Python + NumPy."""
from math import sin, cos, pi, tau, radians
from pathlib import Path
from random import Random
import numpy as np
from block_geometry import Export, Geometry

MODULE = Path(__file__).resolve().parents[1] / 'godot/assets/modules/river_terrace.glb'
CREAM, GREEN, WOOD, BRASS = 'pffedcd', 'e1f6462', 'wbe7541', 'bc49151'
MINT, CORAL = 'p359f97', 'pdc6851'


def rod(g, a, b, r, dye, sides=6):
    a, b = np.array(a), np.array(b)
    direction = b-a
    axis = np.array([0, 1, 0]) if abs(direction[1]) < np.linalg.norm(direction)*.95 else np.array([1, 0, 0])
    u = np.cross(direction, axis)
    u *= r/np.linalg.norm(u)
    v = np.cross(u, direction)/np.linalg.norm(direction)
    offsets = [u*cos(tau*i/sides)+v*sin(tau*i/sides) for i in range(sides)]
    g.loft([a+t for t in offsets], [b+t for t in offsets], dye)


def parasol(dye):
    g = Geometry()
    g.post(0,0,.028,.71,2.19,WOOD)
    g.post(0,0,.049,1.89,.13,BRASS)
    g.post(0,0,.079,2.795,.078,BRASS,top=.041)
    # Ten canvas gores, with a bowed hem and a small contrasting braid.
    for i in range(10):
        paint = dye if i%2 == 0 else CREAM
        a, b = tau*i/10, tau*(i+1)/10
        def pt(t, r, h):
            return (r*((1-t)*cos(a)+t*cos(b)),h,r*((1-t)*sin(a)+t*sin(b)))
        rod(g, (0,1.98,0), pt(0,.83,2.59),.013,BRASS)
        rod(g, (0,2.76,0), pt(0,1.59,2.286),.014,WOOD)
        for j in range(6):
            def seam(t):
                dip = sin(pi*t)
                low = 2.174-.104*dip
                return [pt(t,.054,2.806),pt(t,.83,2.616-.023*dip),pt(t,1.62,2.303-.025*dip),
                        pt(t,1.623,low+.029),pt(t,1.624,low)]
            left, right = seam(j/6), seam((j+1)/6)
            for k in range(4):
                g.face([left[k],right[k],right[k+1],left[k+1]],paint if k<3 else 'pd6a253')
    return g


def bistro():
    g = Geometry()
    # Round stone top on a turned enamel foot, with two paper sodas.
    for y,r,h,top,paint in [(0,.303,.05,.284,GREEN),(.05,.23,.07,.115,GREEN),(.12,.105,.055,.063,BRASS),
                            (.175,.061,.406,.061,GREEN),(.581,.071,.112,.246,GREEN),
                            (.693,.484,.035,.491,BRASS),(.728,.491,.042,.477,'sf8e6c8')]:
        g.post(0,0,r,y,h,paint,sides=28,top=top)
    for s in (-1,1):
        x,z = .288*s,.082*s
        g.post(x,z,.069,.77,.007,GREEN, sides=16)
        g.post(x,z,.042,.777,.154,CORAL if s<0 else MINT, sides=16,top=.057)
        g.post(x,z,.055,.825,.033,CREAM, sides=16)
        g.post(x,z,.061,.931,.014,CREAM, sides=16)
        rod(g,(x,.94,z),(x+s*.026,1.047,z-.025),.006,GREEN)
    g.post(0,0,.47,0,.78,None,True,12)
    g.post(0,0,.048,.78,1.96,None,True,8)
    return g


def chair():
    g = Geometry()
    for s in (-1,1):
        for f in (-1,1):
            rod(g,(s*.201,.007,f*.197),(s*.142,.43,f*.142),.021,GREEN)
        rod(g,(s*.139,.4,-.145),(s*.21,.872,-.171),.019,GREEN)
    g.post(0,0,.23,.399,.041,GREEN, sides=20)
    g.post(0,0,.213,.44,.032,WOOD, sides=20)
    for y in (.668,.812):
        points = [(.251*sin(a*.18),-.251*cos(a*.18)) for a in range(-5,6)]
        for a,b in zip(points,points[1:]):
            g.span(a,b,y,.091,.027,WOOD)
    g.post(0,0,.241,0,.864,None,True,8)
    return g


def planter():
    g = Geometry()
    for s in (-1,1):
        g.box(s*1.02,0,0,.36,.094,.51,GREEN,r=.046)
    g.box(0,.087,0,2.78,.45,.646,CREAM,r=.17)
    g.box(0,.163,0,2.79,.038,.659,GREEN,r=.17)
    g.box(0,.483,0,2.824,.089,.69,GREEN,r=.178)
    g.box(0,.57,0,2.59,.018,.485,'p493d2b',r=.11)
    g.box(0,0,0,2.78,.575,.65,None,True,r=.115)
    rng=Random(771)
    for i in range(16):
        x,z=(i-7.5)*.152,(-1)**i*.081
        for j in range(10):
            a=tau*j/10+rng.uniform(-.17,.17)
            h=rng.uniform(.144,.35)
            l=rng.uniform(.145,.35)
            def tip(f,y,t=0):
                return (x+f*l*cos(a)-t*sin(a),.582+h*y,z+f*l*sin(a)+t*cos(a))
            dye=rng.choice(['p2e7151','p488553','p72a34d','p86aa5c'])
            g.face([tip(0,0),tip(.57,1,.063),tip(1,.82),tip(.57,1,-.063)],dye)
        y=.81+rng.uniform(.02,.17)
        rod(g,(x,.585,z),(x,y,z),.009,'p387845',5)
        color=rng.choice(['pe65343','pffad5b','pfff5dc','pff7563'])
        for j in range(6):
            a=tau*j/6
            g.face([(x,y,z),(x+.058*cos(a-.57),y+.014,z+.058*sin(a-.57)),
                    (x+.091*cos(a),y+.044,z+.091*sin(a)),(x+.058*cos(a+.57),y+.014,z+.058*sin(a+.57))],color)
        g.post(x,z,.029,y,.027,'effb931',sides=7,top=.021)
    return g


def build():
    glb=Export(MODULE.parents[1]/'zones/zone_houses_base.glb')
    meshes={}
    def register(name,geo):
        parts=[]
        for k,s in geo.surfaces.items():
            parts.append(glb.primitive(s.xyz,s.normals,s.indices,glb.mats[k],s.colors))
        display=glb.add('meshes',{'name':name,'primitives':parts})
        collision=None
        if geo.body.indices:
            s=geo.body
            collision=glb.add('meshes',{'name':name+' solid','primitives':[
                glb.primitive(s.xyz,s.normals,s.indices,glb.mats['c'])]})
        meshes[name]=display,collision

    def place(name,x,z,angle=0):
        mesh,collision=meshes[name]
        number=len(glb.out['scenes'][0]['nodes'])
        tag=f'{name} {number:02}'
        a=radians(angle)*.5
        transform={'translation':[x,0,z], 'rotation':[0,sin(a),0,cos(a)]}
        for index,suffix in [(mesh,''),(collision,'-colonly')]:
            if index is not None:
                node=glb.add('nodes',dict(transform,mesh=index,name=tag+suffix))
                glb.out['scenes'][0]['nodes'].append(node)

    register('Mint',parasol(MINT))
    register('Coral',parasol(CORAL))
    register('Soda',bistro())
    register('Bentwood',chair())
    register('Windowbox',planter())
    for x,z,turn,cloth in [(-8.45,12.58,22,'Mint'),(-4.68,15.04,-12,'Coral'),
                           (4.75,14.43,8,'Mint'),(8.59,12.47,-27,'Coral')]:
        place('Soda',x,z,turn)
        place(cloth,x,z,turn+13)
        for side in (-1,1):
            angle=90*side+turn+9
            reach=.812 if side<0 else .923
            place('Bentwood',x-sin(radians(angle))*reach,z-cos(radians(angle))*reach,angle+5*side)
    for s in (-1,1):
        place('Windowbox',s*10.42,13.46,s*90)
        place('Windowbox',s*6.85,17.56-s*.23,s*2)
    glb.save(MODULE)


if __name__=='__main__':
    build()
