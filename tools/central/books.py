"""Library: two independent book carriers, one receiving desk. The giant
paper leaves sit inside the weaving lines, clear of the upstairs gallery.
"""
from fittings import *
from west import chair,pencil,note

def samples(knots,count=10):
    """Uniform Catmull-Rom. A single centreline drives both brass rail and trolley."""
    out=[]
    seq=[tuple(2*a-b for a,b in zip(knots[0],knots[1])),*knots,
         tuple(2*a-b for a,b in zip(knots[-1],knots[-2]))]
    for i in range(1,len(seq)-2):
        for j in range(count):
            t=j/count
            out.append(tuple(q+.5*t*((r-p)+t*((2*p-5*q+4*r-s)+t*(3*q-3*r+s-p)))
                       for p,q,r,s in zip(*seq[i-1:i+3])))
    return out+[knots[-1]]

def line(k):
    # Each pair of crossings has a full metre of headroom between carriers.
    # The two tracks approach the one receiving slot side by side.
    knots=[(2.081,16.924,1.083),(2.124,16.236,1.102),(2.838,15.371,1.501),
           (3.039,14.471,2.158),(2.116,14.618,3.142),(.05,13.917,3.678+k*.705),
           (-2.021,12.832,4.321),(-3.44,12.062,5.094),(-3.403,10.514,5.742),
           (-2.121,9.259,6.114),(-.08,9.693,6.298-k*.697),(1.705,10.991,5.345),
           (2.252,11.651,4.067),(1.559,12.071,2.689),(.571,12.722,1.958),
           (.446,14.055,1.579),(.445,15.091,1.351),(.445,16.026,1.108)]
    return [(k*x-.367*min(1,i/4),d,h) for i,(x,d,h) in enumerate(knots)]


shelf_colours=[claret,'f09941','e8b052',green,'117a99','253e63',wine,ivory]
faded=['9b653b','eece91','906443','bb8354','ffe5b0','a0895d','f8d58a']

def shelf(x,d,a,w,rows,section,base=0,colorful=True,back=False):
    """Each run of spines is a shell on the book face, with inset binding bands."""
    height=.173+rows*.433
    palette=shelf_colours if colorful else faded
    with at(x,d,base,a):
        for s in sides:
            box(s*(w-.068)/2,0,height*.5,.067,.463,height,oak,.013)
        box(0,-.166,height*.5,w-.066,.08,height-.012,nut)
        box(0,0,.098,w+.018,.468,.193,nut,.026)
        for j in range(rows):
            y=.183+.433*j
            box(0,.02,y,w-.072,.461,.058,'cd8d55',.012)
            u=-w/2+.086
            # Gaps and the occasional horizontal stack break up the row.
            while u<w/2-.156:
                bw=min(rng.uniform(.067,.157),w/2-.085-u)
                h=rng.uniform(.251,.372)
                c=rng.choice(palette)
                if rng.random()<.066 and w/2-u>.479:
                    for t in range(3):
                        box(u+.156,.048,y+.068+t*.082,.283,.288,.073,rng.choice(palette))
                        box(u+.156,.196,y+.068+t*.082,.274,.008,.041,ivory)
                    u+=.345
                    continue
                v=rng.uniform(.151,.226)
                box(u+bw/2,v-.134,y+.028+h*.5,bw-.005,.269,h,c)
                if rng.random()>.36:
                    box(u+bw/2,v+.004,y+.067,bw-.006,.008,.018,tan)
                    box(u+bw/2,v+.004,y+h*.768,bw*.655,.008,.046,ivory)
                u+=bw
        box(0,0,height+.011,w+.065,.493,.091,oak,.021,.005)
        plate(0,.238,height-.023,.743,.211,.074,brass,.026,.004)
        decal('shelf'+str(section),0,.278,height-.025,.659,.171,lit=False)
        if back:
            with at(0,-.238,0,pi):
                plate(0,0,height*.5,w-.067,height-.127,.067,'ebba80',.05,.005)
                plate(0,.051,height*.497,w-.228,height-.3,.049,tan,.03,.006)
    block(x,d,w,.469,height,base,a)

def book(x,d,h,w,b,t,tint,a=0,cover=''):
    with at(x,d,h,a):
        for s in (0,t-.012):
            box(0,0,s+.006,w,b,.012,tint,.008,n=2)
        box(.002,0,t/2,w-.018,b-.027,t-.019,ivory)
        box(-w/2+.01,0,t/2,.021,b,t,tint,.012,axis='x',n=3)
        for k in sides:box(-w/2+.004,k*b*.378,t/2,.019,.023,t+.004,gold)
        if cover:print_flat(cover,.005,0,t+.001,w-.026,b-.023,a=0)

def reading_light(x,d,z,tint):
    with at(x,d,z):
        lathe((0,0,0),[(.165,.002),(.168,.03),(.109,.063),(.04,.085),(.021,.108)],brass,n=16)
        cyl(0,0,.312,.016,.43,brass,n=10)
        for k in sides:
            pipe([(0,0,.419),(k*.208,0,.451),(k*.284,0,.487),(k*.284,0,.616)],.014,brass)
            cyl(k*.287,0,.619,.042,.084,brass,'x',12)
        profile_x(0,0,.582,.519,[(-.18,-.013),(-.138,.083),(-.093,.122),(0,.129),(.088,.117),(.141,.078),(.177,-.013)],tint)
        box(0,0,.569,.52,.361,.028,brass,.038)
        ball(0,0,.558,.129,opal,16,6,(1.77,1.1,.39))
        rod((.197,.102,.556),(.197,.102,.339),.004,brass,6)
        ball(.197,.102,.331,.014,brass,8,5)

def desk(k):
    i=(k+1)//2
    paint=coral if k<0 else blue
    obj='Reading'+str(i)
    with child(obj,(2.081*k,17.425,0)) as holder:
        holder['control']='line'+str(i)
        holder['aim']=[-.776*k,1.013,.45]
        box(0,0,.899,2.701,1.59,.17,oak,.187,.023)
        box(0,0,.939,2.731,1.604,.046,brass,.219,.007)
        box(0,0,.989,2.729,1.583,.067,'ffdb98',.176,.01)
        box(0,.005,1.025,2.476,1.366,.009,'ebc28f',.096)
        for s in sides:
            u=s*1.073
            box(u,0,.438,.159,1.201,.836,nut,.054,.012)
            box(u,0,.112,.232,1.267,.161,brass,.056,.018)
            box(u,.602,.472,.062,.039,.529,tan)
        box(0,.032,.526,2.096,.141,.601,paint,.036,.009)
        for j in range(12):
            box(.155*(j-5.5),.113,.53,.066,.034,.423,ivory,.013)
        block(0,0,2.698,1.561,1.009)
        # A weighted plunger is flush with the reading surface.
        with at(-k*.812,.392,1.028):
            cyl(0,0,.021,.228,.046,nut,n=30,e=.012)
            torus(0,0,.039,.195,.022,brass,'h')
        with child('ReadKey'+str(i),(-k*.812,.392,1.094)):
            cyl(0,0,0,.174,.086,paint,n=32,e=.025)
            print_flat('start'+str(i),0,0,.044,.199,.073)
        # Open volume and an unfilled borrowing card at each seat.
        with at(.066*k,.362,1.032,-k*.129):
            for s in sides:
                box(.184*s,0,.022,.371,.495,.034,nut,.022,.006,n=3)
                box(.184*s,0,.048,.337,.456,.036,ivory,.018,n=2)
                print_flat('print',.181*s,0,.0668,.331,.446)
            box(0,.182,.066,.021,.31,.007,paint)
        note('borrow',k*.641,.35,1.029,.231,.31,k*.173)
        pencil(k*.633,.551,1.035,k*.203,paint)
        reading_light(k*1.056,-.273,1.024,paint)
        plate(-k*.792,-.486,1.478,.685,.922,.117,paint,.214,.018)
        plate(-k*.792,-.413,1.461,.604,.812,.041,ivory,.194,.009)
        disc(-k*.792,-.374,1.593,.208,.064,paint,32,.015)
        for j in range(i+1):plate(-k*.792+.102*(j-i/2),-.333,1.593,.041,.243,.021,ivory,.023,.004)
        panel('lane'+str(i),0,.837,.699,1.949,.305,paint,brass,.131)
        for s in sides:
            box(.343*s,-.468,1.083,.056,.602,.103,paint,.026,.008)
        box(0,-.423,1.046,.653,.558,.032,nut,.034)
        for j in range(5):
            cyl(0,-.66+j*.097,1.073,.028,.617,brass,'x',10)
        chair(k*1.109,1.446,pi-k*.245,oak,brass)
    lamp((k*3.146,17.188,1.532),.518,9,'ffedbe',.324)

def leaf(side,j,t,v):
    # Pages spring from a single spine, wider and lower at the fore-edge.
    angle=.175+j*.201
    radius=3.672+.064*j
    run=(radius*t*cos(angle)+.51*sin(pi*t)*sin(angle))
    lift=radius*t*sin(angle)+.37*sin(pi*t)-.105*sin(t*pi*2)
    x=-.367+side*run*.908
    z=1.362+lift*.864+.126*v
    d=9.327+v*(1.18+.13*t)+.069*t*t-.321*sin(t*pi)+.079*side
    return x,d,z

def sculpture():
    with child('纸页剧场 · 翻开的书',(0,0,0)):
        # A central binding on a rising timber lectern, with ruled paper above.
        box(-.367,9.326,.648,6.45,2.653,.648,nut,.315,.082,n=6)
        box(-.367,9.326,1.001,6.536,2.702,.151,brass,.301,.028,n=6)
        box(-.367,9.326,1.155,6.53,2.677,.216,'f8cd80',.312,.024,n=6)
        cyl(-.367,9.33,1.353,.22,3.063,brass,'d',28,.03)
        for side in sides:
            for j in range(7):
                front=ivory if j%2 else 'ffe9b5'
                dye=[nut,claret,sun,teal,mint,blue,coral][j]
                rings=[]
                for l in range(21):
                    t=l/20
                    points=[]
                    for s,v in ((-1,-1),(-1,1),(1,1),(1,-1)):
                        x,d,h=leaf(side,j,t,v)
                        q=.032 if j else .056
                        points.append((x-side*s*q*sin(.175+j*.201),d,h+s*q*cos(.175+j*.201)))
                    rings.append(points if side>0 else points[::-1])
                loft(rings,front if j else nut)
                for v in sides:pipe([leaf(side,j,t/24,v) for t in range(25)],.044,dye,7)
                rod(leaf(side,j,1,1),leaf(side,j,1,-1),.044,dye)
                for u in (.697,.784,.873,.923):
                    x,d,h=leaf(side,j,u,-.72)
                    v=.72 if u<.916 else .074
                    p=leaf(side,j,u,v)
                    angle=.175+j*.201
                    off=(-side*.04*sin(angle),0,.04*cos(angle))
                    rod(tuple(Vector((x,d,h))+Vector(off)),tuple(Vector(p)+Vector(off)),.011,oak,5)
        # Narrow hardware with the shape of a ribbon bookmark.
        for k in sides:
            pipe([(-.367+k*.14,8.287,1.28),(-.367+k*.14,10.708,1.417),
                  (-.367+k*.152,10.987,1.401),(-.367+k*.152,11.146,.88)],.046,coral)

def line_frame(knots,j):
    p=Vector(knots[j])
    z=(Vector(knots[max(0,j-1)])-Vector(knots[min(j+1,len(knots)-1)])).normalized()
    x=Vector((z.y,-z.x,0)).normalized()
    y=x.cross(z).normalized()
    return p,x,y,z

def track(i,k):
    points=samples(line(k),11)
    paint=(coral,blue)[i]
    with child('BookLine'+str(i),(0,0,0)) as track_obj:
        track_obj['points']=[round(y,5) for p in points for y in (p[0],p[2],p[1])]
        edge=[[],[]]
        frames=[line_frame(points,j) for j in range(len(points))]
        for p,x,y,z in frames:
            for s in (0,1):edge[s].append(p+x*(s-.5)*.516)
        # Stamped steel channel under the wheels, with a fine contrasting edge.
        loft([[tuple(p+x*u+y*v) for u,v in [(-.265,-.142),(.265,-.142),(.265,-.024),(-.265,-.024)]]
              for p,x,y,z in frames],paint)
        for row in edge:
            pipe(row,.034,brass,7)
            pipe([v-y*.103 for v,(p,x,y,z) in zip(row,frames)],.017,ivory,6)
        for j,(p,x,y,z) in enumerate(frames):
            if j%4==1:
                rod(p-x*.238+y*.004,p+x*.238+y*.004,.026,oak if j%8==1 else tan,7)
            if j in (20,33,47,69,86,99,121,136,158,175):
                rod(p-x*.34-y*.127,p+x*.34-y*.127,.038,brass,8)
        # Profiles at the edges of the platform carry the overpasses.
        for t in (2,3,4,13,14,15):
            p,right,up,back=frames[t*11]
            x,d,h=p-up*.235
            cyl(x,d,(h+.445)/2,.064,h-.445,brass,n=12)
            cyl(x,d,.479,.143,.141,paint,n=12)
            ball(x,d,h,.116,paint,14,8)
            rod((x,d,h),p-up*.121,.077,brass)
        for t in (7,8,9):
            p,x,y,z=frames[11*t]
            edge=p-x*float(k)*.371-y*.109
            rod(p-y*.103,edge,.033,brass)
            rod(edge,(edge.x,edge.y,9.541),.018,copper)
            cyl(edge.x,edge.y,9.371,.083,.351,brass,n=12)
            ball(*edge,.069,paint,10,5)
        for j in (58,114):
            p,x,y,z=frames[j]
            arm=p+x*k*.404-y*.107
            q=(arm.x,arm.y,9.351)
            rod(p-y*.083,arm,.036,brass)
            rod(arm,q,.013,brass)
            cyl(arm.x,arm.y,9.38,.064,.324,brass,n=12)
    with child('Volume'+str(i),points[0]):
        box(0,0,.059,.557,.712,.073,paint,.077,.014)
        for s in sides:
            for u in sides:cyl(.241*s,.204*u,.061,.057,.067,steel,'x',14,.007)
            box(.267*s,0,.139,.024,.608,.086,brass,.009)
            box(0,.333*s,.116,.384,.021,.062,brass,.006)
        book(0,0,.098,.492,.626,.135,paint,cover='cover'+str(i))
        # The raised tab and retaining bands are visible edge-on at the crossings.
        for s in sides:
            box(s*.201,0,.235,.028,.652,.012,brass,.005)
            for u in sides:box(s*.201,u*.334,.169,.028,.017,.132,brass,.004)
        box(0,.342,.182,.104,.123,.027,paint,.018)
        plate(0,.245,.414,.441,.394,.058,ivory,.061,.01,-.068)
        for s in sides:
            disc(0,.245+s*.044,.417,.138,.02,paint,24,.004)
            for t in range(i+1):
                plate(.073*(t-i/2),.245+s*.061,.417,.034,.156,.018,ivory,.008,.002)
        for s in sides:disc(.19*s,.362,.067,.024,.019,opal,10)

def receiver():
    # Two hinged slats in one dark return slot acknowledge the passing volumes.
    with child('两路归还 · 同一书口',(-.367,16.298,0)):
        box(0,.051,.724,2.038,.631,.747,nut,.133,.027)
        for k in sides:
            box(k*.934,-.209,1.457,.203,1.186,1.063,oak,.078,.021)
            box(k*.926,.045,1.929,.234,.672,.261,brass,.044,.009)
        box(0,-.161,2.121,2.066,1.121,.31,oak,.122,.019)
        box(0,-.161,1.946,1.987,1.111,.037,brass,.051)
        box(0,.027,2.283,2.086,.732,.058,brass,.124,.018)
        panel('finish',0,.426,2.101,1.474,.263,nut,brass,.091,r=.029)
        box(0,.331,1.493,1.764,.044,.894,bark,.018)
        box(0,.356,1.059,1.713,.158,.038,brass,.033)
        for i,k in enumerate(sides):
            u=k*.42
            cyl(u,.391,1.879,.036,.806,brass,'x',12)
            with child('ReturnFlap'+str(i),(u,.394,1.879)):
                plate(0,0,-.393,.795,.758,.046,nut,.036,.009)
                for j in range(7):
                    box((j-3)*.108,.032,-.407,.069,.038,.65,bark,.011)
                box(0,.035,-.721,.747,.055,.046,brass,.011)
                for s in sides:disc(.313*s,.046,-.059,.025,.015,gold,10)
            # The colour behind each flap is readable as the book arrives.
            plate(u,.364,1.244,.721,.25,.016,coral if i==0 else blue,.018)
            for j in range(i+1):
                plate(u+(j-i/2)*.081,.375,1.244,.037,.147,.008,ivory,.009)
            for x in (.33,.536):disc(x*k,.428,1.933,.025,.035,opal)
        block(0,.012,2.028,.747,2.32)

def stage():
    with child('剧场 · 书背台座',(-.363,12.282,0)):
        for y,w,d,h,dye in ((.136,8.38,8.474,.159,nut),(.23,8.30,8.421,.069,brass),
                            (.316,8.15,8.307,.124,oak),(.403,8.14,8.27,.065,'f3cd87')):
            box(0,0,y,w,d,h,dye,1.126,.021,n=7)
        strip(0,0,.44,7.80,7.887,1.026,.049,ivory)
        block(0,0,8.14,8.264,1.055)
        for j in range(60):
            x=(j-29.5)*.105
            box(x,4.217,.284,.069,.055,.167,shelf_colours[j%7],.008)
        for k in sides:
            for j in range(44):
                d=(j-21.5)*.137
                box(k*4.08,d,.294,.09,.116,.167,shelf_colours[j%7],.012)
            # Low rails keep foot traffic beside the two moving lines.
            for j in range(5):
                d=(j-2)*1.436
                cyl(3.85*k,d,.68,.034,.601,brass,n=10)
                ball(3.85*k,d,.955,.073,brass)
            rod((3.85*k,-2.919,.912),(3.85*k,2.919,.912),.047,nut)
            rod((3.85*k,-2.898,.628),(3.85*k,2.898,.628),.018,brass)
    sculpture()
    for i,k in enumerate(sides):
        desk(k)
        track(i,k)
    receiver()

def stacking():
    with child('阅览室 · 沿窗书架',(0,0,0)):
        for j in range(6):
            shelf(-7.947,2.38 if j==0 else 2+j*4,pi/2,2.86 if j==0 else 3.3,5,j,0,j<4)
        for j in (0,1,4,5,6):
            shelf(7.99,2.38 if j==0 else 2+j*4,-pi/2,2.86 if j==0 else 3.311,5,(5-j)%6,0,j<4)
        for j in range(4):
            shelf(-5.94+3.936*j,.531,0,3.789,7,j,0,True)
        for j in (0,1,2,3,4):
            shelf(-7.933,2.40 if j==0 else 2.13+4*j,pi/2,2.82 if j==0 else 3.288,4,(j+1)%6,4.8,j<4)
        for k in sides:
            for x in (3.753,6.644):
                shelf(k*x,.526,0,2.704,6,1 if k>0 else 0,4.8,True)
            for d in ((19.75,25.35) if k<0 else (21.15,24.55)):
                shelf(k*5.523,d,-k*pi/2,2.776,3,0 if k>0 else 1,0,False,True)
            with at(k*5.262,27.722,0,pi):
                panel('fast',0,.083,2.012,2.142,2.958,ivory,brass,.092)
            plant(k*3.718,25.93,0,1.1,ivory)
        for d in (2.50,5.75):
            plant(7.65,d,4.8,1.072)
    with child('纸页剧场 · 阅览长桌',(0,0,0)):
        # A conventional reading room beneath the viewing deck.
        for i,x in enumerate((-4.349,3.611)):
            with at(x,3.492,0):
                for s in sides:
                    box(s*2.192,0,.447,.231,1.124,.79,oak,.069,.012)
                    box(s*2.192,0,.119,.34,1.216,.118,brass,.092,.018)
                box(0,0,.84,5.525,1.636,.145,oak,.184,.019)
                box(0,0,.92,5.572,1.673,.039,'f0c587',.189,.014)
                for t in (-1,0,1):
                    reading_light(t*1.682,0,.94,teal)
                    for k in sides:
                        u=t*1.667+k*.199
                        box(u,k*.47,.941,1.234,.584,.004,'b67843',.057)
                        note('print',u,k*.49,.945,.255,.369,.115 if k>0 else pi)
                        pencil(u+.317,k*.477,.958,1.679)
                    book(t*1.641-.311,.448,.954,.247,.328,.067,shelf_colours[(3*t+i)%6],-.066)
            block(x,3.492,5.463,1.65,.95)
            for t in (-1,0,1):
                for k in sides:
                    chair(x+t*1.66,3.499+k*1.201,pi if k>0 else 0,'b86e3e',brass,True)
        for j in range(4):
            d=9.516+j*3.584
            with at(-6.15,d,4.8,pi/2):
                box(.849,0,.537,.092,.51,1.056,nut,.032)
                box(.856,0,.126,.154,.739,.103,brass,.045)
                box(.037,0,.478,2.322,.552,.084,oak,.089,.011)
                box(.043,0,.523,2.338,.568,.016,tan,.085)
                for u in (-.879,.012):
                    box(u,0,.235,.087,.491,.474,nut,.018)
                for k in (-1,0,1):
                    rod((k*.891,-.175,.488),(k*.891,-.266,.912),.027,brass)
                plate(0,-.257,.878,2.324,.287,.078,oak,.065,.017)
            block(-6.15,d,.55,2.339,.897,4.8)
    with child('纸页剧场 · 楼层标识',(0,0,0)):
        for d in (8.895,10.388,12.21,13.27):
            box(0,d,9.408,10.477,.239,.164,oak,.042)
        for s in sides:
            box(4.905*s,11.53,9.467,.327,6.743,.282,nut,.043)
        panel('reading',.014,.883,3.847,3.17,.728,ivory,oak)
        # A sign over the portal, visible from both banks of the upper gallery.
        panel('link',0,.295,9.067,3.719,.781,blue,brass)
        for x in (-1.778,1.778):rod((x,.192,9.027),(x,.192,9.807),.031,brass)
        for t in (-1,1):
            rod((5.629+t*1.551,10.51,6.372),(5.629+t*1.551,10.51,9.783),.016,brass)
        panel('up',5.629,10.602,6.467,3.22,.632,nut,brass,.181)
        for x in (-5.29,5.29):
            for d in (20,24.87):
                # Under the 2F west gallery (d<=23.33), anchor rods cleanly to the 4.41m soffit
                # instead of piercing through the 2F floor and benches.
                under_deck = (x < 0 and d < 23.3)
                lx = -7.0 if under_deck else x
                span = 3.0 if under_deck else 4.42
                rx = 1.15 if under_deck else 1.796
                top_z = 4.415 if under_deck else 9.706
                box(lx,d,3.971,span,.109,.074,brass)
                for k in sides:
                    rod((lx+k*rx,d,3.99),(lx+k*rx,d,top_z),.016,brass)
                for i,tint in enumerate((nut,oak,tan,ivory)):
                    box(lx,d,3.904-.057*i,(span-.21)-i*(.30 if under_deck else .427),.244,.074,tint,.035)
        for s in sides:
            for x in (3.81,4.236):
                box(x*s,22.071,.067,.097,11.331,.009,oak)
        for k in sides:
            # Folding paper canopy, offset cleanly clear of the concrete ceiling beams.
            for j in range(5):
                d=3.20+j*5.5
                for i in range(3):
                    pts=[(k*.122,d+i*.024,9.391-.094*i),
                         (k*2.831,d+i*.024,9.687-.094*i),
                         (k*5.859,d+i*.024,10.479-.094*i),(k*8.42,d+i*.024,11.01-.094*i)]
                    for p,q in zip(pts,pts[1:]):
                        face([p,q,(q[0],q[1]+.716,q[2]),(p[0],p[1]+.716,p[2])],ivory if i%2 else tan,k>0)
                    pipe(pts,.025,brass)
        for z in (3.628,14.015,19.35,24.875):
            for x in (-4.233,4.367):
                lamp((x,z,7.945),4.1,567,'fff3da',3.961)
        for k in sides:
            lamp((4.241*k,3.413,4.218),4.54,167,'ffe4b7',2.105)
            lamp((k*7.529,14.076,3.177),6.432,338,'e8fbff',2.26,(k*1.502,12.557,1.833))
            lamp((k*7.528,22.13,3.165),5.6,294,'fff5df',2.227,(k*1.502,22.57,1.153))

def library():
    with room('Stacks',65):
        with child('阅览室 · 桦木与纸',(0,0,0)):
            surface(0,14,.059,17.104,27.584,'f6deb3')
            for x,d,w,b in ((-4.747,3.57,7.382,6.716),(4.755,3.57,7.371,6.716),(-6.929,15.137,3.208,16.24)):
                surface(x,d,4.811,w,b,'efd2a9')
            surface(0,3.57,4.393,17.018,6.785,'fff2d2',tilt=-pi/2)
            surface(0,.215,2.156,16.90,4.305,'dec496',tilt=0)
        stacking()
        stage()
        view('23 / 第一眼',(-.528,24.241,1.654),(-.18,12.843,2.817),20)
        view('23 / 甲桌',(-1.227,19.116,1.628),(-1.123,15.1,1.426),19)
        view('23 / 书页背面',(-5.893,14.619,6.438),(-.229,12.146,3.472),19)
