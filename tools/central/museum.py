"""Brass and velvet. A long clear gallery, a marble lift and a very small loss."""
from fittings import *
from central_banks import MUSEUM_DEPTH, MUSEUM_INSET, MUSEUM_PIERS, MUSEUM_WEST_RAIL
from books import samples
from west import pendant,sofa,sconce

red='b92921'
damask='782433'
kiln='ab572a'
ocher='e1a04d'
ivory2='fff1c5'
blueblack='232f3a'
gilt='^f5b24b'
silver='^d5e2f0'

def orbit(cx,d,y,r,span,depth,paint,tilt=0):
    pipe([(cx+r*cos(a),d+span*sin(a),y+tilt*cos(a)) for a in angles(60)],depth,paint,8,True)

def stone(x,d,y,r,paint='^d1ebf0',n=20):
    ball(x,d,y,r,paint,n,n//2)
    ball(x-.39*r,d+.72*r,y+.52*r,.144*r,opal,10,5)
    ball(x-.137*r,d+.85*r,y+.462*r,.063*r,ivory,8,5)

def relic(kind):
    # Same high-security mounting, regardless of the size of the item.
    cyl(0,0,.018,.321,.033,gilt,n=36,e=.008)
    cyl(0,0,.053,.279,.063,damask,n=36,e=.012)
    if kind==0:
        lathe((0,0,.079),[(.171,0),(.173,.07),(.123,.08),(.12,.019)],nut,n=32)
        cyl(0,0,.097,.122,.013,ink,n=28)
        stone(.021,0,.292,.179,silver,28)
    elif kind==1:
        lathe((0,0,.082),[(.115,0),(.101,.029),(.024,.068),(.019,.322),(.087,.363),(.087,.382)],gilt)
        cyl(0,0,.469,.078,.014,ivory)
        ball(.003,.001,.482,.0063,nut,7,5)
        # A jeweller's loupe trained on the grain.
        torus(0,.193,.478,.162,.015,gilt,n=32)
        disc(0,.193,.478,.151,.008,glass,32)
        rod((.118,.193,.369),(.227,0,.053),.016,brass)
        arch(0,.205,.478,.138,.447,1.281,.006,opal,11)
    elif kind==2:
        with at(0,0,.246,.265):
            box(0,0,0,.324,.324,.324,'^dd583a',.036,.026,n=4)
            for k in sides:
                plate(0,k*.162,0,.226,.224,.009,gilt,.034,.004)
                disc(0,k*.171,0,.082,.008,red,20)
            cyl(0,0,.165,.108,.012,gilt,n=20)
    elif kind==3:
        for x in sides:
            for d in sides:rod((x*.129,d*.101,.083),(x*.104,d*.083,.287),.009,gilt)
            rod((x*.114,-.083,.257),(x*.122,-.111,.501),.011,brass)
        box(0,0,.308,.289,.231,.054,red,.051,.013)
        plate(0,-.102,.447,.288,.126,.054,red,.036)
        stone(-.033,.017,.406,.075,blue)
    elif kind==4:
        for k in sides:
            rod((k*.119,0,.082),(k*.119,0,.291),.012,gilt)
            ball(k*.119,0,.292,.025,brass)
        cyl(0,0,.334,.025,.341,'ffc534','x',6)
        for i in range(4):
            ball(.161-i*.014,.017,.334+.007*(i%2),.009,nut,7,4)
        lathe((-.167,0,.334),[(.003,-.065),(.025,0)],'fccb8c','x',6)
        cyl(-.229,0,.334,.004,.019,ink,'x',6)
    elif kind==5:
        box(0,0,.114,.473,.339,.064,oak,.044,.012)
        cyl(0,0,.151,.124,.009,ink,n=32)
        torus(0,0,.166,.131,.015,brass,'h',36)
        for s in sides:
            rod((.178*s,-.072,.151),(.178*s,-.093,.37),.011,brass)
        arch(0,-.088,.367,.179,0,pi,.014,brass)
    elif kind==6:
        for k in sides:rod((k*.114,0,.079),(k*.114,0,.273),.012,brass)
        rows=[[(z,cos(a)*w,.296+sin(a)*h) for a in angles(26)]
              for z,w,h in ((-.238,.043,.024),(-.11,.032,.03),(.134,.081,.051),(.201,.134,.071),(.259,.181,.054))]
        loft(rows,red,False)
        pipe([(.257,.181*cos(t),.296+.054*sin(t)) for t in angles(26)],.008,gold,7,True)
    elif kind==7:
        for k in sides:rod((k*.078,0,.081),(k*.078,0,.28),.009,gilt)
        disc(0,0,.331,.14,.029,'d88556',32,.012)
        torus(0,.02,.331,.111,.014,ivory)
        for x in sides:
            for h in sides:disc(x*.036,.019,.331+.035*h,.017,.009,nut,12)
    elif kind==8:
        torus(0,0,.143,.123,.043,steel,'h',6,8)
        cyl(0,0,.099,.098,.028,ink,n=6)
        torus(0,0,.183,.104,.011,silver,'h',6,6)
    elif kind==9:
        for s in sides:
            u=.187+s*.039
            pipe([(u*cos(a),u*sin(a)*.674,.309+.108*a/pi) for a in (-pi*.899+j*pi*1.754/25 for j in range(26))],.014,red,7)
        for a in (-2.77,0,2.58):
            rod((.193*cos(a),.128*sin(a),.082),(.193*cos(a),.128*sin(a),.309+.108*a/pi),.009,brass)
        stone(.183,0,.336,.043,silver)

def vitrine(x,d,a,num,base=0):
    with child('藏品 '+str(num+1).zfill(2),(x,d,base),a):
        box(0,0,.146,2.052,1.394,.243,nut,.106,.019)
        box(0,0,.274,1.982,1.321,.084,gilt,.136,.012)
        box(0,0,.626,1.851,1.208,.683,damask,.112,.019)
        box(0,0,.898,1.998,1.337,.096,gilt,.105,.013)
        box(0,0,.992,2.114,1.437,.139,nut,.13,.031)
        box(0,0,1.064,1.926,1.321,.037,gilt,.109)
        box(0,0,1.086,1.816,1.22,.035,wine,.073)
        for k in sides:
            for s in sides:
                u,v=k*.891,s*.574
                cyl(u,v,1.756,.032,1.392,brass,n=12)
                cyl(u,v,1.792,.044,.874,gilt,n=10)
                for h in (1.159,2.368):
                    cyl(u,v,h,.072,.141,gilt,n=12,e=.013)
            box(k*.884,0,1.742,.008,1.141,1.285,glass)
            box(k*.887,.003,1.742,.009,1.114,.019,'^ffcd83')
            box(0,k*.576,1.738,1.756,.012,1.298,glass)
            # Catchlights and bevel lines make the panes legible at an angle.
            rod((k*.794,.587,1.212),(k*.794,.587,1.684),.004,ivory,5)
            rod((k*.814,.587,1.363),(k*.814,.587,1.887),.003,ivory,5)
            for i in range(4):cyl(k*.661+i*.044-.066,-.581,1.723,.009,1.243,brass,n=6)
        box(0,0,2.456,2.039,1.394,.163,damask,.094,.025)
        box(0,0,2.539,2.084,1.437,.066,gilt,.098,.013)
        box(0,0,2.587,1.826,1.242,.073,nut,.092,.013)
        box(0,0,2.354,1.708,1.036,.059,opal,.078,.009)
        box(0,-.468,1.744,1.378,.016,1.265,wine,.008)
        with at(0,-.49,1.737,pi):
            torus(0,0,0,.393,.012,gilt,n=32)
            torus(0,0,0,.327,.008,brass,n=32)
            star(0,.011,0,.212,gilt)
            for k in sides:
                rod((.419*k,.006,0),(.624*k,.006,0),.011,gilt)
                disc(.634*k,.006,0,.026,.012,gilt,12)
        for i in range(3):
            arch(0,-.431,1.641,.538-.073*i,0,pi,.007,gilt,23)
        cyl(0,0,1.251,.414,.297,nut,n=24,e=.026)
        for y in (1.148,1.374):cyl(0,0,y,.429,.039,brass,n=24)
        with at(0,0,1.40):relic(num)
        plate(0,.718,.869,1.366,.607,.094,gilt,.038,.008,.287)
        decal('item'+str(num),0,.767,.884,1.292,.565,.287,False)
        for k in sides:
            for u in (.164,.277,.39):box(k*(.506+u),.618,.572,.038,.049,.466,gilt)
        # Match the plinth, including the outward rake of the reading plate.
        block(0,0,2.11,1.437,2.59)
        block(0,.778,1.36,.172,.62,.56)
    lamp((x,d,base+2.253),1.284,24,'ffddad',.745)

def empty_stand(x,d,a,base):
    with at(x,d,base,a):
        for h,w,b,t,c in ((.105,1.73,.82,.168,nut),(.219,1.642,.76,.052,gilt),
                          (.665,1.511,.68,.845,damask),(1.125,1.683,.78,.09,brass),
                          (1.214,1.621,.74,.082,bark)):
            box(0,0,h,w,b,t,c,.062,.008)
        plate(0,-.274,1.891,1.512,1.331,.138,nut,.062,.008)
        plate(0,-.177,1.891,1.374,1.226,.073,wine,.054,.007)
        arch(0,-.116,1.829,.531,0,pi,.009,brass,18)
        for k in sides:
            box(k*.734,0,1.914,.041,.702,1.379,gilt)
            cyl(k*.122,0,1.476,.016,.426,gilt,n=10)
            arch(k*.113,0,1.714,.046,pi,2*pi,.009,gilt,12)
        cyl(0,0,1.286,.281,.065,nut,n=20)
        box(0,.294,1.893,1.438,.009,1.253,glass)
        box(0,0,2.537,1.671,.772,.116,brass,.073,.011)
        box(0,-.012,2.467,1.35,.391,.039,opal,.059)
        panel('preserve',0,.354,.872,1.153,.183,wine,brass,.038,r=.026)
    block(x,d,1.73,.833,2.56,base,a)

def tassel(x,y,d):
    with at(x,d,y):
        folds=[]
        for j in range(45):
            u=j/44-.5
            t=sin(j*pi*.5)
            row=[(u*1.292,.09*t,0),(u*1.053,.129*t,.871),
                 (u*.462,.04*t,1.732),(u*.556,.047*t,1.903),
                 (u*1.357,.136*t,3.601),(u*1.649,.174*t,5.238)]
            if folds:
                add(folds+row,[(v,v+1,v+7,v+6) for v in range(5)],
                    [wine,damask,red,damask][j%4])
            folds=row
        box(0,0,1.791,.708,.321,.086,gilt,.043,.009)
        pipe([(-.232,.03,1.77),(.16,.209,1.701),(.136,.245,1.493),(.12,.243,1.169)],.021,gilt)
        lathe((.118,.241,1.198),[(.086,-.191),(.04,-.01),(.055,.062)],gold,n=12)

def missing():
    # The far end of the upper galleries. Leave the route right up to the mount clear.
    with child('终厅 · 庆典题词与题座',(27.001,-6.81,4.8),-pi/2):
        box(0,-.352,2.911,10.96,.428,5.794,bark,.09,.019)
        box(0,-.138,2.837,10.707,.092,5.642,damask)
        block(0,-.201,10.862,.684,5.693)
        box(0,.179,.237,11.127,.998,.454,nut,.124,.023)
        box(0,.181,.489,11.255,1.174,.072,brass,.131,.017)
        block(0,.303,11.033,.833,.548)
        for k in sides:
            tassel(k*4.941,.513,.397)
            for u in (1.663,1.852,4.065):
                box(u*k,.098,2.842,.083,.419,4.952,brass,.039,.007)
                for h in (.666,4.911):
                    cyl(u*k,.114,h,.112,.298,gilt,n=12,e=.031)
            for j in (0,1):
                idx=(0 if k<0 else 2)+j
                z=2.974-j*1.35
                panel('tribute'+str(idx),k*2.974,.321,z,1.956,1.06,ivory,gilt,.257)
            panel('visitors' if k==1 else 'marbles',k*2.965,.297,4.116,1.899,.362,wine,brass,.16)
        # A fan of stepped sunrays in cast brass rises above the tiny recess.
        for j in range(-12,13):
            a=j*.108
            length=1.464 if j%2==0 else 1.265
            rod((.661*sin(a),.061,3.436+.661*cos(a)),(length*sin(a),.066,3.436+length*cos(a)),.028,gilt,7)
        for r in (.568,.722,1.577):
            arch(0,.067,3.426,r,0,pi,.037,brass,42)
        for j in range(-11,12):
            a=j*.136
            ball(1.67*sin(a),.101,3.453+1.67*cos(a),.052,amber,12,6)
        panel('master',0,.498,3.782,2.821,.563,wine,gilt,.442)
        for k in sides:
            box(0,.066,5.368+k*.146,10.811,.717,.115,gilt,.037,.008)
        # No velvet rope across the centre, so the empty fasteners can be inspected.
        for k in sides:
            for x in (1.704,3.702,5.561):
                lathe((x*k,1.963,0),[(.235,.017),(.241,.063),(.18,.101),(.041,.144),(.033,1.026),(.075,1.038)],gilt,n=20)
                ball(x*k,1.963,1.116,.095,gilt)
                block(x*k,1.963,.366,.366,1.213)
            for lo,hi in ((1.704,3.702),(3.702,5.561)):
                pipe([(k*(lo+t*(hi-lo)),1.963,1.048-.331*sin(pi*t)) for t in [j/17 for j in range(18)]],.041,red)
            block(k*3.641,1.951,3.764,.094,1.003)
        strip(0,2.596,.028,12.229,4.594,.57,.049,brass)
        strip(0,2.596,.03,11.999,4.364,.473,.021,brass)
        box(0,2.963,.023,2.677,4.827,.014,damask,.12)
        for k in sides:box(k*1.222,2.997,.036,.035,4.704,.013,gold)
    with child('终厅 · 破损的镇馆之宝展框',(25.99,-6.81,4.8),-pi/2):
        for h,w,d,col in ((.238,2.411,1.211,brass),(.42,2.335,1.108,damask),(.698,1.995,1.045,nut),
                           (.909,2.133,1.111,gilt),(.984,2.211,1.196,bark)):
            box(0,0,h,w,d,.191 if h>.31 else .446,col,.087,.016)
        block(0,0,2.243,1.136,2.744)
        plate(0,-.263,1.989,2.09,1.998,.611,nut,.249,.033)
        plate(0,.053,1.95,1.925,1.809,.119,gilt,.133,.019)
        plate(0,.124,1.983,1.734,1.693,.127,wine,.116,.023)
        for i,r in enumerate((.601,.552,.421,.354,.322)):
            torus(0,.213,1.808,r,.011 if i!=1 else .025,brass,n=52)
        for j in range(32):
            a=j*tau/32
            r=.466 if j%2 else .498
            rod((r*cos(a),.216,1.808+r*sin(a)),(.531*cos(a),.216,1.808+.531*sin(a)),.009,gilt,6)
        for k in sides:
            box(.923*k,.321,1.961,.064,.571,1.811,brass)
            cyl(k*.878,.58,1.932,.034,1.81,gold,n=14)
            for h in (1.149,2.711):cyl(k*.878,.58,h,.069,.121,brass,n=16)
            sconce(k*.713,.235,1.928,.539)
        box(0,.257,2.886,2.173,1.026,.146,gilt,.171,.018)
        box(0,.224,2.77,1.727,.719,.093,opal,.083,.014)
        box(0,.382,1.083,1.743,.432,.031,damask,.059)
        # The object itself is elsewhere. The lining remembers a 111 x 71 mm case.
        plate(0,.237,1.808,.519,.376,.048,copper,.047,.012)
        plate(0,.271,1.808,.463,.323,.038,bark,.021,.006)
        plate(0,.309,1.808,.286,.193,.034,gilt,.019,.005)
        plate(0,.329,1.808,.257,.171,.021,wine,.012,.004)
        plate(0,.341,1.808,.111,.071,.004,'26151c',.003,.001)
        for k in sides:
            for t in sides:
                u=k*.104
                disc(u,.342,1.808+t*.061,.006,.006,gold,10)
                rod((u-.003,.347,1.805+t*.061),(u+.003,.347,1.811+t*.061),.0007,nut,5)
            box(k*.058,.346,1.794,.007,.015,.046,gold,.001)
            box(k*.046,.35,1.77,.026,.019,.006,gold,.001)
        # A broken latch pulled out of alignment.
        pipe([(-.019,.344,1.847),(-.027,.368,1.859),(-.057,.399,1.867),(-.064,.398,1.884)],.0034,gold)
        # Shards only around the opening, with actual empty space in the centre.
        outer=[(-.862,-.696),(-.533,-.696),(-.117,-.696),(.468,-.696),(.858,-.696),
               (.858,-.211),(.858,.235),(.858,.904),(.364,.904),(.024,.904),(-.493,.904),
               (-.862,.904),(-.862,.353),(-.862,-.166)]
        hole=[(-.261,-.175),(-.149,-.273),(-.072,-.171),(.057,-.127),(.263,-.251),
              (.214,-.108),(.357,.142),(.137,.147),(.099,.315),(-.009,.153),
              (-.064,.202),(-.128,.131),(-.337,.118),(-.213,-.027)]
        pt=lambda p:(p[0],.564,1.808+p[1])
        for j,a in enumerate(hole):
            b=hole[(j+1)%len(hole)]
            q=outer[(j+1)%len(hole)]
            face(list(map(pt,[a,b,q,outer[j]])),glass)
            rod(pt(a),pt(b),.0037,'b2d9db',5)
            if j in (0,2,4,6,8,10,12):
                mid=Vector(pt(a)).lerp(Vector(pt(outer[j])),.461)
                mid.x+=.028
                pipe([pt(a),mid,pt(outer[j])],.0024,'c1dcda',5)
                rod(mid,mid.lerp(Vector(pt(q)),.327),.0018,ivory,5)
        for j in range(7):
            with at(rng.uniform(-.689,.662),rng.uniform(.309,.566),1.101+j*.0007,j*1.632):
                face([(-.044,-.016,0),(.061,.01,0),(.013,.051,0)],'^a7d5df')
    for d in (-9.832,-6.82,-3.814):
        lamp((24.417,d,8.443),2.107,188,'ffdd99',1.879,(26.807,d,6.494))
    lamp((25.487,-6.81,7.508),1.511,33,'ffdda8',.57)

def rail_points():
    # One path and one hoist. A long sweeping descent turns around the head frame.
    p=[]
    for j in range(181):
        t=j/180
        a=t*tau*2.25+pi
        r=2.202-.236*t+.43*(1+cos(pi*min(1,j/12)))
        p.append((-6.15+r*cos(a),-6.814+r*sin(a),7.827-4.682*t))
    x,d,h=p[0]
    knots=[p[-3],p[-1],(-4.171,-8.079,2.969),(-3.354,-6.706,2.801),
           (-3.947,-4.964,2.519),(-5.915,-4.317,2.049),(-8.463,-4.731,1.663),
           (-9.101,-5.769,1.463),(x,-6.314,1.354),(x,d,1.308)]
    p.extend(samples(knots,9)[10:])
    return p

def machine():
    points=rail_points()
    x0,d0,h0=points[0]
    with child('MarbleRun',(0,0,0)) as run:
        run['points']=[round(a,5) for p in points for a in (p[0],p[2],p[1])]
        # A low octagonal case with gold kick plates and a lockable circular cage.
        for r,h,t,col in ((3.453,.131,.181,nut),(3.338,.239,.081,gilt),(3.237,.517,.494,red),
                          (3.291,.803,.105,gilt),(3.142,.889,.084,damask)):
            box(-6.157,-6.764,h,2*r,5.57*(r/3.453),t,col,1.81,.014,n=6)
        block(-6.157,-6.764,6.771,5.548,1.491)
        for t in range(16):
            for s in sides:
                u=-6.151+.269*(t-7.5)
                box(u,-6.766+s*2.551,.515,.073,.157,.364,gilt)
        for a in angles(22):
            u=-6.15+1.387*cos(a)
            v=-6.814+1.387*sin(a)
            cyl(u,v,4.516,.052,7.203,brass,n=9)
            for h in (1.314,3.361,5.723,7.856):
                cyl(u,v,h,.082,.149,copper,n=9)
                ball(u,v,h+.158,.076,amber,9,5)
        for r,h,t,col in ((1.721,1.158,.443,nut),(1.735,1.416,.092,gilt),
                          (1.504,1.527,.166,red),(1.504,7.971,.295,red),(1.566,8.162,.113,gilt),
                          (1.241,8.287,.177,bark),(.511,8.497,.377,brass)):
            cyl(-6.15,-6.814,h,r,t,col,n=44,e=.021)
        for h in (2.332,3.891,5.45,7.008):
            torus(-6.15,-6.814,h,1.413,.056,red,'h',38,7)
            torus(-6.15,-6.814,h+.123,1.41,.026,gilt,'h',38,6)
        cyl(-6.15,-6.814,4.756,.41,6.938,kiln,n=24)
        for a in angles(5):
            u,v=-6.15+.779*cos(a),-6.814+.779*sin(a)
            cyl(u,v,4.756,.074,6.179,amber,n=12)
        # Repoussé brass wings and a crown of red bumpers.
        for i,a in enumerate(angles(12)):
            u,v=-6.15+1.164*cos(a),-6.814+1.164*sin(a)
            h=.512 if i%2==0 else .281
            cyl(u,v,8.231+h/2,.046,h,gilt,n=12)
            stone(u,v,8.231+h,.17,red,14)
        # Twin rails cradle the marble by its sides. No clips through the ball.
        rows=[[],[]]
        for i,(x,d,z) in enumerate(points):
            a,b,c=points[max(0,i-1)]
            l,m,n=points[min(len(points)-1,i+1)]
            span=hypot(l-a,m-b)
            ux,ud=(m-b)/span,(a-l)/span
            for idx,k in enumerate(sides):rows[idx].append((x+k*.156*ux,d+k*.156*ud,z-.205))
            if i%5==0 and 0<i<len(points)-4:
                rod((x-.227*ux,d-.227*ud,z-.294),(x+.227*ux,d+.227*ud,z-.294),.041,brass,7)
            if i%12==3 and i<182:
                rod((x,d,z-.29),(-6.15+(x+6.15)*.55,-6.814+(d+6.814)*.55,z-.29),.046,gilt)
            if i in (194,209,222,235,244):
                cyl(x,d,(z+.67)/2,.052,max(.081,z-1.167),gilt,n=10)
        for rail in rows:
            row=rail[1:-4]
            pipe(row,.069,red,9)
            pipe([(x,d,z-.092) for x,d,z in row],.021,gilt,7)
        # Lift and return chute, mechanically aligned with the two ends.
        for k in sides:
            cyl(x0+k*.37,d0,4.74,.065,7.72,gilt,n=12)
            cyl(x0+k*.37,d0,.961,.129,.207,red,n=12)
        cyl(x0,d0,8.424,.107,.829,brass,'x')
        disc(x0,d0+.012,8.474,.333,.277,nut)
        disc(x0,d0+.167,8.474,.276,.042,gilt)
        arch(x0,d0+.202,8.474,.159,.046,pi,.029,red)
        box(x0-.37,d0,4.447,.071,.097,6.866,brass,.016)
        for j in range(21):
            box(x0-.37,d0,1.406+j*.311,.195,.107,.032,red)
        # Side medallion under the highest bend.
        with at(-3.121,-6.778,0,pi/2):
            disc(0,0,1.219,.489,.172,brass,36,.023)
            disc(0,.091,1.219,.427,.058,red,36,.012)
            torus(0,.133,1.219,.376,.018,gold)
            star(0,.143,1.219,.301,ivory)
            rod((0,0,.754),(0,0,.917),.071,brass)
    with child('Marble',(x0,d0,h0)):
        ball(0,0,0,.187,'^bce6ff',36,18)
        for u in (-.052,.052):
            torus(0,u,0,.18,.006,'^367897',n=36)
    with child('MarbleLift',points[-1]):
        box(0,0,-.258,.731,.221,.092,gilt,.038,.017)
        for k in sides:
            cyl(.37*k,0,-.227,.092,.236,steel,n=12)
            cyl(k*.123,0,-.201,.049,.321,red,'d',n=14,e=.011)

def gallery():
    # The central machine stays in the same local frame as its moving parts.
    # Measure perimeter fittings from the walls, not the edge of the stair.
    front,back=MUSEUM_INSET,MUSEUM_INSET-MUSEUM_DEPTH
    left=MUSEUM_WEST_RAIL
    with child('展廊 · 石材与天花',(0,0,0)):
        surface(5,-6.8,.011,45.641,MUSEUM_DEPTH-.374,'f1c388')
        for x,d,w,b in ((5,(front-.21-3.358)/2,45.678,front+3.148),
                        (5,(back+.193-10.348)/2,45.678,-back-10.541),
                        ((-17.753+left-.071)/2,-6.802,17.682+left,6.818),
                        (20.25,-6.802,14.986,6.827)):
            surface(x,d,4.819,w,b,'f6d9aa')
            surface(x,d,4.387,w,b,'ffdb9e',tilt=-pi/2)
        surface(5,back+.205,5.851,45.503,11.651,'c5763a',tilt=0)
        surface(5,-6.804,11.726,45.468,MUSEUM_DEPTH-.474,'b96a36',tilt=-pi/2)
    with child('展廊 · 线脚和玻璃砖',(0,0,0)):
        # The old gallery ring and the new continuous marble lift meet at floor level.
        for i,r in enumerate((.22,.111)):
            strip(-3.71,-6.8,.025+.003*i,16.1-i*.99,6.23-i*.99,2.87-i*.46,r,'bf832e' if i==0 else red)
        for x,d,w,a in ((5,back+.271,45.596,0),(-10.59,front-.246,14.102,pi),
                        (15.532,front-.246,23.971,pi),(-17.688,-6.79,MUSEUM_DEPTH-.384,pi/2),
                        (27.644,-6.79,MUSEUM_DEPTH-.38,-pi/2)):
            skirting(x,d,w,a,kiln,brass,.902)
        for x,d,w,a in ((5,back+.292,45.462,0),(-.072,front-.258,34.617,pi),
                        (-17.682,-6.813,MUSEUM_DEPTH-.436,pi/2)):
            skirting(x,d,w,a,oak,brass,.739,4.8)
        for y,w,c in ((4.087,.214,red),(4.289,.153,brass),(10.081,.322,nut),
                      (10.317,.117,gilt),(10.724,.351,damask),(10.965,.081,gilt)):
            for d in (front-.318,back+.373):
                box(5,d,y,45.912,.337,w,c)
        for j in range(8):
            x=-15.418+5.848*j
            with at(x,back+.356,0):
                box(0,0,7.479,5.321,.144,4.817,nut)
                box(0,.11,7.481,5.179,.123,4.724,brass)
                for i in range(5):
                    u=(i-2)*1.017
                    if j in (2,4) and 1<=i<=3:
                        box(u,.21,8.574,.973,.071,2.172,'ffda88')
                        box(u,.34,7.512,1.016,.117,.115,nut)
                        continue
                    box(u,.19,7.486,.973,.056,4.536,'d58339')
                    box(u,.239,7.569,.862,.073,4.053,'ffbe59')
                    box(u,.282,7.839,.718,.057,3.172,'ffda88')
                    for h in (6.354,8.74):box(u,.342,h,1.046,.118,.11,nut)
                for i in range(6):
                    column=(i-2.5)*1.018
                    if j in (2,4) and i in (2,3):
                        box(column,.282,8.584,.054,.099,2.319,nut)
                    else:
                        box(column,.367,7.433,.054,.099,4.621,nut)
                if j in (2,4):
                    # Shorter hangings leave room for the two deep display cases.
                    for k in sides:
                        panel('banner'+str(j%3),k*1.795,.479,7.397,1.024,2.445,wine,brass,.074)
                else:
                    panel('banner'+str(j%3),0,.479,7.397,1.577,3.772,wine,brass,.074)
            if j<7:
                sconce(x+2.902,back+.483,7.26,1.539)
                sconce(x+2.902,back+.503,2.545,1.41)
                for k in sides:box(x+2.913+.164*k,back+.383,7.478,.062,.199,4.851,brass)
        for j,x in enumerate((-15.106,-10.109,-5.095,.004,4.98,9.88,14.78)):
            with at(x,front-.325,0,pi):
                for s in sides:
                    box(2.292*s,.009,7.582,.163,.273,5.552,nut)
                    box(2.292*s,.168,7.582,.071,.065,5.552,gilt)
                if j==3:
                    panel('museum',0,.254,7.112,4.318,.722,wine,brass,.221)
                    for u in (-1.32,0,1.32):
                        disc(u,.211,8.642,.638,.362,nut,36,.033)
                        disc(u,.413,8.642,.591,.095,gilt,36,.021)
                        disc(u,.469,8.642,.512,.061,damask,36,.012)
                        stone(u,.477,8.642,.468,silver)
                else:
                    plate(0,.079,7.457,4.291,5.112,.151,oak,.256,.011)
                    plate(0,.157,7.447,4.055,4.954,.131,kiln,.19,.012)
                    for r in (1.36,1.631,1.911):
                        arch(0,.268,7.533,r,0,pi,.056,brass,23)
                        for k in sides:box(k*r,.266,6.383,.098,.116,2.37,brass)
                    panel('banner'+str((j+1)%3),0,.309,7.504,1.441,3.476,wine,brass,.086)
        mid,span=(12.71+left)/2,12.71-left
        for d in (-3.407,-10.265):
            box(mid,d,4.271,span+.36,.236,.149,red)
            for y in (4.13,4.356):box(mid,d,y,span+.46,.247,.046,brass)
            for j in range(30):
                ball(left+(j+.5)*span/30,d,4.21,.057,opal,9,5)
        for x,d in MUSEUM_PIERS:
            for y,r,t,col in ((.233,.448,.396,nut),(.512,.446,.141,brass),(.633,.362,.102,red),
                              (3.703,.408,.122,gilt),(3.898,.446,.212,red),(4.054,.501,.098,brass)):
                cyl(x,d,y,r,t,col,n=20,e=.014)
        for x in (-12,-6,0,6,12,18,24):
            lamp((x,-6.839,9.407),3.576,572,'ffdea2',4.419)
            for d in (-1.572+front*.5,-11.805-front*.5):
                box(x,d,4.323,2.81,.303,.124,brass,.111)
                box(x,d,4.249,2.631,.238,.044,opal,.072)
                lamp((x,d,4.113),2.879,181,'ffdcaf',1.636)
            for d in (-2.713+front*.5,-10.886-front*.5):
                pendant(x,d,8.459,11.721,.386,nut)
                lamp((x,d,8.328),2.429,201,'ffe4b5',1.431)
        for d in (-6.8,-5.325,-8.285):
            for x in (-15.25,15.671,23.245):
                lamp((x,d,4.051),3.565,158,'ffd398',1.677)
        for x in (-6,0,6,12):
            for d in (front-.904,back+.828):
                box(x,d,4.904,5.976,.054,.038,gilt)
        # A band under the gallery points to the upstairs collection.
        panel('next',-.061,-10.164,3.451,5.025,.751,wine,brass,.331)
        for x in (-2.128,2.128):rod((x,-10.291,3.742),(x,-10.291,4.309),.033,brass)
        with at(21.154,front-.238,0,pi):
            panel('exits',0,.171,9.743,5.265,.852,wine,brass,.134)
        with at(-17.585,-6.8,0,pi/2):
            panel('loop',0,.158,3.137,3.84,.715,damask,gilt,.148)
            panel('marbles',0,.158,8.557,4.366,.795,damask,gilt,.141)
        for u in (-15.7,14.349,22.722):
            with at(u,front-.287,0,pi):
                panel('banner'+str(int(abs(u))%3),0,.11,2.468,1.201,2.831,wine,brass,.092)
        for x,d,a in [(-16.85,-6.729,pi/2),(16.834,back+1.008,0),(24.271,back+1.038,0),
                      (17.638,front-1.087,pi),(24.33,front-1.097,pi)]:
            sofa(x,d,a,damask)
        for x in (-15.038,-5.275,4.854,10.281):
            empty_stand(x,back+.915,0,0)
        for x in (-10.466,5.676,9.871):
            empty_stand(x,front-.867,pi,0)
        empty_stand(26.871,-6.735,-pi/2,0)
        for x in (-9.497,2.11,13.812):
            empty_stand(x,back+1.285,0,4.8)
        for x in (-12.013,-3.943,7.306,14.838):
            empty_stand(x,front-1.127,pi,4.8)

def museum():
    with room('Marbles',69):
        gallery()
        machine()
        front,back=MUSEUM_INSET,MUSEUM_INSET-MUSEUM_DEPTH
        for index,(x,d,angle,h) in enumerate([
                (-.093,back+1.14,0,0),(-9.703,back+1.14,0,0),(-6.117,front-1.112,pi,0),
                (16.561,-6.857,-pi/2,0),(21.42,-6.832,pi/2,0),
                (17.118,-9.387,pi,4.8),(17.118,-4.217,0,4.8),
                (7.974,back+1.235,0,4.8),(-3.722,back+1.235,0,4.8),(-16.704,-6.939,pi/2,4.8)]):
            vitrine(x,d,angle,index,h)
        missing()
        view('21 / 门厅',(.371,front-1.695,1.628),(-3.967,-7.163,3.267),19)
        view('21 / 环廊上方',(1.117,-3.082,6.441),(-6.288,-6.95,4.717),21)
        view('21 / 终厅',(20.92,-6.79,6.427),(26.312,-6.793,6.991),23)
