"""Two streets around the dam. Plan coordinates are (east, upstream) in metres.
Only the numbered lot roots and Frame convert to the game's +Y up, -Z upstream.
The bridge heights, portals and main stair are fixed by the retained arcade.
"""
from math import atan2, ceil, cos, hypot, pi, sin, sqrt
from block_geometry import Geometry

from central_arcade import (
    Frame, DECK, CREAM, MILK, STONE, BISQUE, TEAL, MINT, OCEAN, FOAM, GLASS,
    SKY, GOLD, BRASS, CARAMEL, LAMP, CORAL, BRICK, PEACH, SUN, WINE, INK,
    GAME_BLUE, GAME_CYAN, GAME_PALE, SIDES, LANES, arcade, archway, civic_pier,
    ceiling_lamp, disk, oval, positions, rail, stairs, stripe, strip_window, tube,
)

PAPER, HONEY, AMBER = 'pfff3d4', 'ee79d31', 'ed87935'
VELLUM, RED, CLARET = 'pf3d299', 'ec94233', 'e712e35'
TILE, JADE, JADE_DARK = 'pcee4d7', 'e35b49e', 'e197777'
SLATE, SAND, CLAY = 'p4e6870', 'pf1d5ac', 'pce8b6a'
ARCADE = (109.4,545.8)
BOOK_SPAN = 12.5
# The v3 spillway toes reach northing 516.66. Keep the arcade and both
# bridges fixed while stepping the street entrances back from the dam.
CLINIC_N = 501.0
BOOK_SHIFT = 9.0
BOOK_DX = BOOK_SHIFT/sqrt(2)
MARBLE_SPAN = 22
# The 8.45 m front stair starts at 592.40, 13 m clear of the rear dam wall.
MUSEUM_X, MUSEUM_N, MUSEUM_FLOOR = 48,600.85,10.22
# Leave a service lane between the museum and the two hillside houses.
HILL_LOTS = {58:(28.4,631.0),59:(53.2,631.25)}
MUSEUM_DEPTH = 16.6
MUSEUM_INSET = MUSEUM_DEPTH/2-6.8
MUSEUM_WEST_RAIL = -12.55
# Keep supports out of the moving marble's perimeter. The two middle pairs
# butt against the stair cheeks, leaving no slot between a post and the flight.
MUSEUM_PIERS = ((-12.98,-3.62),(-12.98,-10.02),(4.48,-4.30),(4.48,-9.50),
                (12.25,-4.30),(12.25,-9.50),(21.42,MUSEUM_INSET-.79),(21.42,MUSEUM_INSET-MUSEUM_DEPTH+.79))


def grade(north):
    return 2+min(8,max(0,(north-558)*.16))


def from_arcade(x,z):
    return ARCADE[0]+(z-x)/sqrt(2), ARCADE[1]+(x+z)/sqrt(2)


def site(world, x,n,y=2,angle=0):
    return Frame(world,x,-n,angle,y)


def facade(world,a,b,y=2):
    """Frame of an edge, viewed from the right of a -> b in plan."""
    dx,dn=b[0]-a[0],b[1]-a[1]
    return site(world,*a,y,atan2(dn,dx)),hypot(dx,dn)


def partition(g,a,b,z,low,top,color,gaps=(),depth=.32):
    # Gaps are (centre, width, sill, lintel). No hidden risers at doorways.
    def piece(l,r,h,t):
        if r-l>.001 and t-h>.001:
            g.box((l+r)*.5,h,z,r-l,t-h,depth,color,True)
    cursor=a
    for x,w,s,t in sorted(gaps):
        assert cursor <= x-w/2+.001 and x+w/2 <= b+.001
        piece(cursor,x-w/2,low,top)
        # Drop doorway sills below the adjacent floor slab so wall tops never Z-fight decks/stairs.
        sill_top=s-.025 if (s<=.01 or abs(s-DECK)<.01) else s
        piece(x-w/2,x+w/2,low,sill_top)
        piece(x-w/2,x+w/2,t,top)
        cursor=x+w/2
    piece(cursor,b,low,top)


def deck(g,a,b,start,end,level,paint,edge=BRASS,thick=.39):
    x,z=(a+b)/2,(start+end)/2
    g.box(x,level-thick,z,b-a,thick,end-start,paint)
    g.box(x,level-thick+.09,z,b-a+.022,.093,end-start+.022,edge)
    g.face([(a,level,end),(b,level,end),(b,level,start),(a,level,start)],None,True)


def cornice(g,x,z,width,depth,base,paint,rad=.24):
    for h,t,d,ink in ((0,.185,.1,paint),(.17,.295,.46,CREAM),(.45,.069,.5,GOLD),
                      (.504,.185,.32,paint),(.674,.094,.11,CREAM)):
        g.box(x,base+h,z,width+d,t,depth+d,ink,r=rad+d*.5)


def threshold(g,x,z,w,h,paint,trim,sign=None,sign_width=None):
    """Two leaves folded back onto the reveals. Bright light inside an open door."""
    for k in SIDES:
        f=Frame(g,x+k*w/2,z)
        f.box(k*.14,0,.01,.32,h+.46,.67,paint,True,r=.055)
        f.box(-k*.012,.16,.34,.071,h-.14,.065,trim)
        f.box(k*.27,.06,.36,.19,h,.06,trim)
        f.box(k*.029,.025,-.82,.129,h-.09,1.53,paint)
        f.box(-k*.043,.6,-.84,.041,h-1,1.23,GLASS)
        f.box(-k*.14,.75,-1.34,.067,.78,.08,trim)
        f.box(k*.159,0,.028,.4,.27,.754,trim)
    g.box(x,h,z,w+.7,.35,.73,paint)
    g.box(x,h+.04,z+.41,w+.8,.061,.17,trim)
    g.box(x,h-.082,z-.2,w-.2,.095,.34,LAMP)
    if sign:
        span=sign_width or w+1.6
        g.box(x,h+.32,z+.33,span,1.17,.48,paint,r=.14)
        g.box(x,h+.34,z+.601,span-.14,.058,.07,trim)
        g.label(sign,x,h+.95,z+.593,span-.7,.76,CREAM)


def panes(g,x,z,w,sill,height,count,paint=CREAM,glass=GLASS):
    # Each pane has a reveal and its own reflection even on a long gallery.
    g.box(x,sill,z,w,height,.15,paint)
    step=(w-.146)/count
    for j in range(count):
        u=x+(j+.5-count*.5)*step
        g.box(u,sill+.092,z+.096,step-.069,height-.18,.054,glass)
    for u in positions(x-w/2+.073,x+w/2-.073,count+1):
        g.box(u,sill,z+.141,.087,height,.153,paint)
    g.box(x,sill+height*.737,z+.163,w,.073,.144,paint)
    g.box(x,sill-.093,z+.064,w+.22,.15,.41,'sf3e6cf',r=.041)
    g.box(x,sill+height-.088,z+.094,w+.126,.124,.334,paint)
    g.box(x,sill+height-.124,z+.133,w-.14,.046,.17,'b826a4b')


def link(g,length,books):
    """Two genuine spans. The uphill one climbs between two level thresholds."""
    rise=0 if books else MUSEUM_FLOOR-2
    accent,trim,floor=(GAME_BLUE,GAME_CYAN,GAME_PALE) if books else (RED,BRASS,VELLUM)
    lift=lambda d: DECK+rise*min(1,max(0,(d-1.6)/(length-3.2)))
    divisions=4 if books else 8
    stops=[0]+positions(1.6,length-1.6,divisions+1)+[length]
    for j,(a,b) in enumerate(zip(stops,stops[1:])):
        ha,hb=lift(a),lift(b)
        def panel(x,w,y,h,color,solid=False):
            near=[(x-w/2,ha+y,-a),(x+w/2,ha+y,-a),
                  (x+w/2,hb+y,-b),(x-w/2,hb+y,-b)]
            g.loft(near[::-1],[(u,v+h,z) for u,v,z in near[::-1]],color,solid)
        def band(x,w,y,dye):
            g.face([(x-w/2,ha+y,-a),(x+w/2,ha+y,-a),
                    (x+w/2,hb+y,-b),(x-w/2,hb+y,-b)],dye)
        panel(0,4.55,-.41,.4,CREAM)
        if ha==hb:
            band(0,4.4,.003,floor)
        g.face([(-2.2,ha,-a),(2.2,ha,-a),(2.2,hb,-b),(-2.2,hb,-b)],None,True)
        panel(0,4.88,3.54,.29,CREAM)
        panel(0,4.94,3.81,.12,trim)
        panel(0,4.74,3.91,.13,accent)
        if books:
            for index,col in enumerate(LANES):
                band((index-2.5)*.371,.296,.011,col)
        elif ha!=hb:
            # Small nosings rise over a single walkable slope, leaving the view open.
            step_d=(b-a)/6
            for k in range(6):
                d=a+step_d*k
                h=lift(d+step_d)
                g.box(0,h-.25,-d-step_d*.5,4.04,.25,step_d+.008,floor)
                g.box(0,h-.058,-d+.010,3.96,.064,.044,BRASS)
                for side in SIDES:
                    g.box(side*1.52,h-.002,-d-step_d*.5-.016,.24,.011,max(.04,step_d-.036),RED)
        for k in SIDES:
            x=k*2.15
            panel(x,.28,-.47,.65,accent,True)
            panel(x,.25,.16,.51,CREAM)
            panel(x,.33,.65,.105,GOLD)
            panel(x,.083,.75,2.52,None,True)
            panel(x,.21,3.11,.45,accent)
            panel(x,.13,2.84,.065,trim)
            panel(x,.45,-.33,.092,trim)
            tube(g,(k*1.925,ha+1.0,-a),(k*1.925,hb+1.0,-b),.062,trim)
            tube(g,(x,ha+2.52,-a),(x,lift(a+(b-a)*.32)+3.19,-a-(b-a)*.32),.093,accent)
            tube(g,(x,hb+2.52,-b),(x,lift(b-(b-a)*.32)+3.19,-b+(b-a)*.32),.093,accent)
            if books:
                band(k*1.69,.13,.014,accent)
    for j,d in enumerate(stops):
        h=lift(d)
        for k in SIDES:
            g.box(k*2.15,h-.44,-d,.36,4.26,.24,CREAM)
            g.box(k*2.15,h+.63,-d,.42,.25,.30,trim)
        g.box(0,h+3.33,-d,4.56,.23,.25,CREAM)
        g.box(0,h+3.31,-d,2.31,.048,.14,LAMP)
    for d,sign in ((0,1),(length,-1)):
        for k in SIDES:
            x=k*2.13
            tube(g,(x,lift(d)-1.51,-d),(x,lift(d+sign*2.3)-.37,-d-sign*2.3),.15,trim)
            g.box(x,lift(d)-1.59,-d,.41,1.43,.25,BRASS)


class LibraryLink(Frame):
    """Level landings on the arcade axis and the offset library axis."""
    def point(self,x,y,z):
        shift=BOOK_SHIFT*min(1,max(0,(-z-1.6)/(BOOK_SPAN-3.2)))
        return super().point(x-shift,y,z)


def arcade_block(lot):
    arcade(lot)
    link(LibraryLink(lot,-6.6,-8.7),BOOK_SPAN,True)
    link(Frame(lot,11.4,5.25,-pi/2),MARBLE_SPAN,False)
    # A lip visible above the canopy when coming down from the museum.
    f=Frame(lot,angle=pi)
    for i,col in enumerate((GAME_BLUE,GAME_CYAN,GAME_BLUE)):
        f.box(-(8.9-i*.34),4.45,8.997,.15,5.78,.57,col,r=.061)
    f.box(-2.25,5.69,9.12,11.2,2.37,.56,GAME_BLUE,r=.24)
    f.box(-2.25,5.75,9.416,10.9,2.24,.098,GAME_CYAN)
    f.box(-2.25,5.86,9.478,10.7,2.03,.095,'e18589f')
    f.label("游  戏  厅",-2.25,6.872,9.55,6.9,1.377,GAME_PALE)
    for k in SIDES:
        for j in range(3):
            disk(f,-2.25+k*(3.65+j*.62),6.86,9.54,.234,.093,(LAMP,GOLD,CORAL)[j])


def library(world):
    # A quiet, low entrance, then a long reading room running up to the link.
    g=site(world,*from_arcade(-6.6-BOOK_SHIFT,-8.7-BOOK_SPAN),2,-pi/4)
    w,d=8.75,28
    stripe(g,0,.028,d/2,2*w,d,VELLUM)
    stripe(g,0,.041,d/2,2*w-1,d-1,PAPER)
    partition(g,-w,w,d,0,9.96,PAPER,[(0,5.8,0,4.11)])
    partition(g,-w,w,0,0,9.96,VELLUM,[(0,4.4,DECK,DECK+3.65)])
    threshold(g,0,d,5.8,4.11,CARAMEL,GOLD)
    for k in SIDES:
        side=Frame(g,w*k,d/2,k*pi/2)
        # The spine-side clerestory is really open. Windows carry collision.
        side.box(0,0,0,d,1.11,.34,VELLUM,True)
        side.box(0,3.98,0,d,2.49,.34,PAPER,True)
        side.box(0,8.99,0,d,.99,.34,PAPER,True)
        for i in range(7):
            x=-12+i*4
            strip_window(side,x-2,x+2,0,1.11,3.98,2,CREAM,i%3!=0)
            strip_window(side,x-2,x+2,0,6.47,8.99,2,CREAM,True)
            side.box(x,1.19,.016,3.86,2.71,.033,'tbcdeca')
            side.box(x,6.48,.016,3.86,2.49,.033,'tbcdeca')
        for u in range(-14,15,4):
            side.box(u,0,0,.4,10.06,.88,PAPER,True,r=.057)
            side.box(u,.15,.46,.24,9.74,.19,HONEY)
            side.box(u,.07,0,.61,.43,.98,CARAMEL)
        for h,t,p,dy in ((.1,.35,.39,CARAMEL),(4.03,.17,.88,HONEY),
                         (4.22,.31,1.24,PAPER),(4.54,.082,1.25,GOLD),(9.02,.37,.52,AMBER)):
            side.box(0,h,p*.48,d+.26,t,p,dy)
        for i in range(3):
            g.box(k*(4.65+i*1.58),.02,d+.23,.8,9.86,.65,(HONEY,AMBER,CARAMEL)[i])
            g.box(k*(4.65+i*1.58),.43,d+.61,.36,8.87,.26,CREAM)
        # Each leaf folds down into a valley on the centre line.
        for j in range(4):
            y=9.79+j*.231
            a=w+1.37-j*.31
            b=1.89+.065*j
            leaf=[(0,y),(a*k,y+b),(a*k,y+b+.20),(0,y+.20)]
            g.profile(leaf if k>0 else leaf[::-1],d/2,d+2.71-j*.19,(AMBER,CREAM,HONEY,PAPER)[j])
            g.box(k*(a-.04),y+b,d/2,.21,.29,d+2.78-j*.19,CREAM)
    # Thin spine between folded roof sheets, visible through the glazed high slot.
    for k in SIDES:
        lip=[(0,9.68),(w*k,9.68),(w*k,11.52),(0,9.93)]
        g.profile(lip if k>0 else lip[::-1],d,.26,SUN)
        g.profile(lip if k>0 else lip[::-1],0,.26,SUN)
    g.box(0,5.33,d+.32,16.91,2.05,.72,HONEY,r=.21)
    g.box(0,5.45,d+.712,16.64,1.82,.13,CREAM)
    g.label("赛 书 图 书 馆",0,6.37,d+.806,13.21,1.27,CARAMEL)
    g.box(0,4.32,d+1.46,18.61,.3,3.54,PAPER,r=.39)
    g.box(0,4.62,d+1.46,18.66,.089,3.63,GOLD,r=.4)
    for x in (-7.81,-3.66,3.66,7.81):
        civic_pier(g,x,d+2.64,4.32)
    for k in SIDES:
        g.box(k*5.61,.033,d+1.77,4.87,.038,3.43,VELLUM)
    # Leave the ground-floor reading room below the viewing gallery.
    deck(g,-w,w,0,7,DECK,PAPER,HONEY)
    deck(g,-w,-5.27,7,23.33,DECK,PAPER,HONEY)
    rail(g,(-5.27,7),(-5.27,23.33),DECK,CARAMEL)
    rail(g,(-5.27,23.33),(-8.63,23.33),DECK,CARAMEL)
    rail(g,(-5.27,7),(3.92,7),DECK,CARAMEL)
    rail(g,(7.26,7),(8.64,7),DECK,CARAMEL)
    stairs(g,5.59,16.49,7,3.34,HONEY,'ef7cc74')
    for x,z in ((-5.62,7.09),(-5.62,14.9),(-5.62,22.94),(-1.01,6.7),(3.2,6.7)):
        civic_pier(g,x,z,DECK-.39)
    for z in (3,8.5,14,19.5,25):
        g.box(0,9.46,z,17.59,.48,.28,CREAM)
        for x in (-4.2,4.2):
            ceiling_lamp(g,x,8.4,z,.64,1.28)
    for i,col in enumerate(LANES[::-1]):
        stripe(g,(i-2.5)*.371,DECK+.01,2.19,.296,4.37,col)
    for x in (-3.81,3.81):
        stripe(g,x,.051,21.72,.094,12.39,HONEY)
    g.box(-.75,3.863,7.01,6.13,.89,.29,CREAM,r=.082)
    g.label("请 保 持 安 静",-.75,4.291,7.191,5.6,.47,CARAMEL)


def stepped_entry(g,start,end,width,height,paint,accent,count,carpet=None):
    """Broad approach from sloping terrain. Only the continuous slant collides."""
    run=(start-end)/count
    for j in range(count):
        z=start-run*(j+.5)
        step=height*(j+1)/count
        # Penetrate riser 20mm inside tread so paint.top != CREAM.bottom under cull_disabled.
        g.box(0,-.08,z,width,step+.040,run,paint)
        if j==count-1:
            # Trim top tread 2mm short of upper deck so it never overlaps the landing floor.
            front=end+run+.013
            back=end+.002
            g.box(0,step-.06,(front+back)*.5,width+.02,.06,front-back,CREAM)
        else:
            g.box(0,step-.06,z,width+.02,.06,run+.026,CREAM)
        g.box(0,step-.064,z+run*.5+.006,width+.032,.069,.036,accent)
        if carpet:
            c_d=max(.04,run-.034)
            g.box(0,step-.003,z-.012,width*.56,.012,c_d,carpet)
            for k in SIDES:
                g.box(width*.255*k,step+.005,z-.012,.06,.007,max(.02,c_d-.006),GOLD)
    # Flush solid threshold bar covering the 2mm seam to the upper landing deck.
    g.box(0,height-.064,end,width+.032,.069,.052,paint)
    half=width/2
    # Above a sloping footway, close the landing and its jambs to side entry.
    if end>.01:
        g.box(0,-1.08,end/2,width,height+1.04,end,None,True)
    g.face([(-half,-.018,start),(half,-.018,start),
            (half,height+.055,end),(-half,height+.055,end)],None,True)
    for k in SIDES:
        x=(half-.13)*k
        side=[(x,-.44,start),(x,-.44,end),(x,height+1.03,end),(x,1.03,start)]
        g.face(side,None,True)
        g.face(side[::-1],None,True)
        for h,r,col in ((.14,.11,paint),(.55,.044,accent),(1,.09,paint),(1.084,.042,GOLD)):
            tube(g,(x,h,start),(x,h+height,end),r,col)
        for f in positions(0,1,1+ceil((start-end)/1.13)):
            g.post(x,start+(end-start)*f,.058,f*height,1.01,paint)
        g.post(x,start,.14,-.55,1.68,paint)
        oval(g,x,1.18,start,.16,.16,.16,accent,12,6)


def gallery_link(world):
    # The projecting loggia stays open underneath, clear of the street bend.
    a=from_arcade(11.4+MARBLE_SPAN,1.25)
    b=from_arcade(11.4+MARBLE_SPAN,11.25)
    c,d=(MUSEUM_X+27.65,MUSEUM_N),(MUSEUM_X+14.5,MUSEUM_N)
    east,west=(87.53,MUSEUM_N-4.35),(78.58,MUSEUM_N-11.52)
    top=MUSEUM_FLOOR+DECK
    for loop in ((d,c,east,west),(west,east,b,a)):
        pts=[(x,-n) for x,n in loop]
        world.slab(pts,top-.58,.58,VELLUM)
        world.face([(x,top,z) for x,z in reversed(pts)],None,True)
        world.slab(pts,top+4.5,.38,RED)
        world.slab(pts,top+4.88,.16,GOLD)
        world.slab(pts,top+5.04,.22,CREAM)
    for p,q in ((a,b),(b,east),(east,c),(d,west),(west,a)):
        g,length=facade(world,p,q,top)
        if p==a:
            rail(g,(0,0),(1.8,0),0,RED)
            rail(g,(6.2,0),(length,0),0,RED)
            bays=[0,1.59,6.41,length]
        else:
            rail(g,(0,0),(length,0),0,RED)
            bays=positions(0,length,round(length/4.7)+1)
        g.box(length/2,-.41,0,length,.18,.28,RED)
        g.box(length/2,-.17,0,length,.073,.29,BRASS)
        for i,(l,r) in enumerate(zip(bays,bays[1:])):
            g.box(l,0,0,.39,4.52,.45,CREAM,True)
            g.box(l,.79,0,.46,.21,.53,GOLD)
            if r-l>2:
                archway(g,(l+r)/2,0,r-l,3.04,1.09,4.51,CREAM,BRASS,.39)
            if i==0 or (i==2 and p in (b,east,d)):
                base=grade(p[1]+(q[1]-p[1])*l/length)-top-.29
                f=Frame(g,l,0,y=base)
                civic_pier(f,0,0,-base-.58,VELLUM)
        g.box(length,0,0,.39,4.54,.46,CREAM,True)
    # A brass trough follows the bend in the uphill exhibit wing.
    for i in range(2):
        pts=[(x+i*.37,top+.012,-n) for x,n in ((89.79,573.01),(83.18,MUSEUM_N-12.43),(79.19,MUSEUM_N-8.75),(69.1,MUSEUM_N))]
        for p,q in zip(pts,pts[1:]):
            tube(world,p,q,.047,RED if i==0 else GOLD)


def museum(world):
    # The street stair follows the slope. The upper door meets the extended loggia.
    base=MUSEUM_FLOOR
    g=site(world,MUSEUM_X,MUSEUM_N,base)
    floor=grade(MUSEUM_N-8.45)
    stepped_entry(Frame(g,y=floor-base),8.45,1.63,16.3,base-floor,RED,BRASS,20)
    deck(g,-8.15,8.15,0,1.63,0,VELLUM,BRASS,3.11)
    for k in SIDES:
        rail(g,(k*8.02,0),(k*8.02,1.73),0,RED)
    # Foundation walls stop at the entrance. The stair lip is an open edge.
    depth=MUSEUM_DEPTH
    half=depth*.5
    g.box(5,-4.88,-half,46,4.868,depth,CLAY)
    deck(g,-18,28,-depth,0,0,BISQUE,AMBER)
    partition(g,-18,28,0,-4.41,12.12,VELLUM,
              [(0,7,0,4.21),(21,7.44,DECK,DECK+4.19)])
    partition(g,-18,28,-depth,-1.62,12.1,CREAM)
    for x,k in ((-18,-1),(28,1)):
        f=Frame(g,x,-half,k*pi/2)
        f.box(0,-4.42,0,depth,6.2,.36,VELLUM,True)
        strip_window(f,-half,half,0,1.78,4.1,6,BRASS,True)
        f.box(0,4.1,0,depth,1.91,.36,AMBER,True)
        strip_window(f,-half,half,0,6.01,10.05,6,BRASS,True)
        f.box(0,10.05,0,depth,2.1,.36,VELLUM,True)
        for z in positions(-half,half,5):
            f.box(z,-4.51,0,.53,16.56,.68,CREAM,True)
            f.box(z,.27,.39,.2,10.42,.09,AMBER)
    for x in (-14.07,-7.77,7.77,14.07):
        panes(g,x,.24,5.1,.81,3.43,3,BRASS,'g945f47')
        panes(g,x,.24,5.1,5.26,3.56,3,BRASS,'gd58745')
        archway(g,x,1.04,6.33,7.36,2.83,10.83,AMBER,CREAM,.59)
        g.box(x,4.51,.64,6.18,.38,1.36,CREAM)
        g.box(x,4.61,1.36,6.17,.146,.11,RED)
        for dx in (-2.35,-1.18,0,1.18,2.35):
            g.box(x+dx,4.86,1.25,.049,.89,.053,RED)
        g.box(x,5.72,1.26,6.21,.082,.09,RED)
    for x in (-17.28,-10.92,-4.55,4.55,10.92,17.28):
        f=Frame(g,x,1.04,y=-4.5)
        civic_pier(f,0,0,12.04,CREAM)
        f.box(0,11.83,0,.65,3.48,.67,CREAM)
        f.box(0,4.58,0,.99,.38,.99,RED,r=.06)
    # A layered cream-stone portal, with the museum red and brass kept in the focal trim.
    archway(g,0,1.91,12.08,7.02,3.48,10.92,AMBER,CREAM,.72)
    for x in (-6.08,6.08):
        civic_pier(g,x,1.91,10.72,CREAM)
        g.box(x,1.15,2.27,.115,8.47,.075,BRASS,r=.035)
    g.box(0,10.55,1.94,13.08,.39,1.05,CREAM,r=.12)
    g.box(0,10.91,1.94,12.74,.12,.92,GOLD,r=.08)
    g.box(5,4.54,1.86,45.2,.27,.63,PAPER,r=.08)
    g.box(5,4.79,1.86,45.0,.075,.70,GOLD,r=.05)
    threshold(g,0,.03,7,4.21,RED,BRASS)
    g.box(0,5.87,1.24,15.8,1.82,.74,RED,r=.24)
    g.box(0,5.86,1.637,15.6,.076,.079,GOLD)
    g.label("弹 珠 博 物 馆",0,6.82,1.655,13.26,1.24,CREAM)
    for k in SIDES:
        disk(g,k*6.86,6.81,1.664,.38,.12,GOLD)
    # The main arch cradles a single silver sphere, with red rails running outwards.
    oval(g,0,9.35,1.58,1.16,1.16,1.16,MILK,24,12,True)
    for y in (10.91,11.26):
        g.box(5,y,.28,46,.18,1.86,RED)
        g.box(5,y+.16,1.21,46,.046,.16,GOLD)
    cornice(g,5,.65-half,47.73,depth+2.39,11.75,PAPER)
    # The stair, hoist and gallery share a frame. Its centre line is d=-6.8.
    g=Frame(g,0,-MUSEUM_INSET)
    back,front=MUSEUM_INSET-depth,MUSEUM_INSET
    for x in positions(-15,25,9):
        g.box(x,12.47,-6.62,4.44,.55,depth-3.27,BRASS,r=.31)
        g.box(x,12.93,-6.62,4.08,.24,depth-3.63,'g9dcaba',r=.26)
    # A ring around a clear two-storey hall. The front balcony bridges the doors.
    left=MUSEUM_WEST_RAIL
    for a,b,c,d in ((-18,28,back,-10.27),(-18,28,-3.39,front),
                    (-18,left,-10.27,-3.39),(12.71,28,-10.27,-3.39)):
        deck(g,a,b,c,d,DECK,PAPER,BRASS)
    for a,b in (((left,-3.39),(12.71,-3.39)),((left,-10.27),(12.71,-10.27)),
                ((left,-10.27),(left,-3.39)),((12.71,-10.27),(12.71,-8.9)),
                ((12.71,-4.9),(12.71,-3.39))):
        rail(g,a,b,DECK,RED)
    stairs(Frame(g,12.71,-6.9,-pi/2),0,9.43,0,4,AMBER,RED)
    for x,z in MUSEUM_PIERS:
        civic_pier(g,x,z,DECK-.39)
        # Short corbels pick up the balcony edges above the two stair cheeks.
        if 3.28<x<12.71:
            sign=1 if z>-6.9 else -1
            for y,w,h,d,col in ((3.93,.69,.19,.94,AMBER),(4.12,.81,.21,1.52,CREAM),
                                (4.34,.93,.08,1.65,BRASS)):
                g.box(x,y,z+sign*(d/2-.36),w,h,d,col,r=.057)
    for x in (-12,-6,0,6,12,18,24):
        g.box(x,11.23,-6.8,.29,.67,depth-.05,BRASS)
        ceiling_lamp(g,x,9.86,-6.8,.77,1.53)
        panes(Frame(g,angle=pi),-x,.2-back,5.31,5.55,4.33,3,BRASS,'gbb8256')
    # The Blender insert supplies the exhibits inside this continuous gallery.
    for i,r in enumerate((.21,.12)):
        g.ring(-3.71,.008+.01*i,-6.8,16.1-i*.99,6.23-i*.99,2.87-i*.46,r,RED if i else BRASS)
    gallery_link(world)


def hospital(world):
    # Street ward. The return wing is set back, so the clinic hides the club
    # until the street swings around it. The two entrances do not share a lobby.
    g=site(world,-86,CLINIC_N)
    stripe(g,0,.017,0,30,16,TILE)
    stripe(g,0,.023,0,29.3,15.2,FOAM)
    partition(g,-15,15,8,0,9.12,PAPER)
    partition(g,-15,15,-8,0,9.12,PAPER,[(-9.45,5.4,0,3.54)])
    west=Frame(g,-15,0,-pi/2)
    partition(west,-8,8,0,0,9.12,PAPER)
    f=Frame(g,15,0,pi/2)
    partition(f,-8,8,0,0,9.12,FOAM,[(-.3,5,0,3.68)])
    threshold(f,-.3,0,5,3.68,JADE_DARK,CREAM)
    for k in SIDES:
        panes(f,k*5.61,.19,3.65,.88,2.52,3,CREAM,SKY)
        for u in (-6.7,-5.27,-3.84,3.84,5.27,6.7):
            f.box(u,.071,.395,.071,.62,.042,JADE)
    for i in range(3):
        f.box(0,4.76+.134*i,.21,16.3,.091,.31,JADE)
    panes(f,0,.21,14.7,5.72,2.48,11,CREAM,GLASS)
    # Continuous white canopy with a gold lip across the corner.
    for y,h,ex,ink in ((3.77,.33,0,CREAM),(4.1,.089,.13,GOLD),(4.19,.18,-.22,MILK)):
        g.box(1.59,y,.99,33.73+ex,h,20.23+ex,ink,r=2.17)
    for x,z in ((-13,10.03),(-5,10.03),(3,10.03),(10,10.03),(17.12,7.19),(17.12,-6.61)):
        g.post(x,z,.159,0,3.8,CREAM,True)
        g.post(x,z,.23,.02,.47,JADE_DARK)
        g.post(x,z,.25,3.42,.37,JADE,sides=16,top=.44)
    for i in range(5):
        x=-12+i*6
        panes(g,x,8.17,5.63,.93,2.48,4,CREAM,SKY)
        panes(g,x,8.17,5.63,5.2,2.92,4,CREAM,GLASS)
        if i>1:
            panes(Frame(g,angle=pi),-x,8.17,5.52,5.22,2.9,4,CREAM,SKY)
    cornice(g,0,0,31.25,17.41,8.79,JADE,1.51)
    g.box(-1.77,9.54,.12,23.1,1.08,11.02,FOAM,r=2.16)
    g.box(-1.77,10.62,.12,23.47,.24,11.36,CREAM,r=2.29)
    f.box(-.3,4.28,2.69,9.32,1.73,.54,JADE_DARK,r=.16)
    f.box(-.3,5.93,2.69,9.51,.107,.63,CREAM,r=.2)
    f.label("医   院",.63,5.162,2.99,5.86,1.15,CREAM)
    for w,h in ((1.15,.36),(.36,1.15)):
        f.box(-3.23,5.14-h/2,3.014,w,h,.148,MILK)
    for x in (-9.45,.21,9.54):
        g.box(x,4.26,0,.44,4.89,15.96,CREAM)
    g.box(0,4.39,0,30,.33,16,PAPER)
    # One low public hall leads into the double-depth wing along the street.
    h=site(world,-103.5,534.5)
    stripe(h,0,.019,0,27,29,TILE)
    stripe(h,0,.033,0,25.9,27.92,'pe2eee1')
    partition(h,-13.5,2.33,14.5,0,10.77,PAPER)
    partition(h,2.33,13.5,14.5,0,10.77,PAPER,[(8.05,5.4,0,3.54)])
    # Link the offset wards under the awning. Pull the front block clear of
    # the inside turn without changing the shared wall with the uphill club.
    span=520-(CLINIC_N+8)
    mid=14.5+span*.5
    for x in (5.21,10.89):
        h.box(x,0,mid,.32,4.17,span+.04,FOAM,True)
        h.box(x,.47,mid,.38,.26,span+.09,JADE)
    h.box(8.05,3.55,mid,6.17,.72,span+.05,CREAM)
    stripe(h,8.05,.031,mid,5.46,span+.03,TILE)
    for z in positions(16.0,13+span,3):
        h.box(8.05,3.42,z,2.6,.12,.43,LAMP)
        for x in (5.51,10.59):
            h.box(x,0,z,.23,3.55,.37,CREAM)
    for k in SIDES:
        wall=Frame(h,k*13.5,0,k*pi/2)
        wall.box(0,0,0,29,10.77,.32,FOAM,True)
        for i in range(6):
            x=-12+i*4.8
            panes(wall,x,.19,4.41,1.09,2.41,3,CREAM,SKY)
            panes(wall,x,.19,4.41,6.39,2.57,3,CREAM,GLASS)
            wall.box(x,3.83,.56,4.79,.18,1.39,CREAM)
            wall.box(x,4.009,1.19,4.79,.09,.16,GOLD)
            for u in (-1.71,0,1.71):
                wall.box(x+u,.059,.179,.037,.81,.04,JADE)
        for u in positions(-14.4,14.4,7):
            wall.box(u,.11,.21,.23,10.28,.45,CREAM)
        wall.box(0,4.24,.21,29,.19,.44,JADE)
        wall.box(0,4.56,.21,29,.088,.44,CREAM)
    # Sight break before the family room. No door from here to the gambling side.
    partition(h,-13.5,13.5,-4.8,0,4.45,CREAM,[(4.66,3.65,0,3.15)])
    threshold(h,4.66,-4.8,3.65,3.15,JADE_DARK,MINT,"家庭关系沟通辅导室",7.4)
    h.box(-4.3,0,5.64,.33,4.44,12.25,CREAM,True)
    h.box(-4.3,.24,5.64,.38,.45,12.25,MINT)
    h.box(0,4.445,0,27,.31,29,PAPER)
    for z in (-11.6,-7.2,-1.7,4.3,10.84):
        for x in (-8.4,.21,7.6):
            h.box(x,4.31,z,2.68,.15,.54,LAMP)
    cornice(h,0,0,28.22,30.23,10.28,JADE,1.17)
    h.box(0,11.03,0,17.15,.89,20.28,CREAM,r=.84)
    h.box(0,11.88,0,17.44,.15,20.57,MINT,r=.94)
    # A single common wall. Front-only silver backing obscures the side room.
    # From the other side the transparent surface and the mullions stay visible.
    mirror=site(world,-106,549)
    partition(mirror,-11,16,0,0,10.65,CREAM,[(0,10.8,.89,4.12)])
    mirror.box(0,.89,0,10.8,3.23,.04,None,True)
    pane=Geometry()
    world.base.moving={'辅导室 · 镜面':pane}
    for z,color,target in ((.025,'m85afb7',pane),(-.035,'t96ccc5',world.base)):
        points=[(-5.4,.89,z),(5.4,.89,z),(5.4,4.12,z),(-5.4,4.12,z)]
        target.face([world.point(*mirror.point(*p)) for p in points],color)
    for y in (.89,4.12):
        mirror.box(0,y-.078,0,11.18,.16,.54,JADE_DARK)
    for x in (-5.45,-1.82,1.82,5.45):
        mirror.box(x,.83,0,.115,3.38,.35,JADE_DARK)
    mirror.box(0,.69,.19,11.17,.19,.69,CREAM)
    mirror.box(0,1.62,-.21,11.22,.082,.35,BRASS)


def casino(world):
    # The upper hall is level. Its brass threshold sits on the cross-slope,
    # away from the single-sided mirror in the low, windowless side room.
    base,lower=9.58,3.48
    g=site(world,-93,579,base,pi/4)
    start,end=7.90,1.30
    # Symmetrical Beaux-Arts axial arrival terrace aligned squarely with the Casino facade:
    # zero-burial 6-step grand left wing + beveled marble apron on the downhill side, and
    # wide-open flush beveled marble threshold on the uphill right side (strictly above grade).
    landing_y=5.02
    stepped_entry(Frame(g,y=landing_y-base),start,end,7.76,base-landing_y,BRASS,GOLD,24,CLARET)
    # Level rectangular terrace (x in [-3.98, +3.98], z in [7.90, 9.95]) — zero top==bottom seams!
    tw,td=7.96,2.05
    tz=(start+start+td)*.5
    gl=Frame(g,y=landing_y-base)
    gl.box(0,-2.20,tz,tw-.02,2.17,td,BRASS,True)
    gl.box(0,-.20,tz+.02,tw+.02,.07,td+.06,GOLD)
    gl.box(0,-.06,tz+.04,tw,.06,td+.08,VELLUM)
    gl.face([(-tw/2,0,start+td),(tw/2,0,start+td),(tw/2,0,start),(-tw/2,0,start)],None,True)
    gl.box(0,-.003,tz-.06,7.76*.56,.012,td-.32,CLARET)
    for k in SIDES:
        gl.box(7.76*.255*k,.005,tz-.06,.06,.007,td-.34,GOLD)
    # Symmetrical front balustrade + twin corner newel posts
    fz=start+td-.13
    rail(gl,(-tw/2-.016,fz),(tw/2-.12,fz),0,BRASS)
    for k in SIDES:
        nx=k*(tw/2-.12)
        gl.post(nx,fz,.14,-.06,1.19,BRASS)
        oval(gl,nx,1.18,fz,.16,.16,.16,GOLD,12,6)
    def marble_apron(x0,x1,z0,z1,y_in):
        """Beveled VELLUM stone transition apron strictly above grade at x0, flush with grade at x1."""
        def gpt(x,z,y=None):
            wx,_,wz=g.point(x,0,z)
            return (wx,(grade(-wz)+.014) if y is None else y,wz)
        a,b,c,d=gpt(x0,z0,y_in),gpt(x0,z1,y_in),gpt(x1,z1),gpt(x1,z0)
        top=[a,b,c,d] if x1>x0 else [d,c,b,a]
        world.face(top,VELLUM)
        world.face(top,None,True)
        bot_y=2.80
        for p,q in ((b,c),(c,d),(d,a)) if x1>x0 else ((a,d),(d,c),(c,b)):
            world.face([p,(p[0],bot_y,p[2]),(q[0],bot_y,q[2]),q],BRASS)
    # Right (uphill) wide-open 2.05m flush beveled marble welcome threshold (all corners <= 4.99m < 5.02m)
    marble_apron(tw/2,tw/2+.62,start,start+td,landing_y)
    # Left (downhill) wide-open 2.05m 6-step grand wing (foot 3.88m strictly above grade 3.78m!) + marble apron
    left_foot,left_run=3.88,2.04
    left_x0=-tw/2-.016
    left_g=Frame(g,left_x0,tz,-pi/2,left_foot-base)
    stepped_entry(left_g,left_run,0.0,td,landing_y-left_foot,BRASS,GOLD,6,CLARET)
    left_g.box(0,-.70,left_run*.5,td-.02,.65,left_run-.02,BRASS)
    rail(gl,(left_x0,start+.13),(-3.75,start),0,BRASS)
    marble_apron(left_x0-left_run,left_x0-left_run-.90,start,start+td,left_foot)
    deck(g,-3.88,3.88,0,end,0,VELLUM,BRASS,5.65)
    # Flush brass doorway threshold saddles bridging interior carpet cleanly to exterior deck & linkway stair
    g.box(0,-.03,-.08,5.1,.036,.26,BRASS)
    g.box(-10.89,-.03,-5.4,.18,.035,4.54,BRASS)
    for k in SIDES:
        rail(g,(k*3.75,0),(k*3.75,end-.10),0,BRASS)
    g.box(5.5,-7.35,-7,32.72,6.96,13.72,CLAY)
    deck(g,-10.86,21.86,-13.86,-.14,0,CLARET,BRASS)
    partition(g,-11,22,0,-7.33,9.35,'pe1aa73',[(0,5.1,0,4.06)])
    partition(g,-11,22,-14,-7.33,9.35,CARAMEL)
    left=Frame(g,-11,0,pi/2)
    partition(left,0,14,0,-7.27,9.35,CARAMEL,[(5.4,4.5,0,4.14)])
    g.box(22,-7.29,-7,.36,16.61,14,STONE,True)
    for x in (-8.65,-4.86,4.86,8.65,12.44,16.23,20.02):
        panes(g,x,.17,3.02,.87,4.64,2,BRASS,'g694031')
        for k in SIDES:
            g.box(x+k*1.6,-6.84,.22,.21,14.54,.45,CREAM)
            g.box(x+k*1.6,.15,.49,.118,5.59,.18,BRASS)
        g.box(x,.43,.61,3.42,.36,1.32,CARAMEL,r=.09)
        g.box(x,.78,.61,3.42,.064,1.36,GOLD,r=.09)
        g.box(x,-4.09,.21,3.16,3.34,.27,STONE)
        for y in (-3.81,-3.12,-2.43,-1.74,-1.05):
            g.box(x,y,.37,2.81,.069,.17,CREAM)
    for y,h,paint,off in ((-.37,.21,BRASS,.31),(5.76,.29,BRASS,.51),(6.09,.11,GOLD,.52),
                          (7.21,.17,CREAM,.34),(7.54,.23,CLARET,.38)):
        g.box(5.5,y,off-.26,33.48,h,.73,paint)
    # The entrance recess keeps the deep red local to the doorway.
    for k in SIDES:
        g.box(k*3.23,-.03,1.08,.61,4.96,2.62,CLARET,True)
        g.box(k*3.23,.021,2.37,.68,4.86,.24,BRASS)
        for i in range(3):
            g.box(k*(3.03+i*.202),.02,2.534,.058,4.7,.095,GOLD)
        g.box(k*2.88,1.21,1.7,.19,1.49,.247,LAMP)
    threshold(g,0,0,5.1,4.06,BRASS,GOLD)
    g.box(0,4.35,1.46,8,.35,3.53,BRASS,r=.31)
    g.box(0,4.7,1.43,8.28,.13,3.48,GOLD,r=.36)
    g.box(0,4.83,1.47,7.58,1.24,3.25,CLARET,r=.26)
    g.label("赌   场",0,5.47,3.125,4.26,.89,CREAM)
    cornice(g,5.5,-7,34.3,15.44,8.38,CLARET,.66)
    g.box(5.5,9.13,-7,27.84,1.09,11.5,CARAMEL,r=2.21)
    g.box(5.5,10.21,-7,28.31,.24,11.93,CREAM,r=2.39)
    for x in (-8.2,0,8.2,16.4):
        g.box(x,7.52,-7,.39,.83,13.87,BRASS)
        for z in (-4.2,-10.22):
            ceiling_lamp(g,x,6.03,z,.79,1.54)
    for i in range(2):
        g.ring(5.45,.009+i*.011,-7,31.1-i*.61,11.85-i*.61,1.09-i*.26,.08,GOLD)
    # Descend behind the left wall. The outside has the same finish as the
    # service wing. Nothing on the street identifies the room at the far end.
    linkway=Frame(g,-11,-5.4,-pi/2,lower-base)
    rise=base-lower
    stairs(linkway,0,17,0,4.5,BRASS,CLARET,rise,34)
    for k in SIDES:
        linkway.box(k*2.4,-1.87,8.5,.32,12.82,17.1,STONE,True)
        linkway.box(k*2.4,7.16,8.5,.43,.28,17.16,CREAM)
    linkway.box(0,10.78,8.5,5.45,.55,17.5,BRASS)
    for i in range(4):
        linkway.box(0,10.67,2.3+4.08*i,2.31,.12,.43,LAMP)
    def corner(x,z):
        return (-93+(x+z)/sqrt(2),579+(x-z)/sqrt(2))
    p,q=corner(-28,-7.65),corner(-28,-3.15)
    pts=[(-120,549),(-96,549),(-96,q[1]),q,p,(-120,p[1])]
    # The stair makes a re-entrant corner. Split at the jamb to keep slabs convex.
    for patch in ((pts[0],pts[1],pts[2],(-120,q[1])),((-120,q[1]),q,p,pts[5])):
        loop=[(x,-n) for x,n in reversed(patch)]
        world.slab(loop,1.77,lower-1.77,CLARET)
        world.face([(x,lower,z) for x,z in reversed(loop)],None,True)
        world.slab(loop,lower+5.33,.53,STONE)
    world.box(-118.5,1.67,-549,3.11,7.52,.39,CARAMEL,True)
    for i in (1,2,4,5):
        f,l=facade(world,pts[i],pts[(i+1)%len(pts)],lower)
        f.box(l/2,-1.75,0,l+.11,7.12,.34,CARAMEL,True)
        f.box(l/2,4.85,0,l+.25,.32,.6,CREAM)
    cap,span=facade(world,q,p,lower)
    cap.box(span/2,4.35,0,span+.27,6.68,.33,STONE)
    for x in (-115,-109,-102):
        world.box(x,lower+4.92,-554,2.31,.39,.54,LAMP)
    world.box(-106,lower+.103,-549.36,11.59,.085,.56,BRASS)


# Intermediate points describe a walk, not a road spline locked to the towers.
# The two forks stay on the water. The existing bridge decks and circular
# fountain plazas retain their mosaics, hatches and railings.
WEST = [(-17.46,488),(-27,488.3),(-35,489.8),(-48,493),(-56,495.5),(-62.5,500),
        (-64.2,508),(-67.2,512.2),(-71.1,513.03),(-78.4,513.03),(-81.34,517.25),
        (-82.04,527.1),(-83.48,538),(-86,551),(-86.1,561.4),(-83.64,569.4),
        (-81.09,575.27),(-80.92,578.8),(-76.05,584.8),(-56.4,588.2),(-34,592),(-22,596.5),
        (-15.2,602.11),(-12.15,603.26),(-8.69,603.5),(-7.88,603.5)]
EAST = [(17.18,488),(25,488),(37,490.24),(49,494.37),(58,497.48),(66.4,502.7),
        (74.35,509.83),(80.64,514.27),(82.12,518.64),(83.9,525.8),(90.63,542.22),
        (89.44,549.4),(84.14,562.87),(82.78,573.4),(80.52,581.72),(74.2,585.13),
        (64,585.84),(51,585.92),(39.1,586.76),(25.8,594.58),(17.8,600.08),(12.42,603.28),
        (9.45,603.5),(6.89,603.5)]


def sweep(path):
    """Short tangent blends on street corners only. Preserve the long diagonals."""
    def mix(a,b,t):
        return tuple(u+(v-u)*t for u,v in zip(a,b))
    pts=path[:1]
    for a,b,c in zip(path,path[1:],path[2:]):
        p,q=mix(a,b,.67),mix(b,c,.33)
        for t in (0,.25,.5,.75,1):
            pts.append(mix(mix(p,b,t),mix(b,q,t),t))
    pts.append(path[-1])
    normals=[]
    for a,b in zip(pts,pts[1:]):
        dx,dn=b[0]-a[0],b[1]-a[1]
        length=hypot(dx,dn)
        normals.append((-dn/length,dx/length))
    def offset(i,dist):
        p,q=normals[max(0,i-1)],normals[min(i,len(normals)-1)]
        f=dist/(1+p[0]*q[0]+p[1]*q[1])
        return tuple(u+f*(v+w) for u,v,w in zip(pts[i],p,q))
    return pts,offset


def street_lamp(world,x,n,col):
    g=site(world,x,n,grade(n))
    g.post(0,0,.241,-.12,.56,CREAM,True)
    g.post(0,0,.21,.39,.29,col)
    g.post(0,0,.121,.54,3.13,col,True,12,.081)
    g.post(0,0,.23,3.27,.12,BRASS)
    g.post(0,0,.156,3.61,.38,BRASS,sides=12,top=.35)
    oval(g,0,4.24,0,.411,.493,.411,LAMP,12,8)
    g.post(0,0,.19,4.65,.124,col,sides=12,top=.061)
    for k in SIDES:
        tube(g,(0,2.88,0),(.49*k,3.58,0),.041,GOLD)
        tube(g,(.49*k,3.58,0),(0,3.92,0),.041,GOLD)


def seat(world,x,n,angle,col):
    g=site(world,x,n,grade(n),angle)
    for k in SIDES:
        g.box(k*1.13,-.37,0,.25,.84,.72,CREAM,True,r=.06)
        g.box(k*1.13,.39,-.297,.11,.69,.11,col)
        g.box(k*1.13,.41,.21,.081,.26,.081,col)
        g.box(k*1.13,.66,0,.111,.081,.72,GOLD,r=.04)
    for j in range(4):
        timber=('wa9633b','wb17345','w975430','wb46c3a')[j]
        g.box(0,.418,.25-j*.158,2.87,.083,.142,timber,r=.042)
        g.box(0,.59+.14*j,-.36-.019*j,2.87,.119,.102,timber,r=.042)
        for k in SIDES:
            disk(g,k*1.136,.647+.14*j,-.307-.019*j,.019,.013,BRASS,8)
    g.box(0,.337,0,2.69,.083,.58,col,r=.075)
    g.box(0,-.18,0,2.87,1.3,.74,None,True)


def shutter_house(world,x,n,w,d,yaw,top,paint,trim,levels=2,wall=PAPER):
    """Inhabited scale and closed roller blinds. No fake dark door holes."""
    g=site(world,x,n,grade(n),yaw)
    base=-.23-.08*(abs(w*sin(yaw))+abs(d*cos(yaw)))
    g.box(0,base,0,w,top-base-.57,d,wall,True,r=.35)
    g.box(0,base,0,w+.08,1.22-base,d+.08,paint,r=.38)
    cornice(g,0,0,w+.48,d+.48,top-.755,trim,.45)
    bays=max(2,round(w/4.8))
    size=w/bays
    z=d/2
    for j in range(bays):
        u=(j+.5)*size-w/2
        floor=.17+grade(n+u*sin(yaw)-z*cos(yaw))-grade(n)
        # Retain the locked shop fronts but separate them with actual piers,
        # shutter guides, enamel kick plates and a clerestory in each bay.
        g.box(u,floor,z+.106,size-.33,3.05-floor,.23,trim)
        head=2.47
        g.box(u,floor+.09,z+.264,size-.55,head-floor-.09,.142,paint)
        for h in positions(floor+.245,head-.095,13):
            g.box(u,h,z+.348,size-.67,.043,.052,wall)
        g.box(u,floor+.082,z+.338,size-.555,.119,.125,'b766653')
        g.box(u,floor+.452,z+.392,.49,.117,.07,'b746652')
        g.box(u,floor+.499,z+.439,.32,.031,.046,'bceb079')
        g.box(u,head,z+.295,size-.49,.121,.213,trim)
        for k in SIDES:
            g.box(u+k*(size/2-.264),floor+.053,z+.349,.103,head-floor-.047,.168,trim)
            g.box(u+k*(size/2-.103),floor,z+.113,.184,3.102-floor,.352,'sf1e4cb')
            g.box(u+k*(size/2-.103),floor,z+.152,.201,.38,.392,'sccb798')
        for dx in (-1,0,1):
            g.box(u+dx*(size-.52)/3,head+.126,z+.246,(size-.52)/3-.072,.379,.103,GLASS)
        g.box(u,3.005,z+.238,size-.303,.07,.319,'bcea364')
        for level in range(1,levels):
            h=(top-4)/(levels-1)
            sy=3.58+(level-1)*h
            panes(g,u,z+.083,size-.84,sy+.34,h-.88,3,CREAM,GLASS if (level+j)%3 else SKY)
            g.box(u,sy,z+.42,size-.57,.12,.94,'sf0dfc2')
            g.box(u,sy+.121,z+.85,size-.62,.107,.098,trim)
            g.box(u,sy+.929,z+.85,size-.56,.092,.125,trim)
            g.box(u,sy+1.021,z+.85,size-.58,.036,.098,'bb59058')
            for dx in positions(-size/2+.36,size/2-.36,9):
                g.box(u+dx,sy+.19,z+.85,.052,.768,.067,trim)
            for k in SIDES:
                ax=u+k*(size/2-.36)
                g.box(ax,sy+.932,z+.426,.097,.094,.846,trim)
                g.box(ax,sy+.12,z+.429,.123,.823,.09,trim)
                g.box(ax,sy-.16,z+.273,.211,.167,.63,'sd9c7ac')
                g.box(ax,sy-.267,z+.17,.151,.134,.34,'sd9c7ac')
    # Service facade follows the same local grade and storeys as the front.
    rear=Frame(g,0,-d/2,pi)
    for j in range(bays):
        u=(j+.5)*size-w/2
        sill=max(.9,grade(n-u*sin(yaw)+z*cos(yaw))-grade(n)+.83)
        if sill<2.25:
            panes(rear,u,.033,size*.58,sill,min(1.64,2.99-sill),2,CREAM,GLASS)
        for level in range(1,levels):
            h=(top-4)/(levels-1)
            panes(rear,u,.033,size*.6,3.92+(level-1)*h,min(2.07,h-.88),2,CREAM,SKY)
    for k in SIDES:
        px=k*(w*.5-.5)
        rear.post(px,.121,.064,base+.15,top-base-.71,'b577475',sides=8)
        for height in (.53,3.26,top-.98):
            rear.box(px,height,.071,.182,.071,.25,'ba28555')
    for k in SIDES:
        side=Frame(g,k*w/2,0,k*pi/2)
        panes(side,0,.17,d-.89,1.61,1.38,4,CREAM,GLASS)
        if levels>1:
            panes(side,0,.17,d-.89,4.36,1.62,4,CREAM,SKY)
        g.box(k*(w/2-.27),base,z+.21,.39,top-base-.49,.53,wall)
    g.box(0,3.1,z+.65,w+.59,.29,1.74,CREAM,r=.36)
    g.box(0,3.39,z+.65,w+.78,.085,1.8,GOLD,r=.41)
    g.box(0,3.459,z+.63,w+.5,.136,1.63,trim,r=.34)



def trough(world,x,n,yaw,length,trim,variant):
    """Low public planters, like the enamel tubs at the ferry."""
    g=site(world,x,n,grade(n),yaw)
    depth=.28+abs(sin(yaw))*length*.086
    g.box(0,-depth,0,length,depth+.54,1.03,CREAM,True,r=.39)
    g.box(0,.18,0,length+.04,.157,1.081,trim,r=.42)
    g.box(0,.53,0,length+.15,.114,1.21,trim,r=.48)
    g.box(0,.64,0,length-.17,.039,.88,'p67473b',r=.31)
    from random import Random
    rng=Random(round(51*x+113*n))
    foliage=('p1d654a','p337f52','p56974e','p77a346','p97b454')
    bloom=(('ped654b','pf78c68'),('pfff2b1','pf69b38'),('pfc7752','pfde59d'),('pf37e8b','pc04e68'))[variant%4]
    count=round((length-.62)*2.89)
    for j,u in enumerate(positions(.4-length/2,length/2-.4,count)):
        for row in SIDES:
            v=row*.202+rng.uniform(-.055,.055)
            lift=rng.uniform(.68,1.2)
            for k in range(10):
                a=2.4*k+j+v
                h=lift*rng.uniform(.192,.61)
                reach=rng.uniform(.182,.443)
                radius=rng.uniform(.061,.116)
                root=(u,.663,v)
                mid=(u+.49*reach*cos(a),.664+h*.86,v+.49*reach*sin(a))
                tip=(u+reach*cos(a),.667+h*(1.11 if k%3 else .57),v+reach*sin(a))
                dye=rng.randrange(4)
                for s in SIDES:
                    edge=(mid[0]+s*radius*sin(a),mid[1]-.076,mid[2]-s*radius*cos(a))
                    shade=foliage[dye+int(s==1)]
                    g.face([root,mid,edge],shade)
                    g.face([mid,tip,edge],shade)
            if (row+j*3+variant)%5 in (1,2):
                continue
            rise=.614+lift*.494
            tube(g,(u,.657,v),(u,rise,v),.015,foliage[1],5)
            for t in range(3):
                a=2.4*t+j
                cx,cy,cz=u+.087*cos(a),rise+.037*t,v+.087*sin(a)
                tone=bloom[(t+j)%2]
                r=rng.uniform(.065,.119)
                for i in range(5):
                    ang=2*pi*i/5
                    petal=[]
                    for off,stretch,h in ((-.66,.445,.018),(-.32,.904,.045),(0,1.,.051),
                                          (.32,.904,.045),(.66,.445,.018)):
                        dx,dz=r*stretch*cos(ang+off),r*stretch*sin(ang+off)
                        petal.append((cx+dx,cy+h-.48*dz,cz+dz))
                    g.face([(cx,cy,cz)]+petal[::-1],tone)
                g.post(cx,cz,.035,cy-.007,.044,HONEY,sides=6,top=.024)


def ground_arcade(world):
    # Shuttered windows along the club's service wing screen the theatre behind.
    # Carry the clinic's white visor across the corner, but change its metal trim.
    g=site(world,-96,555.215,2,pi/2)
    for i,x in enumerate((-4.5,0,4.5)):
        panes(g,x,.14,3.77,1.04,3.08,3,CREAM,'g618c93')
        for j in range(9):
            g.box(x,1.24+j*.32,.383,3.51,.135,.099,'pafc1ac')
        for k in SIDES:
            g.box(x+k*1.98,-.04,.16,.28,6.44,.57,CREAM)
            g.box(x+k*1.98,.087,.52,.18,3.91,.18,BRASS)
        g.box(x,4.34,.79,4.52,.24,1.92,CREAM)
        g.box(x,4.58,.79,4.52,.083,2.02,GOLD)
        g.box(x,4.66,.76,4.52,.129,1.97,BRASS)
        g.box(x,5.11,.19,3.56,.82,.19,'pe0c8a1')
    for x in (-5.91,5.91):
        g.post(x,1.39,.117,0,4.43,BRASS,True)
        g.post(x,1.39,.21,-.11,.67,CREAM)
    for x in (-6.93,-2.32,2.32,6.93):
        g.box(x,4.13,.58,.171,.16,1.87,BRASS)
    # Dark gaps on the slope read as dead storefronts. Keep the service
    # door recessed and closed, well below the lit main entry up the steps.
    f=site(world,-106.5,561.435,2.6,pi)
    for x in (-6.41,-2.2,2.01,6.22):
        panes(f,x,.17,3.46,.9,3.51,3,CREAM,'g517782')
        f.box(x,4.51,.42,3.88,.21,.99,CREAM)
    f.box(0,5.28,.173,18.59,.087,.19,GOLD)
    wall=site(world,-93,579,9.58,pi/4)
    for x in (-8.65,-4.86,4.86,8.65,12.44,16.23,20.02):
        for j in range(3):
            wall.box(x,-2.93+j*.22,.41,2.32,.101,.093,CARAMEL)
        wall.box(x,5.13,.437,3.05,.133,.1,GOLD)
        for k in SIDES:
            wall.box(x+k*.73,5.27,.44,.1,.44,.109,BRASS)
    for k in SIDES:
        u=k*3.75
        wall.post(u,1.24,.19,.01,1.12,BRASS,sides=12,top=.155)
        wall.post(u,1.24,.235,1.10,.17,GOLD,sides=12)
        oval(wall,u,1.56,1.24,.31,.36,.31,LAMP,12,6)


def approach_details(world,side):
    # Benches and planting stop below eye height on the tower side.
    # Keep the entire spillway apron free. End the short branch in
    # front of the side gates, well downstream of the grilles.
    if side<0:
        ground_arcade(world)
        for x,n,theta,l,col in ((-78.97,529.52,pi/2,4.8,TEAL),(-88.88,544.47,pi/2,5.2,JADE),
                               (-78.97,551.41,pi/2,5.12,TEAL),(-93.35,552.22,pi/2,4.37,BRASS),
                               (-79.04,564.94,pi/2,4.14,BRASS),(-66.41,580.88,.08,4.71,RED),
                               (-47.8,581.01,.08,6.01,TEAL),(-40.11,581.57,.09,4.37,TEAL)):
            trough(world,x,n,theta,l,col,1)
    else:
        for x,n,theta,l,col in ((79.14,533.7,-pi/2,4.72,BRASS),(80.05,550.18,-pi/2,4.52,GAME_BLUE),
                               (79.19,565.61,-pi/2,4.11,GAME_BLUE),(94.54,567.23,-pi/3,5.38,RED),
                               (67.56,596.12,-.16,4.87,BRASS),(32.58,598.32,-.16,2.89,RED)):
            trough(world,x,n,theta,l,col,2)


def west_shops(g):
    shutter_house(g,-107.2,509,8.6,13.37,pi,6.325,FOAM,TEAL)
    shutter_house(g,-121.3,510.4,16.46,14.76,pi-.07,8.36,PEACH,RED)
    shutter_house(g,-130.7,538,19.21,19.3,.29,9.71,VELLUM,AMBER)
    shutter_house(g,-79.76,466.2,22.17,19.5,pi-.15,10.1,PEACH,RED,3)
    shutter_house(g,-110.79,470.59,23.4,17.38,pi+.22,8.8,FOAM,JADE)
    shutter_house(g,-85.0,484.3,18.86,6.45,pi+.027,7.35,SUN,TEAL)
    # Keep the original riverside cycle lane clear from the bus stop to the bridge.
    shutter_house(g,-44.31,605.77,24.63,8.45,.102,7.48,FOAM,TEAL)
    shutter_house(g,-68.53,601.9,16.88,8.3,.26,6.49,SUN,BRASS)


def east_shops(g):
    shutter_house(g,125.6,501.85,20.8,16.75,-.05,9.82,VELLUM,RED,3)
    shutter_house(g,136.0,541.4,14.2,19.2,-.49,8.8,FOAM,TEAL)
    shutter_house(g,127.81,560.76,12.86,9.07,-.38,7.19,PEACH,BRASS)
    shutter_house(g,102.2,588.6,13.4,9.2,-.69,8.12,FOAM,JADE)
    shutter_house(g,112.76,575.32,15.69,10.08,-.69,7.31,VELLUM,BRASS)
    shutter_house(g,21.85,614.86,7.85,6.96,-.106,7.39,PEACH,RED)


def street(world,side):
    if side<0:
        lamps=[(-29.4,493),(-64.71,495.95),(-78.56,520.2),(-79.52,536),(-91.71,555.17),
               (-79.31,568.66),(-75.58,588.46),(-52.45,592.9),(-34.80,597.68),(-15.85,610.84)]
        seats=[(-67.26,590.94,.19,BRICK),(-58.37,592.53,.19,BRICK)]
    else:
        lamps=[(30.34,494.58),(74.57,505.1),(81.68,530.38),(85.41,541.96),
               (91.16,559.98),(78.56,571.4),(64.74,591.42),(34.53,595.51),(13.79,610.67)]
        seats=[(82.41,538.54,pi/2,GAME_BLUE),(79.5,561.18,pi/2,GAME_BLUE),
               (60.51,597.15,0,RED),(36.21,597.03,.05,RED)]
    approach_details(world,side)
    from upper_furnishings import fit_walk
    fit_walk(world,side)
    for x,n in lamps:
        street_lamp(world,x,n,TEAL if n<558 else BRICK)
    for x,n,angle,col in seats:
        seat(world,x,n,angle,col)


LAYOUTS={
        21: (MUSEUM_X,MUSEUM_N,MUSEUM_FLOOR,museum,'弹珠博物馆'),
        22: (*ARCADE,2,arcade_block,'街屋'),
        23: (87+BOOK_DX,515-BOOK_DX,2,library,'赛书图书馆'),
        24: (-86,CLINIC_N,2,hospital,'医院'),
        25: (-106,509,2,west_shops,'西岸街屋'),
        26: (-93,579,9.58,casino,'赌场'),
        52: (125.6,501.85,2,east_shops,'东岸街屋'),
        54: (74,543,2,lambda g:street(g,1),'东岸步道'),
        55: (-74,543,2,lambda g:street(g,-1),'西岸步道'),
}


def align_manifest(data):
    # Both exporters use these world anchors, even when the source Blender
    # street slots still contain old symbols. Preserve the seeded roof order.
    for slot in data['house_slots']:
        i=int(slot['name'][:2])
        if i in HILL_LOTS:
            x,n=HILL_LOTS[i]
            for key in ('base_pos','roof_pos'):
                if slot.get(key):
                    slot[key]=[x,slot[key][1],-n]
        if i in LAYOUTS:
            x,n,y,_,title=LAYOUTS[i]
            slot.update(name=f'{i:02} · {title}',base_pos=[x,y,-n],
                        zone='26b' if x<0 else '26d',roof_pos=None)
    for key,title,x,n,tx,tn,h in (
        ('dam','双塔水坝 · 西岸汀步',-20.12,499.35,0,501.3,2.53),
        ('arcade','中心区 · 售币亭',92.76,533.3,103.84,539.73,6.68),
        ('museum','弹珠博物馆',61.32,584.39,48.4,MUSEUM_N,14.98),
        ('library','赛书图书馆',68.15+BOOK_DX,495.31-BOOK_DX,79.26+BOOK_DX,506.37-BOOK_DX,7.56),
        ('clinic','医院',-56.9,CLINIC_N-3.2,-71,CLINIC_N-.09,6.39),
        ('casino','赌场',-81.82,564.63,-92.8,579,13.94)):
        data['spawns'][key]=dict(label=title,pos=[x,round(grade(n),4),-n],
                                 look=[tx,h,-tn],lens_mm=18.6)


def build_central_lot(lot,root):
    if lot.i in HILL_LOTS:
        x,n=HILL_LOTS[lot.i]
        root['translation']=[x,10,-n]
    if lot.i not in LAYOUTS:
        return False
    x,n,y,build,title=LAYOUTS[lot.i]
    root.update(name=f'{lot.i:02} · {title}',translation=[x,y,-n])
    root.pop('rotation',None)
    if lot.i==22:
        root['rotation']=[0,sin(3*pi/8),0,cos(3*pi/8)]
        build(lot)
    else:
        build(Frame(lot,-x,n,y=-y))
    return True
