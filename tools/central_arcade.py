"""The retained arcade insert, its folded stair and shared architectural details."""
from math import atan2, ceil, cos, hypot, pi, sin, sqrt, tau

from block_geometry import Geometry
from matchmaking_rink import arc, disk, stroke, tube

DECK = 4.80
CREAM, MILK, STONE, BISQUE = 'pffedcc', 'efffae8', 'pd4ad80', 'pf3d3a9'
TEAL, MINT, OCEAN, FOAM = 'e098a86', 'e49c2ad', 'e11525d', 'pabdfcd'
INK, GLASS, SKY, PALE = 'e193949', 'g346476', 'g81c0ca', 'pcfe9dc'
GOLD, BRASS, CARAMEL, LAMP = 'effbd39', 'ec07830', 'pa75c3c', 'lfff1b7'
CORAL, BRICK, PEACH, SUN = 'ef55843', 'eb93037', 'pffab8b', 'pffda73'
OAK, WALNUT, ROSEWOOD = 'pc37c48', 'p713e32', 'p8b4835'
WINE, NAVY, AZURE = 'e812f40', 'e244667', 'e347eab'
BONE = 'effe7b4'
LANES = (CORAL, 'ef58b27', GOLD, MINT, AZURE, 'ea56494')
GAME_BLUE, GAME_DEEP = 'e267fc9', 'e174b96'
GAME_CYAN, GAME_PALE = 'e27c9df', 'pdef8ff'
GAME_ORANGE = 'ef59c37'
SIDES = (-1, 1)


class Frame(Geometry):
    """Emit in the parent mesh. Angles match the Godot Y axis."""
    def __init__(self, base, x=0, z=0, angle=0, y=0):
        self.base, self.origin = base, (x, y, z)
        self.c, self.s, self.angle = cos(angle), sin(angle), angle

    def point(self, x, y, z):
        a,b,c = self.origin
        return (a+x*self.c+z*self.s, b+y, c+z*self.c-x*self.s)

    def face(self, vertices, dye, solid=False, uvs=None):
        self.base.face([self.point(*p) for p in vertices], dye, solid, uvs=uvs)

    def label(self, text, x, y, z, width, height, color, angle=0):
        self.base.label(text, *self.point(x,y,z), width, height, color, angle+self.angle)


def positions(a, b, count):
    return [a+(b-a)*i/(count-1) for i in range(count)] if count > 1 else [(a+b)/2]


def oval(g, x,y,z, rx,ry,rz, col, n=14, bands=8, shine=False):
    """A faceted casting. Rings split the silver ball at its horizon."""
    def row(j):
        a = (j/bands-.5)*pi
        return [(x+rx*cos(a)*cos(i*tau/n), y+ry*sin(a), z+rz*cos(a)*sin(i*tau/n))
                for i in range(n)]
    lo = row(0)
    for j in range(bands):
        hi = row(j+1)
        paint = col if not shine else (
            'e45617b','e9c7261','efbc890','effe5bc','e466376','e3b829b',
            'e82c5d0','ebbebf1','ed2f7f3','efff9dc')[j*10//bands]
        for k in range(n):
            pts = [lo[k],lo[k-1],hi[k-1],hi[k]]
            if j == 0:
                pts.pop(0)
            elif j == bands-1:
                pts.pop()
            g.face(pts,paint)
        lo = hi
    if shine:
        oval(g,x-rx*.38,y+ry*.51,z+rz*.773,rx*.126,ry*.12,rz*.077,MILK,10,5)


def star(g,x,y,z,r,paint,flat=False,points=5):
    def p(i):
        a = pi/2 + i*pi/points
        u,v = (r if i%2==0 else .44*r)*cos(a), (r if i%2==0 else .44*r)*sin(a)
        return (x+u,y,z-v) if flat else (x+u,y+v,z)
    for i in range(0,points*2,2):
        g.face([(x,y,z),p(i-1),p(i),p(i+1)],paint)


def stripe(g,x,y,z,w,d,col,r=0):
    # A thin paint layer without side triangles or collision.
    g.face([(u,y,v) for u,v in reversed(g.outline(x,z,w,d,r,4))],col)


def token(g,x,y,z,r):
    disk(g,x,y,z,r,.19,BRASS,32)
    for k in SIDES:
        f=Frame(g,x,z,k*pi/2-pi/2,y)
        disk(f,0,0,.097,r*.92,.038,GOLD)
        arc(f,0,0,.125,r*.81,r*.052,.025,BRASS,0,tau,28)
        star(f,0,0,.144,r*.68,CREAM)
        star(f,0,0,.15,r*.53,BRASS)


def terrace(g,x1,x2,z1,z2,top,trim):
    x,z,w,d = (x1+x2)/2,(z1+z2)/2,x2-x1,z2-z1
    g.box(x,DECK-.39,z,w,.24,d,CREAM)
    g.box(x,DECK-.15,z,w,.112,d,trim)
    g.box(x,DECK-.038,z,w,.038,d,top)
    g.face([(x1,DECK,z2),(x2,DECK,z2),(x2,DECK,z1),(x1,DECK,z1)],None,True)


def rail(g,p,q,base=DECK,paint=OCEAN,h=1.02):
    length = hypot(q[0]-p[0],q[1]-p[1])
    if length < .03:
        return
    g.span(p,q,base,h,.087,None,True)
    g.span(p,q,base,h*.136,.13,paint)
    g.span(p,q,base+.30,.047,.05,BRASS)
    g.span(p,q,base+h-.108,.11,.115,paint)
    g.span(p,q,base+h+.002,.036,.13,GOLD)
    count=max(1,ceil(length/.88))
    for j in range(count+1):
        a=j/count
        x,z=(u+(v-u)*a for u,v in zip(p,q))
        g.box(x,base,z,.068,h,.068,paint)
        if j%2==0:
            g.post(x,z,.074,base+h-.23,.095,GOLD,sides=8)


def stairs(g,x,start,end,width,paint,carpet,rise=DECK,count=26):
    """Stair flights are closed to side entry. Top lip is flush with the gallery."""
    run,step = (end-start)/count,rise/count
    sgn = 1 if run > 0 else -1
    for j in range(count):
        z=start+run*(j+.5)
        y=step*(j+1)
        # Penetrate riser 25mm inside tread and inset width so paint never Z-fights CREAM under cull_disabled.
        g.box(x,.005,z,width-.008,max(.01,y-.030),abs(run),paint)
        if j==count-1:
            # Stop top tread 2mm short of upper deck so it never Z-fights the landing floor at y=rise.
            front=z-sgn*(abs(run)*.5+.011)
            back=end-sgn*.002
            g.box(x,y-.05,(front+back)*.5,width+.02,.05,abs(back-front),CREAM)
        else:
            g.box(x,y-.05,z,width+.02,.05,abs(run)+.022,CREAM)
        # Solid seated carpet, gold pinstripes, and brass binding bar (zero floating paper stripes).
        c_d=max(.04,abs(run)-.034)
        g.box(x,y-.003,z,width*.64,.011,c_d,carpet)
        for k in SIDES:
            g.box(x+k*width*.284,y+.004,z,.048,.007,max(.02,c_d-.006),GOLD)
        g.box(x,y-.004,z-sgn*(abs(run)*.5-.005),width*.656,.018,.024,BRASS)
    # Flush solid brass threshold bar bridging the 2mm seam to the upper landing.
    g.box(x,rise-.052,end,width+.024,.058,.056,BRASS)
    a,b=x-width/2,x+width/2
    # A little clearance above the landing keeps the leading edge of its
    # collision plane outside the character capsule at running speed.
    crest=rise+.061
    floor=[(a,.002,start),(b,.002,start),(b,crest,end),(a,crest,end)]
    g.face(floor if end<start else floor[::-1],None,True)
    for k in SIDES:
        u=x+k*(width/2-.043)
        face=[(u,.012,start),(u,.012,end),(u,rise+.99,end),(u,.99,start)]
        g.face(face,None,True)
        g.face(face[::-1],None,True)
        for r,dy,col in [(.078,1,paint),(.042,.925,GOLD),(.029,.47,BRASS)]:
            tube(g,(u,dy,start),(u,rise+dy,end),r,col)
        for t in positions(0,1,9):
            v=start+(end-start)*t
            g.post(u,v,.045,rise*t,.98,paint,sides=8)
            g.post(u,v,.068,rise*t+.8,.11,GOLD,sides=8)
        g.post(u,start,.108,.015,1.04,paint)
        oval(g,u,1.1,start,.124,.12,.124,GOLD,10,5)


def ceiling_lamp(g,x,y,z,r,drop):
    g.post(x,z,.041,y,drop,BRASS,sides=8)
    g.post(x,z,r*.27,y-.02,.13,OCEAN)
    g.post(x,z,r,y-.25,.25,TEAL,sides=20,top=r*.22)
    g.post(x,z,r*1.04,y-.29,.069,GOLD,sides=20)
    g.post(x,z,r*.82,y-.36,.078,LAMP,sides=20)


def civic_pier(g,x,z,top,col=CREAM):
    g.box(x,0,z,.76,.83,.76,STONE,True,r=.067)
    g.box(x,.65,z,.82,.22,.82,CREAM,r=.07)
    g.post(x,z,.327,.86,top-1.42,col,True,16,.285)
    for h,rad,dye in ((.88,.365,BISQUE),(1.04,.34,BRASS),(top-.79,.34,BRASS),
                      (top-.67,.38,CREAM),(top-.54,.425,STONE)):
        g.post(x,z,rad,h,.123,dye,sides=16)
    g.box(x,top-.44,z,.88,.44,.88,col,r=.12)


def archway(g,x,z,w,spring,rise,cap,dye,trim,depth=.46):
    # Elliptical lintel, with voussoirs on both sides.
    for j in range(16):
        def at(i,dr=0):
            a=pi*i/16
            return x+(w/2-dr)*cos(a),spring+(rise-dr)*sin(a)
        a,b=at(j+1),at(j)
        g.profile([a,b,(b[0],cap),(a[0],cap)],z,depth,dye)
        g.profile([at(j+1,.14),at(j,.14),b,a],z,depth+.13,trim)
    g.box(x,spring+rise-.23,z,.32,cap-spring-rise+.24,depth+.20,BISQUE)


def strip_window(g,a,b,z,low,high,n,pier=CREAM,open_light=True):
    """Alternating opaque panels and deep, open window reveals."""
    w=(b-a)/n
    for j in range(n):
        x=a+(j+.5)*w
        if not open_light or j%3==1:
            g.box(x,low,z,w,high-low,.085,GLASS if j%2 else SKY)
        for k in SIDES:
            g.box(x+k*w*.25,low,z,.055,high-low,.119,pier)
        g.box(x,low,z,.097,high-low,.16,pier)
        g.box(x,low+(high-low)*.73,z,w,.075,.165,pier)
        g.box(x,low-.088,z,w+.02,.12,.55,pier)
    for x in positions(a,b,n+1):
        g.box(x,low,z,.16,high-low,.3,pier)
    g.box((a+b)*.5,low,z,b-a,high-low,.12,None,True)


def coin_booth(g):
    g.box(0,.012,0,3.34,.99,3.05,CORAL,True,r=.74)
    for h,col in ((.09,BRICK),(.21,GOLD),(.87,CREAM)):
        g.box(0,h,0,3.42,.071,3.13,col,r=.78)
    g.box(0,.985,0,3.67,.152,3.42,CREAM,True,r=.85)
    g.box(0,1.138,0,3.01,1.39,2.81,OCEAN,True,r=.65)
    for k in SIDES:
        g.box(k*1.17,1.121,1.28,.108,1.4,.15,GOLD)
        g.box(k*.765,1.13,1.38,.67,1.22,.13,SKY)
        g.box(k*.375,1.111,1.401,.06,1.318,.16,CREAM)
        g.box(k*1.49,1.125,0,.15,1.29,1.71,GLASS)
        for z in (-.87,0,.87):
            g.box(k*1.56,1.13,z,.096,1.32,.078,CREAM)
    g.box(0,1.117,1.433,.67,1.196,.13,BRASS)
    g.box(0,1.285,1.5,.522,.22,.07,INK)
    g.box(0,1.68,1.528,.075,.418,.065,INK)
    g.box(0,1.17,1.57,.647,.097,.241,CREAM)
    for i in range(4):
        g.post(-.68,1.535,.087,1.138+i*.035,.032,GOLD,sides=12)
    g.box(0,2.46,0,3.98,.12,3.58,GOLD,r=.87)
    g.box(0,2.55,0,3.84,.76,3.42,CORAL,r=.81)
    g.box(0,3.29,0,4.01,.16,3.59,CREAM,r=.93)
    g.box(0,3.44,0,3.81,.105,3.43,BRICK,r=.84)
    for j in range(-4,5):
        disk(g,j*.28,2.665,1.727,.046,.069,LAMP,10)
    g.label("售 币 处",0,3,1.735,2.15,.45,MILK)
    g.box(0,.369,1.55,1.99,.396,.095,BRICK)
    g.label("一 元 一 枚",0,.571,1.619,1.65,.245,CREAM)
    token(g,0,3.788,1.04,.569)


def entrance_level(lot):
    # The upper hall and both machine bezels stay in their original coordinates.
    # Return under the stairwell so both the ticket window and the stair face town.
    g = Frame(lot, angle=pi)
    stripe(g,0,.022,.7,23.54,19.5,'p9abbd5',.78)
    g.ring(0,.026,.7,23.04,18.99,.64,.19,GAME_PALE)
    for k in SIDES:
        f=Frame(g,9.43*k,0,k*pi/2)
        f.box(0,0,0,13.69,4.42,.39,FOAM,True)
        f.box(0,.18,.21,14.01,.61,.13,TEAL)
        for t in (-4.65,0,4.65):
            strip_window(f,t-1.86,t+1.86,.24,1.08,3.55,3,CREAM,False)
        for z in (-7.79,7.79):
            civic_pier(g,k*10.54,z,DECK-.31,FOAM)
        for z in (-5.8,-1.85,2.5):
            g.box(10.92*k,0,z,.43,DECK-.37,.49,MINT,True,r=.105)
    for a,b in ((-9.48,-.05),(3.05,9.48)):
        mid=(a+b)*.5
        g.box(mid,0,6.795,b-a,4.41,.4,TEAL,True)
        g.box(mid,.15,7,b-a,.61,.13,OCEAN)
        for x in positions(a+(b-a)*.25,b-(b-a)*.25,2):
            w=(b-a)*.47
            g.box(x,.65,7,w,2.8,.11,CREAM)
            g.box(x,.78,7.079,w-.22,2.53,.1,SKY)
            for y in positions(.9,3.28,13):
                g.box(x,y,7.143,w-.23,.036,.079,TEAL)
    g.box(0,0,-6.84,19.08,4.42,.39,FOAM,True)
    g.box(0,.18,-7,19,.61,.16,TEAL)
    for x in positions(-7,7,5):
        strip_window(g,x-1.62,x+1.62,-7.053,1.06,3.58,2,CREAM,False)
    for k in SIDES:
        g.box(6.20*k,0,0,6.28,4.395,13.48,FOAM,True)
        g.box(3.13*k,0,0,.22,4.40,13.55,OCEAN,True)
        g.box(3.13*k,.87,0,.27,.15,13.55,GAME_CYAN)
        g.box(3.13*k,1.03,0,.27,.043,13.55,CREAM)
        g.box(1.5+k*1.63,.01,7.09,.31,4.29,.35,OCEAN,True,r=.079)
    g.box(-1.54,0,4.22,3.15,4.396,4.94,FOAM,True)
    g.box(-.05,0,2.43,.14,4.38,8.48,OCEAN,True)
    # The landing is low enough to pass underneath the gallery. No vertical
    # riser collision on either lip, even while descending at a sprint.
    turn = 2.04
    stairs(g,1.50,4.32,-3.08,2.91,GAME_BLUE,GAME_ORANGE,turn,12)
    g.box(0,.008,-4.876,6.09,turn-.008,3.592,GAME_BLUE)
    g.face([(-3.04,turn,-3.08),(3.04,turn,-3.08),(3.04,turn,-6.64),(-3.04,turn,-6.64)],None,True)
    stripe(g,0,turn+.008,-4.77,4.92,2.98,GAME_ORANGE,.4)
    stairs(Frame(lot,y=turn),1.50,3.08,-1.72,2.926,GAME_BLUE,GAME_ORANGE,DECK-turn,15)
    for i in range(3):
        for k in SIDES:
            g.span((1.5+.61*k,5.25+i*1.13),(1.5,4.87+i*1.13),.032,.011,.141,GAME_PALE)
    g.box(0,2.64,-6.58,4.56,1.13,.14,GAME_BLUE,r=.06)
    g.label("二 楼   ←   游 戏 厅",0,3.23,-6.494,3.93,.48,CREAM)
    for z in (4.8,1.9,-1.1,-4.62):
        g.box(1.49,4.29,z,1.95,.11,.32,LAMP)
    coin_booth(Frame(g,-2.059,8.42))
    g.box(1.53,3.12,7.75,3.64,.81,2.04,OCEAN,r=.21)
    g.box(1.53,3.91,7.75,3.85,.12,2.2,GOLD,r=.28)
    g.label("二 楼  ·  游 戏 厅",1.56,3.52,8.798,3.02,.37,CREAM)
    for k in SIDES:
        for i in range(4):
            disk(g,1.5+k*1.61,1.36+i*.45,7.27,.091,.114,LAMP,12)


def arcade(g):
    entrance_level(g)
    # Large central cut-out. No collision riser at either end of the ramp.
    for a,b,c,d in ((-11.4,-.05,-8.7,8.7),(-.05,3.05,-8.7,-1.72),
                    (-.05,3.05,6.6,8.7),(3.05,11.4,-8.7,8.7)):
        terrace(g,a,b,c,d,GAME_DEEP,GAME_BLUE)
    # The Blender insert owns the interior surfaces and furnishings. Structural
    # collision for the well stays with the ramp, continuous from bottom to top.
    for k in SIDES:
        g.box(1.5+k*1.585,DECK-.4,2.461,.14,1.52,8.37,None,True)
    g.box(1.5,DECK,6.63,3.26,1.12,.143,None,True)
    up=Frame(g,y=DECK)
    def wall(f,a,b,window=False):
        x,w=(a+b)*.5,b-a
        f.box(x,-.45,0,w,4.088 if window else 5.58,.39,GAME_PALE,True)
        f.box(x,-.21,0,w,.17,.48,GAME_CYAN)
        f.box(x,.05,.029,w,.66,.43,GAME_BLUE)
        f.box(x,1.03,0,w,.15,.57,GAME_PALE)
        f.box(x,3.427,0,w,.16,.49,GAME_BLUE)
        if window:
            strip_window(f,a,b,0,3.638,4.16,3,GAME_BLUE)
            f.box(x,4.16,0,w,.97,.39,GAME_PALE,True)
        f.box(x,4.16,0,w,1.14,.414,GAME_CYAN)
        f.box(x,4.17,0,w,.23,.49,GAME_PALE)
        for u in positions(a,b,max(2,round(w/3)+1)):
            f.box(u,-.41,0,.24,5.6,.51,GAME_PALE,r=.07)
    for a,b in ((-11.4,.6),(.6,5.24),(5.24,11.4)):
        wall(Frame(up,0,8.7),a,b,a==.6)
    wall(Frame(up,-11.4,0,-pi/2),-8.7,8.7)
    for a,b in ((-11.4,-8.8),(-4.4,11.4)):
        wall(Frame(up,0,-8.7),a,b)
    for a,b in ((-8.7,3.05),(7.45,8.7)):
        wall(Frame(up,11.4,0,-pi/2),a,b)
    for y,h,ex,ink in ((5.03,.29,.74,GAME_PALE),(5.32,.42,.55,GAME_BLUE),
                       (5.74,.135,.77,GAME_CYAN),(5.875,.179,.46,GAME_PALE)):
        up.box(0,y,0,22.8+ex,h,17.4+ex,ink,r=1.2)
    up.box(0,6.05,-.8,15.46,.65,11.71,GAME_CYAN,r=4.2)
    up.box(0,6.68,-.8,14.46,.23,10.71,GAME_PALE,r=3.73)
    for x,z,r in ((-10.76,8.08,.913),(11.157,8.489,.438)):
        up.post(x,z,r,-.43,5.54,GAME_PALE,True,24)
        for y in (.17,.51,4.41,4.74):
            up.post(x,z,r+.058,y,.176,GAME_BLUE,sides=24)
    for x in (-8.72,-8.32,-7.92,7.92,8.32,8.72):
        up.box(x,-.28,9.12,.19,6.51,.71,GAME_CYAN if abs(x)==8.32 else GAME_PALE,r=.088)
    for j in range(2):
        up.box(0,.37+.31*j,8.989,16,.129,.15,CREAM)
    # Keep both giant arcade screen openings clear for the two bridges.
    up.box(-6.6,3.8,-8.7,4.4,1.31,.39,GAME_CYAN)
    up.box(11.4,3.8,5.25,.39,1.31,4.4,GAME_CYAN)
