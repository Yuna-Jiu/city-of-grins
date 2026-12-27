R.seed(6706)
street=layer('04  ·  OCEAN DRIVE  /  滨海路')
layer('4A  标线与雨水口',street)
box('Coastal fill · 填方地台',(0,11.9,-1.14),(208,44.9,2.235),'concrete')
box('Bay Drive · 车行道',(0,-2.82,-.042),(206,6.86,.084),'tar')
box('North bedding · 垫层',(0,7.58,.066),(205,14.11,.16),'grout')
box('South bedding · 垫层',(0,-8.42,.061),(205,4.44,.15),'grout')
for md in range(3):
    g=Geo()
    for i in range(-54,54):
        if min(2,int(abs(i)/14))!=md:continue
        for places,dy in [(3,1),(3,-1)]:
            for j in range(places):
                x=(i+.5)*1.902
                if dy>0:y=.718+(j+.5)*1.122;depth=1.122
                else:y=-6.334-(j+.5)*1.319;depth=1.319
                g.box((x,y,.11),(1.892,depth-.009,.1),R.choice(['slab%d'%a for a in range(5)]))
        for y in (.623,-6.229):
            col='slab2'
            if y>0 and -14<i<-9:col='sun'
            if y>0 and 5<i<10:col='sunset'
            g.box((x,y,.077),(1.896,.192,.166),col)
    g.obj('Expansion joints · 车止石与人行道 %d'%md,.009 if md==0 else .003)
box('Back pavement',(0,8.651,.086),(209,9.18,.125),'slab2')
box('Back avenue',(0,17.86,-.036),(209,11.318,.192),'tar2')
g=Geo()
for y in (-6.019,.412):g.box((0,y,.004),(201,.22,.007),'caisson')
for y in (-5.762,.1):g.box((0,y,.005),(201,.08,.009),'line')
for y in (-2.926,-2.734):
    for a,b0 in [(-99,-10.2),(-5.883,8.93),(13.6,103)]:g.box(((a+b0)/2,y,.005),(b0-a,.096,.01),'goldline')
for x in np.arange(-99,100,3.92):
    if (-11<x<-5) or (8.24<x<13.92):continue
    g.box((x,-2.83,.016),(.11,.077,.021),'orange')
    g.box((x-.04,-2.83,.027),(.026,.066,.009),'sign')
for x in (11.27,-8.12):
    for j in range(8):
        g.box((x,-5.46+j*.753,.006),(3.25,.336,.009),'line')
    for sx in (-1,1):g.box((x+sx*2.43,-2.84+sx*1.49,.005),(.236,2.84,.009),'line')
g.obj('Zebra crossings · 马路线',.002)
for x in (-19,-2.2,7.12,19.24,25.34):
    g=Geo()
    for y in (.397,-6.011):
        g.box((x,y,.01),(.803,.226,.013),'iron')
        for i in range(14):g.box((x-.351+i*.054,y,.018),(.033,.184,.008),'rubber')
    g.obj('Storm grid · 路边地漏',.003,pivot=(x,0,0))
# expansion covers and repairs
for x,y in [(-2.73,-4.31),(7.96,-1.75),(21.4,-4.59),(-18.6,-1.02)]:
    g=Geo()
    g.disk((0,0,.014),.341,.016,'iron',52)
    for r in (.121,.199,.29,.323):g.hoop((0,0,.023),r,.004,'zinc',Z,44,6)
    for j in range(28):
        a=tau*j/28
        g.box(polar(a,.235)+Z*.026,(.062,.013,.008),'rubber',a)
    for j in range(5):g.box(((j-2)*.046,0,.025),(.015,.101,.007),'zinc')
    g.obj('Inspection · 井盖',loc=(x,y,0))
g=Geo()
for k in range(29):
    x,y=R.uniform(-22,28),R.uniform(-5.61,.1);p=[(x,y,.005)]
    for i in range(R.randint(6,25)):
        x+=R.uniform(.016,.152);y+=R.uniform(-.12,.128);p.append((x,y,.005))
    g.path(p,R.uniform(.003,.008),'rubber',4)
g.obj('Joint sealer · 沥青修补线')
layer('4B  海墙与系泊',street)
# Concrete seawall, individual panels, tide line, cooling stains and rail
g=Geo()
for k in range(-41,41):
    x=(k+.5)*2.53
    g.box((x,-10.588,-.964),(2.52,.623,2.209),'caisson')
    g.box((x,-10.629,.195),(2.526,.702,.163),'slab1')
    g.box((x,-10.608,-1.641),(2.518,.65,.581),'wetrock')
    g.box((x,-10.874,-.454),(.209,.135,.207),'concrete')
    g.cyl((x,-10.954,-.458),(x,-10.963,-.458),.066,'rubber',15)
g.obj('Salt rim · 海堤压顶',.014)
g=Geo()
for k in range(-41,42):
    x=k*2.53
    if k in (-2,-1):continue
    g.box((x,-10.592,.319),(.157,.178,.086),'petrol')
    g.cyl((x,-10.592,.32),(x,-10.592,1.125),.049,'pacific',12)
    g.ball((x,-10.592,1.122),.064,'foam',12,7)
    if k in (-3,41):continue
    for h in (.534,.794,1.109):g.cyl((x,-10.592,h),(x+2.53,-10.592,h),.034 if h>1 else .018,'foam' if h>1 else 'pacific',10)
g.obj('Rail · 栈道青釉栏杆')
def cleat(p,r=0):
    g=Geo()
    g.box((0,0,.031),(.322,.23,.057),'iron')
    for xx in (-.114,.114):
        for yy in (-.069,.069):g.disk((xx,yy,.069),.019,.026,'satin',6)
    g.cyl((0,0,.056),(0,0,.266),.085,'iron',24,.114)
    g.cyl((-.18,0,.234),(.18,0,.234),.069,'iron',16)
    g.ball((0,0,.289),(.16,.121,.043),'sun',20,8)
    return g.obj('Bollard · 系缆柱',.006,p,r)
def life(p,angle=0):
    g=Geo()
    p=V(p)
    g.hoop(O,.308,.084,'orange',Y,60,12)
    for i in range(4):
        a=pi*(.25+.5*i)
        angles=[a+.29*(j/7-.5) for j in range(8)]
        g.path([V((cos(k),0,sin(k)))*.308 for k in angles],.087,'canvas',12)
        angles=[a+.5*pi*j/12 for j in range(13)]
        g.path([V((cos(k),0,sin(k)))*(.392+.049*sin(pi*j/12))-Y*.025 for j,k in enumerate(angles)],.011,'canvas',6)
    g.obj('Life ring · 救生圈',loc=p,r=angle)
for k in (-11,-4,1,6,11):life((k*2.53,-10.467,.798))
# rubber fenders and steel side ladders
for k in range(-13,15):
    if -4<k<1:continue
    g=Geo();x=k*2.53
    if k%5:
        g.hoop((0,0,-.889),.304,.114,'rubber',Y,30,10)
        g.hoop((0,-.094,-.889),.288,.013,'iron',Y,30,6)
        for a in (-.14,.14):g.cyl((0,-.04,-.614),(a,.076,-.105),.017,'iron',10)
    else:
        for dx in (-.224,.224):
            g.path([(dx,.291,.255),(dx,.291,.398),(dx,.267,.497),(dx,.18,.537),(dx,0,.537),(dx,-.132,.512),(dx,-.16,.423),(dx,-.16,-1.87)],.021,'steel')
        for j in range(9):g.cyl((-.224,-.16,.202-.252*j),(.224,-.16,.202-.252*j),.014,'steel',9)
    g.obj('Fender · 轮胎靠垫与下水梯',loc=(x,-11.022,0))
# small quay, boarding steps
g=Geo()
for j in range(11):g.box((-3.796,-11.29-.286*j,.126-.106*j),(4.21,.319,.257),'slab1')
for x in (-5.944,-1.648):
    g.path([(x,-10.72,.239),(x,-10.72,1.092),(x,-11.16,1.092),(x,-14.16,-.026),(x,-14.5,-.026),(x,-14.5,-.95)],.032,'steel')
    for k in range(3):
        a=1.22*k+.31
        g.cyl((x,-11.16-a,.245-a*.369),(x,-11.16-a,1.092-a*.369),.022,'satin')
g.obj('Landing · 登船石阶',.011,pivot=(-3.796,-11.296,.126))
g=Geo()
for i in range(62):g.box((-6.28+.164*i,-14.896,-.89),(.157,1.986,.104),R.choice(['plank','teak','sunbleach','timber']))
for j in (-15.715,-14.051):
    g.box((-1.27,j,-1.094),(10.43,.187,.281),'timber')
    for i in range(6):
        x=-6.247+i*1.983
        g.cyl((x,j,-2.11),(x,j,-.729),.109,'plank')
        g.disk((x,j,-.729),.124,.079,'cream')
g.obj('Pier · 浮桥木板',.005)
for x in (-5.112,-1.752,2.924):cleat((x,-15.561,-.839))
# sidewalk along the artificial grove
layer('4C  林间人行道与挡墙',street)
box('Planter · 林道土台',(37.68,11.804,.27),(56.36,18.228,.32),'soil',.052)
box('Retainer · 土台外缘',(37.718,2.746,.338),(56.48,.264,.501),'concrete',.015)
box('Retainer · 转角',(9.497,11.78,.338),(.266,18.3,.495),'concrete',.014)
g=Geo()
for i in range(41):
    x=9.28+(i+.5)*1.388
    g.box((x,2.728,.586),(1.38,.372,.101),'slab1')
    g.box((x,2.595,.379),(1.379,.044,.241),'pool' if i%3==1 else 'pacific')
for j in range(9):g.box((9.511,3.607+j*1.26,.587),(.368,1.253,.101),'slab2')
g.obj('Seat edge · 绿化带座沿',.012)
# Promenade lamps, white enamel shades, small period banners
layer('4D  路灯与迎风挂旗',street)
def lamp(x,y,turn,tone):
    g=Geo()
    g.disk((0,0,.22),.203,.113,'petrol')
    g.cyl((0,0,.266),(0,0,.583),.139,'pacific',20,.113)
    for i in range(4):g.disk(polar(.47+pi*.5*i,.173)+Z*.289,.022,.05,'satin',6)
    g.cyl((0,0,.58),(0,0,5.58),.092,'pacific',20,.063)
    for z in (.579,.717,2.639,4.614,5.281):g.disk((0,0,z),.104 if z<2 else .089,.061,'sun')
    neck=bz((0,0,5.577),(0,0,6.68),(0,-1.503,6.57),(0,-1.503,5.858),23)
    g.path(neck,.063,'pacific',12)
    g.cyl((0,-1.503,5.858),(0,-1.503,5.537),.084,'petrol',32,.42)
    g.disk((0,-1.503,5.537),.432,.044,'sun')
    g.ball((0,-1.503,5.517),(.367,.366,.12),'floodglass',24,10)
    for z in (2.723,4.549):g.cyl((-.934,0,z),(.128,0,z),.024,'cream',10)
    g.box((-.511,0,3.644),(.762,.032,1.838),tone)
    for j,c in enumerate(['orange','sun','canvas']):
        g.box((-.51,0,3.118+j*.119),(.765,.036,.122),c)
    g.obj('Promenade light · 弯臂灯',loc=(x,y,0),r=turn)
    for s in (-1,1):daisy('路旗 · 木槿',V((x,y,0))+RZ(turn)@V((-.514,s*.03,3.962)),.322,turn+(pi if s>0 else 0),.104,'canvas','sun',9)
for i,x in enumerate([-72,-58,-41,-25.4,8.55,28.47,43,59.5,75.6]):lamp(x,1.112,0,['coral','pacific','guava'][i%3])
for i,x in enumerate([-65,-46,-33.4,-18.18,25.45,42.5,60.8]):lamp(x,-6.92,pi,['pacific','coral'][i%2])
