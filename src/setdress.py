# A short moment between festivities: occupied furniture, no occupants, no date.
props=layer('08  ·  AFTERNOON  /  生活痕迹')
layer('8A  Balcony · 浴巾、躺椅与花箱',props)
R.seed(240)
def towel(pos,yaw,c,c2='canvas',h=.723,w=.67):
    g=Geo()
    # over a rail of 76 mm diameter
    path=[(.081,-.441),(.069,-.364),(.071,-.219),(.071,-.098)]
    path+=arc(0,0,.071,0,pi,12)
    path+=[(-.071,-h*(k+1)/22) for k in range(22)]
    m=len(path)
    vs=[];n=32
    for j,(y,z) in enumerate(path):
        u=max(-z,0.)
        for k in range(n+1):
            t=k/n;d=(sin(t*23+u*1.9)+.33*cos(t*42+u*5.)+.47*sin(14*t))*.031
            x=(t-.5)*w+.042*u*u
            vs.append((x,y+(d*(.25+u*.37))+(1 if y>=0 else -1)*u*.048,z+.039*sin(5*t)*u+.014*d))
    mats1=[]
    for j in range(m-1):
        for k in range(n):
            a=j*(n+1)+k;quad=(a,a+1,a+n+2,a+n+1)
            m1=c2 if j in (m-3,m-6,m-7,m-18,m-19,m-21) or (k in (0,1,30,31)) else c
            g.add([vs[q] for q in quad],[(0,1,2,3)],m1,True)
    for k in range(n):
        p=V(vs[-n+k])
        g.cyl(p,p+Z*R.uniform(-.044,-.02),.0031,c2,5)
    g.obj('Over the rail · 条纹浴巾',loc=pos,r=yaw)
def chair(pos,a,tone='sun',upright=True):
    g=Geo();s=1 if upright else 1.18
    for j in (-1,1):
        x=j*.221
        for k in (-1,1):
            g.path([(x,k*.22,.012),(x,k*.248,.039),(x,-k*.146,.428),(x,-k*.156,.465)],.014,'satin',7)
            g.disk((x,k*.219,.024),.023,.031,'rubber',8)
        g.cyl((x,.163,.389),(x,.251*s,.893),.017,'porcelain',9)
        g.ball((x,0,.274),.022,tone,8,6)
        g.path([(x,-.162,.438),(x,-.15,.614),(x,-.106,.648),(x,.212,.648)],.014,'porcelain',8)
    g.path([(-.22,-.169,.443),(-.22,-.208,.46),(.22,-.208,.46),(.22,-.169,.443)],.017,'satin',9)
    for j in range(7):
        g.box((-.171+j*.057,0,.466),(.056,.419,.017),tone if j%2==0 else 'canvas')
        g.box((-.171+j*.057,.226,.687),(.056,.019,.408),tone if j%2==0 else 'canvas',RX(-.196))
    g.cyl((-.226,.25,.899),(.226,.25,.899),.014,'satin',10)
    g.obj('Pool chair · 铝管折椅',.002,pos,a)
def pot(p,s=.8,col='sunset'):
    g=Geo()
    g.cyl(O,Z*.298,.133,col,24,.202)
    g.disk((0,0,.273),.216,.068,col,24)
    g.disk((0,0,.316),.199,.016,'soil',24)
    for j in range(24):
        a=j*2.4
        d=polar(a,R.uniform(.132,.349))+Z*R.uniform(.072,.425)
        blade(g,Z*.313,d,R.uniform(.039,.081),.31,.087,'leaf%d'%R.choice([5,9,10,15,8]),7)
    for k in range(9):
        a=tau*.381*k;q=polar(a,R.uniform(.046,.207))+Z*R.uniform(.539,.747)
        g.cyl(Z*.319,q,.004,'leaf8',5)
        for f in range(6):g.ball(q+polar(f*tau/6,.032),(.024,.023,.018),'orange' if k%2 else 'guava',6,4)
        g.ball(q+Z*.008,.018,'sun',8,4)
    obj=g.obj('花盆 · 太阳花',loc=p)
    obj.scale=(s,s,s)
for j,z in enumerate((3.49,6.57)):
    r=(4.33,4.24)[j]
    front=cy-r+.17
    for x in (-6.985,-3.39,.22):pot((x,front+.434,z+.154),.92,'cream' if j else 'sunset')
    for x in (-5.99,-2.406,1.81):chair((x,front+.499,z+.154),R.uniform(-.29,.24),R.choice(['pool','sun','awning']))
    for y in (9.34,13.56):
        chair((6.577,y+.369,z+.151),1.81,'pool')
        pot((6.536,y+1.08,z+.155),.96,'sunset')
    if j==0:
        towel((-4.975,front,z+.939),0,'awning','canvas',.73,.73)
        towel((-4.24,front,z+.94),0,'lemonade','canvas',.452,.413)
        towel((1.15,front,z+.941),0,'pool','cream',.61,.56)
        towel((cx+r-.17,8.99,z+.941),pi*.5,'guava','canvas',.661)
    else:
        towel((-.926,front,z+.939),0,'lemonade','canvas',.641,.77)
        towel((cx+r-.17,12.331,z+.94),pi*.5,'awning','canvas',.684)
    for a in (-1.35,-.46):
        pp=V((cx,cy,z+.151))+polar(a,3.521)
        pot(pp,1.037,'pool' if j else 'sunset')
# Porthole details and starburst clocks on balcony walls
for j in range(2):
    for i in range(2):
        x=-6.949+3.547*i
        sd=awning(x+.841,5.697,5.958+j*3.08,2.126,1.02,.374,0 if j==0 else 1)
# furniture at street level
layer('8B  Cold drinks · 露天座席',props)
def cup(p,a=0,tone='coral',tall=True):
    g=Geo();h=.162 if tall else .112
    g.cyl(O,Z*h,.038,'canvas',28,.057)
    g.cyl(Z*(h*.18),Z*(h*.79),.042,tone,28,.054)
    g.disk(Z*(h+.005),.061,.015,'porcelain',26)
    g.disk(Z*(h+.016),.053,.01,'canvas',24)
    g.cyl(Z*h,(.032,0,h+.102),.0039,'coral',8)
    g.cyl((.031,0,h+.101),(.069,0,h+.13),.0039,'coral',8)
    g.obj('纸杯 · 弯吸管',loc=p,r=a)
def cafe(p,tone,rad0=1.29,shade=True):
    g=Geo()
    g.disk((0,0,.052),.298,.081,'slab1',32)
    g.hoop((0,0,.067),.281,.019,'paint')
    g.cyl((0,0,.076),(0,0,.783),.051,'porcelain',16)
    g.disk((0,0,.774),.474,.055,'porcelain',48)
    g.hoop((0,0,.776),.473,.016,tone,Z,52)
    if shade:
        g.cyl((0,0,.799),(0,0,2.584),.024,'satin',18)
        g.ball((0,0,2.587),.06,tone)
        for j in range(14):
            a=j*tau/14;c='canvas' if j%2 else tone
            # bowed seams with a bound scallop
            vs=[];fs=[]
            for k in range(7):
                u=k/6;ang=a+u*tau/14;t=sin(u*pi)
                for r,h in [(.009,2.584),(.37,2.479+.025*t),(.79,2.319+.061*t),(1,2.147+.032*t),(1,2.052-.063*t)]:vs.append(polar(ang,rad0*r)+Z*h)
            for k in range(6):
                for i in range(4):
                    b=k*5+i;fs.append((b,b+1,b+6,b+5))
            g.add(vs,fs,c,True)
            g.path([vs[0],vs[1],vs[2],vs[3]],.008,'cream',6)
            g.path([vs[k*5+4] for k in range(7)],.011,'canvas',6)
            g.cyl(Z*1.977,polar(a,.69)+Z*2.408,.008,'satin',7)
    g.obj('Ice cream · 露台圆桌与遮阳伞',loc=p)
def seatset(x,y,t,a=0,shade=True,rd=1.33):
    cafe((x,y,.163),t,rd,shade)
    for j in range(2):
        an=j*pi+a;v=polar(an,.781+.12*j)
        chair((x+v.x,y+v.y,.163),an-pi/2+.14*j,t)
    cup((x+.16,y-.22,.969),.1,'coral')
    cup((x-.16,y-.181,.969),3.113,'pool',False)
for x,y,t,a in [(-4.488,2.28,'awning',.124),(-1.14,2.305,'lemonade',-.266),(3.917,2.19,'awning',.229),(-12.637,2.309,'mintcloth',-.129)]:
    seatset(x,y,t,a,True,1.196)
for x,y,a,t in [(1.83,5.517,1.1,'pool'),(.34,5.53,.4,'coral'),(.612,5.53,2.41,'sun'),(-3.41,5.534,1.38,'coral')]:cup((x,y,1.292),a,t)
# espresso machine
g=Geo()
g.box((3.845,6.038,1.473),(.601,.414,.39),'satin')
g.box((3.83,5.79,1.671),(.614,.239,.132),'cherry')
for i in range(3):
    x=3.64+.205*i
    g.cyl((x,5.702,1.614),(x,5.702,1.519),.042,'iron',12)
    g.cyl((x,5.837,1.597),(x-.074,5.591,1.603),.017,'gasket',12)
    g.cyl((x,5.756,1.306),(x,5.756,1.423),.036,'porcelain',16,.055)
g.obj('Espresso · 咖啡机',.012,pivot=(3.84,6.03,1.39))
# sundae menu sandwich board
def menu(p,a):
    q=RZ(a)
    g=Geo()
    for s in (-1,1):
        for d in (-.354,.354):
            g.box((d,s*.143,.528),(.065,.053,1.07),'teak',RX(s*.222))
            g.disk((d,0,1.01),.027,.082,'satin',12,X)
        g.box((0,s*.14,.621),(.657,.056,.873),'petrol',RX(s*.222))
        for z in (.207,1.008):g.box((0,s*(.138-(z-.623)*.229),z),(.731,.073,.06),'teak',RX(s*.222))
    g.obj('A board · 折叠菜单',.008,p,a)
    for text0,h,z,m,w in [('SODA',.148,.825,'sign',.485),('FLOATS',.072,.66,'sun',.351),('2   50',.116,.461,'canvas',.276)]:
        ps=V(p)+q@V((0,-.188+(z-.62)*.222,z))
        label('Hand board',text0,ps,h,m,'impact',w,.003,.0007,plane=q@RX(1.352))
    daisy('Menu · 花贴纸',V(p)+q@V((.257,-.254,.338)),.059,a,0,'canvas','orange',8)
menu((2.029,3.462,.164),.497)
# Surf rental rest, molded boards with long stripes.
def surf(p,yaw,tip,hue,trim):
    g=Geo();q=RZ(yaw)@RX(-.17)@RY(tip)
    vs=[];fs=[]
    n=55
    for j in range(n+1):
        u=j/n;ph=(u-.5)*pi
        z=.978+.978*sin(ph)
        for k in range(18):
            a=tau*k/18
            vs.append((.274*cos(ph)**.673*cos(a),.053*sin(a)*cos(ph)+.093*(u-.351)**2,z))
    for j in range(n):
        for k in range(18):
            b=j*18+k;c=j*18+(k+1)%18;fs.append((b,c,c+18,b+18))
    g.add(vs,fs,hue,True)
    for k in (12,13,14):
        g.add([V(vs[j*18+l])-Y*.0017 for j in range(n+1) for l in (k,k+1)],[(2*j,2*j+1,2*j+3,2*j+2) for j in range(n)],'canvas' if k!=13 else trim,True)
    g.obj('Longboard · 租用冲浪板',loc=p,r=q)
surf((6.23,7.305,.241),1.027,-.206,'orange','sun')
surf((6.365,7.657,.253),1.431,.024,'pool','orange')
surf((6.414,7.941,.253),1.428,.151,'sun','guava')
# Change machine / chilled drinks, with return slot
g=Geo();a=-.18;p=V((-11.206,3.481,.167))
g.box((0,0,.904),(.947,.769,1.808),'coral')
g.box((0,-.395,1.038),(.771,.058,1.365),'cream')
g.box((0,-.438,.893),(.632,.026,.979),'wine')
for k in range(5):
    for j,col in enumerate(('coral','sun','pool')):
        g.box((-.198+j*.171,-.464,.616+.157*k),(.111,.08,.098),col)
    g.box((.244,-.457,.628+.155*k),(.078,.041,.044),'porcelain')
g.box((.037,-.447,.272),(.528,.108,.145),'rubber')
g.box((0,-.431,1.576),(.723,.036,.235),'petrol')
g.obj('Chiller · 自动售货柜',.026,p,a)
label('Soda · 冰柜','ICE  COLD',p+RZ(a)@V((0,-.462,1.583)),.131,'sign','impact',.607,.013,.002,yaw=a)
for xyz in [(-10.601,3.055,.162),(-7.641,3.15,.161),(-.164,3.817,.164),(6.837,5.988,.222),(7.223,6.476,.22),(-14.378,3.218,.16)]:
    pot(xyz,1.329,'sunset')
