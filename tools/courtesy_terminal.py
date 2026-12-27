"""Civil Courtesy Terminal. All dynamic pieces share the local frame of lot 20."""
from math import cos, sin, pi, tau
from block_geometry import Geometry
from matchmaking_rink import tube, disk, arc, stroke

CREAM, MILK, OPAL = 'pffedc9','efff9e9','lfff0b9'
DARK, INK, SEA, TEAL = 'e124c54','e193746','e007e82','e26b3a8'
GOLD, CORAL, CHERRY, PINK = 'effb62a','ef54b39','eb42b34','pfb9079'
MINT, PEACH, SKY, GLASS = 'p9cdccc','pffb890','p93cfd4','g376775'
SLATE, ROAD, EDGE, RUBBER = 'p577079','p3b5863','pe3b477','p1b3039'
PAINT = (TEAL,CORAL,GOLD)
TRIM = (DARK,CHERRY,'ec46924')
LANES = (-3.55,0,3.55)
LINE, MARK, DECK = 2.12,3.56,3.44


def part(g,tag):
    obj=Geometry()
    g.moving[tag]=obj
    return obj


def panel(g,x,y,z,w,h,d,r,col):
    g.profile(g.outline(x,y,w,h,r),z,d,col)


def lettering(g,txt,x,y,z,w,h,col,back=False):
    g.label(txt,x,y,z,w,h,col,pi if back else 0)


def checker(g,x,y,z,w,n,depth=.028,light=MILK,dark=INK):
    step=w/n
    for j in range(n):
        for i in range(2):
            g.box(x-w/2+(j+.5)*step,y+i*step,z,step,.99*step,depth,light if (j+i)%2 else dark)


def rail(g,x1,z1,x2,z2,base,count,high=.92):
    for i in range(count+1):
        a=i/count
        x,z=x1+(x2-x1)*a,z1+(z2-z1)*a
        g.post(x,z,.041 if i%3 else .063,base,high,DARK,sides=8)
        if i%3==0:
            g.post(x,z,.077,base+high-.13,.11,GOLD,sides=10)
    for y,r,c in ((.15,.042,SEA),(.56,.026,SEA),(high,.055,CORAL)):
        tube(g,(x1,base+y,z1),(x2,base+y,z2),r,c)
    g.span((x1,z1),(x2,z2),base,high,.082,None,True)


def shell(g):
    # Three scalloped arches, with a glazed fanlight at each end.
    g.paving(CREAM,SEA)
    for j,x in enumerate((-6.62,0,6.62)):
        dye=(SEA,CORAL,SEA)[j]
        g.vault(x,0,6.65,16.92,6.48,1.76,dye,steps=24)
        for s in (-1,1):
            z=s*8.126
            def rim(k,r=1):
                a=pi*k/24
                return x+3.13*r*cos(a),6.41+1.59*r*sin(a)
            for i in range(24):
                g.profile([(x,6.405),rim(i),rim(i+1)],z,.11,GLASS if i%6<3 else 'g477e89')
                g.profile([rim(i,.9),rim(i),rim(i+1),rim(i+1,.9)],z,.25,CREAM)
            for k in range(0,25,3):
                u,v=rim(k,.93)
                tube(g,(x,6.41,z+s*.09),(u,v,z+s*.09),.043,GOLD)
            disk(g,x,6.41,z,.54,.32,dye)
            disk(g,x,6.41,z,.34,.37,OPAL)
            g.box(x,6.16,z,6.58,.29,.42,CREAM)
            g.box(x,6.18,z,6.6,.09,.47,GOLD)
        g.box(x,3.45,8.11,6.54,2.74,.24,MINT,True)
        for s in (1,2):
            g.ribbon(x,8.23 if s==1 else 7.99,6.18,3.83,2.28,5,CREAM,0 if s==1 else 2)
        # Suspended light strips keep the lane colors legible from the street.
        for dx in (-1.11,1.11):
            g.box(x+dx,5.98,-1.4,.178,.125,11.5,DARK)
            g.box(x+dx,5.94,-1.4,.126,.055,11.43,OPAL)
            for z in (-6.51,3.68):
                g.post(x+dx,z,.028,6.09,1.81,SEA,sides=8)
        g.arch(x,8.12,6.57,2.37,.69,3.38,.49,dye,CREAM)
        for i in range(17):
            a=(i+1)*pi/18
            disk(g,x+3.13*cos(a),2.4+.67*sin(a),8.4,.052,.053,OPAL,10)
    for x in (-9.93,-3.31,3.31,9.93):
        g.box(x,6.12,0,.41,.43,16.58,CREAM)
        g.box(x,6.08,0,.32,.12,16.62,SEA)
        for z in (-7.95,8.03):
            g.col(x,z,6.48,DARK,.208)
            g.post(x,z,.29,2.46,.33,GOLD,top=.38)
            g.post(x,z,.34,2.7,.57,CREAM,top=.48)
    # Exterior fascia and side portals. The crosswalk exits both sides at grade.
    g.box(0,0,-8.13,19.96,6.2,.31,MINT,True)
    g.ribbon(0,-8.286,19.29,.8,2.28,11,CREAM,2)
    for z,side in ((-7.97,0),(-8.29,2)):
        g.ribbon(0,z,19.34,3.99,1.94,12,CREAM,side)
    for s in (-1,1):
        x=s*9.96
        for z,d in ((-3.06,10.22),(6.98,2.47)):
            g.box(x,0,z,.34,6.29,d,MINT,True)
            for side in (-1,1):
                g.ribbon(x+side*.17,z,d-.31,.67,2.34,round(d/1.8),CREAM,side)
            g.box(x,.05,z,.46,.51,d,SEA)
            g.box(x,.51,z,.5,.09,d,GOLD)
        g.box(x,3.01,3.905,.36,3.25,3.76,CREAM,True)
        for side in (-1,1):
            g.ribbon(x+side*.18,0,15.7,3.86,2.18,9,CREAM,side)
        g.box(x,3.15,0,.54,.42,16.48,SEA)
        g.box(x,3.47,0,.61,.095,16.57,GOLD)
        g.cap(s*10.27,3.08,3.88,1.35,4.06,CORAL,.32,.34)
        g.box(x,2.48,3.88,.57,.44,3.73,DARK)
        g.label('庆典桥  →' if s>0 else '←  滨河步道',s*9.655,2.7,3.88,2.62,.32,MILK,-s*pi/2)
        g.label('行 人 通 道',s*10.268,2.7,3.88,2.54,.32,MILK,s*pi/2)
        for z in (2.09,5.69,-3.0):
            g.col(s*9.76,z,6.27,DARK,.145)
    g.box(0,3.07,8.22,20.45,.41,.79,CREAM,r=.29)
    g.box(0,3.13,8.22,20.52,.21,.84,CORAL,r=.33)
    g.marquee(0,5.29,8.43,14.82,1.77,DARK,'文 明 礼 让 示 范 总 站',1.41)
    for s in (-1,1):
        x=s*7.84
        for j in range(3):
            g.box(x,5.56+.29*j,8.51,2.54-j*.32,.128,.43,GOLD,r=.055)
        disk(g,x,5.96,8.85,.86,.21,CREAM)
        disk(g,x,5.96,8.974,.745,.1,CORAL)
        lettering(g,'礼' if s<0 else '让',x,5.98,9.034,1.08,.86,MILK)
    g.anchor(0,8.19,-2.6,.47)
    for x,txt in ((-6.62,'二楼  ·  观众席'),(0,'免费领票'),(6.62,'庆典桥  →')):
        panel(g,x,3.37,8.707,4.08,.68,.124,.28,CREAM)
        panel(g,x,3.37,8.783,3.94,.56,.06,.24,SEA if x else CORAL)
        lettering(g,txt,x,3.37,8.82,3.34,.408,MILK)


def stairs_and_deck(g):
    # A clear passage under the balcony. Stair visuals share a single walkable ramp.
    g.box(0,DECK-.29,6.7,19.68,.29,2.88,CREAM)
    g.face([(-9.84,DECK,8.14),(9.84,DECK,8.14),(9.84,DECK,5.26),(-9.84,DECK,5.26)],None,True)
    g.box(0,DECK-.03,6.7,19.6,.036,2.86,'pdbac80')
    g.box(0,DECK-.26,5.25,19.61,.18,.076,CORAL)
    g.box(0,DECK-.04,5.23,19.63,.062,.117,GOLD)
    g.box(-8.74,DECK-.28,.43,2.14,.28,9.69,CREAM)
    g.face([(-9.81,DECK,5.26),(-7.67,DECK,5.26),(-7.67,DECK,-4.32),(-9.81,DECK,-4.32)],None,True)
    # Share the top edge with the incline. A vertical edge here catches the
    # capsule just before its feet have reached the last tread.
    g.box(-7.62,DECK-.28,-5.31,4.39,.28,2.03,CREAM)
    g.face([(-9.815,DECK,-4.32),(-5.425,DECK,-4.32),(-5.425,DECK,-6.325),(-9.815,DECK,-6.325)],None,True)
    for x,z in ((-7.83,5.43),(-7.83,-4.54),(-7.83,.28),(8.43,5.52)):
        g.col(x,z,3.26,DARK,.14)
    for x1,x2 in ((-7.71,-4.55),(-2.55,-1),(1,2.55),(4.55,9.7)):
        rail(g,x1,5.34,x2,5.34,DECK,round((x2-x1)*2.3))
    rail(g,-7.71,-4.21,-7.71,5.3,DECK,20)
    rail(g,-9.61,-6.29,-5.51,-6.29,DECK,10)
    rail(g,-5.51,-6.29,-5.51,-4.22,DECK,5)
    x,z0,z1,w=-6.57,2.04,-4.32,2.09
    rows=21
    step=(z0-z1)/rows
    for i in range(rows):
        z=z0-step*(i+.5)
        h=(i+1)*DECK/rows
        g.box(x,.018,z,w,h-.02,step+.003,MINT)
        g.box(x,h-.056,z,w,.056,step+.005,CREAM)
        g.box(x,h-.054,z+step*.49,w,.056,.034,CORAL)
    for s in (-1,1):
        a=x+s*(w/2-.043)
        for i in range(0,rows+1,3):
            g.post(a,z0-step*i,.042,i*DECK/rows,.96,DARK)
        for y,c,r in ((.43,SEA,.029),(.96,GOLD,.056)):
            tube(g,(a,y,z0),(a,y+DECK,z1),r,c)
        g.box(a,.02,(z0+z1)/2,.075,DECK+.8,z0-z1,None,True)
    g.face([(x-w/2,.024,z0),(x+w/2,.024,z0),(x+w/2,DECK,z1),(x-w/2,DECK,z1)],None,True)
    g.box(x,0,z1-.08,w,DECK,.13,SEA)
    g.box(x,0,z1-.08,w,DECK-.4,.13,None,True)
    panel(g,x,2.84,z0,2.22,.75,.128,.2,DARK)
    lettering(g,'↑  观众驾驶席',x,2.85,z0+.078,1.92,.298,MILK)
    for a in (x-.86,x+.86):
        g.post(a,z0,.021,3.17,2.99,SEA)
    panel(g,0,2.68,5.156,6.37,.7,.12,.18,DARK)
    lettering(g,'请站在黄色脚印上  ·  按键领票',0,2.68,5.227,5.82,.364,MILK)
    lettering(g,'二楼观众驾驶席     5 元／次  →',0,2.68,5.081,5.84,.354,OPAL,True)
    # A permanent record visible on arrival upstairs.
    panel(g,7.51,4.99,7.77,4.08,2.22,.2,.29,CORAL)
    panel(g,7.51,4.99,7.63,3.83,2.02,.118,.23,CREAM)
    panel(g,7.51,4.84,7.55,3.52,.77,.066,.09,DARK)
    lettering(g,'礼 让 光 荣 榜',7.51,5.59,7.547,3.11,.356,CHERRY,True)
    lettering(g,'0.3  厘米',7.51,4.86,7.509,3.08,.60,OPAL,True)
    lettering(g,'本站最佳纪录',7.51,4.235,7.55,2.78,.257,DARK,True)


def crosswalk(g):
    g.box(0,.022,-2.63,10.98,.012,10.75,ROAD)
    g.box(0,.025,3.696,19.93,.011,3.12,SLATE)
    for k in range(-12,13):
        g.box(k*.78,.038,3.62,.43,.005,2.55,CREAM)
    for z in (LINE,5.17):
        g.box(0,.044,z,19.85,.002,.106,GOLD)
    g.box(0,.038,LINE-.101,10.88,.005,.113,MILK)
    # Inlaid target with radial ticks. The ticket machine stands outside the tread.
    for r,y,dye in ((1.52,.046,CREAM),(1.411,.048,CORAL),(1.183,.050,CREAM),(.925,.052,CORAL),(.725,.054,DARK)):
        g.post(0,MARK,r,y,.002,dye,sides=72)
    for s in (-1,1):
        for k in range(3):
            g.box(s*(1.69+.24*k),.048,MARK,.174,.006,.087,CORAL)
        for i in range(13):
            a=i*.19635+.388
            g.box(s*1.297*cos(a),.057,MARK+1.297*sin(a),.027,.004,.123,MILK,angle=pi/2-a)
        g.box(s*.158,.058,MARK-.069,.161,.006,.297,GOLD,r=.076,angle=s*.1396)
        g.box(s*.131,.058,MARK+.14,.137,.006,.108,GOLD,r=.032,angle=s*.1396)
    # Rumble strips and starting boxes. The white line is the bumper datum.
    for j,x in enumerate(LANES):
        for s in (-1,1):
            g.box(x+s*1.59,.037,-2.94,.082,.006,9.39,PAINT[j])
            for i in range(9):
                g.box(x+s*1.367,.043,-2.8+i*.535,.107,.006,.22,CREAM)
            for i in range(11):
                g.box(x+s*.89,.039,-2.59+i*.42,.167,.003,.36,'p334955')
            g.span((x+s*.45,-1.18),(x,-.76),.042,.006,.174,PAINT[j])
        g.box(x,.042,-1.537,.172,.006,1.25,PAINT[j])
        g.box(x,.041,-2.923,3.02,.006,.138,MILK)
        # Three elevated racing lights with metallic cowls.
        panel(g,x,3.955,-1.48,2.97,.992,.266,.294,DARK)
        panel(g,x,3.955,-1.323,2.8,.856,.078,.222,PAINT[j])
        panel(g,x+.302,3.955,-1.265,2.09,.744,.077,.166,INK)
        lettering(g,'0'+str(j+1),x-1.024,3.961,-1.262,.577,.419,MILK)
        for i in range(3):
            u=x+.298+(i-1)*.634
            disk(g,u,3.955,-1.196,.28,.119,RUBBER)
            disk(g,u,3.955,-1.122,.22,.052,'e4a3d3d')
            arc(g,u,3.955,-1.063,.287,.039,.326,INK,0,pi,14)
        for s in (-1,1):
            g.post(x+s*.99,-1.48,.035,4.39,2.23,SEA)
    g.box(0,4.485,-1.492,10.89,.131,.202,GOLD)
    for x in (-5.41,5.41):
        rail(g,x,-7.63,x,2.017,0,17)
        g.col(x,1.944,4.714,DARK,.094)
    # Low optical barrier at the end of the run, flush with the crosswalk.
    g.box(0,0,LINE-.035,10.82,1.35,.038,None,True)
    g.box(0,0,-7.689,10.89,1.47,.10,SEA,True)
    for x in (-1.777,1.777):
        for j,c in enumerate((CREAM,CORAL,CREAM,CORAL,CREAM)):
            g.post(x,LINE-.135,.085,.018+.144*j,.144,c)
        g.post(x,LINE-.135,.121,.01,.113,INK)
    # A green signal at hand level and the gantry are fed from a common bus.
    x,z=1.052,2.765
    g.box(x,.036,z,.592,1.78,.464,None,True)
    g.box(x,.05,z,.78,.028,.66,DARK,r=.115)
    g.box(x,.07,z,.731,.023,.604,GOLD,r=.106)
    kiosk=part(g,'T20_Kiosk')
    kiosk.box(x,.036,z,.592,1.78,.464,CORAL,r=.107)
    kiosk.box(x,.039,z,.675,.121,.524,DARK,r=.117)
    kiosk.box(x,.176,z,.614,.069,.486,GOLD,r=.118)
    kiosk.box(x,.8,z,.623,.993,.493,CREAM,r=.087)
    kiosk.box(x,1.678,z,.65,.102,.51,GOLD,r=.078)
    kiosk.box(x,1.807,z,.347,.12,.294,DARK)
    panel(kiosk,x,2.209,z,.704,.733,.344,.126,DARK)
    disk(kiosk,x,2.209,z+.175,.293,.065,INK)
    disk(kiosk,x,2.209,z+.22,.234,.046,CHERRY)
    arc(kiosk,x,2.209,z+.223,.304,.04,.312,DARK,0,pi,18)
    panel(kiosk,x,1.539,z+.251,.85,.243,.067,.078,SEA)
    disk(kiosk,x,1.203,z+.264,.213,.063,DARK)
    disk(kiosk,x,1.203,z+.313,.18,.067,GOLD)
    key=part(g,'T20_Button')
    disk(key,x,1.203,z+.373,.144,.085,CORAL)
    disk(key,x,1.203,z+.42,.113,.016,'eff7452')
    kiosk.box(x,.85,z+.25,.495,.107,.042,INK,r=.015)
    # Inset panel at the back of the signal.
    panel(kiosk,x,1.436,z-.239,.923,.521,.067,.104,DARK)
    for j,dx in enumerate((-.264,0,.264)):
        kiosk.box(x+dx,1.804,z,.039,.053,.296,PAINT[j])
    # The hollow practice target is a mechanical paddle, with a separate striker.
    prop=part(g,'T20_Target')
    prop.post(0,MARK-.099,.079,.015,1.328,SEA)
    prop.post(0,MARK,.136,.014,.274,GOLD)
    for r,d,c in ((.437,.072,DARK),(.405,.091,CREAM),(.326,.113,CORAL),(.23,.128,CREAM),(.123,.144,CORAL)):
        disk(prop,0,1.32,MARK,r,d,c)
    panel(prop,0,.753,MARK+.017,.696,.273,.064,.075,GOLD)
    tube(prop,(.0,1.204,MARK),(.63,1.204,MARK),.047,DARK)
    rod=part(g,'T20_Striker')
    stroke(rod,[(.536,1.204,MARK),(x,1.204,MARK),(x,1.204,MARK-.203)],.044,SEA)
    disk(rod,x,1.204,MARK-.226,.099,.074,GOLD)


def coach(g,i):
    # Short round-nosed municipal shuttle. z=0 is the foremost face of its bumper.
    b=part(g,'T20_Coach'+str(i))
    c,shade=PAINT[i],TRIM[i]
    b.box(0,.084,-2.29,2.34,.035,4.51,'p273d45',r=.46)
    b.box(0,.36,-2.33,2.27,.54,4.43,RUBBER,r=.17)
    b.box(0,.493,-2.329,2.591,1.007,4.465,c,r=.396)
    b.box(0,1.426,-2.327,2.602,1.14,4.484,CREAM,r=.4)
    b.box(0,1.319,-2.324,2.63,.085,4.50,shade,r=.403)
    b.box(0,1.416,-2.327,2.64,.071,4.557,MILK,r=.41)
    b.box(0,2.489,-2.327,2.624,.242,4.48,c,r=.424)
    b.box(0,2.694,-2.33,2.671,.098,4.567,CREAM,r=.499)
    b.box(0,2.782,-2.33,2.491,.135,4.376,CREAM,r=.5)
    b.box(0,2.899,-2.33,2.093,.071,4.007,'pffe6b4',r=.51)
    b.box(0,2.965,-2.52,1.35,.125,1.68,SEA,r=.18)
    for k in range(6):
        b.box(0,3.078,-3.17+.23*k,1.16,.038,.093,CREAM)
    panel(b,0,1.994,-.108,2.29,1.02,.12,.189,INK)
    for s in (-1,1):
        panel(b,.562*s,1.997,-.045,1.02,.905,.04,.137,GLASS)
        panel(b,.562*s,2.019,-.021,.942,.786,.021,.11,'g254e5d')
        b.box(.561*s,2.288,-.012,.932,.04,.025,'g79b5ba')
        tube(b,(s*.828,1.522,-.008),(s*.349,1.932,-.008),.021,DARK)
        tube(b,(s*.63,1.78,-.003),(s*.153,2.17,-.003),.016,RUBBER)
        stroke(b,[(s*1.16,2.36,-.33),(s*1.432,2.36,-.24),(s*1.459,2.13,-.212)],.034,INK)
        panel(b,1.459*s,2.02,-.214,.212,.381,.108,.062,shade)
        for k in range(4):
            z=-.951-k*.842
            b.box(s*1.298,1.559,z,.031,.884,.771,INK,r=.008)
            b.box(s*1.317,1.619,z,.021,.777,.694,GLASS)
            b.box(s*1.338,2.192,z,.029,.046,.744,CREAM)
        for z in (-1.019,-3.546):
            for r,x1,x2,col in ((.468,1.046,1.345,RUBBER),(.319,1.336,1.364,CREAM),(.23,1.36,1.386,shade),(.149,1.386,1.412,GOLD)):
                tube(b,(s*x1,.494,z),(s*x2,.494,z),r,col,20)
        for r,z,col in ((.216,-.128,shade),(.182,-.098,CREAM),(.142,-.067,OPAL)):
            disk(b,s*.916,.962,z,r,.053,col)
        panel(b,s*.927,.702,-.118,.265,.084,.046,.033,GOLD)
        b.box(s*1.303,.955,-2.325,.035,.067,3.606,CREAM)
        b.box(s*1.307,1.056,-2.325,.033,.042,3.606,GOLD)
    for k in range(4):
        panel(b,0,.733+.069*k,-.079,1.134-.056*k,.036,.044,.017,INK)
    b.box(0,.461,-.158,2.592,.203,.316,CREAM,r=.133)
    b.box(0,.525,-.151,2.607,.071,.3,shade,r=.138)
    panel(b,0,.501,-.012,.581,.194,.023,.054,GOLD)
    panel(b,0,2.596,-.126,1.978,.439,.208,.129,c)
    panel(b,0,2.596,-.023,1.88,.348,.047,.087,INK)
    # Split-flap odometer and the striped trim of a race number.
    panel(b,0,1.235,-.084,1.283,.436,.087,.068,CREAM)
    panel(b,0,1.235,-.041,1.212,.368,.02,.034,INK)
    for s in (-1,1):
        checker(b,s*.907,1.193,-.084,.422,6,.033)
    b.box(0,3.002,-.627,.918,.076,.262,shade,r=.082)
    panel(b,0,3.24,-.661,1.029,.455,.184,.152,shade)
    panel(b,0,3.24,-.556,.925,.367,.044,.112,CREAM)


def console(g,i):
    x,c,trim=LANES[i],PAINT[i],TRIM[i]
    y=DECK
    # Stagger the bucket seat to leave a continuous aisle behind it.
    g.box(x,y,5.94,1.92,.047,1.47,trim,r=.192)
    g.box(x,y+.046,5.94,1.818,.016,1.36,'p617a76',r=.168)
    g.box(x,y+.057,5.35,1.88,.531,.432,c,True,r=.134)
    g.box(x,y+.52,5.386,1.969,.232,.561,CREAM,True,r=.145)
    g.box(x,y+.592,5.389,1.985,.052,.566,GOLD,r=.128)
    g.box(x,y+.103,5.58,.536,.38,.068,INK)
    # Coin acceptor, scalloped ticket slot and local race number.
    g.box(x+.666,y+.656,5.49,.458,.472,.291,trim,r=.066)
    panel(g,x+.666,y+.934,5.641,.35,.309,.034,.053,CREAM)
    panel(g,x+.746,y+.941,5.672,.036,.172,.031,.014,RUBBER)
    lettering(g,'5元',x+.595,y+.941,5.67,.185,.109,INK)
    panel(g,x-.693,y+.838,5.522,.49,.338,.282,.055,DARK)
    panel(g,x-.69,y+.83,5.673,.388,.076,.029,.024,INK)
    lettering(g,'取票',x-.691,y+.941,5.673,.268,.087,MILK)
    g.box(x,y+.093,6.317,.628,.336,.539,DARK,r=.131)
    g.box(x,y+.41,6.303,.846,.163,.636,c,r=.119)
    g.box(x,y+.551,6.518,.846,.694,.203,c,r=.09)
    g.box(x,y+.605,6.416,.659,.51,.077,'pf8ce96',r=.032)
    g.box(x,y+1.178,6.527,.79,.091,.22,CREAM,r=.045)
    panel(g,x,y+.881,6.632,.638,.386,.049,.126,trim)
    lettering(g,'0'+str(i+1),x,y+.879,6.669,.428,.302,MILK)
    # The entry barrier is at the dashboard. The player may walk right up to the seat.
    g.box(x,y,5.346,1.969,1.03,.229,None,True)
    g.box(x,y,6.31,.782,1.04,.566,None,True)
    tube(g,(x,y+.608,5.49),(x,y+.987,5.91),.073,INK)
    def rim(a,r=.287):
        return x+r*cos(a),y+.99+r*sin(a)*.78,5.91-r*sin(a)*.626
    for j in range(28):
        tube(g,rim(j*tau/28),rim((j+1)*tau/28),.029,trim,9)
    for a in (0,pi,1.5*pi):
        tube(g,rim(a,0),rim(a),.019,CREAM)
    tube(g,(x,y+.96,5.88),(x,y+1.044,5.969),.092,c,16)
    tube(g,(x,y+1.042,5.963),(x,y+1.054,5.986),.057,GOLD,16)
    pedal=part(g,'T20_Pedal'+str(i))
    tube(pedal,(0,0,0),(0,.241,.117),.034,INK)
    for k in range(5):
        pedal.box(0,.144+k*.034,.126+k*.01,.258,.035,.076,CREAM if k%2 else trim,r=.013)
    # The tube and its split-flap header rise together after braking.
    tv=part(g,'T20_TV'+str(i))
    panel(tv,0,0,-.024,1.529,.938,.318,.144,trim)
    panel(tv,0,0,.054,1.49,.896,.24,.113,CREAM)
    panel(tv,-.075,0,.14,1.259,.767,.117,.077,INK)
    panel(tv,-.076,0,.193,1.171,.672,.029,.029,'g173746')
    for h in (.22,.033):
        disk(tv,.63,h,.179,.08,.072,DARK)
        disk(tv,.63,h,.216,.045,.023,GOLD)
    for j in range(5):
        tv.box(.63,-.319+.037*j,.179,.133,.014,.021,trim)
    panel(tv,0,.646,-.01,1.758,.403,.138,.099,c)
    panel(tv,0,.646,.071,1.688,.36,.061,.064,DARK)
    for s in (-1,1):
        tv.post(s*.452,-.019,.044,-1.35,1.843,trim)
    # Control legend faces the landing. The raised sign is readable over the seat.
    panel(g,x,6.18,5.47,2.712,.54,.138,.157,trim)
    lettering(g,'0'+str(i+1)+'   礼让挑战   5 元',x,6.18,5.554,2.376,.237,MILK)
    for s in (-1,1):
        g.post(x+s*.953,5.46,.025,6.435,.378,SEA)


def build_terminal(g):
    g.moving={}
    shell(g)
    stairs_and_deck(g)
    crosswalk(g)
    for i in range(3):
        coach(g,i)
        console(g,i)
