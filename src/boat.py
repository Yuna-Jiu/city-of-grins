boatCol=layer('07  ·  RUNABOUT  /  玻璃钢小艇')
# 6.4 m open bowrider, coordinates local to the waterline. Port is -X.
head=.178
az=RZ(head)
dock=V((7.8,-45,sea))-az@V((0,-1.02,0))
def atsea(q):return dock+az@V(q)
def afloat(g,name,b=0):return g.obj(name,b,dock,head)
def marinebox(name,p,sz,c,b=.016,r=0):
    g=Geo();g.box(p,sz,c,r);return afloat(g,name,b)
def marinepanel(name,p,w,d,h,c,roundness,b=.012):
    g=Geo();g.extr(rr(w,d,roundness,9),h,c,p)
    return afloat(g,name,b)
# sheer and concave bow sections with pronounced exterior chines
stations=[(-2.91,.951,.728),(-2.72,1.029,.762),(-2.05,1.124,.797),(-.74,1.161,.832),(.453,1.15,.854),(1.3,1.104,.894),(1.965,.982,.936),(2.605,.72,.984),(3.123,.386,1.052),(3.394,.164,1.103),(3.495,.062,1.128)]
st=spline(stations,6)
g=Geo()
# longitudinal stripes follow the exact hull
for side in (1,-1):
    def pp(s,w,h,dy=0,dz=0):
        y,x,z=s
        return V((x*side*w,y+dy,z*h+dz))
    cross=[(0,-.55,-.51),(.58,-.19,-.25),(.831,-.081,-.14),(.842,.021,-.108),(.91,.281,-.061),(.918,.304,-.056),(.961,.672,-.029),(.965,.702,-.024),(.998,.921,-.01),(1.,1,0),(.782,.994,0),(.68,.415,-.197),(0,.415,-.197)]
    palette=['porcelain','porcelain','navy','blue','pool','porcelain','coral','porcelain','rubber','porcelain','chalk','slab1']
    vs=[pp(p,*v) for p in st for v in cross]
    count=len(cross)
    for j,c in enumerate(palette):
        ff=[]
        for i in range(len(st)-1):
            k=i*count+j
            face=(k,k+count,k+count+1,k+1)
            ff.append(face if side==1 else face[::-1])
        g.add(vs,ff,c,True)
    g.face([pp(st[0],*v) for v in cross],'porcelain')
    for s,m,up in [(1.001,'navy',-.037),(1.006,'steel',-.012),(.815,'foam',.003)]:g.path([pp(p,s,1,0,up) for p in st],.013,m,8)
afloat(g,'Freeboard · V 型艏与侧舷')
marinepanel('Stern seat · 船尾坐垫',(0,-2.39,.625),1.842,.608,.214,'canvas',.173,.053)
marinepanel('Stern bolster · 靠背',(0,-2.738,.878),1.922,.223,.59,'porcelain',.104,.056)
marinepanel('Stern band · 蓝色嵌条',(0,-2.614,.933),1.81,.035,.109,'blue',.012,.007)
marinepanel('Console · 驾驶台基座',(0,.24,.725),1.22,.804,.84,'porcelain',.163,.063)
marinebox('Console · 操作台饰板',(0,-.197,1.032),(1.029,.149,.307),'navy',.041,RX(-.162))
marinepanel('Sun pad · 艏舱盖',(0,1.944,.739),1.752,1.259,.179,'porcelain',.49,.042)
marinepanel('Deck · 防滑板',(0,1.8,.835),1.493,.957,.012,'slab0',.311,.003)
g=Geo()
g.extr([(-.699,2.358),(.699,2.358),(.586,2.833),(.239,3.26),(-.245,3.26),(-.599,2.85)],.112,'porcelain',(0,0,.88))
g.path([(-.342,2.509,.946),(-.389,2.763,.96),(-.109,3.124,.96),(.125,3.124,.96),(.388,2.763,.96),(.355,2.508,.946)],.006,'iron',8,True)
g.box((0,2.916,.95),(.106,.04,.017),'satin')
afloat(g,'Anchor locker · 艏尖舱',.008)
# Five-point rails, fairleads, navigation lights and coil of dock line
g=Geo()
for s in (1,-1):
    ns=[x for x in st if x[0]>.835]
    rail=[V((s*x*.917,y,z+.311+.055*sin(y*.742))) for y,x,z in ns]
    g.path(rail,.018,'steel',14)
    for j in (0,8,17,24,len(ns)-2):
        p=rail[j];y,x,z=ns[j]
        g.cyl((s*x*.891,y,z-.02),p,.015,'steel',12)
        g.disk((s*x*.89,y,z+.001),.044,.022,'satin',18)
        g.ball(p,.019,'steel',10,6)
    for j in (19,):
        y,x,z=ns[j];q=V((s*x*.924,y,z+.021))
        g.ball(q,(.037,.087,.03),'steel',16,9)
        g.ball(q+V((.006*s,.026,.022)),(.031,.05,.022),'coral' if s<0 else 'pool',16,9)
    for j in (12,21):
        y,x,z=ns[j]
        q=V((s*x*.878,y,z+.015));d=V((-.36*s,1,.069)).normalized()
        if s==1 and j==12:ropeEnd=q+Z*.025;ropeDir=d
        g.cyl(q-.113*d+Z*.052,q+.119*d+Z*.052,.014,'satin',14)
        for dd in (-.037,.037):g.cyl(q+d*dd-Z*.012,q+d*dd+Z*.05,.015,'steel',12)
    g.path([(s*.467,-1.61,.449),(s*.467,-1.31,.768),(s*.47,-.936,.839)],.033,'steel')
g.disk((0,3.285,1.112),.057,.106,'steel')
g.ball((0,3.285,1.163),(.055,.065,.045),'floodglass',18,9)
for j in range(6):g.hoop((.252,2.325,.862+j*.021),.13+.008*sin(j*2.),.012,'canvas',Z,33,6)
g.path(spline([(.38,2.325,.939),(.373,2.406,.94),(.421,2.469,.955),(.531,2.531,.964),ropeEnd-X*.042+ropeDir*.083,ropeEnd+ropeDir*.072,ropeEnd+X*.034+ropeDir*.035,ropeEnd+X*.034-ropeDir*.035,ropeEnd-ropeDir*.076,ropeEnd-X*.033-ropeDir*.069,ropeEnd-X*.068-ropeDir*.078],6),.012,'canvas',8)
afloat(g,'Stanchions and cleats · 舷灯、缆绳与艏栏')
g=Geo()
for x in (-.284,0,.284):
    q=V((x,-.294,1.049))
    g.disk(q,.079,.024,'satin',28,Y)
    g.disk(q-Y*.013,.069,.012,'ink',28,Y)
    for j in range(9):
        a=mix(-.64,3.844,j/8)
        g.box(q+V((.054*cos(a),-.023,.054*sin(a))),(.012,.003,.003),'sign',RY(-a))
    g.cyl(q-Y*.028,q+V((.047,-.029,.017)),.0029,'orange',8)
g.cyl((0,-.244,.938),(0,-.449,1.017),.033,'satin',18)
g.hoop((0,-.472,1.037),.183,.021,'rubber',(.0,1,-.381),42)
for j in range(3):
    a=tau*j/3-.1
    g.cyl((0,-.472,1.037),(.184*cos(a),-.472+.066*sin(a),1.037+.163*sin(a)),.012,'steel')
g.disk((0,-.479,1.052),.054,.07,'navy',24,Y)
g.cyl((.416,-.241,.978),(.456,-.32,1.169),.018,'satin',14)
g.ball((.463,-.329,1.18),(.036,.044,.071),'rubber')
afloat(g,'Instrumentation · 仪表与方向盘')
marinepanel('Helm · 驾驶座',(0,-1.333,.731),1.084,.644,.227,'canvas',.209,.049)
marinepanel('Helm · 驾驶靠垫',(0,-1.604,.979),1.165,.204,.558,'canvas',.095,.041)
for dx in (-.287,.287):marinebox('Seat post',(dx,-1.34,.51),(.081,.064,.46),'satin',.015)
marinepanel('Outboard · 舷外机',(0,-3.222,.526),.605,.761,1.039,'navy',.201,.043)
marinepanel('Motor lid · 整流罩',(0,-3.295,.899),.653,.82,.517,'rubber',.23,.043)
marinepanel('Outboard · 装饰线',(0,-3.296,.79),.657,.823,.066,'coral',.237,.007)
marinebox('Outboard · 浸水段',(0,-3.296,-.211),(.173,.36,.813),'iron',.045)
label('Outboard number','90',atsea((0,-3.708,.972)),.172,'cream','arialbd',.292,.009,.002,yaw=head)
