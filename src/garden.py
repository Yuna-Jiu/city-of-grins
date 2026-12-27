# Botanical meshes. Leaf fans, crowns, and grass all use true geometry rather than billboards.
R.seed(855)
layer('6A  近处阔叶仿真树',trees)
def blade(g,p,vec,wd,wr,bend,col,sections=5,side=None,roll=.11,twist=.13):
    v=V(vec);a=V(p);w=V(side).normalized() if side!=None else V((-v.y,v.x,.001)).normalized()
    n=v.normalized().cross(w).normalized()
    vs=[];fs=[]
    for k in range(sections+1):
        t=k/sections
        m=a+v*t+Z*(sin(t*pi)*bend)
        span=sin(.001+3.139*(t**1.12))**.72*wd
        q=w+n*(roll+twist*(t-.5))
        vs.extend([m-q*span,m+n*(span*wr),m+q*span])
        if k:
            j=k*3
            fs.extend([(j-3,j,j+1,j-2),(j-2,j+1,j+2,j-1)])
    g.add(vs,fs,col,True)
def leafball(j,compact=False):
    g=Geo();rr=R.uniform(.31,.53)
    pal=R.choice([[0,3,4,5,7],[8,9,10,5,15],[1,2,4,6,3],[4,5,8,15,9]])
    for k in range(11 if compact else 13):
        a=k*2.4
        h=R.uniform(-.42,1.29)
        d=polar(a,cos(h))+Z*sin(h)
        v=d*R.uniform(.23,.45)
        g.path([O,v*.56+Z*.042,v],[.012,.009,.0034],'twig',5)
        for m in range(8):
            t=.29+.083*m
            ang=a+(-1 if m%2 else 1)*R.uniform(.52,1.52)
            q=v*t+Z*(sin(pi*t)*.048)
            le=polar(ang,R.uniform(.136,.254))+Z*R.uniform(-.136,.167)
            gn=R.choice(pal)
            blade(g,q,le,R.uniform(.051,.093),.14,R.uniform(.025,.071),'leaf%d'%gn,4,roll=R.uniform(-1,1))
        blade(g,v-.021*d,d*.187+Z*.056,.071,.16,.056,'leaf%d'%R.choice(pal),4)
    return g.obj('Cluster%02d'%j)
leaflib=[leafball(j) for j in range(10)]
sprigs=[]
def leafy(h,sz=1,pts=sprigs):
    pts.append((h,(sz,sz,sz*R.uniform(.68,1.29)),(R.uniform(-.68,.65),R.uniform(-.5,.37),R.uniform(0,tau)),R.randrange(len(leaflib))))
def limbs(g,base,ang,l,h,a=0):
    e=R.uniform(-.15,.32)
    pt0=base+polar(ang,.419)+Z*2.52
    pt1=base+polar(ang+.09,.79)+Z*2.734
    pt2=base+polar(ang+e,l*.74)+Z*(2.48+h*.64)
    end=base+polar(ang+e*.85,l)+Z*(2.5+h)
    ss=spline([pt0,pt1,pt2,end],5)
    g.path(ss,[.109*(1-.898*k/(len(ss)-1)) for k in range(len(ss))],'bark',12)
    leafy(end,.94)
    for k in range(7):
        p=ss[5+k]
        a1=ang+(-1 if k%2 else 1)*R.uniform(.38,1.54)
        v=polar(a1,R.uniform(.69,1.34))+Z*R.uniform(.68,1.64)
        q=p+v
        t=p+.52*v+polar(a1+.58,.162)
        g.path([p,t,q],[.057,.043,.016],'bark',8)
        for j in range(4):
            a2=a1+R.uniform(-1.78,1.77)
            w=q+polar(a2,R.uniform(.3,.74))+Z*R.uniform(-.084,.72)
            b=mix(t,q,R.uniform(.32,.99))
            g.path([b,(b+w)*.5+Z*.074,w],[.024,.016,.0049],'twig',7)
            leafy(w,R.uniform(.85,1.46))
            if j%2:leafy((w+b)*.5,R.uniform(.67,1.17))
def shade_tree(at,angle,n):
    p=V(at);g=Geo()
    g.path([p+Z*2.56,p+Z*3.172,p+V((.126,-.03,4.037)),p+V((.174,.1,5.24))],[.284,.204,.151,.038],'bark',21)
    for j in range(5):
        limbs(g,p,angle+j*tau/5-.064,R.uniform(1.461,2.097),R.uniform(1.29,2.44))
    for j in range(4):
        e=polar(j*2.39,1.367)+Z*R.uniform(5.55,6.56)
        g.path([p+Z*3.32,p+polar(j*2.39,.38)+Z*4.47,p+e],[.129,.098,.035],'bark',12)
        for a in range(9):
            d=polar(R.uniform(0,tau),R.uniform(.42,1.118))+Z*R.uniform(-.722,.567)
            g.path([p+e*.71+Z*1.04,p+e+d*.5,p+e+d],[.042,.024,.01],'twig',8)
            leafy(p+e+d,R.uniform(1.1,1.64))
            if not a%2:leafy(p+e+d*.62,1.24)
    g.obj('P-%02d · 主枝与接头'%n,pivot=p)
shade_tree(heroXY,yaw,7)
for i,at in enumerate(((18.866,4.417,0),(25.053,3.797,0),(13.201,10.21,0),(20.501,9.87,0),(28.238,12.21,0),(25.43,16.73,0),(33.68,5.28,0))):
    shade_tree(at,.157*i-.054,8+i)
for j in range(8):
    at=bRoot+Br@V((R.uniform(-.23,.31),R.uniform(.982,1.67),.125))
    leafy(at,R.uniform(.425,.712))
# island of foliage to conceal the transition to background stand-ins
for i in range(830):
    x=R.uniform(-68,66);y=R.uniform(7.,20.72)
    if -16.53<x<10.61:continue
    if 8.<x<19 and y<9:continue
    if x<-18 and y<14.5:continue
    leafy(V((x,y,R.uniform(.33,1.57))),R.uniform(1.21,2.66))
inst_points('Broadleaf · 阔叶树冠',leaflib,sprigs)
# A short salvia bed and low natural grasses around the bolts. No leaf overlaps the keyway.
layer('6B  土壤、海风草与落叶',trees)
def beachplant(j):
    g=Geo();palette=R.choice(([8,5,6,15],[0,1,2,4,6],[5,8,9,9,10],[5,10,15,8]))
    for k in range(17):
        a=tau*.382*k
        l=R.uniform(.28,.57);h=R.uniform(.26,.82)
        b=polar(a,l*.22)+Z*(h*.38);d=polar(a,l)+Z*R.uniform(.12,.43)
        g.cyl(O,b,.009,'petiole',5)
        blade(g,b,d,R.uniform(.067,.176),-.173,.121,'leaf%d'%R.choice(palette),6,twist=R.uniform(-.89,.56))
    if j%2==0:
        for k in range(4):
            p=polar(k*2.4,.146);q=p+Z*R.uniform(.63,.94)
            g.cyl(O,q,.009,'leaf5',6)
            for f in range(6):blade(g,q,polar(k*2.62+f*.36,.125)+Z*(f*.025),.03,.28,.031,'orange' if f<3 else 'sun',4)
    return g.obj('Ginger%02d'%j)
shrubs=[beachplant(j) for j in range(6)]
ps=[]
for i in range(540):
    x=R.uniform(9.74,40);y=R.uniform(3.28,11)
    if y<5.36 and 11.205<x<14.7:continue
    sc=R.uniform(.44,.93) if y<4.74 else R.uniform(.56,1.17) if y<6.1 else R.uniform(.84,1.99)
    ps.append(((x,y,.419),(sc,)*3,(0.,0.,i*2.4),i%6))
for i in range(210):
    x=R.uniform(-46,-17.111);y=R.uniform(3.84,8.44)
    sc=R.uniform(.51,1.73)
    ps.append(((x,y,.14),(sc,)*3,(0.,0.,i*2.4),i%6))
inst_points('Sea ginger · 绿篱',shrubs,ps)
def clump(j):
    g=Geo()
    for k in range(24):
        a=R.uniform(0,tau);d=polar(a);p=d*R.uniform(.015,.096)
        h=R.uniform(.077,.344)
        a0=p+d*R.uniform(0,.06)+Z*(h*.604)
        b=p+d*R.uniform(.083,.191)+Z*h
        w=polar(a+pi*.5,R.uniform(.004,.011))
        g.add([p-w,p+w,a0+.76*w,a0-.76*w,b],[(0,1,2,3),(3,2,4)],'leaf%d'%R.choice((0,1,2,4,6,7,10,11,1)),True)
    if j%3==0:
        for i in range(5):
            a=2.29*i
            p=polar(a,R.uniform(.031,.165))+Z*R.uniform(.149,.4);g.cyl(O,p,.0019,'leaf3',4)
            g.ball(p,(.019,.02,.012),'sun',8,5)
            for k in range(5):g.ball(p+polar(k*1.256,.022),(.014,.012,.007),'canvas',6,4)
    return g.obj('Weeds %02d'%j)
tufts=[clump(i) for i in range(7)];ps=[]
for i in range(995):
    x=R.uniform(9.77,25.98);y=R.uniform(2.966,7.62)
    if abs(x-12.646)<.646 and abs(y-3.917)<.613:continue
    if 13.01<x<13.79 and y<4.04:continue
    sc=R.uniform(.38,.88) if x<13.56 and x>11.77 and y<3.68 else R.uniform(.42,1.27)
    ps.append(((x,y,.424),(sc,)*3,(0,0,R.random()*tau),R.randrange(7)))
for x,y,sc in [(-.551,-.622,.944),(-.433,-.634,.85),(-.21,-.594,.466),(.59,-.125,.83),(.311,.487,.64),(-.244,-.405,.32),(-.379,-.389,.37)]:
    ps.append((nearp((x,y,.55 if abs(y)<.51 else .426)),(sc,)*3,(0.,0.,1.),0))
for i in range(139):
    x=R.randrange(-17,16)*1.902+R.uniform(-.024,.012)
    y=R.choice((.73,-6.335,4.081))+R.uniform(-.11,.36)
    if y<0:y-=.337
    else:y+=.104
    if y>4.14 and -15<x<8:continue
    sc=R.uniform(.091,.423)
    ps.append(((x,y,.153),(sc,)*3,(0,0,R.random()*tau),i%7))
inst_points('Wild grass · 少量野草',tufts,ps)
g=Geo()
for i in range(2628):
    x=R.uniform(10.31,15.97);y=R.uniform(2.941,6.3);p=V((x,y,.431))
    if max(abs(x-12.646),abs(y-3.917))<.608:continue
    s=R.uniform(.008,.042)
    if i%11==0:
        blade(g,p,polar(i*2.39,s*4.),s*1.14,.181,.009,'leaf%d'%R.choice([12,13,1,2,0,15,11]),4)
    else:g.ball(p,(s*.871,s*.551,s*.333),R.choice(['soil','bark','barkLite','caisson','twig','wetrock']),6,4,R.random()*tau)
g.obj('小石子与枯叶',pivot=heroXY)

layer('6C  海滨椰林 · 模具与环形节',trees)
def palmfrond(v):
    g=Geo()
    # natural spine tangent changes independently of each falling leaflet
    r=R.uniform(.9,1.09)
    life=v%5
    L=R.uniform(2.989,3.814)*r
    bend=R.uniform(.83,1.39)
    dy=R.uniform(-.67,.82)
    def spine(t):
        return V((L*t,dy*t*t,.72*t+bend*(sin(pi*t)*.84)-.856*t*t))
    ps=[spine(k/28) for k in range(29)]
    col='petiole' if life!=4 else 'scarf'
    g.path(ps,[.054*(1-j/31)**1.23+.001 for j in range(29)],col,7)
    pal=([4,9,8,5,3],[5,15,4,6,1],[8,4,1,3,15],[4,0,1,6,2],[13,1,12,0,13])[life]
    for side in (1,-1):
        for i in range(42):
            t=.153+i*.0199+R.uniform(0,.011)
            a=spine(t);z=(spine(t+.006)-a).normalized()
            s=z.cross(Z).normalized()*side
            u=s.cross(z)*side
            dl=(sin((t-.084)*pi)**.74)*R.uniform(.71,1.112)
            w=R.uniform(.035,.069)
            vers=R.uniform(-.52,.26)
            step=R.uniform(.153,.439)+.62*t*t
            base=s*.69+u*vers+z*step
            b=a+dl*base*.45
            c=a+dl*(base-Z*R.uniform(.245,.93))
            vtx=[]
            for f in range(5):
                k=f/4
                pp=(1-k)**2*a+2*k*(1-k)*b+c*k*k
                ww=w*(.81+.32*sin(k*pi)-.709*k**2)
                vtx.extend((pp-z*ww,pp+u*ww*.365,pp+z*ww))
            ff=[]
            for k in range(4):
                j=k*3;ff.extend([(j,j+3,j+4,j+1),(j+1,j+4,j+5,j+2)])
            g.add(vtx,ff,'leaf%d'%R.choice(pal),True)
    return g.obj('Frond-%02d'%v)
pf=[palmfrond(j) for j in range(15)]
fcoords=[]
def palm(x,y,h,i,sc=.93,land=.16):
    g=Geo()
    tilt=polar(R.random()*tau,R.uniform(.42,1.557))
    def center(t):return V((0,0,h*t))+tilt*(t*t*1.62-.62*t)
    # precast flange
    if land<.23:
        g.disk((0,0,.008),.578,.033,'concrete',36)
        g.disk((0,0,.034),.413,.074,'paint',36)
        for j in range(10):
            g.cyl(polar(j*.628,.359)+Z*.071,polar(j*.628,.359)+Z*.109,.023,'satin',6,sm=False)
    n=int(h/.172)
    for j in range(n):
        a=j/n;b=(j+1)/n
        width=.184+.135*exp(-a*11)+.054*a**6+.013*sin(a*9)
        g.cyl(center(a),center(b+.0029),width,'palm' if R.random()<.844 else 'scarf',17,width+.017)
        g.cyl(center(b-.005),center(b+.00251),width+.031,'twig' if j%3 else 'barkLite',17,width+.014)
    for j in range(2):
        a=(j+1)*.31
        g.cyl(center(a),center(a)+Z*.026,.213,'iron')
    c=center(1)
    g.ball(c,(.33,.348,.625),'twig')
    for j in range(44):
        a=j*2.4
        q=c+polar(a,.19)+Z*(.027*j-.686)
        g.cyl(q,q+polar(a,.204)+Z*.162,.109,'palm' if j%2 else 'twig',7,.092)
    for j in range(7):
        p=c+polar(j*2.4,.404)+Z*R.uniform(-.44,-.19)
        g.ball(p,(.1,.117,.171),'leaf0',10,6)
    base=V((x,y,land))
    for j in range(29):
        a=j*2.4+i*.89+R.uniform(-.12,.14)
        angle=rad(mix(-61.,66.,j/28))+R.uniform(-.235,.13)
        rz=RZ(a)@RY(-angle)@RX(R.uniform(-.345,.35))
        scl=R.uniform(.746,1.109)*sc
        t=R.randrange(3)*5+(4 if (j<4 and R.random()<.77) else R.randint(0,3))
        fcoords.append(((base+c)+Z*(j*.021-.156),(scl,)*3,tuple(rz.to_euler()),int(t)))
    g.obj('Coastal palm %02d · 环纹树身'%i,loc=base)
for i,(x,y,h,scale) in enumerate([(-14.3,-7.47,9.07,1.01),(-20.52,2.084,10.35,1.14),(-21.64,-7.31,6.85,.85),(-30.12,2.77,9.4,.97),(-37.6,-7.45,7.95,.87),(-43.52,1.79,9.94,1.105),(-52.9,-7.625,10.87,1.),(-60.64,1.981,7.68,.91),(-68.9,-7.68,8.489,.89),(-77.2,1.74,9.543,.91),(-86.1,-7.365,7.98,.744),(10.319,10.697,10.791,.982),(14.22,13.3,11.77,.894),(27.64,-7.484,8.57,.974),(33.74,-7.43,9.32,.92),(42.612,1.917,8.61,1.),(54.71,-7.39,8.68,.981),(66.37,-7.25,10.64,.98),(-17.63,8.64,7.28,.89),(-23.58,12.64,8.64,.89)]):
    palm(x,y,h,i,scale,.445 if x==14.22 else .16)
inst_points('Palm fans · 模制椰叶',pf,fcoords)
