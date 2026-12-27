layer('2D  Sundaze · 手写天际招牌',hotel)
def wordmark(name,point,scale=1.0,yaw=0):
    outlines=json.loads((SRC/'script.json').read_text())
    g=Geo()
    for j,(ii,col,dx,dz,off,depth) in enumerate(((3,'petrol',.013,-.093,.091,.146),(2,'cherry',.007,-.036,.003,.088),(1,'orange',0,0,-.045,.06),(0,'sign',0,0,-.091,.056))):
        pts,ff,ee=outlines[ii];n=len(pts)
        vs=[((x+dx)*scale,(off+y)*scale,(z+dz)*scale) for y in (-depth*.5,depth*.5) for x,z in pts]
        fs=ff+[tuple(k+n for k in reversed(f)) for f in ff]+[(b,a,a+n,b+n) for a,b in ee]
        g.add(vs,fs,col)
    return g.obj(name,loc=point,r=yaw)
logo=wordmark('Sundaze · 奶油色立体字',(-7.02,3.505,11.127),1.44,.058)
g=Geo()
for i in range(8):
    x=-6.51+1.451*i;y=3.85+(x+7)*.058;h=11.974+.069*i
    g.box((x,y,10.074),(.391,.409,.332),'chalk')
    g.box((x,y,(h+10.21)*.5),(.053,.066,h-10.21),'iron')
    g.cyl((x,y+.022,h-.09),(x,y+1.02,9.87),.028,'zinc',8)
for j in (0,.61):
    g.cyl((-6.6,3.92,11.211+j),(3.69,4.514,11.714+j),.031,'iron',8)
g.obj('字架 · 行架与斜撑',.005,pivot=(-2,6,10))
def daisy(name,point,r,angle=0,turn=0,col='porcelain',col2='sun',petals=10):
    g=Geo()
    for i in range(petals):
        a=turn+tau*i/petals
        center=V((.624*r*cos(a),0,.624*r*sin(a)))
        g.ball(center,(r*.391,r*.085,r*.195),col,18,10,RY(-a))
    g.disk((0,-.073*r,0),.35*r,.067*r,'orange',36,-Y)
    g.ball((0,-.11*r,0),(.312*r,.105*r,.312*r),col2,32,12)
    return g.obj(name,loc=point,r=angle)
def sparkle(g,x,y,z,r,m):
    pp=[]
    for k in range(4):
        a=k*pi/2
        for j in range(10):
            t=j/10
            u=(1-t)**2;v=t*t
            pp.append((.63*r*(u*cos(a)-v*sin(a)),r*(u*sin(a)+v*cos(a))))
    g.extr(pp,.033,m,(x,y,z),RX(pi/2))
# Overscale mural follows the actual staircase rather than a floating decal
for j,col in enumerate(['guava','cherry','orange','sun','pool','pacific']):
    u=.323*j
    vs=[]
    for w in (0,.326):
        x=-10.884+u+w
        pts=[(x,3.27),(x,5.54)]
        pts+=arc(-7.48,5.54,-7.48-x,pi,pi*.5,46)[1:]
        vs.extend([(px,4.079,py) for px,py in pts])
    n=len(vs)//2
    fs=[(i,n+i,n+i+1,i+1) for i in range(n-1)]
    meshob('West mural · 外墙虹彩 %02d'%j,vs,fs,[col])
daisy('缤纷花 · 电梯塔',(-9.62,3.913,8.14),1.358,0,.05,'porcelain','sun',11)
daisy('海湾花 · 高处',(-12.07,3.972,9.56),.513,0,.13,'orange','custard',8)
g=Geo()
for x,z,r in [(-11.64,6.598,.39),(-8.05,9.671,.425),(-14.23,8.04,.382),(-10.56,9.69,.22),(-12.97,9.23,.136)]:
    sparkle(g,x,4.04,z,r,'sun')
g.obj('Sun flecks · 星芒')
# roadside pylon
layer('2E  MOTOR LODGE · 沿街灯牌',hotel)
pylon=V((-15.821,1.98,0));pa=.542
def signpos(x,y,z):return pylon+RZ(pa)@V((x,y,z))
g=Geo()
for x in (-.385,.385):
    g.cyl((x,0,.21),(x,0,9.34),.122,'pacific',32,.101)
    g.disk((x,0,.226),.21,.121,'satin')
    for i in range(4):g.disk(V((x,0,.311))+polar(i*pi/2+.65,.159),.032,.05,'iron',6)
    for h in (1.1,1.204,3.302):g.disk((x,0,h),.128,.04,'foam')
g.obj('钢管招牌 · 双柱',loc=pylon,r=pa)
for k,(w,h,d,c,off) in enumerate([(1.751,5.588,.468,'petrol',0),(1.696,5.501,.49,'sun',0),(1.554,5.326,.51,'cherry',0),(1.404,5.17,.524,'coral',0)]):
    facebox('Motel blade · 霓虹灯箱',signpos(0,0,5.832),(w,h,d),.344,c,.015,pa)
for s in (-1,1):
    for j,letter in enumerate('MOTEL'):
        label('Motel · '+letter,letter,signpos(0,s*.299,7.591-.904*j),.71,'sign','impact',width=.816 if j==0 else .696,depth=.091,edge=.009,yaw=pa+(pi if s>0 else 0))
    g=Geo()
    for u in (-.693,.693):
        for j in range(21):
            g.ball((u,s*.268,3.627+.221*j),.029,'floodglass',8,6)
    g.obj('Motel · 白炽灯泡',loc=pylon,r=pa)
    daisy('Motel · 木槿灯牌',signpos(0,s*.271,9.263),1.007,pa+(pi if s>0 else 0),.09,'sign','sun',10)
facebox('Vacancy · 包边',signpos(0,0,2.709),(2.397,.702,.274),.18,'petrol',.034,pa)
facebox('Vacancy · 透光板',signpos(0,0,2.709),(2.292,.594,.296),.15,'cream',.013,pa)
for s in (-1,1):label('Vacancy · 空房灯牌','VACANCY',signpos(0,s*.161,2.701),.29,'cherry','arialbd',1.91,.019,.002,yaw=pa+(pi if s>0 else 0),spacing=1.22)
# curved end has a hotel medallion above the bar
for i in range(3):
    a=-.78+(i-1)*.456
    daisy('廊下小花',V((cx,cy,2.966))+polar(a,2.762),.315 if i==1 else .193,a+pi/2,.13,'sun' if i!=1 else 'porcelain','orange',9)
