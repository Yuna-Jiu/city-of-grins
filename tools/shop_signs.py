"""Enamel silhouettes for the individual businesses, located by the shop builder."""
from math import cos, sin, pi, tau
from matchmaking_rink import disk, stroke, arc

CREAM, SKY, HONEY, VERMILION = 'efff1ca','e59bbc0','ef5b83e','ee84435'
NAVY, METAL, ROSE, BRASS = 'e19435a','b2e5355','ef77670','bb78040'
TEA, SAGE, OPAL = 'e86452f','e28745b','lffe4a6'


def trade_sign(g,x,y,z,k):
    # Local dimensions are in metres before the individual shop's scale.
    def p(a,b,d=0):
        return (x+a*k,y+b*k,z+d*k)
    def circle(a,b,r,c,d=.0,th=.16,steps=32):
        disk(g,*p(a,b,d),r*k,th*k,c,steps)
    def line(seq,r,c,off=0):
        stroke(g,[p(a,b,off) for a,b in seq],r*k,c,8)
    def plate(seq,c,off=0,th=.145):
        g.profile([(x+a*k,y+b*k) for a,b in seq],z+off*k,th*k,c)
    def ring(a,b,r,c,d=.14,start=0,end=tau,th=.10):
        arc(g,*p(a,b,d),k*r,k*th,k*.123,c,start,end,40)
    def dot(a,b,r,c,d):
        circle(a,b,r,c,d,.092,12)
    # A shallow oval plinth with proper feet, scaled to the available sill.
    w=5.65 if g.i==4 else 6.08
    for h,width,dep,rise,dye in ((-.025,w,1.55,.155,METAL),(.117,w-.225,1.32,.109,HONEY),(.219,w-.47,1.22,.147,NAVY)):
        g.box(x,y+h*k,z,width*k,rise*k,dep*k,dye,r=.545*k)
    for s in (-1,1):
        line([(s*1.58,.285),(s*.55,1.54)],.083,METAL,-.105)
        line([(s*.97,.29),(s*.97,1.276)],.081,BRASS)
    if g.i==1: # sun behind a racing yacht
        circle(-.37,2.39,1.764,HONEY,-.21)
        plate([(-3.,1.29),(3.11,1.29),(1.84,.62),(-1.77,.62)],NAVY,.071)
        line([(-3.,1.29),(3.11,1.29)],.092,CREAM,.154)
        plate([(-2.37,1.58),(.12,4.94),(.12,1.58)],CREAM)
        plate([(.39,1.56),(.39,4.21),(2.38,1.56)],VERMILION)
        line([(.26,1.15),(.26,5.213)],.061,BRASS)
        plate([(.25,5.16),(-.76,4.99),(.25,4.73)],VERMILION,.115)
        for j in (0,1):
            line([(a*.21,.53+.126*sin(a*.76)+j*.277) for a in range(-15,16)],.087,SKY if j else CREAM,.217)
    elif g.i==4: # calendula
        for j in range(12):
            a=j*tau/12
            b=2.88
            plate([(cos(a)*1.62+cos(a)*.985*cos(t)-sin(a)*.509*sin(t),
                    b+sin(a)*1.62+sin(a)*.985*cos(t)+cos(a)*.509*sin(t))
                    for t in (u*tau/16 for u in range(16))],CREAM if j%2 else ROSE,j%2*.066)
        circle(0,2.88,1.137,VERMILION,.14)
        circle(0,2.88,.943,HONEY,.24)
        for j in range(9):
            dot(.66*cos(tau*j/9),2.88+.66*sin(tau*j/9),.096,CREAM,.358)
    elif g.i==5: # two scoops on a pressed waffle cone
        plate([(-1.59,3.21),(1.59,3.21),(0,.24)],'ecc7e3b')
        for j in range(1,6):
            t=j*.17
            for s in (-1,1):
                line([(s*t*1.59,.24+2.97*t),(s*(2*t-1)*1.59,3.21)],.032,HONEY,.09)
        circle(-.734,3.65,1.032,ROSE,-.111)
        circle(.732,3.657,1.032,SKY,-.18)
        circle(0,4.56,1.08,CREAM)
        line([(-1.75,3.18),(1.75,3.18)],.128,HONEY,.177)
        circle(.28,5.62,.307,VERMILION,.114)
        line([(.24,5.74),(.28,6.17),(.55,6.38)],.063,SAGE)
    elif g.i==8: # porcelain demitasse with two copper curls of steam
        circle(1.96,2.31,.922,TEA,-.112)
        ring(1.96,2.31,.89,CREAM,.045,th=.231)
        plate([(-2.27,3.24)]+[(-2.18*cos(i*pi/22),3.124-2.41*sin(i*pi/22)) for i in range(23)]+[(2.27,3.24)],CREAM)
        line([(-2.74,.794),(-1.67,.482),(1.67,.482),(2.74,.794)],.138,VERMILION,.076)
        line([(-2.275,3.27),(2.21,3.27)],.091,BRASS,.083)
        line([(-2.06,2.64),(2.06,2.64)],.08,SKY,.126)
        for u in (-.59,.56):
            line([(u+.284*sin(j*.391),3.64+j*.103) for j in range(21)],.094,BRASS)
    elif g.i in (7,41):
        # Reel on the cinema, a distinct vintage projector on the projection room.
        if g.i==7:
            circle(0,2.89,2.55,NAVY)
            ring(0,2.89,2.45,HONEY,th=.136)
            circle(0,2.89,2.134,CREAM,.14)
            for j in range(6):
                a=j*tau/6
                circle(1.382*cos(a),2.89+1.382*sin(a),.531,NAVY,.258,.09,20)
            circle(0,2.89,.46,VERMILION,.298,.125)
            dot(0,2.89,.18,OPAL,.412)
            for s in (-1,1):
                for j in range(3):
                    line([(1.89*s,2.38+j*.496),((3.5+j*.44)*s,2.38+j*.496)],.123,HONEY if j==1 else VERMILION,-.118)
        else:
            plate([(-2.65,.73),(1.5,.73),(1.5,3.22),(-2.65,3.22)],NAVY)
            plate([(1.36,1.61),(3.46,.777),(3.46,3.31),(1.36,2.37)],VERMILION)
            line([(3.48,.72),(3.48,3.41)],.114,HONEY)
            for a in (-1.78,.64):
                circle(a,3.97,1.217,CREAM,-.17)
                ring(a,3.97,1.18,BRASS,-.043,th=.196)
                for j in range(5):
                    dot(a+.634*cos(j*tau/5),3.97+.634*sin(j*tau/5),.223,NAVY,.011)
            for j in range(6):
                line([(-2.2+j*.381,1.26),(-2.2+j*.381,2.49)],.069,SKY,.14)
    elif g.i==19: # open lattice radio mast, beacon and concentric air waves
        for s in (-1,1):
            line([(s*1.78,.305),(s*.178,7.012),(0,8.19)],.17,VERMILION)
            line([(s*1.78,.315),(0,6.873)],.085,CREAM,-.17)
            for j in range(5):
                a=1.73-.305*j
                line([(s*a,.435+1.26*j),(-s*(a-.305),1.695+1.26*j)],.055,METAL)
            for j in range(3):
                a=(0 if s==1 else pi)
                ring(0,6.8,1.697+.959*j,SKY if j==1 else HONEY,.24,a-.917,a+.917,.189)
        circle(0,6.80,.691,NAVY)
        circle(0,6.80,.506,OPAL,.149)
        g.post(x,z,.093*k,y+7.128*k,1.881*k,BRASS)
        circle(0,9.077,.307,VERMILION)
    elif g.i==20: # station clock
        circle(0,2.786,2.512,NAVY)
        ring(0,2.786,2.4,HONEY,th=.161)
        circle(0,2.786,2.11,CREAM,.113)
        for j in range(12):
            line([(r*cos(j*pi/6),2.786+r*sin(j*pi/6)) for r in (1.58,1.925)],.065,NAVY,.258)
        line([(-.859,3.47),(0,2.786),(1.13,3.68)],.118,VERMILION,.278)
        dot(0,2.786,.196,BRASS,.365)
    elif g.i==36:
        circle(0,3.29,3.01,NAVY)
        for j in range(6):
            ring(0,3.29,2.806-j*.255,BRASS if not j else METAL,.106,th=.071)
        circle(0,3.29,1.23,VERMILION,.143)
        circle(0,3.29,.292,CREAM,.242)
        line([(3.56,.45),(3.65,3.68),(1.76,4.38)],.131,HONEY,.26)
        line([(1.64,4.25),(1.96,4.52)],.207,CREAM,.285)
        line([(1.84,.32),(3.66,.34),(3.66,.83)],.136,METAL)
    elif g.i==44:
        # High-top skate with an upturned toe and true circular wheels.
        plate([(-2.24,1.54),(2.99,1.54),(2.67,2.28),(.544,3.38),(.21,4.88),(-2.33,4.88)],VERMILION)
        line([(-2.42,1.61),(2.77,1.61),(3.04,1.90)],.138,CREAM,.159)
        line([(-2.29,4.57),(.237,4.57)],.125,HONEY,.152)
        for j in range(4):
            line([(-.51+j*.43,3.79-j*.338),(.401+j*.55,3.79-j*.338)],.085,CREAM,.124)
        for u in (-1.47,1.78):
            circle(u,.941,.724,NAVY)
            circle(u,.941,.487,HONEY,.11)
            dot(u,.941,.197,CREAM,.228)
    elif g.i==50:
        for s in (-1,1):
            plate([(1.45*s,2.91),(3.72*s,1.53),(3.49*s,3.07),(3.82*s,4.51)],SKY)
            line([(1.746*s,2.414),(1.746*s,3.517)],.125,HONEY,.177)
        circle(0,2.911,2.252,VERMILION,.17)
        ring(0,2.911,2.193,CREAM,.265,th=.155)
        line([(.026*j*cos(.17*j),2.911+.026*j*sin(.17*j)) for j in range(76)],.205,CREAM,.31)
    else:
        raise ValueError(f'No roof sign designed for {g.name}')
