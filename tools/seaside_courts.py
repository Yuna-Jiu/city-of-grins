"""Two small pockets on the existing street lots. All dimensions in metres."""
from math import atan2, cos, sin, pi, tau
from central_arcade import (Frame, positions, disk, tube, stroke, arc, star, SIDES,
                            CREAM, MILK, CORAL, BRICK, GOLD, TEAL, MINT, OCEAN, AZURE, INK)
from central_banks import seat, trough
from upper_furnishings import awning, BRONZE, STEEL, LIMESTONE

RUBBER, CHROME, RED, SEAM = 'p263139', 'bbbc9b9', 'ed73234', 'e873530'


def air_pump(g, k):
    """Bakelite gauge with a coiled hose hung on the outboard side."""
    g.box(0,.14,0,.86,.17,.75,STEEL,r=.16)
    g.box(0,.27,0,.74,1.31,.65,RED,r=.15)
    g.box(0,.34,.304,.44,1.08,.064,SEAM,r=.031)
    g.box(0,.39,.341,.383,.98,.023,CORAL)
    for y in (.48,.545,.61,.675):
        g.box(0,y,.359,.28,.027,.025,SEAM)
    g.box(0,1.22,0,.79,.084,.71,CHROME,r=.135)
    for z,r,d,c in ((0,.488,.59,BRICK),(.29,.442,.077,CHROME),
                    (.333,.391,.034,INK),(.353,.36,.015,MILK)):
        disk(g,0,1.687,z,r,d,c,32)
    for j,a in enumerate(positions(-.21*pi,1.21*pi,21)):
        r=.234 if j%5==0 else .272
        tube(g,(r*cos(a),1.687+r*sin(a),.369),
             (.309*cos(a),1.687+.309*sin(a),.369),.011,RED if j<4 else INK,5)
    tube(g,(0,1.687,.381),(k*.149,1.892,.381),.018,RED)
    disk(g,0,1.687,.391,.043,.024,BRONZE,12)
    g.label('AIR',0,1.542,.378,.251,.096,INK)
    for y in (.854,1.08):
        g.box(0,y,.372,.32,.031,.032,GOLD,r=.014)
    star(g,0,.98,.38,.086,MILK)
    tube(g,(k*.34,1.45,0),(k*.76,1.45,0),.044,CHROME)
    tube(g,(k*.74,1.45,-.18),(k*.74,1.45,.26),.06,STEEL)
    line=[(k*.34,1.14,.05),(k*.519,1.139,.13)]
    for a in positions(pi*.85,pi*5.32,62):
        line.append((k*(.74+.216*cos(a)),.963+.554*sin(a),.138+.021*a))
    stroke(g,line,.026,RUBBER,6)
    tube(g,line[-1],(k*.49,.87,.437),.037,CHROME)
    tube(g,(k*.49,.87,.437),(k*.424,.938,.432),.033,INK)


def service_island(world):
    g=Frame(world,-46.66,-275.3,pi/2,2)
    g.box(0,-.024,0,5.76,.168,1.82,LIMESTONE,r=.78)
    g.ring(0,.147,0,5.69,1.76,.761,.122,GOLD)
    for k in SIDES:
        air_pump(Frame(g,k*1.214,.04),k)
        g.box(k*1.45,-.07,.057,1.42,2.22,.806,None,True)
        g.post(k*2.421,0,.107,.14,.789,STEEL,True)
        g.post(k*2.421,0,.113,.63,.13,GOLD)
        g.post(k*2.421,0,.126,.92,.069,CHROME)
        g.box(k*.37,.141,-.43,.151,2.89,.226,RED,r=.053)
        tube(g,(k*.37,2.05,-.43),(k*1.87,2.748,-.43),.073,STEEL)
    g.box(0,0,-.405,.914,2.81,.358,None,True)
    g.box(0,.129,-.438,.652,2.62,.14,CREAM)
    for y,w,d,h,c in ((2.67,5.97,2.18,.092,RED),(2.754,6.15,2.32,.11,MILK),
                      (2.861,6.19,2.36,.195,RED),(3.051,6.08,2.28,.061,GOLD),
                      (3.103,5.9,2.13,.076,CREAM)):
        g.box(0,y,0,w,h,d,c,r=d*.484)
    for k in SIDES:
        g.box(0,3.029,k*1.076,2.54,.328,.174,RED,r=.054)
        face=Frame(g,0,.173*k,0 if k==1 else pi)
        disk(face,0,3.35,1.026,.737,.211,RED,36)
        disk(face,0,3.35,1.141,.652,.032,MILK,36)
        disk(face,0,3.35,1.163,.582,.025,TEAL,36)
        face.label('免费',0,3.561,1.19,.625,.233,MILK)
        face.label('充气',0,3.226,1.19,.792,.317,MILK)
        for side in SIDES:
            for j in range(3):
                face.box(side*(1.178-.081*j),3.036+.113*j,.995,1.06-.15*j,.048,.121,GOLD)
    # The riverside seats share a frame with the pumps, clear of the crossing.
    seat(world,-45.29,302.9,pi/2,OCEAN)
    g=Frame(world,-45.29,-302.9,pi/2,2)
    for k in SIDES:
        g.post(1.65*k,-.367,.086,0,2.86,STEEL,True)
        g.post(1.65*k,-.367,.158,0,.346,TEAL)
        g.post(1.65*k,-.367,.117,2.71,.198,GOLD)
    g.box(0,2.67,-.37,3.57,.177,.17,OCEAN,r=.074)
    awning(g,0,-.438,3.91,3.034,1.965,'pdb4933')
    trough(world,-45.27,305.96,pi/2,2.36,TEAL,1)


def buoy(g,x,y,z):
    # Four white canvas straps wrap all the way round the cork float.
    def at(i,j):
        a,b=i*tau/32,j*tau/10
        radius=.407+.109*cos(b)
        return (x+radius*cos(a),y+radius*sin(a),z+.109*sin(b))
    for i in range(32):
        for j in range(10):
            g.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],
                   MILK if i%8 in (3,4) else RED)
    stroke(g,[(x+.561*cos(a),y+.561*sin(a),z) for a in positions(0,tau,33)],.016,'wbd854c',5)
    for a in positions(pi/4,pi*1.75,4):
        tube(g,(x+.483*cos(a),y+.483*sin(a),z),(x+.58*cos(a),y+.58*sin(a),z),.028,CREAM)


def lockers(g):
    for k in SIDES:
        bank=Frame(g,k*4.305,.04)
        bank.box(0,.025,.49,5.07,2.215,.98,OCEAN,True,r=.106)
        bank.box(0,.094,.52,5.153,.146,1.078,CREAM,r=.093)
        for j,x in enumerate(positions(-2.12,2.12,7)):
            col=(AZURE,TEAL,MINT,'ef5ae3b',CORAL,'ef8845a',TEAL)[(j+(k+1))%7]
            bank.box(x,.259,1.016,.687,1.934,.125,col,r=.041)
            for y in (.406,.483,.56,1.956,2.033,2.11):
                bank.box(x,y,1.087,.386,.032,.023,OCEAN)
            bank.box(x,1.595,1.087,.308,.183,.024,MILK,r=.011)
            bank.label('%02d'%(j+1+7*(k+1)//2),x,1.689,1.111,.189,.118,INK)
            bank.box(x+.216,.999,1.088,.091,.261,.041,STEEL,r=.019)
            disk(bank,x+.216,1.133,1.14,.048,.081,GOLD,10)
        bank.box(0,2.218,.538,5.196,.154,1.169,MILK,r=.123)
        bank.box(0,2.362,.519,5.269,.086,1.237,TEAL,r=.159)
        awning(bank,0,.003,5.79,3.649,2.18,'p209d9c')
        for u in SIDES:
            bank.post(u*2.728,1.954,.06,.01,3.098,TEAL,True)
            bank.post(u*2.728,1.954,.116,.002,.268,STEEL)
            bank.post(u*2.728,1.954,.084,2.763,.13,GOLD)
        bench=Frame(bank,0,2.964)
        for u in SIDES:
            bench.box(u*1.29,.003,0,.192,.441,.559,TEAL,r=.067)
        for j in range(4):
            bench.box(0,.421,j*.149-.2235,3.321,.087,.132,'wbb7341',r=.034)
        bench.box(0,0,0,3.32,.509,.599,None,True)
    g.box(0,.029,.131,2.793,2.733,.237,'p75c9c4',True,r=.111)
    for x in (-.622,.622):
        tube(g,(x,2.11,.235),(x,2.11,.631),.045,BRONZE)
        buoy(g,x,1.72,.442)
    for j in range(5):
        g.box(0,.369+j*.112,.284,2.665,.091,.064,'wbf7a42')
    g.box(0,2.52,.217,2.952,.69,.4,OCEAN,r=.19)
    g.label('泳 具 寄 存',0,2.863,.432,2.415,.386,MILK)
    arc(g,0,3.104,.187,1.167,.075,.222,TEAL,n=26)
    disk(g,0,3.503,.228,.363,.117,GOLD)
    for a in positions(.2,pi-.2,9):
        tube(g,(.553*cos(a),3.503+.553*sin(a),.226),(.72*cos(a),3.503+.72*sin(a),.226),.033,GOLD)


def dress_courts(lot,root):
    if lot.i not in (1,14):
        return
    x,y,z=root['translation']
    qx,qy,qz,qw=root['rotation']
    assert abs(qx)+abs(qz)<.001
    yaw=2*atan2(qy,qw)
    world=Frame(lot,-x*cos(yaw)+z*sin(yaw),-z*cos(yaw)-x*sin(yaw),-yaw,-y)
    if lot.i==14:
        service_island(world)
    else:
        lockers(Frame(lot,0,-10.04,pi))
        seat(world,-118.82,209.2,pi/2,TEAL)
        for n,variant in ((206.31,0),(212.09,1)):
            trough(world,-118.82,n,pi/2,2.179,TEAL,variant)
