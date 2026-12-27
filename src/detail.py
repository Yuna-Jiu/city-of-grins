# Wear at the interfaces. Keep the tourist colors bright in the sun.
def scars(mkey,freq,amplitude,stre,ink,light,amount=.43):
    m=mats[mkey];t=m.node_tree;bs=getP(m)
    col=bs.inputs['Base Color'];prior=col.links[0].from_socket if col.is_linked else tuple(col.default_value)
    nrm=bs.inputs['Normal']
    orig=nrm.links[0].from_socket if nrm.is_linked else None
    q=node(t,'ShaderNodeNewGeometry',-1530,-715).outputs['Position']
    p=vmult(t,q,stre,-1323,-741)
    n=noise(t,p,freq,4,.64,-1139,-761)
    f=mr(t,n,.363,.614,0,1,-892,-754)
    v=blend(t,rgb(ink),rgb(light),f,-675,-594)
    bump(t,bs,n,amplitude,.52,-47,-208,orig)
    wire(t,blend(t,prior,v,amount,-207,717),col)
scars('bark',16.9,.023,(1.898,1.746,.29),'452D29','B67D4E',.541)
scars('zinc',53,.0012,(.97,.84,.71),'6F6A62','E4E3E3',.36)
scars('paint',28,.00145,(1,1,1),'22545B','3D9389',.224)
scars('caisson',6.2,.0073,(3.5,3.4,.37),'6C7168','C7C2A8',.292)
scars('tar',4.51,.0015,(1,1,1),'343333','7A7371',.147)
scars('soil',8.925,.011,(1,1,1),'282728','997043',.56)
scars('chalk',18,.00144,(1.375,1,.35),'CABCA4','FFF6E5',.096)
scars('canvas',95,.0004,(1,1,1),'CEC7AB','FCF0CC',.086)
scars('enamel',65,.0008,(1,1,1),'CD7427','FFE947',.11)
# An improvised service shim and a few brass clips on the loose shell.
layer('P-07  拆下的树皮与替换枝',trees)
g=Geo()
for x,y in [(12.737,3.475),(12.747,3.386)]:
    g.disk((x,y,.562),.026,.006,'satin',18)
    g.disk((x,y,.5651),.012,.006,'concrete',18)
for x,y,a in [(12.808,3.342,.317),(12.917,3.429,-.37)]:
    p=V((x,y,.575))
    d=polar(a,.088)
    g.cyl(p,p+d,.008,'zinc',12)
    g.cyl(p,p+d*.202,.017,'iron',6,sm=False)
    for j in range(7):g.hoop(p+d*(.61+j*.057),.0076,.0013,'iron',d,10,4)
g.obj('Service bolts · 卸下的螺丝和垫圈',pivot=(12.727,3.522,.56))
# safety rails to fill the two gaps above the landing
layer('4B  海墙与系泊',street)
g=Geo()
for xl,xr in [(-7.59,-5.912),(-1.666,0)]:
    for x in (xl,xr):
        g.cyl((x,-10.592,.319),(x,-10.592,1.112),.045,'pacific',16)
        g.ball((x,-10.592,1.112),.055,'foam',12,6)
        g.box((x,-10.592,.319),(.147,.142,.087),'petrol')
    for h in (.534,.794,1.109):g.cyl((xl,-10.592,h),(xr,-10.592,h),.034 if h>1 else .018,'foam' if h>1 else 'pacific',10)
g.obj('Handrails · 扶手转接',pivot=(-3.6,-10.6,.52))
# city identity repeats from rail badges to the small round label on the paper cup
layer('8B  Cold drinks · 露天座席',props)
def plate_logo(o,a,r):
    g=Geo()
    for j in range(9):
        aa=tau*j/9;u=.67*r
        g.ball((cos(aa)*u,0,sin(aa)*u),(.323*r,.048*r,.219*r),'canvas',11,5,RY(-aa))
    g.disk(O,r*.39,.003,'sun',20,Y)
    g.obj('Paper fleur · 纸杯上的小花',loc=o,r=RZ(a)@RX(-.105))
for x,y in [(-1.14,2.305),(-4.488,2.28),(3.917,2.19),(-12.637,2.309)]:
    for a in (.24,2.751,-1.231):
        plate_logo(V((x+.16,y-.22,1.053))+RZ(a)@V((0,-.049,0)),a,.031)
# Narrow signs of everyday utility, adding scale without a visible person
layer('2C  屋顶设备',hotel)
g=Geo()
for x in (-14.812,-7.584):
    pts=[(x,3.924,.21),(x,3.971,.457),(x,3.971,9.88),(x,3.966,10.398)]
    if x>-9:pts[0]=(x,4.108,.255)
    g.path(pts,.048,'cream',12)
    for z in np.arange(.871,10.5,1.97):
        g.disk((x,3.967,z),.057,.037,'satin',14)
        g.box((x,4.033,z),(.036,.121,.036),'zinc')
g.obj('Drainpipes · 排水管',pivot=(-14.812,4.,.2))
# A clipped beach towel and soft vinyl sandals in the room bay.
layer('8A  Balcony · 浴巾、躺椅与花箱',props)
g=Geo()
for i in (-1,1):
    x=-.926+.259*i
    for side in (-1,1):g.box((x,4.079+.08*side,7.517),(.027,.024,.129),'teak',RX(side*.128))
    g.cyl((x,3.997,7.576),(x,4.155,7.576),.009,'timber',8)
    g.cyl((x-.019,3.986,7.519),(x+.019,3.986,7.519),.009,'zinc',8)
g.obj('Clothespins · 木衣夹',.002,pivot=(-.926,4.07,7.52))
g=Geo()
for j in (0,1):
    p=V((0,.17*j,0));M=RZ(-.194+.541*j)
    g.extr(rr(.25,.098,.046,9),.022,'coral',p,M)
    g.path([p+M@V((0,-.046,.009)),p+M@V((.072,0,.053)),p+M@V((0,.045,.009))],.009,'sun',7)
g.obj('Sandals · 一双人字拖',.003,(-1.713,4.674,6.737),.404)
# Short recesses on side walls
for y in (11.12,14.817):
    g=Geo()
    for j in range(8):g.box((5.757,y,2.119+j*.069),(.051,1.132,.047),'cream',RY(-.207))
    g.obj('Soda · 阳极氧化窗帘',.006,pivot=(5.742,y,2.16))
