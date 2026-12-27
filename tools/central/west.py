"""Rooms on the clinic side and the club side of the same window."""
from fittings import *

def chair(x,d,a,paint=teal,leg=chrome,no_arms=False):
    # Shaped plywood shell, piping, bent tubular feet and black ferrules.
    with at(x,d,0,a):
        for k in sides:
            u=k*.235
            pipe([(u,-.27,.057),(u,-.24,.06),(u,.203,.06),(u,.245,.08),
                  (u,.245,.38),(u,.21,.43),(u,-.18,.43),(u,-.215,.5),(u,-.292,.885)],.019,leg)
            for z in (-.23,.183):box(u,z,.039,.05,.079,.051,rubber,.015)
            if not no_arms:
                rod((u,.14,.41),(u,.14,.655),.015,leg)
                box(u,-.018,.663,.062,.433,.047,paint,.03,.007)
        box(0,.035,.459,.549,.492,.085,paint,.094,.021,n=3)
        strip(0,.035,.503,.517,.464,.085,.006,ivory,5)
        plate(0,-.236,.801,.565,.338,.071,paint,.087,.019,.144,4)
        plate(0,-.185,.798,.455,.193,.019,paint,.06,.004,.144,3)
        for s in sides:disc(s*.226,-.19,.804,.015,.013,leg,10)
    block(x,d,.528,.572,.916,0,a)

def pencil(x,d,h,a,tint=coral):
    with at(x,d,h,a):
        cyl(0,0,.009,.009,.187,tint,'x',6)
        cyl(.078,0,.009,.0095,.019,brass,'x',10)
        lathe((-.089,0,.009),[(.0007,-.029),(.009,0)],tan,'x',6)

def note(tag,x,d,h,w,b,a):
    with at(x,d,h,a):
        box(0,0,.002,w+.006,b+.006,.004,ivory)
        print_flat(tag,0,0,.0048,w,b)

def sofa(x,d,a,paint=teal):
    with at(x,d,0,a):
        for s in sides:
            for k in sides:cyl(s*1.078,k*.264,.119,.044,.216,brass)
            box(s*1.128,.026,.503,.184,.802,.396,paint,.074,.036)
        box(0,0,.295,2.294,.794,.239,green,.092,.023)
        for i in (-1,0,1):
            box(i*.675,.089,.456,.66,.632,.184,paint,.074,.031)
            plate(i*.675,-.278,.757,.671,.665,.195,paint,.069,.025,.123)
            for u in sides:disc(i*.675+u*.146,-.173,.753,.019,.019,green,10)
    block(x,d,2.414,.82,1.04,0,a)

def pendant(x,d,z,ceiling,r,colour=teal):
    with at(x,d,z):
        cyl(0,0,(ceiling-z)*.5,.017,ceiling-z,brass,n=10)
        cyl(0,0,ceiling-z-.05,r*.38,.109,colour)
        lathe((0,0,0),[(r,.087),(r,.129),(r*.84,.177),(r*.39,.235),(r*.21,.272),(r*.21,.338)],colour,n=36)
        cyl(0,0,.078,r*1.008,.026,brass,n=36)
        ball(0,0,.068,r*.94,opal,24,8,(1,1,.37))

def counselling():
    # Origin of the table group is on the centre line of the mirror.
    with room('Ward',55):
        records()
        with child('病案楼 · 地面与墙板',(0,0,0)):
            surface(0,0,.046,26.72,28.68,'d5eee3')
            surface(-5.2,-5.0,2.21,15.2,4.39,'ffefd0',pi,0)
            surface(0,-14.12,4.437,26.66,.79,'fff2d6',tilt=-pi/2)
            for s in sides:surface(s*13.306,0,2.22,28.65,4.41,'9ddcc9',-s*pi/2,0)
        with child('家庭辅导 · 木护墙',(-2.5,-14.5,0)):
            for x,w in ((-8.2,5.25),(10.64,10.38)):
                skirting(x,.215,w,0,mist,green,1.19)
            for x,w in ((-3.0,15.69),(12.35,6.88)):
                skirting(x,9.465,w,pi,mist,green,1.12)
            for k in (-1,1):
                x=-10.785 if k<0 else 15.785
                skirting(x,4.87,9.28,-k*pi/2,mist,green,1.12)
            for x in (-5.54,5.54):
                box(x,.214,2.48,.18,.138,3.39,green,.036)
                box(x,.284,2.48,.033,.038,3.28,brass)
            for x in (-3.62,0,3.62):
                box(x,.269,.78,3.55,.47,.048,mint,.017)
            # Slats line the wall which both the mirror and the spectators frame.
            with at(-.04,9.431,0,pi):
                box(0,0,2.23,8.46,.097,4.39,'edbb78')
                for k in range(-19,20):
                    box(k*.215,.062,2.23,.123,.063,4.39,'cc955e',.01)
                plate(0,.145,2.41,6.75,1.23,.14,green,.13,.021)
                panel('talk',0,.253,2.436,6.29,.797,ivory,brass)
                turn_clock(0,.172,3.714,.5)
            panel('family',8.02,.254,2.04,2.61,1.434,ivory,green)
            plant(4.05,8.72,0,1.05)
            plant(-5.59,8.32,0,1.36)
            sofa(-9.95,4.7,pi/2,mint)
            sofa(14.84,5.03,-pi/2,mint)
            for x,d in ((-9.93,2.53),(14.85,7.52),(-8.48,1.113),(14.57,1.12)):
                plant(x,d,0,.95,teal)
            strip(0,5.53,.055,7.13,5.5,1.78,.044,teal)
            strip(0,5.53,.057,6.83,5.2,1.63,.019,'c08f55')
            for x in (-1.62,1.62):pendant(x,5.423,3.322,4.442,.497)
        with child('家庭辅导 · 两把椅子',(-2.5,-8.97,0)):
            # A water glass set for each visitor. Only one page bears a signature.
            box(0,0,.745,2.192,1.254,.083,nut,.61,.016,n=9)
            box(0,0,.804,2.223,1.277,.063,'ffc979',.61,.014,n=9)
            strip(0,0,.838,2.08,1.133,.55,.012,nut)
            for k in sides:
                lathe((k*.581,0,0),[(.367,.049),(.37,.079),(.328,.12),(.116,.179),
                                      (.088,.208),(.088,.666),(.206,.718)],green,n=24)
                for h in (.2,.629):cyl(k*.581,0,h,.092,.024,brass)
            block(0,0,2.08,1.217)
            chair(-1.53,.146,pi/2+.17,'e6885e')
            chair(1.62,-.21,-pi/2-.31,mint)
            chair(.027,1.01,pi,green)
            note('sheet',-.08,.291,.838,.278,.344,pi+.07)
            pencil(.172,.306,.84,-1.357)
            for s in sides:
                cup(s*.665,-.186,.839)
                note('sheet',s*.682,.135,.839,.213,.286,s*1.46)
            box(.044,-.266,.912,.264,.157,.146,mint,.029,.009)
            box(.044,-.266,.987,.189,.055,.006,green,.024)
            profile_x(.044,-.269,.986,.127,[(0,0),(.051,.099),(.011,.157),(-.022,.115),(-.01,.022)],milk)
            with at(.013,.518,.84,0):
                box(0,0,.009,.448,.089,.018,brass,.018)
                panel('doctor',0,.019,.099,.38,.086,green,brass,.045,r=.011)
                with at(0,-.05,0,pi):decal('doctor',0,0,.1,.377,.084,lit=False)
        with child('03 · 辅导员收件柜',(-8.94,-14.16,0)):
            # Both ends of the speaking tube are centred on world X = -112.44.
            cabinet(0,.269,0,1.32,.588,2,teal)
            block(0,.32,1.427,.814,2.43)
            plate(0,.02,1.867,1.372,2.008,.214,green,.192,.021)
            plate(0,.151,1.861,1.22,1.81,.107,mist,.156,.014)
            panel('doctor',0,.277,2.48,.949,.26,green,brass,.068)
            for s in sides:
                cyl(s*.452,.318,2.173,.049,.199,brass,'x')
                rod((s*.487,.312,2.128),(s*.487,.411,1.345),.022,brass)
            plate(0,.29,2.165,.877,.153,.18,brass,.047,.009)
            plate(0,.392,2.157,.792,.066,.024,ink)
            for x in (-.297,.297):cyl(x,.367,2.086,.034,.112,steel,'x')
            plate(0,.37,1.796,.854,.574,.024,ivory,.021,.004,.093)
            decal('order',0,.385,1.796,.819,.529,.093,False)
            box(0,.451,1.459,1.091,.481,.071,brass,.048,.012)
            for i in range(5):note('sheet',-.171,.452,.92+i*.009,.329,.408,.012*i)
            cup(.293,.46,.916)
            pipe([(0,.091,2.82),(0,.091,3.041),(0,.081,3.167),(0,-.147,3.27),(0,-.36,3.27)],.092,brass,14)
            for u in (-.49,.49):disc(u,.218,1.137,.037,.053,brass,12)
        for x,d in ((-2.5,-8.95),(-8.84,-12.43),(7.7,-9.5),(-10.6,-8.5)):
            lamp((x,d,3.988),3.4,268,'fff2db',1.82)
        lamp((-2.5,-13.65,3.08),6.8,154,'c9faff',2.5,(-2.5,-5.4,1.81))
        view('24 / 家庭辅导',(3.6,-6.472,1.63),(-3.21,-11.1,1.47))
        view('24 / 收件柜',(-8.82,-12.59,1.63),(-8.94,-14.1,1.69),30)

def chips(x,d,h,n,paint,scale=1):
    with at(x,d,h):
        r,t=.041*scale,.0116*scale
        cyl(0,0,t*n*.5,r,n*t,paint,n=20)
        for i in range(n):
            cyl(0,0,t*(i+.07),r*1.012,.0016*scale,ivory,n=16)
        for a in angles(8):
            with at(0,0,0,a):
                box(0,r*.889,t*n*.5,r*.34,r*.26,n*t+.00032,ivory)
        cyl(0,0,n*t+.0007,r*.646,.0015,ivory,n=16)
        cyl(0,0,n*t+.0016,r*.469,.0011,paint,n=16)

def stool(x,d,a,tint=velvet):
    start=len(bp.current.v)
    with at(x,d,0,a):
        lathe((0,0,0),[(.315,.012),(.316,.056),(.272,.088),(.132,.121),
                      (.078,.18),(.061,.556),(.222,.596)],brass,n=18)
        for z in (.173,.479):cyl(0,0,z,.083,.042,bark)
        torus(0,0,.221,.239,.019,brass,'h',22,6)
        for s in sides:
            rod((.058*s,0,.221),(.224*s,0,.221),.019,brass)
            pipe([(s*.172,-.125,.58),(s*.201,-.26,.59),(s*.19,-.342,.952)],.022,brass)
        cyl(0,0,.642,.312,.129,tint,n=28,e=.027)
        torus(0,0,.646,.314,.009,tan,'h',28,5)
        plate(0,-.336,.958,.517,.206,.104,tint,.078,.023,.11)
    for i in range(start,len(bp.current.v)):
        u,v,h=bp.current.v[i]
        bp.current.v[i]=(u,v,h*.82)
    block(x,d,.557,.618,.88,0,a)

def curtain(x,d,z,w,h):
    with at(x,d,z):
        for k in range(19):
            u=(k/18-.5)*w
            profile=[(u+.063*sin(t*pi)*w,d0,z0) for t,d0,z0 in (
                (0,.12,0),(.455,.063,h*.336),(.5,.059,h*.411),(.8,.084,h*.83),(1,.11,h))]
            for j in range(len(profile)):
                a,b,c=profile[j]
                profile[j]=(a+(.39*u*sin(j*pi/4)*-1),b+(.058 if k%2 else -.043),c)
            if k:
                add(prev+profile,[(i,1+i,6+i,5+i) for i in range(4)],velvet if k%2 else wine)
            prev=profile
        box(.064*w,.112,h*.37,w*.707,.218,.109,brass,.044,.006)
        rod((.049*w,.238,h*.37),(.101*w,.25,h*.259),.017,gold)
        lathe((.101*w,.25,h*.258),[(.058,-.143),(.037,-.028),(.044,0)],gold,n=12)

def sconce(x,d,h,s=1):
    with at(x,d,h):
        plate(0,0,0,.207*s,1.24*s,.124,bark,.064,.008)
        for k in sides:cyl(0,.14,k*.39*s,.128*s,.16*s,brass)
        cyl(0,.14,0,.092*s,.662*s,opal)
        for k in sides:cyl(k*.121*s,.129,0,.016*s,.77*s,gold,n=8)

def parlour():
    with room('Parlour',48):
        with child('侧厅 · 地毯与墙绸',(0,0,0)):
            surface(2,6.033,.018,23.69,11.749,'681f32')
            surface(1.98,12.073,2.651,19.28,5.278,'692733',pi,0)
            surface(-9.783,6.024,2.65,11.748,5.282,'642337',pi/2,0)
            surface(13.792,7.6,2.65,14.76,5.28,'602031',-pi/2,0)
            surface(1.955,6.1,5.303,23.532,11.839,'6c2d2e',tilt=-pi/2)
        with child('03 · 铜框和帷幕',(0,0,0)):
            for x,w in ((-7.67,4.3),(9.7,8.28)):
                box(x,.227,2.61,w,.09,5.216,bark)
                skirting(x,.304,w,0,nut,brass,.914)
            skirting(1.98,11.982,19.32,pi,bark,brass)
            skirting(-9.724,6.18,11.83,pi/2,bark,brass)
            skirting(13.736,7.67,14.922,-pi/2,bark,brass)
            for k in sides:
                for u in (5.408,5.576,7.264):
                    box(k*u,.364,2.026,.081,.19,3.971,brass,.026)
                curtain(k*5.184,.444,.286,.716,3.408)
            panel('watch',0,.542,3.409,6.46,.759,wine,brass,.139)
            for x in (-4.61,4.61):
                box(x,.386,3.416,2.44,.16,.669,bark)
                for z in (3.262,3.567):box(x,.477,z,2.34,.046,.038,gold)
            for x in (-5.406,-1.82,1.82,5.406):
                box(x,.201,1.34,.076,.113,2.61,brass)
            box(0,.047,4.561,11.321,.504,1.841,bark)
            for h in (2.616,2.779,3.877,5.03):
                box(0,.385,h,11.61,.306,.078,brass,.03)
            for i in range(-11,12):ball(i*.476,.557,2.796,.047,amber,10,5)
            for x in (-8.56,8.243,12.525):sconce(x,.396,2.173,1.36)
            panel('crest',-7.477,.379,2.39,1.228,1.73,wine,brass)
            for j in range(6):
                x=-7.72+3.107*j
                with at(x,11.98,0,pi):
                    plate(0,0,2.833,2.72,3.33,.11,bark,.21,.014)
                    plate(0,.06,2.833,2.59,3.198,.076,brass,.16,.008)
                    plate(0,.101,2.833,2.51,3.117,.056,wine,.146,.006)
                    if j%2==0:sconce(0,.156,2.73,1.6)
                    else:panel('crest',0,.181,2.778,1.412,1.997,wine,brass)
            strip(1.55,5.913,.026,21.74,10.366,.91,.051,'d69552')
            strip(1.55,5.913,.027,21.337,9.951,.74,.023,'ffc060')
            for x in (-6.914,-3.484,0,3.484,6.914,10.412):
                for d in (2.026,8.975):
                    with at(x,d,.03,pi/4):
                        strip(0,0,0,.711,.711,.04,.057,'d59659')
                        strip(0,0,.001,.478,.478,.038,.02,'d59659')
            for x in (-6.72,.05,6.82):
                sofa(x,10.966,pi,velvet)
            for x in (-8.729,-3.4,3.4):plant(x,10.988,0,1.229,copper)
            plant(12.945,6.86,0,1.229,copper)
            for x in (-6.62,0,6.62):
                pendant(x,5.014,3.278,5.32,.845,bark)
            for z in (1.97,6.81,10.103):
                box(1.81,z,5.075,23.58,.43,.47,nut,.051)
                box(1.81,z,4.822,23.58,.462,.079,brass,.021)
        with child('03 · 离席时间与现场情况',(0,3.42,0)):
            box(0,0,.364,5.232,1.615,.666,bark,.321,.046)
            for h in (.094,.206,.599):box(0,0,h,5.324,1.72,.084,brass,.366,.016)
            for i in range(28):box((i-13.5)*.164,.826,.405,.045,.036,.339,copper,.016)
            with at(0,0,-.21):
                box(0,0,.897,5.83,2.245,.168,brass,.289,.039)
                box(0,0,.991,5.832,2.234,.151,bark,.278,.053)
                box(0,0,1.051,5.445,1.961,.043,'11524b',.122,.016)
                strip(0,0,1.076,5.498,2.016,.132,.032,gold)
                print_flat('bets',0,0,1.076,5.284,1.847)
                block(0,0,5.768,2.19,.87)
                for i,(x,d,n,c) in enumerate(((-1.72,-.252,3,coral),(-1.28,-.243,7,ivory),
                    (.629,-.243,3,blue),(2.046,-.249,5,coral),(-.052,.571,8,coral),
                    (1.237,.565,6,green),(2.123,.572,1,coral),(-.94,.568,4,blue))):
                    chips(x,d,1.078,n,c,1.45)
            for i in (-2,-1,0,1,2):stool(i*1.089,1.758+(.24 if i==1 else 0),i*.079)
        with child('03 · 添火投筹器',(6.44,.33,0)):
            box(0,.237,.524,1.601,.72,1.011,bark,.11,.023)
            box(0,.348,.927,1.846,.966,.11,brass,.132,.014)
            block(0,.322,1.804,.937,2.718)
            plate(0,.08,1.789,1.569,1.812,.31,brass,.241,.031)
            plate(0,.258,1.791,1.456,1.72,.092,wine,.216,.015)
            decal('spark',0,.307,2.309,1.146,.241,lit=False)
            decal('stoke',0,.309,2.04,1.329,.12,lit=False)
            plate(0,.371,1.781,.688,.281,.137,brass,.069,.017)
            plate(0,.449,1.78,.412,.078,.031,rubber,.038,.005)
            # A token caught halfway and the matching numbered carbon copy below it.
            cyl(0,.478,1.779,.084,.019,coral,n=20)
            torus(0,.478,1.791,.062,.005,ivory,'h',20,6)
            decal('chute',0,.307,1.495,.523,.121,lit=False)
            plate(0,.37,1.222,.672,.354,.019,ivory,.012,.003,.147)
            decal('stub',0,.381,1.222,.662,.347,.147,False)
            for j,k in enumerate((coral,teal,ivory)):
                chips(.431+j*.116,.577,.985,6-j*2,k,1.17)
            for s in sides:disc(s*.583,.31,1.776,.085,.056,brass)
            cyl(0,-.178,1.794,.105,.514,brass,'d')
        for x,d in ((0,4.15),(-6.65,5.17),(6.65,5.17),(10.104,10.621)):
            lamp((x,d,3.092),3,192,'ffd59b',2.2)
        lamp((0,1.6,2.45),8.7,129,'fff1cb',1.2,(0,4.04,1.033))
        view('26 / 侧厅',(2.038,6.636,1.637),(-.119,1.531,1.459),18)

def waiting(x,d,a,k=4):
    spacing=.672
    with at(x,d,0,a):
        width=spacing*k
        box(0,0,.371,width,.122,.087,steel,.021)
        for s in sides:
            u=s*(width/2-.291)
            box(u,0,.201,.102,.117,.372,chrome,.013)
            box(u,0,.074,.148,.623,.067,steel,.027,.012)
        for i in range(k):
            u=(i-(k-1)*.5)*spacing
            dye=[mint,teal,mint,'e6ab62',mint][i%5]
            box(u,.026,.464,.59,.536,.091,dye,.106,.023,n=3)
            plate(u,-.279,.735,.59,.507,.095,dye,.103,.022,.13,3)
            for j in range(-2,3):plate(u+.085*j,-.235,.765,.044,.092,.017,green,.018,.001,.13,2)
            for t in sides:
                pipe([(u+t*.202,.123,.416),(u+t*.202,-.293,.39),
                      (u+t*.202,-.337,.438),(u+t*.202,-.378,.802)],.018,chrome,7)
        for u in (-width*.5,width*.5):
            pipe([(u,.23,.359),(u,.23,.642),(u,.186,.682),(u,-.246,.682),
                  (u,-.279,.639),(u,-.279,.359)],.024,chrome)
            box(u,0,.693,.061,.454,.032,ivory,.023)
    block(x,d,width,.618,.99,0,a)

def door(x,d,a,label,num=1):
    with at(x,d,0,a):
        plate(0,.02,1.496,1.976,2.993,.211,green,.055,.009)
        plate(0,.113,1.445,1.747,2.879,.101,teal,.035,.007)
        for k in sides:
            u=k*.426
            plate(u,.174,1.466,.818,2.821,.071,mist,.022,.006)
            plate(u,.211,1.981,.606,1.15,.04,ivory,.066,.004)
            plate(u,.238,1.978,.53,1.058,.028,'588d96',.057,.003)
            for j in range(5):plate(u,.253,1.656+j*.126,.53,.039,.01,'8cbcb4',.003,0)
            plate(u,.218,.303,.802,.352,.04,steel,.019,.004)
            rod((k*.14,.243,.842),(k*.14,.243,1.265),.026,brass)
        panel(label,0,.226,3.275,1.694,.431,ivory,teal,.189)
        if num:
            disc(1.386,.142,2.214,.243,.139,teal,24,.021)
            for i in range(num):plate(1.386+.083*(i-(num-1)/2),.214,2.214,.043,.182,.023,ivory,.016,.003)
    block(x,d,1.92,.365,2.926,0,a)

def dossier(x,d,w,count,a=0):
    with at(x,d,0,a):
        cabinet(0,0,0,w,.617,count,mint)
        box(0,-.212,1.895,w,.195,1.968,green)
        for i in range(count+1):
            box(w*(i/count-.5),0,1.896,.044,.591,1.962,mist)
        for j in range(4):
            h=.928+j*.474
            box(0,0,h,w,.578,.041,milk,.017)
            for k in range(count):
                start=w*(k/count-.5)+.09
                for i in range(6):
                    if i>2 and (j*5+k*3)%7==1:break
                    u=start+(i+.5)*(w/count-.18)/6
                    v=rng.uniform(.173,.218)
                    dye=rng.choice([ivory,'ddaa67','eccf95',mint,'9eb6ae'])
                    box(u,v-.118,h+.204,(w/count-.18)/6-.016,.239,.364,dye)
                    box(u,v+.002,h+.231,.061,.007,.103,milk)
                    box(u,v+.007,h+.134,.055,.006,.027,teal)
        box(0,0,2.844,w+.069,.66,.118,teal,.036,.011)
        for j in range(count):panel('files',(j+.5)*w/count-w/2,.326,2.844,.293,.076,teal,teal,.023,r=.009)
    block(x,d,w,.679,2.871,0,a)

def packet():
    # Sealed, unmarked contents. The same die forms the stock and the dispensed packet.
    box(0,0,0,.275,.167,.057,apricot,.031,.012,n=3)
    for k in sides:
        box(k*.144,0,0,.026,.163,.017,coral)
        for j in range(6):box(k*.151,j*.026-.064,0,.021,.009,.024,'ffa446')
    print_flat('pack',0,0,.0297,.219,.073)
    decal('pack',0,.084,0,.149,.034,lit=False)

def pharmacy():
    with child('发放岛 · 弯漆柜与库存',(-5.87,.21,0),pi/2):
        box(0,-.02,.221,8.068,1.93,.383,green,.67,.035,n=7)
        box(0,-.061,1.411,8.34,1.881,2.43,mint,.676,.049,n=7)
        box(0,-.061,.418,8.408,1.966,.121,ivory,.648,.017,n=7)
        box(0,-.061,.538,8.401,1.956,.059,brass,.648,.009,n=7)
        box(0,-.061,2.54,8.513,2.076,.167,green,.761,.033,n=7)
        box(0,-.061,2.654,8.473,2.054,.068,ice,.739,.019,n=7)
        box(0,-.061,2.984,8.421,2.029,.665,green,.731,.057,n=7)
        box(0,-.061,3.338,8.581,2.13,.137,ivory,.757,.027,n=7)
        box(0,-.061,3.614,8.013,1.643,.409,teal,.707,.013,n=7)
        decal('dispense',0,.96,2.997,3.798,.579)
        block(0,-.06,8.191,1.838,3.27)
        for k in sides:
            u=k*2.51
            for w,t in ((.493,.157),(.157,.493)):plate(u,.97,2.998,w,t,.041,ice,.027,.007)
            plate(u,.921,1.552,1.901,1.569,.284,green,.148,.019)
            plate(u,1.081,1.565,1.71,1.373,.034,'234a52',.132,.008)
            for j in range(4):
                h=1.048+.327*j
                box(u,1.208,h,1.621,.271,.038,ivory,.012)
                box(u,1.358,h,.932,.035,.037,ice)
                for i in range(6):
                    if j==0 and i<3:continue
                    q=u+(i-2.5)*.258
                    col=[coral,'faa034',ivory,teal][(i//2+j)%4]
                    cyl(q,1.221,h+.132,.085,.212,col,n=12)
                    cyl(q,1.221,h+.144,.086,.092,ivory,n=12)
                    cyl(q,1.221,h+.26,.067,.044,chrome,n=12)
                    box(q,1.308,h+.14,.038,.006,.039,col)
            plate(u,1.363,1.56,1.723,1.376,.011,glass,.102,0)
            for s in sides:
                box(u+s*.842,1.172,1.56,.058,.464,1.385,brass,.017)
            box(u,1.219,2.31,1.925,.68,.125,ivory,.049,.014)
            box(u,1.231,.824,1.969,.864,.114,ivory,.052,.009)
            block(u,1.142,1.868,.582,2.289)
            for j in range(4):
                plate(u-.57+j*.379,.943,.716,.314,.207,.082,mist,.021,.005)
                plate(u-.57+j*.379,.995,.732,.146,.05,.035,brass,.008,.003)
        with at(0,-1.028,0,pi):
            panel('desk',0,.07,2.828,1.733,.519,teal,brass)
            plate(0,.35,1.727,5.77,1.264,.627,mist,.133,.012)
            for i in range(-7,8):
                for j in range(3):
                    plate(i*.372,.677,1.382+j*.369,.339,.337,.027,ivory,.016,.003)
                    plate(i*.372,.699,1.382+j*.369,.16,.079,.026,teal,.01,.002)
            cabinet(0,.368,0,5.976,.836,8,teal)
        block(0,-1.366,5.981,.827,2.351)
    with child('Happiness',(-4.713,.21,0),pi/2) as machine:
        machine['control']='packet'
        machine['aim']=[.782,1.339,.565]
        plate(0,.013,1.471,2.709,1.98,.761,milk,.242,.041,n=8)
        plate(0,.362,1.496,2.471,1.803,.159,teal,.181,.025,n=8)
        panel('take',0,.484,2.079,1.996,.271,milk,brass,.073)
        plate(-.371,.437,1.383,1.362,.776,.156,brass,.158,.018)
        plate(-.371,.524,1.381,1.26,.669,.088,ink,.127,.014)
        plate(-.371,.572,1.605,.986,.098,.029,steel,.041,.004)
        for x in (-.879,.136):
            rod((x,.599,1.5),(x,.601,1.128),.022,brass)
            rod((x,.616,1.128),(x,.896,1.128),.024,brass)
        cyl(-.37,.62,1.52,.056,.81,chrome,'x',22,.009)
        cyl(-.37,.626,1.339,.058,.81,steel,'x',22,.009)
        plate(-.37,.586,1.427,.872,.104,.061,rubber,.046,.006)
        for off in (-.226,.226):cyl(-.37+off,.62,1.52,.066,.097,rubber,'x',18)
        for i in range(6):cyl(-.37,.584+.071*i,1.116,.033,.967,steel,'x',10)
        box(-.37,.762,1.06,1.189,.534,.129,green,.077,.015)
        box(-.37,1.021,1.106,1.119,.051,.083,brass,.023,.006)
        disc(.782,.459,1.339,.258,.147,green,36,.018)
        torus(.782,.545,1.339,.201,.028,brass)
        with child('PacketKey',(.782,.565,1.339)):
            disc(0,0,0,.183,.117,coral,36,.028)
            decal('press',0,.06,0,.241,.101)
        for x in (.62,.778,.936):disc(x,.478,1.773,.048,.073,ice)
        for j in range(12):plate(-.931+j*.166,.444,.827,.081,.188,.028,green,.016,.001)
        block(0,.278,2.661,.866,2.421)
        block(-.37,.746,1.196,.547,1.16)
        with child('Issued',(-.37,.48,1.427)):packet()

def clinic():
    with room('Clinic',52):
        with child('门诊 · 磨石与瓷砖',(0,0,0)):
            surface(0,0,.036,29.728,15.69,'c5e7d8')
            surface(0,0,3.747,29.678,15.651,'fcf7df',tilt=-pi/2)
            surface(-14.81,0,1.87,15.644,3.74,'fff9db',pi/2,0)
            surface(0,7.806,1.87,29.612,3.739,'fff6d2',pi,0)
            surface(4.048,-7.802,1.87,21.469,3.74,'fff3d9',0,0)
        with child('门诊 · 窗框与护墙',(0,0,0)):
            for x,d,w,a in [(0,7.731,29.56,pi),(-14.735,0,15.529,pi/2),(4.076,-7.748,21.392,0),
                            (-13.456,-7.748,2.517,0),(14.765,5.197,5.01,-pi/2),(14.765,-5.01,5.52,-pi/2)]:
                skirting(x,d,w,a,mist,teal,1.105)
            # Low wall of ribbed safety glass facing the afternoon sun.
            for x in (-11.9,-6.,0.,6.,11.9):
                with at(x,7.724,0,pi):
                    box(0,0,2.294,5.658,.16,2.166,ivory)
                    for i in range(5):
                        plate((i-2)*1.098,.103,2.329,1.022,1.901,.051,'a4d4d0',.036,.005)
                        plate((i-2)*1.098,.135,2.47,.954,1.551,.013,'caf2e9',.021,.001)
                        for j in range(7):plate((i-2)*1.098,.146,3.156-j*.119,1.01,.056,.013,milk,.006,.001)
                    box(0,.13,1.183,5.831,.448,.11,milk,.04)
            for x in (-10.91,-1.742,4.481,10.49):
                for d in (-4.89,.03,5.06):
                    box(x,d,3.674,3.119,.664,.149,teal,.093,.012)
                    box(x,d,3.582,2.968,.584,.044,ice,.069,.01)
                    box(x,d,3.548,3.135,.026,.035,chrome)
                    lamp((x,d,3.495),2.94,99,'e4fff6',.577)
            strip(-5.975,.166,.048,6.896,10.85,2.317,.088,green)
            strip(-5.967,.166,.049,6.606,10.562,2.193,.034,milk)
            for k in sides:
                box(5.71,.202+k*1.83,.047,17.826,.087,.006,teal)
                for j in range(4):box(-2.441+j*.322,.208+k*1.096,.054,.17,.321,.005,'eb9047')
            for x in (.873,6.446):
                for k in sides:waiting(x,.216+4.918*k,-pi/2,5)
            for x,d in ((-2.92,6.192),(11.595,6.53),(-12.844,-6.568),(11.783,-6.34)):
                plant(x,d,0,1.184,milk)
            for x in (-3.982,6.533):
                panel('clinicPoster',x,-7.633,2.18,1.306,1.854,ivory,teal)
            door(1.277,-7.736,0,'ward',1)
            door(9.559,-7.736,0,'ward',2)
            with at(4.18,-7.633,0):
                plate(0,0,2.376,1.718,1.146,.201,teal,.095,.014)
                decal('call',0,.128,2.701,1.46,.19)
                decal('queue',0,.129,2.217,1.442,.498)
            with at(-14.69,.27,0,pi/2):
                turn_clock(0,.074,2.59,.625)
                panel('hall',2.65,.033,2.181,3.241,.624,ivory,green,.112)
            with at(-14.66,-5.55,0,pi/2):
                panel('clinicPoster',0,0,2.14,1.211,1.722,ivory,brass)
            waiting(-14.009,3.934,pi/2,5)
            # A right turn sign hangs on the approach to the secondary corridor.
            for d in (-5.19,-2.099):rod((0,d,3.396),(0,d,3.762),.021,chrome)
            with at(0,-3.644,0,pi/2):
                panel('hall',0,.088,3.122,3.391,.642,ivory,teal,.177)
            panel('cases',-9.45,-7.622,3.28,4.197,.467,green,brass,.041)
        pharmacy()
        lamp((-2.219,.213,2.722),1.6,98,'ffedd5',1.11,(-5.392,0,1.272))
        view('24 / 发放厅',(7.92,-1.613,1.633),(-5.4,.53,1.661),22)
        view('24 / 取物口',(-1.394,.026,1.629),(-4.213,.194,1.581),22)

def records():
    with child('不快乐门诊 · 候诊长廊',(0,0,0)):
        for x,d,w,a in [(-.651,-4.558,6.879,0),(-8.872,-4.558,8.48,0),(10.052,-4.555,6.346,0),
                        (-4.061,5.61,12.23,pi/2),(-4.536,5.61,12.19,-pi/2),(-4.03,14.266,18.813,pi),
                        (-13.226,4.725,19.113,pi/2),(13.228,4.72,19.08,-pi/2)]:
            skirting(x,d,w,a,mist,teal,1.126)
        for x in (-9.485,.391,8.959):
            for z in (-1.671,4.317,10.816):
                lamp((x,z,4.108),3.5,234,'efffef',2.3)
        # A clear approach from the main aisle to the case board.
        for x,centres in ((1.115,(1.56,9.66)),(11.813,(1.811,8.633))):
            for z in centres:
                waiting(x,z,-pi/2,5)
                box(x,z,.054,.976,3.788,.018,'87c7b9',.231)
        for x,z in [(11.803,5.169),(-2.958,-3.345),(12.35,-3.55),(-11.625,13.044)]:
            plant(x,z,0,1.267,ivory)
        for x in (3.26,8.15):
            box(x,5.193,.054,.089,18.214,.01,teal)
        box(5.71,13.101,.054,5.048,.079,.01,teal)
        for z in (11.149,6.277,1.405):
            for k in sides:
                rod((5.501,.061+z,.063),(5.501+k*.41,z+.397,.063),.024,teal)
        door(10.31,-4.506,0,'ward',3)
        with at(13.237,4.721,0,-pi/2):
            for j in range(4):
                x=(j-1.5)*4.523
                plate(x,.008,2.676,4.164,2.615,.102,ivory,.124)
                for k in sides:
                    plate(x+k*.98,.068,2.682,1.88,2.435,.045,'8ed5cd',.096,.006)
                    for i in range(8):box(x+k*.98,.106,2.598+i*.138,1.887,.027,.046,milk)
                box(x,.072,1.403,4.237,.372,.111,ivory,.038)
        for z in (1.428,7.643):
            dossier(-12.781,z,5.622,6,pi/2)
        for z in (3.031,9.36):
            dossier(-5.044,z,5.341,6,-pi/2)
        with at(-8.689,-4.463,0):
            panel('files',0,.051,2.411,2.973,.772,green,brass)
            cabinet(0,.488,0,6.979,.681,8,teal)
            for i in range(3):
                for j in range(5):
                    note('sheet',(i-1)*1.619+.009*j,.492,.919+.011*j,.466,.477,.11*i+.016*j)
        block(-8.686,-3.967,6.945,.718,.924)
        turn_clock(-.487,-4.417,2.973,.729)
        panel('seat',-.485,-4.305,1.718,1.65,.552,ivory,teal)
        with at(1.662,14.141,0,pi):panel('clinicPoster',0,.093,2.487,1.635,2.311,ivory,teal)
        for k in sides:
            box(4.648+k*1.831,-4.529,1.588,.131,.103,3.127,green,.017)
    with child('诊疗条目 · 公开病案',(-3.99,5.61,0),pi/2):
        plate(0,0,1.961,11.988,2.562,.158,teal,.081,.011)
        for j in range(4):
            x=(j-1.5)*2.893
            plate(x,.121,1.923,2.72,2.249,.115,ivory,.037,.006)
            decal('case'+str(j),x,.182,1.923,2.626,2.142,lit=False)
            for k in sides:disc(x+k*1.184,.193,3.017,.016,.013,chrome,10)
            plate(x,.208,3.125,.476,.101,.089,chrome,.026)
            box(x,.264,3.221,2.739,.48,.047,milk,.017)
            box(x,.461,3.184,2.462,.076,.035,ice,.015)
            lamp((-2.941,5.61-x,3.152),1.936,25,'fff6de',.321,(-3.873,5.61-x,1.827))
        panel('cases',0,.155,3.774,6.396,.759,green,brass)
        box(0,.173,.712,11.972,.585,.094,'e5a45e',.041,.012)
        block(0,.166,11.841,.523,3.223)
    view('24 / 四份病案',(4.141,5.602,1.627),(-3.81,5.61,2.016),21)


def card(name,x,d,z,a,stack=0):
    with at(x,d,z,a):
        if stack:
            box(0,0,.001*stack,.121,.176,.002*stack,ivory,.008)
            for j in range(1,stack,5):box(0,0,.002*j,.122,.177,.0019,'c29d82',.008)
        box(0,0,.002*stack+.001,.121,.176,.002,ivory,.008)
        print_flat(name,0,0,.002*stack+.0028,.115,.169)

def roulette(x,d,h):
    with at(x,d,h):
        lathe((0,0,0),[(.532,-.008),(.563,.035),(.56,.139),(.478,.157),(.417,.114),(.326,.066),(.133,.064)],nut,n=64)
        for r,z,t in ((.549,.148,.015),(.488,.161,.007),(.345,.082,.009),(.25,.081,.011)):
            torus(0,0,z,r,t,brass,'h',52,6)
        for i,a in enumerate(angles(37)):
            q=a+tau/37
            face([(r*cos(b),r*sin(b),z) for b,r,z in ((a,.255,.079),(a,.343,.084),(q,.343,.084),(q,.255,.079))],
                 green if i==0 else claret if i%2 else rubber)
            rod((.246*cos(a),.246*sin(a),.079),(.348*cos(a),.348*sin(a),.084),.0045,gold,5)
        ball(.162,.245,.103,.021,milk,14,9)
        lathe((0,0,0),[(.247,.062),(.245,.085),(.079,.163),(.052,.205),(.051,.243),(.021,.259)],brass,n=32)
        ball(0,0,.275,.041,gold)
        for a in angles(4):
            rod((0,0,.231),(.183*sin(a),.183*cos(a),.235),.012,brass)
            lathe((.179*sin(a),.179*cos(a),.229),[(.016,-.019),(.026,0),(.013,.049)],gold,n=12)

def felt(x,d,a,idx,wheel=False):
    name='轮盘' if wheel else '二十一点'
    with child(name+' · '+str(idx),(x,d,0),a):
        w,b=(4.38,1.84) if wheel else (3.52,1.786)
        # A raised timber rail, leather bumper, chip rack and cup liners.
        for k in sides:
            u=k*(w*.306)
            lathe((u,0,0),[(.441,.023),(.439,.095),(.372,.119),(.327,.156),
                            (.221,.241),(.176,.599),(.283,.648),(.315,.708)],nut,n=16)
            for r,z in ((.414,.105),(.204,.247),(.216,.615)):cyl(u,0,z,r,.034,brass)
        box(0,0,.68,w-.192,b-.192,.187,bark,.478,.024)
        box(0,0,.768,w,b,.071,brass,.543,.016)
        box(0,0,.83,w+.036,b+.038,.118,nut,.541,.041,n=6)
        box(0,0,.884,w-.187,b-.187,.032,'165444' if wheel else '095649',.416,.009,n=6)
        strip(0,0,.9,w-.117,b-.117,.444,.026,gold)
        block(0,0,w-.094,b-.066,.924)
        for k in sides:
            for s in sides:
                cyl((w/2-.297)*k,s*.39,.904,.075,.008,brass)
                cyl((w/2-.297)*k,s*.39,.91,.061,.008,rubber)
        for j in range(4):
            u=(j-1.5)*w*.223
            stool(u,1.263+(.211 if j==idx%4 else 0),-.066*u+.028*(idx%3))
        stool(.04,-1.219,pi,green)
        if wheel:
            roulette(-1.225,-.002,.9)
            print_flat('wheel',.644,-.031,.901,2.366,1.005)
            for k in (-1,1):
                for j in range(4):
                    chips(.708+.19*j*k,.133*k,.905,rng.randrange(1,5),[velvet,ivory,blue,coral][j],.93)
        else:
            print_flat('poker',0,0,.901,2.846,1.493)
            offset=(idx%3)*.161
            for j,name in enumerate(['AS','KH','QD','7C','9H','4D','8S','2C']):
                card(name,-1.011+j//2*.613+j%2*.067+offset,.186+j%2*.048,.904+.003*(j%2),j%2*.31-.147)
            card('reverse',-1.102,-.43,.902,.06,29)
            for j,name in enumerate(('9H','reverse','4D')):card(name,-.286+j*.156,-.553,.903,.083*(1-j))
            for j in range(5):
                chips((j-2)*.448,.478,.904,(j+idx)%9+1,(blue,ivory,coral,ink,green)[j])
        box(.814,-.644,.922,1.065,.241,.034,bark,.034)
        for j in range(8):
            chips(.397+j*.117,-.642,.941,4+(j*3+idx)%9,(coral,blue,ivory,teal)[j%4])
        strip(0,0,.029,w+1.891,4.472,1.371,.031,'d28e50')
        strip(0,0,.023,w+2.105,4.674,1.479,.047,'ad6052')
        # Three softly stepped reflectors directly above each game.
        for j in (-1,0,1):
            u=j*1.102
            pendant(u,0,2.415,3.302,.464,'07605c')
            ball(u,0,3.313,.068,brass)
        rod((-1.377,0,3.319),(1.377,0,3.319),.042,brass)
        for k in sides:rod((k*.936,0,3.318),(k*.936,0,8.354),.016,brass)
    lamp((x,d,2.263),3.68,174,'ffe4b6',1.226)

def cashier():
    with child('筹房 · 兑码窗口',(4.74,-12.419,0)):
        box(0,-.41,1.952,9.29,1.914,3.896,bark,.186,.032)
        block(0,-.34,9.48,2.526,3.878)
        box(0,.469,.534,9.422,.94,.978,velvet,.207,.029)
        for h in (.099,.901,3.008,3.652):box(0,.267,h,9.624,1.493,.106,brass,.221,.018)
        box(0,.818,1.041,9.706,.867,.134,nut,.132,.026)
        box(0,1.18,1.079,9.575,.156,.038,gold,.058)
        for j in range(4):
            u=(j-1.5)*2.294
            plate(u,.563,1.964,2.174,1.876,.291,nut,.141,.023)
            plate(u,.73,1.974,1.936,1.746,.101,'2e1924',.088,.015)
            for i in range(12):
                offset=(i-5.5)*.156
                h=2.064 if abs(offset)>.333 else 2.308
                cyl(u+offset,.849,h,.015,2*(2.933-h),brass,n=8)
            rod((u-.981,.851,2.337),(u+.981,.851,2.337),.027,gold)
            arch(u,.852,1.379,.383,0,pi,.024,gold,18)
            box(u,.927,1.107,1.091,.598,.027,green,.071)
            for i in range(4):chips(u-.399+i*.104,.996,1.13,i*3+1,(claret,blue,ivory,teal)[i])
            for k in sides:
                box(u+k*1.09,.768,1.969,.13,.372,2.104,brass,.041,.005)
                plate(u+k*.469,.944,.504,.77,.643,.042,wine,.075,.007)
                disc(u+k*.469,.986,.504,.076,.053,brass,12)
        panel('cash',0,1.065,3.318,4.052,.592,wine,gold,.163)
        for i in range(27):ball((i-13)*.349,1.036,3.746,.044,amber,10,5)

def club():
    with room('Club',56):
        with child('主厅 · 金边地毯与软包',(0,0,0)):
            surface(5.5,-7,.008,32.619,13.616,'782833')
            surface(5.5,-13.796,4.167,32.692,8.316,'8a4041',0,0)
            surface(21.782,-7,4.167,13.638,8.316,'752e38',-pi/2,0)
            surface(5.5,-7,8.33,32.618,13.61,'964836',tilt=-pi/2)
            for u,w in ((-6.673,7.964),(12.176,19.026)):
                surface(u,-.191,4.16,w,8.312,'914331',pi,0)
        with child('主厅 · 壁灯与横楣',(0,0,0)):
            for x,d,w,a in [(5.47,-13.706,32.68,0),(21.685,-6.937,13.65,-pi/2),
                            (-6.653,-.241,8.068,pi),(12.156,-.245,19.044,pi),
                            (-10.763,-10.769,5.912,pi/2),(-10.763,-1.569,2.763,pi/2)]:
                skirting(x,d,w,a,nut,brass,1.256)
                with at(x,d,0,a):
                    for h,t,b,c in [(5.417,.188,.424,nut),(5.592,.071,.469,gold),(6.708,.255,.498,bark),
                                    (6.868,.065,.622,brass),(7.67,.428,.853,wine),(7.901,.072,.88,gold)]:
                        box(0,0,h,w,b,t,c)
            for j in range(8):
                u=j*4.016-8.507
                for x in (-1.828,1.828):
                    box(u+x,-13.541,3.26,.17,.291,4.571,bark,.027)
                    box(u+x,-13.387,3.26,.032,.042,4.571,gold)
                for k in range(3):
                    arch(u,-13.565+k*.026,3.55,1.553-.141*k,0,pi,.043,brass,22)
                    for s in sides:box(u+s*(1.553-k*.141),-13.568+k*.026,2.32,.079,.105,2.495,brass)
                if j not in (2,3,4):
                    panel('crest',u,-13.408,3.044,1.823,2.673,wine,brass)
                for k in range(6):
                    box(u-1.645+k*.656,-13.494,6.145,.066,.092,.922,brass)
            for x in (-8.58,-4.891,4.82,8.634,12.45,16.23,20.041):
                with at(x,-.285,0,pi):
                    plate(0,0,3.291,3.184,3.927,.128,bark,.174,.022)
                    plate(0,.082,3.3,2.981,3.717,.121,brass,.151,.013)
                    plate(0,.154,3.309,2.848,3.584,.079,wine,.124,.011)
                    for j in range(9):
                        box(.301*(j-4),.202,3.311,.03,.046,3.47,copper)
                    sconce(0,.293,3.16,1.821)
            for d in (-3.037,-7.027,-10.988):
                with at(21.641,d,0,-pi/2):
                    panel('crest',0,.097,3.239,2.64,3.709,wine,brass)
                    for k in sides:sconce(k*1.755,.101,3.3,1.417)
                sofa(20.834,d,-pi/2)
            sofa(-5.974,-.923,pi,velvet)
            for x,d in [(-9.683,-1.528),(-9.032,-12.69),(-1.28,-12.21),(11.204,-12.311),(19.72,-1.12),(19.72,-12.84)]:
                plant(x,d,0,1.453,brass)
            strip(5.47,-7,.026,30.012,10.641,.726,.056,'e09045')
            for x in (-7.532,-4.522,-1.51,1.501,4.52,7.541,10.568,13.541,16.587,19.57):
                for d in (-6.074,-5.263):
                    with at(x,d,.033,pi/4):strip(0,0,0,.449,.449,.029,.055,'e79749')
            with at(-10.628,-5.4,0,pi/2):
                panel('suite',0,.3,4.303,4.526,.853,wine,brass,.352)
                box(0,-.006,6.552,5.18,.435,3.604,nut)
                for k in sides:
                    box(k*2.414,0,2.417,.359,.468,4.793,bark,.074,.011)
                    box(k*2.411,.243,2.386,.136,.081,4.227,brass,.041,.007)
                    sconce(k*2.426,.251,2.553,1.248)
                    curtain(k*2.522,.225,.112,1.251,4.312)
            for i in range(8):
                u=-11.965-i*2.134
                for s in sides:
                    with at(u,-5.4+s*2.147,0,pi if s>0 else 0):
                        sconce(0,0,2.306-.766*i,1.052)
        cashier()
        for j,(x,d,a,wheel) in enumerate([
            (-5.773,-9.47,-.096,False),(.197,-8.806,.035,True),
            (7.233,-8.958,-.126,False),(14.673,-9.132,.072,True),
            (5.811,-2.963,pi+.112,False),(13.462,-2.939,pi-.075,False)]):
            felt(x,d,a,j,wheel)
        for x in (-7.72,.052,8.21,16.403):
            for d in (-4.17,-10.267):
                lamp((x,d,5.589),3.61,367,'ffd8a2',2.251)
        lamp((4.73,-10.411,3.726),6.671,199,'fff1bb',1.73,(4.73,-12.691,1.564))
        view('26 / 主厅',(.319,-1.288,1.628),(.824,-9.447,2.141),20)
        view('26 / 轮盘',(1.422,-7.056,1.629),(-.128,-8.93,.981),19)
