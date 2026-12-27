R.seed(7841)
festive=layer('09  ·  THE FIFTH BEAT  /  庆典余韵')
layer('9A  细索、灯串和三角旗',festive)
def tie(x,y,h):
    g=Geo()
    g.cyl((x,y,.18),(x,y,h+.092),.072,'paint',14,.043)
    g.cyl((x,y,.16),(x,y,.324),.147,'petrol',12,.09)
    g.ball((x,y,h+.11),.084,'sun')
    for k in range(3):g.disk((x,y,h-.073+k*.054),.056,.026,'cream',12)
    g.obj('Flagstaff · 杆座',pivot=(x,y,.16))
def bunting(a,b,d=.93,pitch=.586,size=.301,seed=0,bulbs=True):
    a,b=V(a),V(b);direction=b-a
    side=V((direction.y,-direction.x,0)).normalized()
    def pos(t):return a+direction*t-Z*(4*d*t*(1-t))
    g=Geo()
    g.path([pos(k/52) for k in range(53)],.009,'ink',6)
    n=round(direction.length/pitch)
    colors=['guava','sun','pool','orange','coral','foam','sun','canvas','coral','blue','orange','cream']
    for j in range(n):
        t=(j+.5)/n;q=pos(t)
        w=size*R.uniform(.42,.536)/direction.length;off=side*R.uniform(-.08,.176)
        p1,p2=pos(t-w),pos(t+w)
        tip=q+off-Z*size*R.uniform(1.18,1.47)
        mid=(p1+p2+tip)/3+side*R.uniform(-.036,.062)
        g.add([p1,p2,tip,mid],[(0,1,3),(1,2,3),(2,0,3)],colors[(j+seed)%len(colors)],True)
        if bulbs and j%2==0:
            pt=pos(j/n);g.cyl(pt,pt-Z*.058,.021,'petrol',8)
            g.ball(pt-Z*.082,(.031,.031,.043),'sign',10,6)
    g.obj('Streamers · 沿海庆典旗',pivot=a)
for i,(x,dx,h) in enumerate([(-68,1.,6.571),(-50,2.87,6.61),(-34.49,-1.49,6.62),(-22.53,-.437,6.3),(-16.37,.513,6.96),(22.31,2.14,6.573),(31.03,-1.003,6.26),(51.627,-.38,6.39)]):
    x1=x+dx;y1=-6.725;y2=.999
    tie(x,y1,h);tie(x1,y2,h)
    bunting((x,y1,h),(x1,y2,h),.714,.548,.303,i)
    if i==3:
        bunting((x,-6.725,h-.17),(-15.821,1.98,7.4),.877,.495,.278,1,False)
        bunting((x1,y2,h-.21),(-15.821,1.98,7.4),.97,.49,.238,4,False)
for j,(x,x2) in enumerate([(-50,-34.49),(-34.49,-22.53),(-22.53,-16.37),(22.31,31.03),(31.03,51.627)]):
    bunting((x,-6.725,6.19),(x2,-6.725,6.14),1.25,.582,.257,j+4)
bunting((8.55,1.112,5.211),(24.45,1.,6.28),.697,.497,.242,2)
# swags attached to the railing
for x in (-7.55,-3.85,-.26):
    bunting((x,3.961,4.419),(x+3.432,3.961,4.422),.29,.211,.113,2,False)
# confetti tucked in gutter and narrow caught coils
layer('9B  排水沟里的纸屑',festive)
g=Geo()
for i in range(1808):
    x=R.uniform(-21,24)
    if R.random()<.77:
        u=R.choice((1,-1));s=R.expovariate(3.6)
        y=.504-s if u>0 else -6.128+s
    else:y=R.uniform(-5.52,.256)
    z=.019 if abs(y+2.77)<3.0 else .021
    a=R.random()*tau
    w=R.uniform(.009,.027);l=R.uniform(.016,.054)
    u=polar(a,w*.5);v=polar(a+1.571,l*.5);p=V((x,y,z))
    g.add([p-u-v,p+u-v,p+u+v+Z*.003,p-u+v+Z*.005],[(0,1,2,3)],R.choice(fest))
for i in range(42):
    x=R.uniform(-19,22);y=R.choice((.352,-5.963))
    pts=[(x+.148*t/17+.044*sin(t*.439),y+.047*sin(t*.863),.029+.011*sin(t*.787)) for t in range(18)]
    g.path(pts,.0041,R.choice(fest),5)
g.obj('Parade · 游行留下的几张碎纸')
# pay phone-style public waste bins, behind the seating strip
layer('8C  长凳与海岸骑行',props)
def bin_h(p):
    g=Geo()
    g.cyl((0,0,.081),(0,0,.742),.222,'petrol',30,.262)
    for i in range(20):
        a=i*tau/20
        g.box(polar(a,.245)+Z*.424,(.043,.044,.644),'pacific',a)
    g.disk((0,0,.089),.268,.042,'petrol')
    g.disk((0,0,.765),.286,.054,'sun')
    g.disk((0,0,.793),.201,.022,'rubber')
    g.obj('Litter bin · 公共垃圾桶',.004,p)
def bench(p,a=0):
    g=Geo()
    for d in (-.784,.784):
        g.path([(d,-.211,.021),(d,-.191,.405),(d,.202,.405),(d,.232,.021)],.044,'paint')
        g.path([(d,-.179,.42),(d,-.191,.617),(d,.207,.618),(d,.281,.452)],.018,'paint')
        g.path([(d,.155,.426),(d,.294,.926)],.027,'paint')
        for y in (-.199,.228):
            g.box((d,y,.025),(.125,.109,.048),'iron')
    for j in range(6):
        g.box((0,-.221+.089*j,.447),(2.101,.078,.044),'teak')
    for j in range(3):
        g.box((0,.214+.033*j,.566+.132*j),(2.101,.046,.119),'teak',RX(-.24))
        for d in (-.784,.784):
            g.cyl((d,.166+.033*j,.566+.132*j),(d,.193+.033*j,.566+.132*j),.013,'satin',8)
    g.obj('Boardwalk bench · 长凳',.007,p,a)
for x in (6.95,-9.87,-29.901,29.664,49.982):
    bench((x,-7.396,.168));bin_h((x-1.661,-7.371,.161))
bin_h((8.467,2.884,.159))
def bicycle(p,r):
    g=Geo();A=RZ(r)@RX(-.077)
    def v(x,z,y=0):return V((x,y,z))
    def bar(a,b,d=.023,mat='sun'):
        g.cyl(v(*a),v(*b),d,mat,11)
    def curve(seq,d=.023,mat='sun'):g.path(spline([v(*x) for x in seq],6),d,mat,9)
    for x in [-.596,.588]:
        q=v(x,.337)
        g.hoop(q,.313,.029,'rubber',Y,52,10)
        for s in (-1,1):
            g.hoop(q+Y*s*.024,.31,.009,'cream',Y,52,6)
        g.hoop(q,.279,.015,'steel',Y,52,6)
        g.cyl(q-Y*.062,q+Y*.062,.041,'satin',12)
        for i in range(26):
            a=i*tau/26
            g.cyl(q+Y*.03*(-1)**i,q+v(.279*cos(a),.279*sin(a)),.0018,'satin',4)
        b0=rad(34. if x<0 else 60.)
        g.path([q+v(.36*cos(b0+i*.062),.36*sin(b0+i*.062)) for i in range(40)],.021,'sun',9)
    for y in (-.058,.058):
        bar((-.596,.337,y),(-.167,.772,.029*y),.014)
        bar((-.596,.337,y),(-.013,.312,.017*y),.015)
        curve([(.588,.337,y),(.512,.419,y),(.451,.653,0)],.017)
    bar((-.024,.305),(-.172,.861),.019)
    bar((.458,.62),(.388,.904),.033)
    curve([(-.024,.31),(.158,.349),(.429,.728)],.033)
    curve([(-.064,.47),(.157,.503),(.407,.832)],.021)
    bar((-.151,.773),(-.19,.953),.014,'steel')
    bar((.409,.86),(.367,1.054),.017,'steel')
    g.ball(v(-.191,.926),(.143,.09,.043),'timber',18,8)
    for d in (-1,1):
        curve([(.366,1.05),(.314,1.097,.15*d),(.212,1.061,.297*d),(.101,1.03,.307*d)],.014,'steel')
        bar((.212,1.063,.293*d),(.091,1.027,.305*d),.021,'timber')
        bar((-.596,.357,.061*d),(-.721,.742,.071*d),.009,'satin')
    g.box(v(-.647,.752),(.411,.134,.027),'teak')
    g.hoop(v(-.023,.324,-.067),.092,.014,'satin',Y)
    bar((-.023,.324,-.072),(.079,.216,-.079),.013,'iron')
    g.box(v(.088,.216,-.104),(.084,.099,.022),'gasket')
    g.path([v(-.595,.389,-.067),v(-.022,.42,-.067),v(.031,.236,-.067),v(-.595,.288,-.067)],.006,'iron',6,True)
    # wicker basket
    for j in range(13):
        z=.768+j*.017
        g.path([(x+.581,y,z) for x,y in rr(.222+j*.0058,.294+j*.0065,.047,4)],.009,'sunbleach',6,True)
    for j in range(12):
        a=tau*j/12
        x=.58+.101*cos(a);y=.133*sin(a)
        g.cyl((x,y,.768),(x+.042*cos(a),y+.044*sin(a),.983),.007,'timber',7)
    bar((.471,.797),(.581,.786),.022,'satin')
    g.disk(v(.542,1.033),.046,.082,'steel',17,X)
    g.disk(v(.586,1.033),.041,.017,'floodglass',17,X)
    g.path([v(-.042,.31,.043),v(-.229,.013,.172)],.009,'iron',8)
    g.obj('Cruiser · 黄漆沙滩车',loc=p,r=A)
bicycle((7.29,-6.839,.166),.327)
# paperback and a folded cover on the slats
box('Guide book · 旧手册',(6.827,-7.407,.654),(.204,.301,.026),'canvas',.004,.173)
box('封面 · 珊瑚红',(6.827,-7.407,.669),(.21,.305,.006),'coral',.003,.173)
label('手册名','BAY', (6.823,-7.35,.674),.062,'cream','impact',.147,.001,.0002,plane=RZ(.173))
