"""The island roller rink. Local +Z faces the promenade, Y is height in metres."""
from math import cos, hypot, pi, sin, sqrt, tau
from random import Random

CREAM, MILK, GOLD, BRASS = "effedc6", "efffaf0", "effbd42", "eb26a33"
CORAL, RED, PINK, BLUSH = "ef75245", "eb22e38", "eff9082", "pffd4b8"
MINT, TEAL, DARK, INK = "e46c6b3", "e078e91", "e12515b", "e183641"
WOOD, SKID, OPAL, GLASS = "pb67349", "p79514a", "lffe3a0", "g285569"
Z, FLOOR = -.65, .052
START, TOP, END, RISE = 1.87, 14.35, 16.93, 2.55


def disk(g,x,y,z,r,d,color,n=24):
    g.profile([(x+r*cos(i*tau/n),y+r*sin(i*tau/n)) for i in range(n)],z,d,color)


def tube(g,a,b,r,color,n=8):
    """Round rail or rod in arbitrary orientation."""
    dx,dy,dz = (v-u for u,v in zip(a,b))
    m = sqrt(dx*dx+dy*dy+dz*dz)
    if m < .0001:
        return
    h = hypot(dx,dz)
    u = (dz/h,0,-dx/h) if h > .00001 else (1,0,0)
    v = ((dy*u[2]-dz*u[1])/m,(dz*u[0]-dx*u[2])/m,(dx*u[1]-dy*u[0])/m)
    def rim(p):
        return [tuple(t + r*(a*cos(i*tau/n)+b*sin(i*tau/n)) for t,a,b in zip(p,u,v)) for i in range(n)]
    g.loft(rim(a)[::-1],rim(b)[::-1],color)


def stroke(g,points,r,color,n=8):
    for p,q in zip(points,points[1:]):
        tube(g,p,q,r,color,n)


def arc(g,x,y,z,rad,thick,depth,col,a=0,b=pi,n=36):
    def at(i,r):
        t = a+(b-a)*i/n
        return x+r*cos(t),y+r*sin(t)
    for i in range(n):
        g.profile([at(i,rad-thick),at(i,rad),at(i+1,rad),at(i+1,rad-thick)],z,depth,col)


def track(x):
    t = max(0,min(1,(abs(x)-START)/(TOP-START)))
    return FLOOR+RISE*(.5-.5*cos(pi*t)), .88+1.67*t*t*(3-2*t)


def ramp(g,s):
    paint,shadow = (CORAL,RED) if s<0 else (TEAL,DARK)
    # One smooth top for the player. The paint, seams and dents have no collision.
    breaks = [START+(TOP-START)*i/20 for i in range(21)]+[END]
    def xyz(x,t,up=0):
        y,w=track(x)
        return (s*x,y+up,Z+w*t)
    def patch(x1,x2,t1,t2,up,col,solid=False):
        p=[xyz(x1,t1,up),xyz(x1,t2,up),xyz(x2,t2,up),xyz(x2,t1,up)]
        g.face(p if s>0 else p[::-1],col,solid)
    for j,(a,b) in enumerate(zip(breaks,breaks[1:])):
        patch(a,b,-1,1,0,None,True)
        for i in range(10):
            patch(a,b,-1+i*.2,-.8+i*.2,0,('pe8ab68','pf1b570','pe9a45f','pf4bb79')[i%4])
        patch(a,b,-.145,.145,.012,paint)
        for k in (-1,1):
            patch(a,b,k*.77,k*.986,.012,paint)
            patch(a,b,k*.73,k*.765,.018,CREAM)
            patch(a,b,k*.84,k*.865,.022,GOLD)
            # Continuous tapered kick boards. Near the end the metal has been bent outward.
            def rail(x,dy,off):
                y,w = track(x)
                kink = .14*max(0,1-abs(x-2.49)/.54)
                return s*x,y+dy,Z+k*(w+off+kink)
            def beam(lo,hi,breadth,ink,collide=False,cap_ext=0.0):
                def loop(x):
                    p=[rail(x,lo,-breadth),rail(x,hi,-breadth),rail(x,hi,breadth),rail(x,lo,breadth)]
                    return p if s*k<0 else p[::-1]
                last_j = (len(breaks)-2) if k>0 else 19
                x0 = a - cap_ext if j==0 else a
                x1 = b + cap_ext if j==last_j else b
                g.loft(loop(x0),loop(x1),ink,collide,caps=False)
                if j==0:
                    g.face(loop(x0),ink,collide)
                if j==last_j:
                    g.face(loop(x1)[::-1],ink,collide)
            if k<0 and a>=TOP:
                continue
            beam(-.045,.29,.099,paint,True,cap_ext=0.0)
            beam(.24,.32,.11,CREAM,cap_ext=.016)
            beam(.046,.094,.105,shadow,cap_ext=.008)
            beam(.57,.624,.043,GOLD,cap_ext=0.0)
            beam(.89,.995,.072,CREAM,True,cap_ext=0.0)
            beam(.981,1.056,.082,paint,cap_ext=.012)
            if j%2==0:
                tube(g,rail(a,.29,0),rail(a,1.02,0),.054,shadow)
                tube(g,rail(a,.31,0),rail(a,.395,0),.075,GOLD)
            # Solid skirt down to the apron on both sides.
            xa,ya,za=xyz(a,k)
            xb,yb,zb=xyz(b,k)
            wall=[(xa,.02,za),(xb,.02,zb),(xb,yb,zb),(xa,ya,za)]
            g.face(wall if s*k>0 else wall[::-1],paint,True)
            if ya>.5 and yb>.5:
                g.face([(xa,ya-.33,za+.014*k),(xb,yb-.33,zb+.014*k),
                        (xb,yb-.23,zb+.014*k),(xa,ya-.23,za+.014*k)],CREAM)
            if j<4:
                for offset,dy in ((.06,.179),(.28,.139),(.13,.103)):
                    tube(g,rail(a+offset,dy,.101),rail(a+offset+.245,dy-.035,.101),.012,INK,5)
                    tube(g,rail(a+offset,dy+.018,.103),rail(a+offset+.19,dy-.013,.103),.007,BLUSH,5)
    # Successive chevrons point down both runs, never out of the building.
    for x in (3.4,5.6,7.8,10,12.2):
        for k in (-1,1):
            pts=[xyz(u,v*k,.034) for u,v in [(x-.52,0),(x+.09,.52),(x+.46,.52),(x-.15,0)]]
            g.face(pts,MILK)
    for j in range(6):
        patch(14.25,14.56,-.9+.30*j,-.6+.30*j,.024,CREAM if j%2 else shadow)
    y,w=track(END)
    g.box(s*END,0,Z,.19,y+1,2*w+.21,paint,True)
    g.box(s*END,y+.96,Z,.24,.12,2*w+.25,CREAM)
    g.box(s*END,y-.02,Z,.23,.12,2*w-.8,GOLD)
    # Access from the rear corridor. Shallow collision plane under the visible steps.
    x=s*15.61
    for i in range(15):
        h=(i+1)*y/15
        z=Z-w-4.8+(i+.5)*.32-.010
        g.box(x,0,z,2.36,h-.036,.314,shadow)
        g.box(x,h-.046,z,2.42,.046,.336,CREAM)
    z0=Z-w-4.8
    g.face([(x-1.19,.04,z0),(x-1.19,y,Z-w),(x+1.19,y,Z-w),(x+1.19,.04,z0)],None,True)
    for side in (-1,1):
        u=x+side*1.16
        edge=[(u,.025,z0),(u,y,Z-w),(u,.025,Z-w)]
        g.face(edge if side<0 else edge[::-1],None,True)
        tube(g,(u,1,z0),(u,y+1,Z-w),.068,paint)
        for i in range(6):
            g.post(u,z0+4.8*i/5,.046,y*i/5,1,shadow)
        g.face([(u,.025,z0),(u,1,z0),(u,y+1,Z-w),(u,y,Z-w)],None,True)
    # Three bold enamel arrows on the outside, legible at eye level.
    for i in range(3):
        x=10.8+1.05*i
        for k in (-1,1):
            pts=[]
            for u,v in [(0,0),(.53,.38),(.90,.38),(.37,0)]:
                pts.append((s*(x+u),.8+k*v,Z+track(x+u)[1]+.018))
            g.face(pts,CREAM)


def apron(g):
    g.box(0,.005,Z,35.1,.022,11.06,'p84c7bc',r=1.12)
    g.ring(0,.035,Z,34.76,10.74,.99,.105,CREAM)
    for s in (-1,1):
        # Two colour lanes lead up to a single flower gate.
        for i in range(3):
            g.box(s*(1.67+.14*i),.010,5.96,.077,.022,6.74,(CORAL if s<0 else TEAL) if i!=1 else CREAM)
    g.post(0,Z,3.05,.010,.025,TEAL,sides=72)
    g.ring(0,.043,Z,5.91,5.91,2.955,.087,CREAM)
    g.post(0,Z,2.66,.015,.028,'pf6c786',sides=64)
    g.ring(0,.060,Z,4.96,4.96,2.48,.049,WOOD)
    g.box(0,.020,Z,2*START,.032,1.76,'pf1b570')
    for s in (-1,1):
        g.ring(.46*s,.072+.004*s,Z,1.56,1.56,.78,.13,CORAL if s<0 else DARK)
        ramp(g,s)
    # Pairs of wheel trails, scoring and scraped varnish concentrated at the impact.
    rng=Random(43)
    for s in (-1,1):
        for j in range(17):
            x0=rng.uniform(.04,1.43)
            length=rng.uniform(1.34,4.83)
            z=rng.uniform(-.65,.64)
            angle=rng.uniform(-.49,.49)
            bend=rng.uniform(-.27,.27)
            ink=rng.choice([WOOD,'paa6945','p955947',SKID,'pd48c55'])
            for side in (-1,1):
                prev=None
                for i in range(12):
                    t=i/11
                    x=x0+t*length
                    h=track(x)[0]+.026+j*.0004
                    v=Z+z+side*.071+angle*t+bend*sin(pi*t)
                    w=.003+.015*sin(pi*t)
                    now=[(s*x,h,v-w),(s*x,h,v+w)]
                    if prev:
                        g.face(prev+now[::-1],ink)
                    prev=now

def flower(g,x,y,z,r,ink,phase=0):
    # Folded petals surround a brass button. Two-tone leaves back the spray.
    for i in range(6):
        t=tau*i/6+phase
        def pt(a,b,h):
            return (x+r*(a*cos(t)-b*sin(t)),y+r*(a*sin(t)+b*cos(t)),z+r*h)
        mid=pt(.59,0,.44)
        rim=[pt(.12,0,.2),pt(.63,-.37,.04),pt(.95,-.23,.12),
             pt(1.03,.04,.19),pt(.87,.29,.10),pt(.56,.35,.04)]
        for j in range(len(rim)):
            g.face([rim[j-1],rim[j],mid],ink)
    disk(g,x,y,z+r*.32,r*.27,r*.36,GOLD if ink!=GOLD else CORAL,9)


def heart(g,x,y,z,r,ink):
    def point(i):
        t=i*tau/48
        return x+r*sin(t)**3,y+r*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))/16
    for i in range(48):
        g.profile([(x,y),point(i+1),point(i)],z,.09,ink)


def bower(g):
    # The posts sit outside the lane edges. The arbour spans both tracks.
    zf,zb=Z+1.49,Z-1.49
    for z in (zf,zb):
        for s in (-1,1):
            x=1.84*s
            g.post(x,z,.33,.026,.47,CREAM,True,12,.28)
            g.post(x,z,.34,.115,.076,CORAL)
            g.post(x,z,.287,.46,.14,GOLD)
            g.post(x,z,.131,.57,1.89,CREAM,True)
            for h in (.6,.69,2.20,2.31):
                g.post(x,z,.184,h,.06,GOLD)
            stroke(g,[(x+.142*cos(t*.31),.65+1.61*t/40,z+.142*sin(t*.31)) for t in range(41)],.025,CORAL,6)
        arc(g,0,2.4,z,2.04,.4,.27,CREAM)
        arc(g,0,2.4,z,2.065,.075,.32,GOLD)
        arc(g,0,2.4,z,1.71,.095,.31,CORAL)
        for i in range(17):
            a=i*pi/16
            disk(g,1.84*cos(a),2.4+1.84*sin(a),z+.157,.081,.068,OPAL,10)
            if z==zf and i%2==0:
                u=1.86*cos(a)
                h=2.4+1.86*sin(a)
                tube(g,(u,h,zf),(u,h,zb),.045,CREAM)
    rng=Random(137)
    for s in (-1,1):
        # Taper the bouquets towards the crown; leave the aisle and the sightline open.
        for i in range(16):
            a=i*.083
            x=s*2.048*cos(a)
            y=2.4+2.048*sin(a)
            def leaf(t,r):
                v=(cos(t),sin(t))
                def pt(u,w,h):
                    return x+r*(v[0]*u-v[1]*w),y+r*(v[1]*u+v[0]*w),zf+h
                g.face([pt(0,0,.12),pt(.54,-.24,.16),pt(1,0,.12),pt(.48,0,.21)],DARK)
                g.face([pt(.48,0,.21),pt(1,0,.12),pt(.54,.24,.16),pt(0,0,.12)],TEAL)
            leaf((a if s>0 else pi-a)+rng.uniform(-.85,.85),rng.uniform(.35,.61))
            rad=rng.uniform(.16,.27) if i<10 else .15
            flower(g,x,y,zf+.225,rad,(MILK,PINK,CORAL,BLUSH,MILK,GOLD)[i%6],a)
            if i%3==0:
                flower(g,x*.88,2.4+(y-2.4)*.88,zf+.278,.135,MILK,a)
        for j in range(7):
            flower(g,s*(1.81+.12*sin(j*1.57)),1.35+.149*j,zf+.225,.112+j*.012,(BLUSH,CORAL,MILK)[j%3],j)
        for j in range(2):
            stroke(g,[(s*(1.94+j*.16+.09*sin(i*.42)),2.28-i*.085,zf+.08) for i in range(14+j*3)],.052,PINK if j else CORAL,6)
        # Twin wedding rings over a scalloped ribbon.
        arc(g,.313*s,4.7,zf+.18*s,.57,.105,.16,GOLD,0,tau,32)
    heart(g,0,4.32,zf+.39,.44,RED)
    heart(g,0,4.33,zf+.448,.356,CORAL)
    heart(g,0,4.37,zf+.51,.216,MILK)
    # Dented bases and wheel strikes run into the edges of the arch.
    for s in (-1,1):
        for _ in range(10):
            x=s*1.84+rng.uniform(-.16,.1)
            y=rng.uniform(.19,.43)
            tube(g,(x,y,zf+.304),(x+.12,y-.025,zf+.304),.011,SKID,5)


def camera(g):
    # Large enamel bellows camera looking across the collision spot, on the stands' centreline.
    z=-5.32
    g.box(0,.02,z,1.75,.15,1.29,DARK,True,r=.23)
    g.box(0,.155,z,1.52,.895,1.06,MINT,True,r=.21)
    g.box(0,.84,z,1.56,.09,1.1,GOLD,r=.21)
    g.box(0,.95,z,1.87,1.18,1.07,CREAM,True,r=.16)
    g.box(0,1.16,z+.018,1.93,.72,1.135,RED,r=.17)
    for r,off,ink in [(.52,.58,INK),(.464,.65,GOLD),(.413,.71,DARK),(.372,.77,INK),
                      (.334,.818,MILK),(.292,.86,GLASS),(.213,.895,INK)]:
        disk(g,0,1.53,z+off,r,.094,ink,32)
    disk(g,-.091,1.63,z+.95,.066,.018,MILK)
    disk(g,.091,1.485,z+.95,.029,.018,MINT)
    for i in range(3):
        g.box(-.68,1.42+i*.09,z+.60,.252,.035,.05,GOLD)
    disk(g,.694,1.54,z+.601,.11,.08,INK)
    disk(g,.694,1.54,z+.65,.072,.03,OPAL)
    g.box(0,2.075,z,1.16,.43,.65,DARK,r=.11)
    g.box(0,2.148,z+.337,.957,.273,.055,OPAL)
    for i in range(7):
        g.box(.119*(i-3),2.15,z+.371,.014,.27,.011,CREAM)
    g.box(0,.54,z+.521,1.02,.203,.06,DARK,r=.02)
    g.box(0,.586,z+.551,.86,.09,.034,INK)
    g.label("自动合影",0,.369,z+.563,.91,.174,DARK)
    # The actual light and print emerge at run time, without saving any camera images.
    g.box(0,.05,-4.39,1.2,.13,.46,TEAL,r=.082)
    for i in range(3):
        a=(i-1)*.21
        g.box(.28*(i-1),.181+i*.008,-4.36,.271,.005,.285,MILK,angle=a)
        g.box(.28*(i-1),.184+i*.008,-4.374,.237,.007,.206,DARK,angle=a)
    # Leave the whole promise visible through both arches and above the flash.
    g.box(0,3.255,-8.55,4.82,.60,.22,DARK,r=.08)
    g.box(0,3.285,-8.409,4.71,.54,.093,CREAM,r=.04)
    g.label("本场保证您与心上人撞个满怀。",0,3.555,-8.339,4.56,.35,RED)

def booth(g):
    # The counter is recessed into the left side of the entrance.
    x,z=-5.72,7.89
    g.box(x,0,z,3.65,2.8,2.06,TEAL,True,r=.32)
    for side in (1,-1):
        v=z+side*1.044
        g.box(x,1.04,v,3.12,1.26,.082,CREAM)
        g.box(x,1.112,v+side*.058,2.96,1.1,.071,GLASS)
        g.box(x,.95,v,3.74,.151,.77,CREAM,r=.139)
        g.box(x,.946,v,3.76,.042,.79,GOLD,r=.139)
        for u in (-1,1):
            g.box(x+u*.93,1.1,v+side*.11,.068,1.108,.075,CREAM)
        for i in range(5):
            u=x+(i-2)*.333
            pts=[(u+.113*cos(a*pi/10),1.19,v+side*(.23+.110*sin(a*pi/10))) for a in range(11)]
            stroke(g,pts,.037,(PINK,MINT,CREAM,BLUSH,PINK)[i],6)
        g.box(x,2.33,v,3.47,.646,.135,RED)
        g.label("护 齿 租 赁",x,2.65,v+.094*side,2.94,.403,MILK,0 if side==1 else pi)
    g.cap(x,3.266,z,4.016,2.737,CORAL,.396,.317)
    for i in range(11):
        g.box(x+(i-5)*.313,2.235,z,.31,.142,2.65,CREAM if i%2 else CORAL,r=.065)
    for s in (-1,1):
        g.box(x+1.845*s,.31,z,.035,2.17,1.35,CREAM)
        g.box(x+1.875*s,.43,z,.041,1.93,1.14,RED)
        g.label("租赁",x+s*1.915,1.50,z,.949,.32,MILK,s*pi*.5)


# The boardwalk ballroom: two swept zinc skirts, a ventilated clerestory
# and fanlights in both ends. The only bearings are the original six pairs.
ZINC, EDGE, IRON, SEAFOAM = 'b367e81','b225462','b254957','e9ad8c4'
RIB, COPPER, LINEN = 'ee9dfbf','bb88148','pfff1d5'
FRAMES = (-17.31,-11.2,-5.66,5.66,11.2,17.31)


def ribbon_beam(g,x,width,path,depth,paint,soffit=None):
    """Sweep a closed roof or rafter section in YZ, keeping both edges mitred."""
    left,right=x-width*.5,x+width*.5
    for (z,y),(zz,yy) in zip(path,path[1:]):
        a,b,c,d=(left,y,z),(left,yy,zz),(right,yy,zz),(right,y,z)
        e,f,h,k=[(u,v-depth,w) for u,v,w in (a,b,c,d)]
        g.face([a,b,c,d],paint)
        g.face([k,h,f,e],soffit or paint)
        g.face([a,e,f,b],paint)
        g.face([d,c,h,k],paint)
    for i in (0,-1):
        z,y=path[i]
        side=[(left,y,z),(right,y,z),(right,y-depth,z),(left,y-depth,z)]
        g.face(side if i==0 else side[::-1],paint)


def pendant(g,x,z,y):
    g.post(x,z,.025,y-.67,.69,IRON,sides=8)
    g.post(x,z,.098,y-.74,.16,COPPER,sides=8)
    g.post(x,z,.40,y-.88,.18,DARK,sides=20,top=.12)
    g.post(x,z,.416,y-.91,.049,GOLD,sides=20)
    g.post(x,z,.144,y-1.085,.205,OPAL,sides=16,top=.305)
    g.post(x,z,.083,y-1.126,.054,COPPER,sides=10)


def pavilion(g):
    # Real opening along the ridge, including the louvred band above the glass.
    half=17.86
    pitch=half/16
    for side in (-1,1):
        skirt=[(side*z,y) for z,y in ((2.54,7.59),(3.68,7.37),(5.25,6.91),
                    (7.68,5.72),(8.98,5.14),(9.68,5.018))]
        cap=[(side*z,y) for z,y in ((0,9.71),(.86,9.61),(2.13,9.17),(2.97,8.91))]
        # Half standing-seam panels on each side of the glazed roof lights.
        for j in range(-16,16):
            x=pitch*(j+.5)
            light=abs(j+.5) in (2.5,3.5,6.5,7.5,8.5,11.5,12.5)
            zinc=('b428a87','b398182','b357d7d','b408883','b3a8384')[j%5]
            ribbon_beam(g,x,pitch-.016,skirt,.174,zinc,LINEN)
            if light:
                panel=[(x+u,y,z) for u,z,y in ((-pitch/2,*cap[0]),(-pitch/2,*cap[1]),(pitch/2,*cap[1]),(pitch/2,*cap[0]))]
                g.face(panel,'t82b8c5')
                z,y=cap[1]
                zz,yy=cap[2]
                g.face([(x-pitch/2,y,z),(x-pitch/2,yy,zz),(x+pitch/2,yy,zz),(x+pitch/2,y,z)],'t82b8c5')
                ribbon_beam(g,x,pitch-.016,cap[2:],.125,zinc,LINEN)
            else:
                ribbon_beam(g,x,pitch-.016,cap,.125,zinc,LINEN)
        for j in range(-16,17):
            x=j*pitch
            border=abs(j)==16
            ribbon_beam(g,x,.20 if border else .048,[(z,y+.058) for z,y in skirt],
                        .255 if border else .083,RIB if border else EDGE)
            ribbon_beam(g,x,.193 if border else .079,[(z,y+.054) for z,y in cap],
                        .223 if border else .191,RIB if border else EDGE)
            g.box(x,7.5,side*2.60,.117 if j%4 else .177,1.36,.17,RIB)
        g.box(0,7.47,side*2.60,35.88,.193,.33,EDGE)
        g.box(0,7.64,side*2.60,35.84,.085,.292,CREAM)
        g.box(0,8.744,side*2.60,35.9,.171,.337,DARK)
        g.box(0,8.825,side*2.96,35.88,.135,.123,COPPER)
        for y in (8.408,8.54,8.67):
            g.box(0,y,side*2.614,35.78,.055,.191,SEAFOAM)
        # Single panes: no doubled blended faces along the long side.
        g.face([(-half,7.70,side*2.6),(half,7.70,side*2.6),
                (half,8.76,side*2.6),(-half,8.76,side*2.6)],'t98d2e3')
        g.box(0,4.80,side*9.648,35.92,.206,.204,EDGE)
        g.box(0,4.92,side*9.737,35.98,.085,.083,COPPER)
        g.box(0,4.705,side*9.58,35.77,.118,.23,RIB)
        g.box(0,4.334,side*9.40,35.39,.086,.082,GOLD)
        g.box(0,4.075,side*9.16,35.55,.167,.43,DARK)
        for x in FRAMES:
            # Open web arches instead of a flat false ceiling.
            top=[(x,h-.225,z) for z,h in skirt[:-1]]
            inner=[(x,h-.715+.26*(abs(z)/9.)**2,z) for z,h in skirt[:-1]]
            stroke(g,top,.097,IRON)
            stroke(g,inner,.089,RIB)
            for j in range(len(inner)):
                tube(g,inner[j],top[j],.044,COPPER)
                if j:
                    tube(g,top[j-1],inner[j],.044,DARK)
            tube(g,(x,4.26,side*8.94),(x,5.81,side*7.22),.115,IRON)
            tube(g,top[0],(x,8.84,side*2.55),.10,IRON)
            tube(g,inner[0],(x,7.26,0),.088,RIB)
            tube(g,(x,8.83,side*2.55),(x,9.48,0),.106,IRON)
            tube(g,(x,8.83,side*2.55),(x,8.57,0),.05,COPPER)
            if abs(x)<17:
                pendant(g,x,side*5.25,6.29)
        # Fanlight and stepped radial tracery over each open end.
        x=side*17.76
        xg=side*17.735
        g.box(x,4.56,0,.28,.31,18.94,DARK)
        g.box(x,4.82,0,.35,.09,19.22,CREAM)
        g.box(x,4.55,0,.33,.081,18.91,COPPER)
        span=[(-z,y-.104) for z,y in reversed(skirt[:-1])]+[(0.,7.56)]+[(z,y-.104) for z,y in skirt[:-1]]
        for (a,b),(c,d) in zip(span,span[1:]):
            g.face([(xg,4.89,a),(xg,b,a),(xg,d,c),(xg,4.89,c)],'t84c4c7')
            for j in (0,.5):
                v,h=a+(c-a)*j,b+(d-b)*j
                tube(g,(x,4.91,0),(x,h,v),.057,RIB)
                tube(g,(x,4.91,v),(x,h,v),.029,EDGE)
        tube(g,(x,4.91,0),(x,span[-1][1],span[-1][0]),.056,RIB)
        for radius,hr,ink in ((3.93,1.54,EDGE),(2.34,1.04,RIB),(1.02,.67,GOLD)):
            stroke(g,[(x+side*.068,4.90+hr*sin(j*pi/20),radius*cos(j*pi/20)) for j in range(21)],.065,ink)
        g.box(x,7.435,0,.24,.196,5.55,RIB)
        g.face([(xg,7.59,-2.6),(xg,7.59,2.6),(xg,8.84,2.6),(xg,9.53,0),(xg,8.84,-2.6)],'t84c4c7')
        for j in range(-4,5):
            g.box(x,7.59,j*.64,.137,1.98-abs(j)*.164,.116,EDGE)
        g.box(x,8.678,0,.165,.094,5.29,RIB)
    for x in FRAMES:
        tube(g,(x,7.26,0),(x,9.53,0),.062,COPPER)
        g.box(x-.063,8.535,0,.127,.122,5.3,IRON)
    g.box(0,9.626,0,35.95,.177,.298,EDGE)
    g.box(0,9.796,0,36.01,.061,.134,COPPER)
    for s in (-1,1):
        for z,h in ((.86,9.61),(2.12,9.17)):
            g.box(0,h-.067,s*z,35.75,.123,.087,EDGE)
        for z,h in ((3.68,7.37),(5.25,6.91),(7.68,5.72)):
            g.box(0,h-.307,s*z,35.52,.146,.124,RIB)
        # The long central bay bridges the approach to the photo arch.
        for j in range(13):
            x=j*.89-5.34
            g.post(x,s*9.33,.057,4.377,.061,OPAL,sides=8)
        for x in (-17.31,17.31):
            stroke(g,[(x,4.94,s*9.60),(x,4.29,s*9.29),(x,.24,s*9.29)],.073,COPPER)

def skate_sign(g):
    # A hand-cut winged roller badge in enamel and brass. It bears on the
    # marquee, forward of the gutter and clear of the existing lettering.
    z=9.59
    for s in (-1,1):
        x=.86*s
        g.box(x,5.49,z,.152,.96,.207,IRON)
        g.box(x,5.505,z,.47,.106,.38,COPPER)
        for j,w in enumerate((4.23,3.59,2.81)):
            y=7.12-.32*j
            outline=[(1.05,y-.213),(w-.5,y-.14),(w,y+.158),(1.05,y+.095)]
            g.profile([(u*s,v) for u,v in outline][::s],z,.152,DARK)
            g.profile([(u*s,v) for u,v in ((1.15,y-.141),(w-.57,y-.08),(w-.19,y+.095),(1.15,y+.034))][::s],z+.092,.052,GOLD if j==1 else MILK)
    disk(g,0,6.82,z,1.34,.217,DARK,48)
    disk(g,0,6.82,z+.106,1.245,.091,GOLD,48)
    disk(g,0,6.82,z+.159,1.16,.076,RED,48)
    disk(g,0,6.82,z+.205,1.025,.041,CORAL,48)
    for j in range(24):
        a=j*tau/24
        disk(g,1.098*cos(a),6.82+1.098*sin(a),z+.216,.042,.055,OPAL,8)
    heart(g,0,6.933,z+.26,.814,CREAM)
    heart(g,0,6.959,z+.319,.627,RED)
    g.box(0,6.258,z+.36,1.34,.092,.075,DARK,r=.033)
    for x in (-.451,.451):
        for i,(r,ink) in enumerate(((.205,INK),(.145,GOLD),(.072,CREAM))):
            disk(g,x,6.089,z+.32+i*.065,r,.112,ink,20)


def build_rink(g):
    g.paving('p9bded1',CREAM)
    apron(g)
    g.steps(0,-6.96,23.85,3,-1,CORAL)
    g.box(0,0,-9.04,33.58,3.83,.37,TEAL,True)
    g.ribbon(0,-8.85,32.61,1.87,1.61,14,CREAM)
    pavilion(g)
    for s in (-1,1):
        g.box(0,4.24,s*9.10,35.52,.61,.58,CORAL)
        g.box(0,4.68,s*9.10,35.6,.15,.69,CREAM)
        for x in FRAMES:
            if s==1 and x==-5.66:
                g.post(x,s*8.94,.225,3.24,1.29,MINT)
            else:
                g.col(x,s*8.94,4.35,TEAL,.225)
        g.box(s*17.33,0,0,.58,1.11,17.22,TEAL,True)
        g.box(s*17.33,1.07,0,.65,.14,17.30,MILK)
        for x in [-11.59,11.59]:
            start,end=x-5.42,x+5.42
            if s>0 and x<0:
                end=-7.51
            w=end-start
            mid=(start+end)*.5
            g.box(mid,0,s*8.90,w,.78,.31,CORAL,True)
            g.box(mid,.77,s*8.90,w+.08,.14,.39,CREAM)
            g.box(mid,1.21,s*8.90,w+.08,.09,.12,GOLD)
            for j in range(7):
                g.box(start+j*w/6,.87,s*8.9,.067,.39,.067,DARK)
    bower(g)
    booth(g)
    camera(g)
    g.marquee(0,3.94,8.34,12,3.12,CORAL,'双 人 旱 冰 场',1.53)
    skate_sign(g)
    g.box(0,3.022,9.38,8.77,.923,.246,RED,r=.116)
    g.box(0,3.091,9.51,8.62,.78,.078,CREAM,r=.038)
    g.label("单身入场，成双离场！",0,3.477,9.58,7.81,.579,RED)
    for s in (-1,1):
        heart(g,s*3.66,3.484,9.579,.237,CORAL)
        # Each slope can be reached from the open rear aisle.
        u=s*14.54
        g.post(u,Z+2.53,.067,2.57,2.13,DARK)
        g.post(s*16.77,Z+2.53,.067,2.57,2.13,DARK)
        g.box(s*15.65,4.27,Z+2.53,2.61,.77,.19,RED if s<0 else DARK,r=.082)
        g.label("单人出发",s*15.65,4.66,Z+2.644,2.24,.361,MILK)
