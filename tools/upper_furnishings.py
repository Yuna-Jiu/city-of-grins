"""Furniture and handrails on the circuit around the dam. Plan is east / north."""
from math import pi, cos, sin, tau
from central_arcade import (Frame, disk, star, oval, tube, stroke, positions, SIDES, CREAM,
    TEAL, FOAM, BRICK, OCEAN, GOLD, LAMP, MILK, WINE, MINT, CORAL)
from central_banks import grade, site, seat, trough

BRONZE, STEEL, LIMESTONE, OAK = 'ba47643','b2b535a','se7d8b9','wa56642'
CANVAS, CREAM2, ROSE, BLUE, DARK = 'pc94a39','pfaeccd','ef36143','e3979a2','e163e4c'


def close_rail(world,s):
    # The old bridge at 616 m moved to 603.5 m. Link the surviving posts.
    a,b=(-6.647,-7.305) if s<0 else (6.358,6.08)
    pts=[(a,613.27),((-6.917 if s<0 else 6.214),616.),(b,618.73)]
    mid=site(world,*pts[1],10.)
    mid.post(0,0,.083,0,1.026,OCEAN,True,12)
    mid.post(0,0,.133,.038,.203,STEEL)
    mid.post(0,0,.104,.24,.074,MILK)
    mid.post(0,0,.089,.922,.086,GOLD)
    oval(mid,0,1.05,0,.089,.092,.089,MILK,12,6)
    for (x,n),(u,v) in zip(pts,pts[1:]):
        world.span((x,-n),(u,-v),10.,1.03,.105,None,True)
        world.span((x,-n),(u,-v),10.002,.111,.235,LIMESTONE)
        for h,r,c in ((.407,.016,STEEL),(.683,.016,STEEL),(.967,.048,MILK)):
            tube(world,(x,h+10,-n),(u,h+10,-v),r,c)
    # Span from the last complete towpath posts to the four lamp bases.
    # The apron rises on two axes. The old level returns crossed its face.
    lip=-7.673 if s<0 else 6.751
    for k,ax,n in ((-1,-6.875 if s<0 else 7.052,599.413),
                   (1,-6.568 if s<0 else 6.714,606.343)):
        tip=603.5+2.384*k
        # Full-depth ashlar skewback under the projecting bridge girder.
        center=lip-s*(.33 if s<0 else .23)
        w=1.86 if s<0 else 1.46
        world.box(center,7.19,-tip,w,2.435,.928,'s9e9789',r=.095)
        for y in (7.82,8.28,8.74,9.2):
            world.box(center,y,-tip,w+.034,.051,.964,'s807d71',r=.113)
        world.box(center,9.279,-tip,w+.109,.165,1.04,'sc1b59c',r=.11)
        # Sloping coping is continuous across the shoulder and the wing wall.
        # Its inside edge stays outside the first timber strip.
        px=lip+s*.079
        sill=grade(n)+.135
        # A square cap under the existing round post closes the mitre
        # between the narrow sloping parapet and the wider river coping.
        world.box(ax,-.51+sill,-n,.427,.395,.439,'sc8bda7',r=.041)
        world.box(ax,sill-.141,-n,.498,.123,.486,LIMESTONE,r=.043)
        pts=[(ax,n,sill),(px,tip,10.17)]
        if k<0:
            # Splay out to the towpath. Carry the wing right to the coping
            # so that no sunken triangle of promenade peeks out over the water.
            pts.insert(1,((ax+px)*.5,600.218,9.543))
            edge=-6.49 if s<0 else 6.646
            apron=[(ax,grade(n)+.079,-n),(px,10.091,-tip),
                   (edge,9.417,-tip),(edge,grade(n)+.019,-n)]
            if s>0:
                apron.reverse()
            world.loft([(u,7.32,v) for u,h,v in apron],apron,'sc8bda7')
        elif s<0:
            pts.insert(1,(-7.205,606.202,9.997))
        for x,z,y in pts[1:-1]:
            world.post(x,-z,.111,y-.162,.372,STEEL,sides=12)
            world.post(x,-z,.063,y+.142,.749,OCEAN,sides=12)
            world.post(x,-z,.081,y+.771,.091,BRONZE)
            oval(world,x,y+.909,-z,.091,.1,.091,MILK,12,6)
        for (x,z,y),(u,t,h) in zip(pts,pts[1:]):
            dx,dn=u-x,t-z
            length=(dx*dx+dn*dn)**.5
            def section(width,lower,upper,paint,body=False):
                def row(i,j):
                    a,b,c=((x,z,y),(u,t,h))[i]
                    return (a+j*width*dn/length,c,-b+j*width*dx/length)
                corners=[row(i,j) for i,j in ((0,-1),(1,-1),(1,1),(0,1))]
                def at(d):
                    return [(a,b+d,c) for a,b,c in corners]
                world.loft(at(lower),at(upper),paint,body)
            section(.143,-1.332,-.057,'sbaaf98')
            section(.172,-.118,.008,LIMESTONE)
            section(.102,-.12,.87,None,True)
            for dy,r,col in ((.227,.024,STEEL),(.467,.024,STEEL),(.841,.053,MILK)):
                tube(world,(x,y+dy,-z),(u,h+dy,-t),r,col)
        # Sleeve where the shoulder meets the existing incandescent post.
        world.post(lip,-tip,.157,10.117,.171,STEEL,sides=16)
        world.post(lip,-tip,.169,10.255,.047,BRONZE,sides=16)


def bridge_shoe(world,s):
    # A bevelled sill follows both the crossfall of the street and the
    # first board of the ramp. Its collision remains that of the ramp.
    lip=-.461+s*11.594
    def at(d,n,h):
        y=grade(n)+.026
        return (lip+s*d, y+(10.036-y)*max(0,-d/4.4)+h, -n)
    for a,b,dy,paint in ((-.163,-.126,.018,BRONZE),(-.126,.082,.015,'w865338'),
                         (.082,.145,.016,BRONZE),(.145,.18,.006,STEEL)):
        top=[at(d,n,dy) for d,n in ((a,605.878),(b,605.878),(b,601.122),(a,601.122))]
        if s<0:
            top.reverse()
        world.loft([(x,y-.069,z) for x,y,z in top],top,paint)
    for n in positions(601.32,605.68,11):
        x,y,z=at(-.06,n,.011)
        world.post(x,z,.023,y,.009,BRONZE,sides=8)


def clock_face(g,x,y,z,r):
    for d,k,h,col in ((0,1,.17,STEEL),(.084,.93,.061,BRONZE),(.117,.83,.026,CREAM2)):
        disk(g,x,y,z+d,k*r,h,col,36)
    for i in range(12):
        a=tau*i/12
        tube(g,(x+.58*r*cos(a),y+.58*r*sin(a),z+.134),
             (x+.75*r*cos(a),y+.75*r*sin(a),z+.134),.017 if i%3==0 else .011,DARK,6)
    for a,u in ((2.65,.417),(.529,.62)):
        tube(g,(x,y,z+.151),(x+r*u*cos(a),y+r*u*sin(a),z+.151),.019,DARK)
    disk(g,x,y,z+.16,.043,.035,BRICK,12)


def arcade_seat(world,x,n,yaw,w,trim,bridge=False):
    """A light cast-iron arcade with a clerestory and sheet copper rolled eaves."""
    g=site(world,x,n,grade(n),yaw)
    half=w*.5
    # Low runs of seating keep a gap in the middle. Their feet bed into the slope.
    for k in SIDES:
        t=k*(half-.39)
        base=grade(n+t*sin(yaw)+.394*cos(yaw))-grade(n)
        for r,y,h,c in ((.176,base-.19,.41,LIMESTONE),(.14,base+.219,.22,trim),
                        (.097,base+.406,2.16-base,trim),(.131,2.41,.114,BRONZE),
                        (.177,2.52,.14,trim)):
            g.post(t,-.394,r,y,h,c,sides=12)
        g.box(t,base-.095,-.394,.273,2.75-base,.273,None,True)
        for dir in SIDES:
            dist=1.49 if dir>0 else .831
            arm=[(t,2.025+.619*sin(a),-.394+dir*dist*(1-cos(a))) for a in positions(0,pi/2,9)]
            stroke(g,arm,.041,trim)
            tube(g,arm[3],(t,2.652,-.394+dir*.165),.022,BRONZE)
            tube(g,(t,2.634,-.394),(t,2.634,-.394+dist*dir),.061,trim)
        tube(g,(t,2.625,.813),(t,2.186,.813),.026,BRONZE)
        oval(g,t,2.102,.813,.145,.17,.145,LAMP,12,6)
        g.post(t,.813,.181,2.223,.075,trim,top=.061)
        u=k*(half-.39)*.5
        seat(world,x+u*cos(yaw),n+u*sin(yaw),yaw,trim)
    for h,dep,col in ((.934,.061,trim),(1.185,.036,BRONZE),(2.399,.074,trim),(2.624,.078,trim)):
        g.box(0,h,-.414,w-.78,dep,.081,col)
    for u in positions(.39-half,half-.39,7)[1:-1]:
        g.box(u,1.16,-.413,.038,1.235,.048,BRONZE)
    # One-sided transparent panes avoid doubling the opacity of the glass.
    g.face([(-half+.39,1.197,-.423),(half-.39,1.197,-.423),
            (half-.39,2.41,-.423),(-half+.39,2.41,-.423)],'tb1d7cc')
    g.box(0,.132,-.414,w-.78,2.249,.089,None,True)
    for k in SIDES:
        g.box(0,2.596,k*1.235,w,.164,.115,trim)
        g.box(0,2.688,k*1.299,w+.036,.041,.059,BRONZE)
    # Raised central skylight. Edge segments are rolled to a shallower pitch.
    profile=[(-1.3,2.712),(-1.15,2.817),(-.71,2.989),(-.565,3.091),
             (-.525,3.246),(0,3.316),(.525,3.246),(.565,3.091),(.71,2.989),
             (1.15,2.817),(1.30,2.712)]
    for j,((v,y),(t,h)) in enumerate(zip(profile,profile[1:])):
        under=[(-half,y-.048,v),(half,y-.048,v),(half,h-.048,t),(-half,h-.048,t)]
        if j in (4,5):
            g.face(under[::-1],'ta3d1cd')
        else:
            g.loft(under,[(x,u+.048,z) for x,u,z in under],trim if j not in (3,6) else BRONZE)
    for u in positions(-half,half,9):
        stroke(g,[(u,y+.007,v) for v,y in profile],.031,BRONZE if abs(u)>half-.1 else STEEL,6)
    tube(g,(-half,3.331,0),(half,3.331,0),.044,trim)
    if bridge:
        for k in SIDES:
            f=Frame(g,k*(half+.042),0,k*pi/2)
            f.box(0,2.644,0,2.49,.11,.101,trim)
            clock_face(f,0,3.238,.044,.52)
        g.box(0,2.286,1.312,3.29,.648,.124,DARK,r=.059)
        for k in SIDES:
            g.box(0,2.588+.286*k,1.381,3.16,.026,.021,BRONZE)
            star(g,k*1.324,2.609,1.397,.116,GOLD,points=4)
        g.label("山 涧 桥",0,2.613,1.403,2.047,.4,CREAM)

def glass_case(world,x,n,yaw,w,theme):
    """Shallow display cases with a level cornice and individually bedded feet."""
    g=site(world,x,n,grade(n),yaw)
    half=w*.5
    body,trim,caption={
        'marble':(WINE,'eae4232','弹 珠 博 物 馆'),
        'print':('e184966',TEAL,'城 市 明 信 片'),
        'club':('e672b3c',WINE,'今 夜  好 运')
    }[theme]
    sill=.561+.07*abs(w*sin(yaw))
    height=sill+1.941
    g.box(0,-.65,0,w,height+.65,.796,None,True)
    for k in SIDES:
        u=k*(half-.318)
        base=grade(n+u*sin(yaw))-grade(n)
        g.box(u,base-.16,0,.595,sill-base+.165,.768,LIMESTONE,r=.109)
        g.box(u,base+.079,0,.626,.091,.804,BRONZE,r=.08)
    for h,t,d,col in ((sill-.144,.178,.941,body),(sill+.035,.069,.958,BRONZE),
                      (height-.263,.377,.923,body),(height+.115,.063,1.018,BRONZE),
                      (height+.179,.102,1.114,trim)):
        g.box(0,h,0,w+.137,t,d,col,r=.111)
    g.box(0,sill+.09,-.359,w-.057,1.63,.083,DARK,r=.035)
    g.box(0,sill+.107,.004,w-.07,.039,.801,OAK)
    for u in (-half,half):
        g.box(u,sill,0,.101,1.76,.907,trim,r=.049)
        g.box(u,sill+.063,.467,.072,1.686,.064,BRONZE)
        g.post(u,0,.083,height+.235,.147,BRONZE,top=.041)
        oval(g,u,height+.405,0,.077,.1,.077,GOLD,10,5)
    g.face([(-half,sill,.409),(half,sill,.409),(half,height-.2,.409),(-half,height-.2,.409)],'tbce2d6')
    g.label(caption,0,height-.075,.485,min(w-.19,2.6),.247,CREAM)
    for k in SIDES:
        if w>4.1:
            star(g,k*(half-.355),height-.075,.481,.128,GOLD,points=4)
            g.box(k*(half+1.02)/2,height-.115,.486,(half-1.98)*.62,.031,.016,BRONZE)
    if theme=='marble':
        for j in range(2):
            pts=[]
            for i in range(41):
                u=(w-.27)*(i/40-.5)
                h=sill+.48+j*.716+.193*sin(u*1.684+.45)
                pts.append((u,h,-.019))
            stroke(g,pts,.038,BRONZE,7)
            for i in range(2+j*2,40,5):
                u,h,_=pts[i]
                r=.163+.024*((i+j)%4)
                col=(ROSE,BLUE,MINT,GOLD,'e967acb',CORAL,TEAL)[(i+2*j)%7]
                oval(g,u,h+r+.018,0,r,r,r,col,16,9)
                oval(g,u-r*.32,h+r*1.46,r*.853,.042,.049,.021,MILK,8,4)
                tube(g,(u,h,-.02),(u,h,-.339),.022,BRONZE)
    elif theme=='print':
        # Tiny lithographs echo the red sun and two spires across the reservoir.
        for j in range(3):
            y=sill+.234+j*.485
            g.box(0,y-.065,.055,w-.151,.052,.442,OAK)
            for i,u in enumerate(positions(-half+.453,half-.453,7)):
                f=Frame(g,u,.183,0,y)
                f.box(0,-.042,0,.574,.453,.062,CREAM)
                f.box(0,.029,.038,.51,.348,.022,(FOAM,'pf3ab83','p7aacc9')[(j+i)%3])
                disk(f,.093,.269,.058,.081,.01,(ROSE,GOLD,WINE)[(i+j)%3],12)
                f.box(0,.034,.073,.506,.075,.027,(TEAL,BLUE,DARK)[(i+j)%3])
                for t in (-.124,-.043):
                    f.profile([(t-.032,.085),(t+.032,.085),(t,.299)],.08,.023,CREAM2)
            g.box(0,y+.019,.31,w-.14,.034,.037,BRONZE)
    else:
        for dy,r,col in ((.93,.632,BRONZE),(.942,.569,WINE)):
            disk(g,0,sill+dy,.018 if col==BRONZE else .06,r,.05,col,32)
        for i in range(16):
            a=tau*i/16
            disk(g,.48*cos(a),sill+.936+.48*sin(a),.104,.036,.038,CREAM,8)
        for k in SIDES:
            g.profile([(0,sill+.476),(.31*k,sill+.94),(0,sill+1.395)],.112,.031,GOLD)
        star(g,0,sill+.938,.138,.213,CREAM2,points=4)
        for x in (-.677,.677):
            for y in (.263,1.527):
                star(g,x,sill+y,.295,.108,BRONZE,points=4)


def awning(g,x,z,w,h,depth,dye):
    """Canvas in sewn gores with a scalloped valance."""
    count=2*round(w/.81)+1
    step=w/count
    for i in range(count):
        col=dye if i%2==0 else CREAM2
        u=x-w/2+i*step
        for a,b in zip((0,.29,.66),(.29,.66,1)):
            lo=[(t,h-.526*v**1.6,z+depth*v) for t,v in ((u,a),(u+step,a),(u+step,b),(u,b))]
            g.loft(lo,[(t,y+.041,d) for t,y,d in lo],col)
        v=z+depth
        lip=[(u+step*(.5+.5*cos(a)),h-.663+.115*sin(a)) for a in positions(pi,2*pi,7)]
        g.profile(lip+[(u+step,h-.52),(u,h-.52)],v,.042,col)
    for k in SIDES:
        u=x+k*(w*.5-.079)
        tube(g,(u,h-.98,z),(u,h-.55,z+depth-.025),.033,BRONZE)
        tube(g,(u,h-.98,z),(u,h,z),.038,STEEL)
    tube(g,(x-w*.5,h-.541,z+depth-.079),(x+w*.5,h-.541,z+depth-.079),.048,STEEL)


def east_windows(world):
    from central_banks import from_arcade, ARCADE, BOOK_SHIFT, BOOK_SPAN
    from central_arcade import token
    # Concentric coin and pin lights mounted on the existing shutter guides.
    front=site(world,*ARCADE,2,-pi/4)
    for x in (-7.119,6.265):
        for k in SIDES:
            for i in range(3):
                u=x+k*(.876+i*.246)
                front.box(u,1.693+.112*i,7.221,.13,.89-.224*i,.102,
                          (GOLD,ROSE,CREAM2)[i],r=.041)
        disk(front,x,2.135,7.218,.794,.103,DARK,36)
        token(front,x,2.135,7.358,.634)
        for a in positions(0,tau*15/16,16):
            disk(front,x+.718*cos(a),2.135+.718*sin(a),7.293,.031,.052,LAMP,8)
    # The notice stand is in the first two bays, clear of the side gallery.
    base=from_arcade(-6.6-BOOK_SHIFT,-8.7-BOOK_SPAN)
    lib=site(world,*base,2,-pi/4)
    f=Frame(lib,-9.94,6.,-pi/2)
    f.box(0,-.05,0,3.42,1.968,.692,None,True)
    for k in SIDES:
        f.box(k*1.414,0,0,.211,2.255,.478,DARK,r=.062)
        f.box(k*1.414,.013,0,.323,.27,.631,LIMESTONE,r=.098)
    f.box(0,.283,-.172,3.133,1.777,.232,OAK)
    for i in range(3):
        y=.394+i*.498
        f.box(0,y,0,3.346,.091,.711,'w8c5138',r=.071)
        f.box(0,y+.104,.323,3.247,.051,.042,BRONZE)
        for j,u in enumerate(positions(-1.372,1.372,8)):
            col=(BRICK,BLUE,CREAM2,TEAL,'peda347',WINE)[(j+i*2)%6]
            f.box(u,y+.091,.11,.332,.399,.212,col)
            f.box(u,y+.112,.224,.308,.047,.019,CREAM)
            if (j+i)%2:
                f.box(u,y+.209,.228,.048,.222,.016,CREAM)
            else:
                disk(f,u,y+.318,.234,.085,.019,GOLD if j%3 else DARK,10)
    f.box(0,1.907,0,3.418,.403,.76,DARK,r=.084)
    f.box(0,2.304,0,3.514,.069,.885,BRONZE,r=.061)
    f.label("赛 书 图 书 馆",0,2.106,.401,2.196,.225,CREAM)
    awning(f,0,-.919,3.659,3.189,1.745,'pc9782d')
    for z in (2.,10.,14.):
        x,_,v=lib.point(-9.944,0,z)
        if z==10:
            seat(world,x,-v,-pi*.75,BRONZE)
        else:
            trough(world,x,-v,-pi*.75,3.115,BRONZE,2)


def fit_walk(world,side):
    close_rail(world,side)
    bridge_shoe(world,side)
    if side<0:
        arcade_seat(world,-22.33,606.34,0,6.88,TEAL,True)
        arcade_seat(world,-88.86,535.71,pi/2,7.46,TEAL)
        glass_case(world,-44.22,599.09,.102,4.89,'print')
        glass_case(world,-95.06,570.76,pi/4,1.877,'club')
        trough(world,-27.11,606.59,.07,2.76,BRICK,3)
        for x,n,yaw,w,d,indices,col in (
              (-44.31,605.77,.102,24.63,8.45,(0,1,3,4),TEAL),
              (-68.53,601.9,.26,16.88,8.3,(0,1,2,3),CANVAS)):
            g=site(world,x,n,grade(n),yaw)
            step=w/round(w/4.8)
            for i in indices:
                awning(g,(i+.5)*step-w*.5,d/2+.205,step-.208,3.175,1.401,col)
    else:
        east_windows(world)
        glass_case(world,28.39,605.46,-pi/2,6.617,'marble')
        trough(world,24.64,609.22,-.105,3.51,BRICK,0)
        seat(world,20.33,609.39,-.105,BRICK)
