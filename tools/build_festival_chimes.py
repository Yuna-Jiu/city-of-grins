"""Small mechanical instruments in existing street planters. Requires NumPy."""
import sys
from math import cos, sin, tau, pi, radians
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from block_geometry import Geometry, Export
from central_arcade import Frame, SIDES, disk, tube, stroke, star, oval, positions
from build_festival_streets import flower

ASSETS = Path(__file__).resolve().parents[1]/'godot/assets'
TEAL, INK, IVORY, RED = 'e148e89','e104b50','effedc8','ed34538'
BRASS, GOLD, EDGE, SHADE, DARK = 'bd79638','bf4bd56','bffe19a','baf5925','b572a1a'
# Existing planter centres, facing the walking lane. Positions use east/north.
# Tuple: (name, x, north, yaw_deg, kind, has_plaque, source_glb_tag)
# Three established celebration sites keep their synchronized countdown plaques.
# Two outer-ring sites (WestWalk on west quay, EastQuay on east outer avenue)
# use compact standalone chime/horn posts with no plaque frame, well spaced (>80m)
# from all existing stands and clear of the central district.
SITES = [
    ('Riverside', -43.50, 292.00,  89, 'double', True,  'roses'),
    ('Rollers',    61.85, 372.00, -95, 'triple', True,  'roses'),
    ('Records',    16.43, 413.12, 187, 'horn',   True,  'roses'),
    ('WestWalk',  -45.40, 211.00,   0, 'double', False, 'bed'),
    ('EastQuay',   58.81, 212.00,   0, 'horn',   False, 'bed'),
]


def cast(g, profile, horn=False):
    """Revolve (distance, radius, finish to next band), including the inside."""
    def loop(d,r,_):
        if horn:
            return [(d,r*cos(i*tau/32),r*sin(i*tau/32)) for i in range(32)]
        return [(r*cos(i*tau/32),d,r*sin(i*tau/32)) for i in range(32)]
    for p,q in zip(profile,profile[1:]):
        g.loft(loop(*p),loop(*q),p[2],caps=False)


def bell(size):
    g=Geometry()
    rows=[(-.025,.036,BRASS),(-.096,.047,GOLD),(-.098,.088,BRASS),
          (-.13,.094,GOLD),(-.147,.147,BRASS),(-.192,.182,GOLD),
          (-.247,.195,BRASS),(-.33,.209,BRASS),(-.397,.238,GOLD),
          (-.426,.264,RED),(-.444,.282,EDGE),(-.462,.306,GOLD),
          (-.471,.317,EDGE),(-.493,.317,SHADE),(-.495,.282,SHADE),
          (-.432,.226,DARK),(-.296,.165,DARK),(-.184,.029,DARK),(-.184,0,None)]
    cast(g,[(d*size,r*size,c) for d,r,c in rows])
    g.post(0,0,.024,-.54*size,.54*size,DARK)
    oval(g,0,-.54*size,0,.058*size,.069*size,.058*size,BRASS,16,8)
    disk(g,0,-.025,0,.058,.125,INK,16)
    disk(g,0,-.025,.069,.032,.022,EDGE,16)
    return g


def trumpet(g):
    # A flare turned slightly towards the promenade, with recessed dark throat.
    h=Frame(g,0,0,-.37,2.445)
    cast(h,[(.17,.044,BRASS),(.304,.05,GOLD),(.46,.076,BRASS),
            (.58,.114,GOLD),(.676,.169,BRASS),(.744,.234,GOLD),
            (.793,.302,EDGE),(.809,.329,GOLD),(.831,.33,EDGE),(.84,.31,BRASS),
            (.798,.267,GOLD),(.728,.186,SHADE),(.59,.103,DARK),(.46,.056,DARK),
            (.4,.0,None)],True)
    stroke(h,[(.25,0,0),(-.52,0,0)]+[(-.52+.134*cos(a),-.134+.134*sin(a),0)
          for a in positions(pi/2,1.5*pi,17)[1:]]+[(.277,-.268,0)]+[
          (.277+.084*cos(a),-.184+.084*sin(a),0) for a in positions(-pi/2,pi/2,12)[1:]]
          +[(-.795,-.1,0)],.036,GOLD,10)
    tube(h,(-.739,-.1,0),(-.838,-.1,0),.054,BRASS,14)
    tube(h,(-.817,-.1,0),(-.863,-.1,0),.078,EDGE,14)
    for x in (-.196,-.07,.056):
        h.post(x,.046,.054,-.339,.402,BRASS)
        h.post(x,.046,.026,.059,.11,GOLD)
        h.post(x,.046,.05,.145,.03,IVORY)
        h.post(x,.046,.06,-.311,.031,EDGE)
        h.post(x,.046,.061,.036,.036,GOLD)
    for x in (-.41,.219):
        tube(h,(x,-.25,0),(x,-.377,0),.029,SHADE)
        h.box(x,-.385,0,.154,.04,.267,BRASS,r=.02)
    g.box(0,2.022,0,1.58,.066,.27,RED,r=.12)
    g.box(0,1.999,0,1.41,.036,.239,EDGE,r=.107)
    for s in SIDES:
        for j in range(3):
            u=s*(.31+.092*j)
            tube(h,(u,.097,.0),(u+s*(.079+j*.049),.309-j*.066,0),.021,GOLD)
    star(h,-.386,-.133,.045,.081,RED)


def frame(kind, has_plaque=True):
    g=Geometry()
    trim=RED if kind=='horn' else TEAL
    if has_plaque:
        # Brackets line up with both spigots of the original daisy plaque.
        g.box(0,.47,0,1.668,.162,.654,INK,r=.21)
        g.box(0,.619,0,1.576,.049,.592,BRASS,r=.203)
        for k in SIDES:
            u=k*.446
            g.post(u,.174,.081,.658,.245,TEAL)
            g.post(u,.174,.091,.83,.053,GOLD)
            g.post(u,0,.061,.64,1.36,INK)
            g.post(u,0,.081,1.905,.099,BRASS)
            g.post(u,0,.081,.66,.087,trim)
            tube(g,(u,.74,0),(u,1.043,.18),.04,BRASS)
            # Gently folded supports behind the enamel sign.
            stroke(g,[(u,.76,0),(k*.784,1.04,0),(k*.784,1.63,0),(u,1.926,0)],.032,BRASS)
        g.box(0,1.006,0,1.524,.059,.168,trim,r=.053)
    else:
        # Compact standalone retro-park pedestal post (no hollow plaque frame!)
        # Rises cleanly out of the center of an outer twin-tree planter bed.
        g.post(0,0,.38,.42,.22,INK)
        g.post(0,0,.33,.64,.10,BRASS)
        g.post(0,0,.22,.74,.24,trim)
        g.post(0,0,.12,.98,.08,GOLD)
        g.post(0,0,.082,1.04,.94,INK)
        g.post(0,0,.115,1.46,.075,BRASS)
        g.post(0,0,.115,1.90,.11,BRASS)
        # Graceful symmetric brass scroll braces supporting the upper beam / horn deck
        for k in SIDES:
            stroke(g,[(0,1.36,0),(k*.34,1.54,0),(k*.54,1.82,0),(k*.46,1.98,0)],.028,BRASS)
            oval(g,k*.54,1.82,0,.042,.042,.042,GOLD,10,6)
        # Central retro daisy medallion on both front and back faces of the post
        for face_z in (.095, -.095):
            flower(g,0,1.50,face_z,.195)
    if kind=='horn':
        trumpet(g)
        return g,[]
    bells=[(-.409,.12,.97),(.409,.12,.78)] if kind=='double' else [(-.623,0,.78),(0,.07,.98),(.623,0,.7)]
    tall=2.66
    if has_plaque:
        for k in SIDES:
            stroke(g,[(k*.445,1.971,0),(k*.869,2.111,0),(k*.963,2.249,0),
                      (k*.963,tall,0)],.046,INK)
            g.post(k*.963,0,.077,2.3,.048,GOLD)
            g.post(k*.963,0,.075,tall-.11,.15,BRASS)
            oval(g,k*.963,tall+.151,0,.061,.093,.061,GOLD,12,6)
        g.box(0,tall-.015,0,2.218,.112,.246,trim,r=.105)
        g.box(0,tall+.093,0,2.259,.048,.291,GOLD,r=.14)
        for k in SIDES:
            stroke(g,[(k*.951*cos(a),tall+.122+.277*sin(a),0)
                      for a in positions(0,pi/2,17)],.025,TEAL)
        flower(g,0,tall+.221,.044,.352)
    else:
        # Sleeker arched bell-yoke rising cleanly from the central post for standalone double bells
        g.box(0,1.97,0,.92,.075,.21,trim,r=.06)
        for k in SIDES:
            stroke(g,[(k*.18,1.98,0),(k*.72,2.13,0),(k*.86,2.30,0),
                      (k*.86,tall,0)],.042,INK)
            g.post(k*.86,0,.070,2.34,.046,GOLD)
            g.post(k*.86,0,.070,tall-.10,.14,BRASS)
            oval(g,k*.86,tall+.145,0,.056,.085,.056,GOLD,12,6)
        g.box(0,tall-.015,0,1.96,.106,.23,trim,r=.095)
        g.box(0,tall+.088,0,2.00,.045,.27,GOLD,r=.13)
        for k in SIDES:
            stroke(g,[(k*.84*cos(a),tall+.118+.245*sin(a),0)
                      for a in positions(0,pi/2,17)],.024,TEAL)
        flower(g,0,tall+.210,.044,.31)
    moving=[]
    for x,drop,scale in bells:
        g.box(x,tall-.067-drop*.5,0,.068,.112+drop*.5,.113,BRASS,r=.031)
        moving.append((bell(scale),[x,tall-.064-drop*.5,0]))
    return g,moving


def build():
    # Keep every instrument inside an existing, collidable street planter.
    # Plaque stands bind to festival_streets.glb Roses; standalone outer stands
    # bind to outer twin-tree planter Beds in street_nursery.glb.
    out=Export(ASSETS/'modules/festival_streets.glb')
    nursery=Export(ASSETS/'modules/street_nursery.glb')
    def part(g,name,offset):
        surfaces=[out.primitive(m.xyz,m.normals,m.indices,out.mats[k],m.colors,m.uvs)
                  for k,m in g.surfaces.items()]
        mesh=out.add('meshes',dict(name=name,primitives=surfaces))
        return out.add('nodes',dict(name=name,mesh=mesh,translation=offset))
    for site,x,n,angle,kind,has_plaque,src_tag in SITES:
        if src_tag=='roses':
            bed=next(v for k,v in out.nodes.items() if k.startswith('Roses ')
                     and abs(v['translation'][0]-x)<.02 and abs(v['translation'][2]+n)<.02)
            pos=list(bed['translation'])
        else:
            bed=next(v for k,v in nursery.nodes.items() if k.startswith('Bed ')
                     and abs(v['translation'][0]-x)<.05 and abs(v['translation'][2]+n)<.05)
            pos=list(bed['translation'])
        g,moving=frame(kind,has_plaque=has_plaque)
        children=[part(g,site+'Bracket',[0,0,0])]
        for i,(bell_shape,offset) in enumerate(moving):
            children.append(part(bell_shape,site+'Bell'+str(i),offset))
        a=radians(angle)/2
        node=out.add('nodes',dict(name=site,translation=pos,
                        rotation=[0,sin(a),0,cos(a)],children=children))
        out.out['scenes'][0]['nodes'].append(node)
    out.save(ASSETS/'modules/festival_chimes.glb')


if __name__=='__main__':
    build()
