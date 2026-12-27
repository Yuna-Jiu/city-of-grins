# Life-size municipal shade tree. The removable pieces share the profile of the installed cladding.
trees=layer('06  ·  ASSEMBLY  /  仿真树节点')
heroXY=V((12.646,3.917,0.));yaw=.25
Ar=RZ(yaw)
def nearp(p):return heroXY+Ar@V(p)
def microtag(at,ang,n):
    mat=RZ(ang)
    def p(x,y,z):return V(at)+mat@V((x,y,z))
    facebox('Inventory · 号牌',p(0,0,0),(.211,.103,.014),.014,'enamel',.0024,ang)
    label('Tree ID','P–%02d'%n,p(0,-.008,-.001),.052,'petrol','arialbd',.128,.0012,.00036,yaw=ang)
    for dx in (-.089,.089):
        g=Geo();g.cyl((dx,-.009,0),(dx,-.013,0),.00621,'steel',10)
        g.obj('号牌铆钉',loc=at,r=ang)
def collar(at,a,h,n):
    g=Geo()
    for z,r,hh,m in [(h,.474,.024,'iron'),(h+.026,.462,.045,'zinc'),(h+.054,.396,.032,'paint'),(h+.08,.353,.041,'iron'),(h+.131,.344,.075,'pacific')]:
        g.disk((0,0,z),r,hh,m,64)
    for i in range(10):
        ang=tau*i/10+.173
        p=polar(ang,.422)
        g.disk(p+Z*(h+.052),.036,.009,'satin',24)
        g.cyl(p+Z*(h+.056),p+Z*(h+.094),.03,'iron',6,sm=False,offset=ang)
        g.disk(p+Z*(h+.094),.017,.009,'satin',20)
        g.hoop(p+Z*(h+.1),.014,.0016,'iron',Z,12,4)
        u=polar(ang+.309)
        g.extr([(.32,h+.065),(.32,h+.143),(.403,h+.064)],.014,'paint',O,RZ(ang+.309)@RX(pi/2))
    g.hoop((0,0,h+.165),.34,.008,'satin',Z,60)
    g.obj('P-%02d · 底法兰、肋板与十颗地脚螺栓'%n,.0026,at,a)
def sleeve(z0,z1,t0,t1,rs=1,div=69,lining='resin',coat='bark',th=.032):
    g=Geo();vs=[];ng=8
    def v(j,i,s):
        a=mix(t0,t1,i/div);z=mix(z0,z1,j/ng)
        rr0=.324-.0139*(z-.785)
        r=rs*(rr0+.0113*sin(a*7+sin(z*2.3))+.006*sin(a*17+z*1.7)+.0034*cos(a*38+sin(3*z))-.002*sin(a*79+z*12))-th*s
        return (r*cos(a),r*sin(a),z)
    vs=[v(j,i,k) for k in (0,1) for j in range(ng+1) for i in range(div+1)]
    f=[];ma=[];sm=[]
    stride=div+1;sub=(ng+1)*stride
    for j in range(ng):
        for i in range(div):
            b0=j*stride+i
            f.extend([(b0,b0+1,b0+1+stride,b0+stride),(sub+b0,sub+b0+stride,sub+b0+stride+1,sub+b0+1)])
            ma+=[coat,lining];sm.extend([True,True])
        for i in (0,div):
            b0=stride*j+i
            face=(b0,b0+stride,b0+stride+sub,b0+sub)
            f.append(face if not i else face[::-1]);ma.append(lining);sm.append(False)
    for i in range(div):
        for j in (0,ng):
            b0=stride*j+i
            face=(b0,b0+1,b0+1+sub,b0+sub)
            f.append(face if j else face[::-1]);ma.append(lining);sm.append(False)
    g.add(vs,f,coat,sm)
    g.idx=[g.slot(m) for m in ma]
    return g
def socket(g,at,rotat,missing=True):
    # structural mounting plate and an actual recessed empty square keyway with matching loose lug
    def p(x,y,z):return V(at)+rotat@V((x,y,z))
    def cb(x,y,z,w,d,h,m):g.box(p(x,y,z),(w,d,h),m,rotat)
    cb(0,-.166,0,.229,.13,.247,'iron')
    cb(0,-.237,0,.265,.032,.255,'gasket')
    cb(0,-.257,0,.274,.026,.264,'zinc')
    for x in (-.108,.108):
        for z in (-.102,.102):
            g.cyl(p(x,-.272,z),p(x,-.277,z),.021,'satin',18)
            g.cyl(p(x,-.277,z),p(x,-.291,z),.016,'iron',6,sm=False)
    cb(0,-.276,0,.139,.01,.124,'gasket')
    for k in (-1,1):
        cb(.077*k,-.329,0,.024,.115,.166,'enamel2')
        cb(0,-.329,.07*k,.134,.115,.026,'enamel2')
        cb(.063*k,-.324,0,.006,.102,.119,'rubber')
        cb(0,-.324,.056*k,.122,.102,.005,'rubber')
        cb(.077*k,-.391,0,.025,.015,.17,'enamel')
        cb(0,-.391,.071*k,.131,.015,.026,'enamel')
    if not missing:
        cb(0,-.434,0,.116,.19,.099,'zinc')
        g.cyl(p(0,-.48,0),p(0,-.584,0),.084,'iron',24)
        g.cyl(p(0,-.565,0),p(0,-.625,0),.11,'enamel',24)
    for k in (-1,1):
        g.cyl(p(k*.088,-.337,0),p(k*.094,-.337,0),.021,'satin',12)
        g.cyl(p(k*.093,-.337,0),p(k*.096,-.337,0),.015,'rubber',12)
def standard(at,angle,n=7,isopen=False):
    M=RZ(angle)
    def p(x,y,z):return V(at)+M@V((x,y,z))
    layer('P-%02d  %s'%(n,'开放接头 · 样树' if isopen else '闭合外壳'),trees)
    box('P-%02d · 预制基座'%n,p(0,0,.461),(1.197,1.197,.196),'concrete',.034,angle)
    collar(at,angle,.576,n)
    g=Geo()
    g.disk((0,0,1.22),.155,1.171,'zinc',48)
    for z in (.772,.841,1.502,1.593):
        g.disk((0,0,z),.175,.046,'iron',48)
        g.hoop((0,0,z+.02),.169,.007,'satin',n=50)
    for z in (.796,1.576):
        g.disk((0,0,z),.288,.027,'paint',48)
        g.hoop((0,0,z-.021),.264,.009,'gasket',n=56)
        for ii in range(10):
            g.disk(polar(tau*ii/10,.237)+Z*(z+.015),.014,.016,'satin',6)
    if isopen:
        for i in range(4):
            g.disk((0,0,1.419+.016*i),.157,.009,'sun' if i%2==0 else 'iron',54)
        socket(g,(0,0,1.167),RZ(.311)@RX(-.072))
        for s in (-1,1):
            for z in (.861,1.18,1.506):
                g.box((s*.256,-.121,z),(.052,.042,.089),'satin',-.23*s)
                g.cyl((s*.261,-.14,z),(s*.26,-.157,z),.013,'iron',8)
    g.obj('P-%02d · 钢管主芯与方插口'%n,.0028,at,angle)
    startA=.365
    sleeve(.731,1.691,-startA,pi+startA,div=87).obj('半模 A · 固定背壳',loc=at,r=angle)
    if not isopen:sleeve(.731,1.691,pi+startA+.01,tau-startA-.01).obj('半模 B · 前盖',loc=at,r=angle)
    g=Geo()
    for z in (.733,1.622,1.682):
        g.disk((0,0,z),.335 if z<1 else .324,.043,'satin' if z!=1.622 else 'iron',60)
    g.cyl((0,0,1.592),(0,0,1.68),.306,'rubber',48)
    g.disk((0,0,1.659),.321,.033,'paint',68)
    g.box((0,-.32,1.655),(.089,.036,.062),'satin')
    for x in (-.028,.028):g.cyl((x,-.336,1.655),(x,-.347,1.655),.009,'iron',6)
    g.obj('P-%02d · 不锈钢卡箍'%n,.0022,at,angle)
    for j in range(2):
        sleeve(1.689,2.626,pi*j-.78+.005,pi*(j+1)-.78-.005,div=64).obj('P-%02d · 树皮上盖'%n,loc=at,r=angle)
    g=Geo();g.disk((0,0,2.617),.304,.044,'paint',42)
    g.hoop((0,0,2.61),.306,.008,'satin')
    for j in range(5):
        q=RZ(j*tau/5-.064)
        g.cyl(q@V((0,-.16,2.42)),q@V((0,-.394,2.501)),.118,'iron',18,.103)
        g.cyl(q@V((0,-.301,2.48)),q@V((0,-.337,2.49)),.126,'enamel',24)
        g.cyl(q@V((0,-.363,2.493)),q@V((0,-.451,2.53)),.122,'bark',20,.112)
    g.obj('P-%02d · 分枝接头'%n,.0024,at,angle)
    microtag(p(0,-.329,1.873),angle,n)
standard(heroXY,yaw,7,True)
for i,at in enumerate(((18.866,4.417,0),(25.053,3.797,0),(13.201,10.21,0),(20.501,9.87,0),(28.238,12.21,0),(25.43,16.73,0),(33.68,5.28,0))):
    standard(V(at),.157*i-.054,i+8,False)
layer('P-07  拆下的树皮与替换枝',trees)
# Freestanding removed panel to the left of the socket, interior faces the path.
loose=sleeve(.731,1.691,pi+.375,tau-.375,div=69)
for s in (-1,1):
    for z in (.861,1.18,1.506):
        loose.box((s*.246,-.147,z),(.061,.023,.074),'satin',s*.373)
        loose.cyl((s*.249,-.137,z),(s*.249,-.121,z),.012,'iron',10)
# Place edge along the plinth. Panel slides into soil, with the resin face visible.
Rm=RZ(pi-.51)@RX(.50)
loose.obj('P-07B · 卸下的弧面树皮',loc=nearp((-.766,-.451,.48))-Ar@Rm@V((0,-.13,.731)),r=Ar@Rm)
# Branch with a rectangular lug, dowel hole, clamp and locking tabs lying beside the cladding
g=Geo()
# A real hollow, cross-drilled rectangular tube, legible in untextured mode.
for k in (-1,1):
    g.box((0,-.069,k*.0465),(.117,.273,.011),'zinc')
    oy=-.132;holes=36
    outline=[];bore=[]
    for j in range(holes):
        pts=[(-.2055,-.041),(.0675,-.041),(.0675,.041),(-.2055,.041)]
        side=j//9;u=(j%9)/9
        y,z=mix(V(pts[side]),V(pts[(side+1)%4]),u)
        outline.append((y,z))
        a=5*pi/4+tau*j/holes
        bore.append((oy+.0185*cos(a),.0185*sin(a)))
    vs=[(k*x,y,z)for x in (.0585,.0475)for profile in (outline,bore)for y,z in profile]
    ff=[]
    for j in range(holes):
        m=(j+1)%holes;n=holes
        ff.extend([(j,m,m+n,j+n),(j+3*n,m+3*n,m+2*n,j+2*n),
            (j+n,m+n,m+3*n,j+3*n),(j+2*n,m+2*n,m,j)])
    g.add(vs,ff if k==1 else [f[::-1] for f in ff],'zinc')
g.box((0,.043,0),(.096,.02,.083),'gasket')
g.box((0,.069,0),(.167,.036,.155),'iron')
g.cyl((0,.08,0),(0,.171,0),.105,'enamel2',36,.107)
g.cyl((0,.114,0),(0,.14,0),.109,'enamel',32)
g.hoop((0,.187,0),.091,.016,'zinc',Y)
g.cyl((0,.141,0),(0,.26,0),.088,'iron',30)
g.path(spline([(0,.217,0),(.04,.406,0),(.12,.72,.02),(.03,1.165,.027),(.164,1.606,.021)],6),[.089*(1-i/33) for i in range(25)],'bark',18)
for i in range(3):
    g.path([(.117,.677+i*.202,0),(-.051,.926+i*.211,.061),(-.25,1.22+i*.189,.126)],[.043,.025,.012],'twig',10)
bRoot=nearp((.694,-.556,.55));Br=Ar@RZ(-.927)
g.obj('P-07 · 拆下的树枝、插芯与销孔',.0017,bRoot,Br)
