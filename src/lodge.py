R.seed(542)
hotel=layer('02  ·  SUNDAZE  /  海滨旅馆')
layer('2A  露台与弧形檐口',hotel)
# The exterior balcony edge, glass line and lower canopy use the same quadrant.
cx,cy=3.10,8.14
def rim(r,x=-7.83,end=15.7,N=32):return [(x,cy-r)]+arc(cx,cy,r,-pi/2,0,N)+[(cx+r,end)]
def shell(r):return rim(r)+[(-7.83,15.7)]
def ribbon(name,r,z,h,m,t=.12,x=-7.83,end=15.7,be=.012):
    a=rim(r,x,end);b=rim(r-t,x,end)
    g=Geo()
    vs=[(px,py,pz) for w in (a,b) for pz in (z-h*.5,z+h*.5) for px,py in w]
    fs=[];sn=[]
    n=len(a)
    for j in range(n-1):
        for off in [(0,1,n+1,n),(3*n,3*n+1,2*n+1,2*n),(n,n+1,3*n+1,3*n),(2*n,2*n+1,1,0)]:
            fs.append(tuple(j+k for k in off));sn.append(j!=0 and j!=n-2)
    fs.extend([(0,n,3*n,2*n),(2*n-1,n-1,3*n-1,4*n-1)])
    g.add(vs,fs,m,sn+[False,False])
    return g.obj(name,be,pivot=(0,cy,z))
def floorpan(name,z,h,r,mat,b=.04):
    g=Geo();g.extr(shell(r),h,mat)
    return g.obj(name,b,(0,0,z))
floorpan('通廊 · 入口侧地面',.205,.1,4.08,'slab1')
box('West wing · 防火楼梯间',(-11.15,9.98,5.325),(7.5,11.78,10.24),'chalk',.125)
box('楼梯间压顶',(-11.15,9.98,10.49),(7.76,12.04,.2),'cream',.045)
box('楼梯间帽沿',(-11.15,9.98,10.63),(7.93,12.21,.096),'orange',.027)
box('Roof · 电梯间',(-8.96,10.96,10.94),(3.53,4.24,1.72),'papaya',.065)
box('Roof · 电梯间帽沿',(-8.96,10.96,11.81),(3.7,4.4,.12),'cream',.022)
for z,r,j in [(3.49,4.33,0),(6.57,4.24,1),(9.71,4.49,2)]:
    floorpan('Sun shelf %d · 阳台挑板'%j,z,.295,r,'chalk')
    ribbon('包边 · 滴水线',r+.018,z-.098,.068,'cream',.065)
    ribbon('Color trim · 彩釉檐线',r+.025,z+.09,.083,'orange' if j!=1 else 'pool',.065)
    if j<2:
        ribbon('浅墙',r-.12,z+.255,.244,'chalk')
        ribbon('收边',r-.102,z+.388,.047,'pacific')
        g=Geo()
        for h,k in ((.94,.038),(.54,.017),(.75,.017)):
            g.path([(x,y,z+h) for x,y in rim(r-.17)],k,'petrol',10)
        def post(x,y,p):
            g.cyl((x,y,z+.37),(x,y,z+.94),.024 if p%4==0 else .011,'petrol',8)
        for i in range(65):post(mix(-7.62,cx,i/64),cy-r+.17,i)
        for i,(x,y) in enumerate(arc(cx,cy,r-.17,-pi/2,0,38)[1:]):post(x,y,i)
        for i in range(1,45):post(cx+r-.17,mix(cy,15.6,i/44),i)
        g.obj('细金属护栏 · %d'%(j+2),pivot=(0,cy,z))
    else:
        for i,col in enumerate(('cherry','orange','sun')):
            ribbon('Sun band %d'%i,r-.04,z+.231+i*.166,.169,col,.23)
        ribbon('Porcelain cap · 顶缘',r+.032,z+.7,.172,'porcelain',.38,be=.032)
# upper bedrooms separated from the public service windows
floorpan('Core · 客房与后场',5.04,9.52,.87,'chalk')
box('Service · 后墙',(-1,15.56,4.9),(13.77,.32,9.3),'chalk')
for x in (-7.46,-3.86,-.26,3.16):
    box('Sun divider · 竖向分户墙',(x,5.81,6.58),(.19,2.02,6.05),'chalk',.025)
for y in (8.19,11.88,15.5):
    box('侧向分隔墙',(5.96,y,6.58),(1.87,.18,6.05),'chalk',.027)
for i,(x,y) in enumerate([(-7.43,4.55),(-3.87,4.59),(-.27,4.58),(3.12,4.68),(6.65,8.12),(6.67,11.88),(6.64,15.4)]):
    cyl('Column %d · 象牙色承柱'%i,(x,y,.245),(x,y,3.48),.18,'chalk',32,.017)
    for z,r,d,col in [(.38,.205,.244,'pacific'),(.531,.191,.045,'pool'),(3.21,.21,.13,'cream'),(3.31,.246,.075,'sun')]:
        cyl('铜柱脚',(x,y,z-d*.5),(x,y,z+d*.5),r,col,28,.008)
def room(o,a,z,j,num):
    # each room uses a different curtain, handle position and AC louvre
    def pt(x,y,h):return V(o)+RZ(a)@V((x,y,h+z))
    g=Geo()
    def b(x,y,h,w,d,t,m):g.box(pt(x,y,h),(w,d,t),m,a)
    b(0,.61,1.38,3.45,.23,2.91,'shaded')
    b(0,0,2.51,3.55,.21,.564,'chalk')
    b(-1.16,-.01,1.1,1.05,.155,2.31,'pacific' if num%3!=2 else 'pool')
    for xx in (-1.67,-.64,-.5,.56,1.61):
        b(xx,-.068,1.13,.069,.094,2.29,'cream')
    for xx in (.025,1.087):
        b(xx,-.013,1.14,1.008,.048,2.21,'glass' if num%2 else 'glassB')
    b(.55,-.084,1.9,2.17,.044,.041,'cream')
    b(0,-.1,2.26,3.37,.12,.09,'cream')
    b(-1.49,-.127,1.075,.076,.036,.17,'satin')
    g.cyl(pt(-1.48,-.17,1.08),pt(-1.31,-.17,1.08),.019,'sun',8)
    g.disk(pt(-1.14,-.1,1.58),.022,.05,'steel',12,-(RZ(a)@Y))
    for xx in (-1.414,-1.13,-.846):b(xx,-.094,1.9,.213,.028,.235,'shaded')
    for k in range(R.randrange(8,22)):
        xx=-.45+.088*k
        b(xx,.21+.042*(k%2),1.15,.103,.08,2.11,'linen' if num%3!=2 else 'canvas')
    for xx in (-1.42,1.29):
        if not num%3:b(xx,.082,1.98,.32,.21,.21,'linen')
    for xx in (-1.16,):
        g.disk(pt(xx,-.08,2.52),.125,.054,'petrol',22,-(RZ(a)@Y))
        g.ball(pt(xx,-.132,2.52),(.097,.054,.097),'floodglass',12,7,a)
    g.obj('客房 %d · 窗框与帘幕'%num,.009,pivot=pt(0,0,0))
    label('门牌 %d'%num,str(num),pt(-1.14,-.108,1.329),.082,'cream',width=.198,depth=.004,yaw=a)
for j,z in enumerate((3.638,6.718)):
    for i in range(3):room((-5.67+3.54*i,5.81,0),0,z,j,(j+2)*100+i+1)
    for i in range(2):room((5.43,9.975+3.68*i,0),pi/2,z,j,(j+2)*100+4+i)
    # curved lounge windows
    g=Geo()
    for k in range(10):
        a=-pi*.5+pi*.5*(k+.5)/10
        x,y,_=V((cx,cy,0))+polar(a,2.34)
        g.box((x,y,z+1.31),(.364,.052,2.64),'smoke',a+pi/2)
        x,y,_=V((cx,cy,0))+polar(a+pi/40,2.36)
        g.box((x,y,z+1.32),(.045,.072,2.64),'cream',a+pi/2)
    g.obj('弧窗 · 日光室',.009,pivot=(cx,cy,z))
    ribbon('弧窗顶带',2.43,z+2.69,.37,'foam',.33)
layer('2B  冷饮吧与登记窗',hotel)
# street-level deco panels with turquoise glazed mosaic
ribbon('Soda counter · 实墙',2.55,.732,.963,'petrol',.32)
ribbon('Ice bar · 檐下',2.6,3.112,.55,'pacific',.325)
ribbon('Ice bar · 台面',2.74,1.236,.108,'porcelain',.59,be=.023)
ribbon('Ice bar · 裙边',2.58,.346,.114,'petrol',.29)
def frontage(u,r=2.56):
    if u<=10.93:return V((-7.83+u,cy-r,0)),0.
    if u<10.93+2.56*pi/2:
        a=(u-10.93)/2.56
        return V((cx,cy,0))+polar(a-pi/2,r),a
    return V((cx+r,cy+u-10.93-2.56*pi/2,0)),pi/2
g=Geo()
for i in range(127):
    pt,a=frontage(.09+.1765*i,2.57)
    for j in range(5):
        g.box(pt+Z*(.481+.152*j),(.172,.035,.146),R.choices(['pacific','pool','foam','paint'],[.48,.28,.04,.2])[0],a)
g.obj('Mosaic · 手工釉面砖',.003,pivot=(0,cy,.7))
g=Geo()
for i in range(21):
    pt,a=frontage(.555+1.068*i,2.51)
    # transom, frames and glass panels
    g.box(pt+Z*2.644,(1.08,.057,.375),'glassB',a)
    if i not in (8,9,10,11,12):g.box(pt+Z*1.88,(1.072,.045,1.175),'glass',a)
    pt,a=frontage(.021+1.068*i,2.55)
    g.box(pt+Z*2.07,(.044,.081,1.591),'cream',a)
g.obj('Soda windows · 固定亮窗',.007,pivot=(0,6.1,1.31))
ribbon('推拉槽',2.564,2.477,.079,'cream',.17)
for x in [-5.82,-1.92,1.57]:
    g=Geo()
    g.box((0,0,0),(3.23,.11,.42),'petrol')
    g.obj('墨绿色招牌',.039,(x,5.296,3.031))
for x,a in [(-5.82,'OFFICE'),(-1.92,'COLD DRINKS'),(1.57,'SUNDAE BAR')]:
    label('店招 / '+a,a,(x,5.228,3.025),.218,'sign','arialbd',width=1.59 if x<-4 else 2.374,spacing=1.28)
# old-fashioned service fixtures
g=Geo()
for z in [1.28,1.73,2.19]:g.box((1.4,6.68,z),(5.45,.28,.061),'teak')
for i in range(34):
    x=R.uniform(-.94,3.93);z=R.choice([1.32,1.77,2.227])
    k=R.choice(fest+['soda','soda','glassB'])
    g.cyl((x,6.61,z),(x,6.61,z+.162),.042,k,10)
    g.cyl((x,6.61,z+.162),(x,6.61,z+.236),.041,k,10,.018)
    g.cyl((x,6.61,z+.236),(x,6.61,z+.288),.018,k,10)
    g.disk((x,6.61,z+.103),.043,.066,'cream',10)
for x in (-.33,.77,1.87,2.97):
    g.cyl((x,6.18,2.39),(x,6.18,3.41),.009,'ink',8)
    g.cyl((x,6.18,2.211),(x,6.18,2.426),.196,'orange',22,.05)
    g.ball((x,6.18,2.21),(.098,.098,.084),'cove')
g.obj('Soft drinks · 糖浆瓶与吊灯',pivot=(0,6,1.24))
for u in (7.16,8.11,9.06,10.02,11.66,12.48,13.31,14.15,15.74,16.6):
    pt,a=frontage(u,3.292)
    g=Geo()
    g.disk((0,0,.29),.187,.065,'steel')
    g.cyl((0,0,.31),(0,0,.89),.055,'steel')
    g.hoop((0,0,.522),.172,.016,'satin')
    for j in range(3):g.cyl((0,0,.526),polar(j*tau/3,.17)+Z*.526,.013,'steel',8)
    g.disk((0,0,.875),.212,.052,'satin')
    g.ball((0,0,.937),(.226,.226,.083),'coral',26,12)
    g.hoop((0,0,.945),.224,.006,'canvas')
    g.obj('Counter stool · 红皮转凳',loc=pt,r=a)
# actual entrance to office is in the west wing
facebox('入口阴影',(-9.216,4.038,1.597),(2.83,2.82,.076),.08,'shaded')
g=Geo()
for j,x in enumerate((-10.23,-9.43,-8.60)):
    g.box((x,4.006,1.58),(.76,.068,2.57),'glassB' if j==1 else 'glass')
    g.box((x-.38,3.95,1.58),(.055,.115,2.7),'cream')
    for z in (.32,2.44,2.88):g.box((x,3.946,z),(.814,.148,.075),'cream')
    if j==1:
        g.cyl((x+.246,3.84,1.11),(x+.246,3.84,1.84),.025,'steel',12)
        for z in (1.14,1.81):g.cyl((x+.246,3.84,z),(x+.246,3.98,z),.024,'steel',12)
g.obj('Reception · 玻璃推门',.008,pivot=(-9.4,4.,.3))
for q in range(4):
    box('Welcome mat · 入口地垫',(-9.3,3.41+.095*q,.17),(1.6,.089,.017),'petrol',.004)
def awning(x,y,z,w,l,h,j):
    # canopy and individually scalloped valance
    g=Geo();N=round(w/.27);u=w/N
    for k in range(N):
        s=-w/2+u*k;col='canvas' if k%2 else ['awning','lemonade','mintcloth'][j]
        g.box((s+u*.5,-l*.5,-h*.5),(u+.001,(l*l+h*h)**.5,.024),col,RX(atan2(h,l)))
        shape=[(s,-h),(s+u,-h)]+arc(s+u*.5,-h-.087,u/2,0,-pi,12)
        g.extr(shape,.025,col,(0,-l,0),RX(pi/2))
        g.path([(a,-l-.015,b) for a,b in shape[2:]],.008,'canvas',6)
    for s in (-w/2+.035,w/2-.035):
        g.cyl((s,-l,-h),(s,0,-h-.4),.022,'satin')
    g.cyl((-w/2,-l,-h),(w/2,-l,-h),.023,'cream')
    return g.obj('Canvas · 波浪檐布',loc=(x,y,z))
awning(-9.207,3.99,3.356,3.14,1.63,.596,0)
for i in range(4):awning(-12.793,4.03,2.61+1.87*i,2.094,.54,.27,1)
for i in range(4):
    box('楼梯窗',(-12.793,4.061,1.88+1.87*i),(1.908,.109,1.32),'glassB',.02)
    g=Geo()
    for a in range(4):g.box((-13.733+a*.618,3.989,1.88+1.87*i),(.036,.086,1.304),'cream')
    g.obj('楼梯窗格',.005,pivot=(-12.8,4,.9))
# retro mast and roof air handlers
layer('2C  屋顶设备',hotel)
for i in range(3):
    x=-4.38+2.23*i;y=11.5
    box('Air handler · 冷却塔',(x,y,10.44),(1.94,2.99,1.03),'concrete',.041)
    g=Geo()
    for j in range(13):g.box((x,9.986,10.117+j*.057),(1.76,.068,.023),'iron')
    for dy in (-.66,.66):
        g.disk((x,y+dy,10.995),.532,.109,'satin')
        g.disk((x,y+dy,11.054),.46,.021,'iron')
        for rr0 in range(7):g.hoop((x,y+dy,11.076),.058*(rr0+1),.009,'zinc')
    g.obj('通风格栅',pivot=(x,y,10))
g=Geo()
for x in (-7.9,-10.05):
    g.cyl((x,11,11.82),(x,11,13.03),.078,'steel')
    g.cyl((x,11,13.033),(x,11,13.185),.19,'iron',16,.052)
g.cyl((-10.43,10.2,11.7),(-10.43,10.2,14.09),.024,'satin')
for j in range(6):g.cyl((-10.936+j*.046,10.2,13.3+.122*j),(-9.926-j*.046,10.2,13.3+.122*j),.012,'satin')
g.obj('Vent caps · 电视天线',pivot=(-9,10,11.65))
