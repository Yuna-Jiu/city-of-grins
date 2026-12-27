"""Rebuild the occupied city plots. Run with Python + NumPy before Godot import.
The original Blender lots supply transforms. New signs and gardens use local metres.
"""
from math import pi, cos, sin
from pathlib import Path
import json
import sys

from block_geometry import Geometry, Export
from roof_gardens import Rooftops, rotunda
from central_banks import align_manifest, build_central_lot
from seaside_courts import dress_courts

ROOT = Path(__file__).resolve().parents[1]
ZONES = ROOT / "godot/assets/zones"
sys.path.insert(0, str(ROOT / "河谷小城/src"))
from layout import houses

# sRGB palette. The prefix selects the same paint, glass and opal as the quay.
IVORY, WHITE, BISCUIT = 'pffedc9','efff6df','pe4c398'
INK, PINE, LAGOON, TEAL = 'e204657','e14636a','e158e90','e28b5ad'
RED, RUBY, PEACH, GOLD = 'eed5241','eb63539','pffa889','effb632'
AQUA, SEA, ROSE, LEMON = 'p9bded1','p83bfcd','pf79e9c','pffdb7a'
BLUE, SKY, GREEN, MELON = 'e297b9d','paddae7','e549b74','eff7653'
TILE, CLAY, TERRA, SLATE = 'pcde2d7','pedb990','pd86a4e','p426877'
GLASS, GLASS2, DEEP, GLOW = 'g42778a','g689da3','g235465','lfff0b3'
WOOD, HONEY = 'pbc704a','pe89d57'
STONE, LIMESTONE, OAK, BRONZE, ZINC = 'sd6c8b1','sf3e6cf','w80583e','b997b53','b61777a'
PALETTES = [
    (PEACH,RED,PINE),(AQUA,PINE,RED),(LEMON,LAGOON,RED),
    (SKY,BLUE,GOLD),(ROSE,RUBY,PINE),('pb7ddab',GREEN,MELON),
]

# Mineral wall colours preserve the cream, turquoise, coral and warm gold
# palette while avoiding the uniform gloss of the old toy-like houses.
RESIDENTIAL_PALETTES = [
    ('pf0aa81','ea43d2f','ef2b33b'),  # apricot and tomato
    ('p87d3c5','e12626e','ee48a36'),  # lagoon and copper
    ('pf9ce73','e317273','ec24737'),  # marigold
    ('p91cbe3','e2f5884','edf7342'),  # pier blue
    ('pf4a4a1','eab3955','ef3ac36'),  # raspberry
    ('paccf8f','e347763','eeb8440'),  # pistachio
]


def divisions(mid,width,n):
    return [mid+width*((i+.5)/n-.5) for i in range(n)]


class Lot(Geometry):
    def __init__(self,i,name,plot):
        super().__init__()
        self.i,self.name=i,name.split(' · ')[-1]
        _,_,self.w,self.d,self.floors,_,self.palette,self.role=plot
        self.residential=not self.role
        palette=RESIDENTIAL_PALETTES if self.residential else PALETTES
        self.wall,self.trim,self.accent=palette[self.palette]
        if self.residential:
            # Neighbours share a depth of colour, not a fixed four-colour scheme.
            washes={18:('p80c8c1','e116175','ef19938'),17:('pfaca76','e965232','ed24a3c'),
                    47:('pf7ba6b','e973443','e407b7a'),48:('p94cbd4','e245977','ec74933'),
                    51:('pf5a986','e984534','e227285'),35:('p80bad5','e235572','eea7646')}
            self.wall,self.trim,self.accent=washes.get(i,(self.wall,self.trim,self.accent))
        self.front,self.right=self.d/2,self.w/2
        self.mount=None
        self.facade_volumes=[]
        self.roof_edges=[]
        j=(i-1)%3
        self.roof=(4.369 if self.role else 3.693)+.125*j+(self.floors-1)*(3.258+.185*j)+.326

    def box(self,x,y,z,w,h,d,dye,solid=False,r=0,angle=0):
        super().box(x,y,z,w,h,d,dye,solid,r,angle)
        # Only structural shells qualify: no outlets on marquees, rooftop
        # signs, glass booths or the moving parts of the two interactive lots.
        if (solid and dye and min(w,d)>5 and h>2.65 and not angle
                and -.5<=y<.1 and self.role not in ('bus','skate')):
            self.facade_volumes.append((x,y,z,w,h,d,r))

    def finish_facades(self):
        for x,y,z,w,h,d,r in self.facade_volumes:
            self.box(x,.042,z,w+.18,.206,d+.18,STONE,r=r+.09)
            # A drain must sit on the straight part of a rounded wall. Set it
            # inboard of the corner and continue to the first projecting eave.
            inset=max(.55,r+.13)
            if self.residential or self.role=='pines' or r<.6:
                for side in (-1,1):
                    px,pz=x+side*(w*.5-inset),z-d*.5-.119
                    self.post(px,pz,.061,.11,h-.20,ZINC,sides=8)
                    for sy in (.46,h*.55,h-.53):
                        self.box(px,sy,pz+.044,.159,.059,.216,BRONZE)
                    self.box(px,h-.32,pz,.194,.24,.205,ZINC)
                    self.box(px,.105,pz-.031,.15,.148,.214,ZINC)
            if r<.65:
                for side in (-1,1):
                    for back in (-1,1):
                        # Return the jamb into the corner; no loose projecting
                        # blocks at the building edges or over shop windows.
                        cx=x+side*(w*.5-.29)
                        cz=z+back*(d*.5-.10)
                        self.box(cx,.248,cz,.48,h-.35,.315,LIMESTONE)
                        for sy in (.28,h-.55):
                            self.box(cx,sy,cz,.51,.176,.35,STONE)
        if self.mount and not self.role:
            # Exposed membrane and coping occupy the original plane and outer
            # margins only. Leave the mounting pad and rail bearings flat.
            for x,y,z,w,d in self.roof_edges:
                if abs(self.mount[1]-y-.015)>.003:
                    continue
                margin=.315
                for side in (-1,1):
                    self.box(x,y-.012,z+side*(d/2-margin),w-2*margin,.178,.189,LIMESTONE)
                    self.box(x+side*(w/2-margin),y-.012,z,.187,.178,d-2*margin-.189,LIMESTONE)
                    self.box(x,y+.153,z+side*(d/2-margin),w-2*margin+.225,.051,.232,ZINC)
                    self.box(x+side*(w/2-margin),y+.153,z,.226,.051,d-2*margin-.232,ZINC)
    def paving(self,base=TILE,edge=IVORY):
        w,d=self.w-.08,self.d-.08
        # A flush terrazzo floor, narrow coloured listel and a dressed kerb.
        # Adjacent loops share their edges; no raised decals at the corners.
        def rim(inset,y):
            return [(x,y,z) for x,z in self.outline(0,0,w-2*inset,d-2*inset,.65-inset,8)]
        prev=rim(0,.002)
        for inset,y,dye in ((.014,.014,'s82786a'),(.032,.022,'scdbda5'),
                            (.204,.022,'sbaad98'),(.223,.018,'s766c60'),
                            (.322,.018,edge),(.341,.019,'s9b876b')):
            nxt=rim(inset,y)
            for i in range(len(prev)):
                self.face([prev[i-1],nxt[i-1],nxt[i],prev[i]],dye)
            prev=nxt
        self.face(prev[::-1],'a'+base[1:])

    def cap(self,x,y,z,w,d,trim=TEAL,r=.65,thick=.48):
        # Stone coping with a shallow shadow line and a narrow enamel accent.
        body=max(.24,thick-.08)
        self.box(x,y-body,z,w,body-.018,d,LIMESTONE,r=r)
        self.box(x,y-body+.035,z,w+.08,.07,d+.08,trim,r=r+.03)
        if not self.role and self.i!=6 and (abs(self.roof-y)<.01 or self.i==58 and y==4.19):
            # Replace the top face rather than layering a coplanar rectangle.
            self.roof_edges.append((x,y,z,w,d))
            outline=self.outline(x,z,w+.18,d+.18,r+.09)
            lower=[(u,y-.075,v) for u,v in outline]
            upper=[(u,y+.015,v) for u,v in outline]
            self.loft(lower,upper,LIMESTONE,caps=False)
            self.face(lower,LIMESTONE)
            self.face(upper[::-1],'rabafa4')
        else:
            self.box(x,y-.075,z,w+.18,.09,d+.18,LIMESTONE,r=r+.09)

    def anchor(self,x,y,z,scale=1):
        from shop_signs import trade_sign
        trade_sign(self,x,y,z,scale)

    def col(self,x,z,h,paint=PINE,wide=.17):
        self.post(x,z,wide,0,h,paint,True,12)
        self.post(x,z,wide*1.52,0,.46,IVORY)
        self.post(x,z,wide*1.55,.39,.1,GOLD)
        self.post(x,z,wide,h-.53,.53,paint,False,12,wide*1.85)

    def ribbon(self,x,z,w,y,h,n,trim=IVORY,side=0,door=-1,deep=False):
        # Recessed glazing with a deep reveal, slimmer frames and a projecting sill.
        def bar(dx,dy,dz,length,height,depth,dye):
            if side==1 or side==-1:
                self.box(x+side*dz,dy,z+dx,depth,height,length,dye)
            else:
                self.box(x+dx,dy,z+(-dz if side==2 else dz),length,height,depth,dye)
        # Vertical stiles have a different front plane to the horizontal
        # members. A single centre stile suffices for paired casements.
        step=w/n
        bar(0,y,.033,w,h,.069,INK)
        for sign in (-1,1):
            bar(sign*(w-.107)*.5,y,.121,.107,h,.17,trim)
        bar(0,y,.126,w,.096,.187,trim)
        transom=h*(.73 if h<2.5 else .796)
        for k,u in enumerate(divisions(0,w,n)):
            glass=DEEP if k==door or deep else (GLASS2 if (self.i+k)%5==0 else GLASS)
            bar(u,y+.096,.094,step-.134,h-.171,.033,glass)
            if k:
                bar(u-step*.5,y+.08,.136,.092,h-.129,.147,trim)
            if k==door or step>3.2 or (n==1 and w>1.32):
                bar(u,y+.081,.136,.063,h-.15,.129,trim)
            if k==door:
                for off in (-.18,.18):
                    bar(u+off,y+.79,.20,.045,.54,.09,BRONZE)
                bar(u,y+.098,.158,step-.139,.173,.061,trim)
        if h>1.3:
            bar(0,y+transom,.178,w,.065,.105,trim)
        bar(0,y-.085,.144,w+.165,.138,.325,LIMESTONE)
        bar(0,y+h-.083,.127,w+.139,.121,.242,trim)
        if self.residential and h>1.34 and w>1.22:
            # The inset shadow and the folded cap have distinct front planes.
            bar(0,y-.132,.151,w+.128,.046,.239,'s857260')
            bar(0,y+.014,.305,w+.178,.042,.053,self.trim)
            bar(0,y+h-.034,.175,w+.22,.096,.347,LIMESTONE)
            bar(0,y+h+.054,.194,w+.23,.036,.388,self.trim)
            for f in (-1,1):
                bar(f*(w*.5-.109),y+.064,.155,.028,h-.168,.042,'b947344')
            if h>=1.64 and w>2.08 and y>3.2:
                bar(0,y+.223,.242,w-.13,.031,.043,self.trim)
                for f in (-1,1):
                    bar(f*(w*.5-.18),y+.038,.234,.048,.203,.052,self.trim)

    def gallery(self,x,z,w,y,h,n,paint,depth=1.14):
        # A continuous shoe, pickets, handrail and returns sit on the slab.
        self.box(x,y-.155,z+depth*.5,w,.19,depth+.21,LIMESTONE,r=.12)
        self.box(x,y-.132,z+depth+.105,w-.22,.046,.045,paint)
        self.box(x,y+.020,z+depth,w-.1,.147,.122,paint)
        self.box(x,y+.913,z+depth,w,.085,.135,paint)
        self.box(x,y+.985,z+depth,w-.035,.054,.109,BRONZE)
        bays=max(n,round((w-.18)/1.78))
        span=(w-.18)/bays
        for j in range(bays+1):
            u=x-(w-.18)/2+j*span
            self.box(u,y+.142,z+depth,.089,.785,.089,paint)
            if j<bays:
                self.box(u+span/2,y+.16,z+depth,.043,.764,.058,paint)
                self.box(u+span/2,y+.633,z+depth,span-.066,.05,.068,paint)
        for s in (-1,1):
            u=x+s*(w-.18)/2
            self.box(u,y+.020,z+depth/2,.115,.146,depth,paint)
            self.box(u,y+.913,z+depth/2,.118,.089,depth,paint)
            for part in (.12,.55):
                self.box(u,y+.142,z+depth*part,.065,.784,.068,paint)
        # A bracket carries the load back to the wall, not across the facade.
        for u in divisions(x,w-.48,max(2,round(w/3.5))):
            self.box(u,y-.304,z+depth*.29,.204,.153,depth*.64,STONE)
            self.box(u,y-.472,z+depth*.133,.159,.175,depth*.312,LIMESTONE)

    def entry_door(self,x,z,y=0,w=1.18,h=2.52):
        """A recessed timber house door with stone jambs and a glazed upper panel."""
        self.box(x,y,z,w+.30,h+.17,.25,LIMESTONE)
        for s in (-1,1):
            self.box(x+s*(w*.5+.075),y+.079,z+.157,.133,h+.043,.145,LIMESTONE)
            self.box(x+s*(w*.5+.075),y+.023,z+.164,.164,.296,.177,STONE)
        self.box(x,y+.07,z+.12,w,h,.19,OAK,r=.025)
        self.box(x,y+.19,z+.225,w-.18,.70,.045,OAK,r=.025)
        self.box(x,y+.99,z+.225,w-.18,.09,.045,OAK)
        self.box(x,y+1.15,z+.225,w-.18,max(.44,h-1.43),.045,DEEP,r=.025)
        self.box(x,y+1.15,z+.257,.045,max(.44,h-1.43),.045,OAK)
        self.box(x+w*.32,y+1.05,z+.285,.075,.075,.06,BRONZE,r=.03)
        self.box(x,y+h+.07,z+.12,w+.45,.12,.35,IVORY,r=.035)
        self.box(x,y,z+.15,w+.36,.12,.52,STONE,r=.035)
        self.box(x,y+1.86,z+.252,w-.2,.054,.043,OAK)
        self.box(x+w*.32,y+.93,z+.256,.12,.275,.03,BRONZE)
        for side in (-1,1):
            self.box(x+side*(w*.5-.071),y+.176,z+.236,.078,.787,.046,'w674331')
        for py in (.163,.907):
            self.box(x,y+py,z+.238,w-.118,.051,.047,'wb6784d')
        self.box(x,y+.742,z+.26,.33,.078,.029,BRONZE)
        self.box(x,y+.752,z+.278,.273,.023,.019,INK)
        # A small half lantern above and to one side of the closed door.
        lx=x-w*.5-.41
        self.box(lx,y+1.79,z+.071,.182,.435,.156,ZINC)
        self.box(lx,y+1.815,z+.208,.205,.327,.179,'lfadd9d')
        for sy in (1.752,2.14):
            self.box(lx,y+sy,z+.197,.267,.069,.269,BRONZE)

    def sunblind(self,x,z,w,y,side,paint):
        """A fabric slope sewn in alternating widths, with fixed side arms."""
        s=-1 if side==2 else 1
        span=w+.16
        panels=2*round(span/0.56)+1
        nose=z+s*.86
        # Adjacent panels share edges; no second plane under the stripes.
        for k in range(panels):
            a=x+span*(k/panels-.5)
            b=a+span/panels
            dye=paint if k%2==0 else 'pf9eacf'
            front=[(a,y-.34,nose),(b,y-.34,nose)]
            self.face(front+[(b,y,z+s*.135),(a,y,z+s*.135)],dye)
            self.face([(a,y-.453,nose),(b,y-.453,nose),front[1],front[0]],dye)
        self.box(x,y-.054,z+s*.104,span+.102,.118,.204,LIMESTONE)
        for end in (-1,1):
            ax=x+end*(span/2-.047)
            self.box(ax,y-.386,z+s*.418,.05,.046,.841,ZINC)
            self.box(ax,y-.489,z+s*.042,.092,.219,.094,BRONZE)

    def domestic_bays(self,x,z,w,h,side=0,entry=False):
        # One door per street frontage. Align a loggia with the arches
        # and leave the last bay free for the projecting corner rotunda.
        bays=max(2,round((w-.55)/4.55)) if entry else max(2,round(w/3.71))
        if entry and self.i in {57,58}:
            bays=3
        step=(w-.72)/bays
        door=(bays-1)//2 if self.i%2==0 else bays//2
        for j,u in enumerate(divisions(0,w-.72,bays)):
            if entry and j==door:
                self.entry_door(x+u,z,.024,min(1.28,step*.48),min(2.57,h-.68))
            else:
                width=min(2.48,step-.64)
                px,pz=(x,z+u) if abs(side)==1 else (x+u,z)
                self.ribbon(px,pz,width,.772,min(1.93,h-1.14),2 if width>1.88 else 1,IVORY,side)
                if entry:
                    self.box(px,2.767,pz+.132,width+.246,.121,.37,self.trim)
                if side==2 and self.i%3!=1 and j%3!=1 and width>1.62:
                    self.sunblind(px,pz,width+.02,2.974,2,self.trim)
                elif side==2 and self.i%3==0 and j%2==0 and width>1.85:
                    self.sunblind(px,pz,width,2.83,side,self.trim)

    def arch(self,x,z,w,y,rise,top,depth,dye,edge=IVORY):
        # Spandrels and the soffit are open underneath, even at street level.
        steps=14
        for i in range(steps):
            a,b=pi*i/steps,pi*(i+1)/steps
            def p(t,tuck=0):
                return (x+(w/2-tuck)*cos(t),y+(rise-tuck)*sin(t))
            l,r=p(b),p(a)
            self.profile([l,r,(r[0],top),(l[0],top)],z,depth,dye)
            if edge:
                self.profile([p(b,.13),p(a,.13),r,l],z,depth+.14,edge)

    def arcade(self,x,z,w,n,h,dye,trim,ratio=.8):
        span=w/n
        for u in divisions(x,w,n):
            self.arch(u,z,span,h*(1-ratio*.4),h*ratio*.4-.25,h,.53,dye,trim)
        for j in range(n+1):
            u=x-w/2+j*span
            self.box(u,0,z,.52,h-.17,.55,dye,True,r=.08)
            self.box(u,0,z,.60,.58,.66,trim,r=.08)

    def vault(self,x,z,w,d,y,rise,paint,across=False,steps=28):
        # Open barrel vault with a cream underside and structural edge arches.
        for i in range(steps):
            def p(j,inset=0):
                a=pi*j/steps
                return ((w*.5-inset)*cos(a),y+(rise-inset)*sin(a))
            a,b,c,e=p(i),p(i+1),p(i+1,.24),p(i,.24)
            def line(t,off):
                return (x+off,t[1],z+t[0]) if across else (x+t[0],t[1],z+off)
            def patch(u,v,s,t,dye):
                pts=[line(u,s),line(u,t),line(v,t),line(v,s)]
                self.face(pts if across else pts[::-1],dye)
            patch(a,b,-d/2,d/2,paint)
            patch(c,e,-d/2,d/2,IVORY)
            for s in [-1,1]:
                side=d*s/2
                self.face([line(q,side) for q in (a,b,c,e)],WHITE)
                patch(p(i,-.07),p(i+1,-.07),side-.13,side+.13,WHITE)
            for u in divisions(0,d,max(2,int(d/5))):
                patch(p(i,.46),p(i+1,.46),u-.08,u+.08,WHITE)
                for t in (u-.08,u+.08):
                    self.face([line(q,t) for q in (e,c,p(i+1,.46),p(i,.46))],BISCUIT)

    def steps(self,x,z,w,rows,direction,paint):
        for k in range(rows):
            h=.39*(k+1)
            v=z+direction*k*.78
            self.box(x,0,v,w,h,.8,paint,True,r=.10)
            self.box(x,h-.08,v,w+.05,.1,.86,IVORY,r=.10)

    def bullseye(self,x,y,z,r,trim):
        def disk(radius,off,ink):
            pts=[(x+radius*cos(k*pi/16),y+radius*sin(k*pi/16)) for k in range(32)]
            self.profile(pts,z+off,.12,ink)
        disk(r,0,trim)
        disk(r*.86,.05,WHITE)
        disk(r*.73,.08,DEEP)
        self.box(x-r*.03,y-.055,z+.17,r*1.51,.11,.08,trim)
        self.box(x,y-r*.73,z+.17,.11,r*1.46,.08,trim)

    def marquee(self,x,y,z,w,depth,paint,caption=None,h=1.22):
        r=min(depth*.44,1.8)
        self.box(x,y,z,w,.19,depth,WHITE,r=r)
        self.box(x,y+.16,z,w-.15,h-.30,depth-.14,paint,r=r)
        self.box(x,y+h-.16,z,w,.16,depth,IVORY,r=r)
        self.box(x,y+h-.03,z,w-.36,.09,depth-.32,paint,r=r-.13)
        if caption:
            self.label(caption,x,y+h*.5,z+depth/2-.045,w-2*r-.28,h*.65,WHITE)

    def booth(self,x,z,w,d,h,paint,trim=IVORY):
        self.box(x,0,z,w,h,d,paint,True,r=.45)
        self.box(x,.86,z,w+.25,.14,d+.24,trim,r=.5)
        self.ribbon(x,z+d/2,w-.7,1.03,h-1.31,max(1,round(w/2.25)),trim,deep=True)
        for s in [-1,1]:
            self.ribbon(x+s*w/2,z,d-.72,1.04,h-1.32,max(1,round(d/2.25)),trim,s)
        self.cap(x,h+.28,z,w+.55,d+.55,paint,.53,.37)

    def bus(self):
        from courtesy_terminal import build_terminal
        build_terminal(self)

    def skate(self):
        from matchmaking_rink import build_rink
        build_rink(self)

    def cinema(self):
        # Deep side wings carry the upper auditorium. The forecourt runs through the ticket arcade.
        self.paving(CLAY,IVORY)
        self.box(0,0,-3.23,26.84,7.76,15.72,PEACH,True,r=.92)
        self.box(0,0,-3.19,27.12,.67,15.82,RUBY,r=.94)
        self.cap(0,self.roof,-3.23,27.26,16.22,RED)
        self.box(-2.2,7.79,2.27,9.78,.5,8.95,RUBY,r=.47)
        for s in [-1,1]:
            self.ribbon(13.42*s,-3.2,13.06,1.27,2.19,5,IVORY,s)
            self.box(s*11.38,0,6.86,4.02,8.51,6.6,RED,True,r=.78)
            self.cap(11.38*s,8.68,6.85,4.34,6.98,GOLD)
            self.bullseye(s*11.38,6.68,10.19,1.18,RUBY)
            self.ribbon(s*11.38,10.16,2.77,.35,3.17,2,IVORY)
            self.ribbon(s*5.36,4.63,7.0,.13,3.6,3,GOLD,door=1,deep=True)
            for j in range(3):
                self.box(s*(8.66-.47*j),3.64,7,.26,6.38-j*.53,1.06,IVORY,r=.12)
        self.box(0,4.02,5.34,18.08,4.64,3.8,RUBY,r=.83)
        self.box(0,5.95,6.36,14.8,3.54,2.82,RED,r=.49)
        self.cap(0,9.6,6.24,15.21,3.3,GOLD,.39)
        self.anchor(0,9.61,5.81,.85)
        self.marquee(0,3.6,7.87,20.6,7.56,RED,'海 边 电 影 馆',1.85)
        for k in range(3):
            self.box(0,5.54+k*.31,7.77,16.3-k*1.13,.13,1.31,IVORY,r=.28)
        self.booth(0,8.15,3.47,3.91,3.43,LAGOON)
        for s in [-1,1]:
            self.box(5.45*s,.027,8.05,4.4,.009,6.1,RED,r=.12)
        self.ribbon(0,-11.09,23,.97,2.16,9,IVORY,2)

    def curved_rooms(self,x,z,r,y,h,paint,rim,panes=24):
        # Arc of full-height windows above a curved plinth.
        self.post(x,z,r,y,h,paint,sides=panes)
        self.post(x,z,r+.134,y+.37,.085,LIMESTONE,sides=panes)
        self.post(x,z,r+.145,y+h-.411,.078,rim,sides=panes)
        self.post(x,z,r+.159,y+h-.332,.046,BRONZE,sides=panes)
        self.post(x,z,r+.121,y+h*.69,.084,rim,sides=panes)
        self.post(x,z,r+.11,y+.13,.19,rim,sides=panes)
        self.post(x,z,r+.15,y+h-.24,.21,rim,sides=panes)
        for k in range(panes):
            a=2*pi*(k+.5)/panes
            d=r*cos(pi/panes)+.025
            self.box(x+d*sin(a),y+.49,z+d*cos(a),2*r*sin(pi/panes)-.135,h-.94,.09,
                     GLASS if k%4 else GLASS2,angle=a)
            # Brass cover on each vertical joint and an eyebrow over the fanlight.
            b=a-pi/panes
            self.box(x+(r+.041)*sin(b),y+.425,z+(r+.041)*cos(b),.077,h-.814,.105,rim,angle=b)
            self.box(x+(r+.099)*sin(b),y+.487,z+(r+.099)*cos(b),.021,h-.948,.031,BRONZE,angle=b)
            self.box(x+(d+.052)*sin(a),y+h*.692,z+(d+.052)*cos(a),
                     2*r*sin(pi/panes)-.08,.051,.091,LIMESTONE,angle=a)

    def lido(self):
        self.paving(TILE,TEAL)
        self.box(0,0,-3.37,20.02,7.48,13.34,IVORY,True,r=1.72)
        self.cap(0,7.78,-3.23,20.6,13.9,PINE,1.9)
        self.ribbon(0,3.3,17,.17,3.39,7,PINE,door=3)
        for s in [-1,1]:
            self.ribbon(10.01*s,-3.4,9.7,.48,2.82,4,LAGOON,s)
            self.ribbon(10.01*s,-3.4,9.7,4.95,1.82,4,LAGOON,s)
        self.ribbon(0,-10.04,16,4.74,2.1,6,LAGOON,2)
        self.box(0,3.89,5.86,20.24,.6,8.51,LAGOON,r=3.52)
        self.box(0,4.22,5.86,20.36,.19,8.63,WHITE,r=3.57)
        self.arcade(0,8.95,17.94,3,3.99,IVORY,LAGOON,1.0)
        self.curved_rooms(-4.7,4.09,4.68,4.37,3.49,AQUA,IVORY)
        self.post(-4.7,4.09,5.13,7.76,.45,PINE,sides=32)
        self.anchor(-4.7,8.21,4.15,.78)
        self.ribbon(4.31,3.3,8.75,4.86,2.05,4,PINE)
        self.gallery(4.7,6.23,9.17,4.41,1,5,TEAL,2.8)
        self.label('海 滨 俱 乐 部',0,4.09,10.17,10.65,.37,WHITE)

    def florist(self):
        # A narrow gabled conservatory with a full-height porch.
        self.paving(CLAY,PINE)
        self.box(0,0,-2.61,9.07,4.49,16.98,AQUA,True,r=.31)
        self.ribbon(0,5.88,8.58,.16,3.58,4,PINE,door=1)
        self.box(0,4.25,-.22,9.1,1.74,21.88,GREEN)
        self.ribbon(0,10.72,8.57,4.51,1.31,5,IVORY)
        for s in [-1,1]:
            self.ribbon(s*4.535,-2.55,15.74,.51,3.38,8,PINE,s)
            self.ribbon(s*4.55,-.25,20.99,4.49,1.32,10,IVORY,s)
        self.profile([(-4.62,5.95),(4.62,5.95),(0,9.18)],-.2,21.98,GLASS2)
        for s in [-1,1]:
            self.profile([(-4.84,6.0),(0,9.27),(0,9.47),(-4.84,6.24)] if s<0 else
                         [(0,9.27),(4.84,6.0),(4.84,6.24),(0,9.47)],-.21,22.54,GREEN)
        for j in range(-3,4):
            self.box(j*1.09,5.88,10.88,.14,3.35-abs(j)*.73,.17,WHITE)
        self.arcade(0,10.41,8.53,2,4.31,PINE,IVORY)
        self.marquee(0,3.70,8.34,9.54,5.85,RED,'花 店',.98)
        self.box(0,8.38,6.75,5.3,1.12,3.37,GREEN,r=.45)
        self.anchor(0,9.5,6.75,.57)

    def parlor(self):
        # A circular sundae counter projects into an open, shaded wraparound terrace.
        ice=self.role=='ice'
        w,d=self.w,self.d
        paint,trim,flavor=(AQUA,LAGOON,RED) if ice else (LEMON,RED,PINE)
        self.paving(IVORY,trim)
        core=d*.6
        z=-d*.185
        self.box(0,0,z,w-.97,7.02,core,paint,True,r=1.82)
        self.cap(0,7.28,z,w-.25,core+.66,trim,1.97)
        self.ribbon(0,z-core/2,w-5,1.19,2.1,5,IVORY,2)
        for s in [-1,1]:
            self.ribbon(s*(w-.97)/2,z,core-3.8,.54,2.47,4,IVORY,s)
            self.ribbon(s*(w-.97)/2,z,core-3.8,4.46,1.88,4,IVORY,s)
        end=z+core/2
        self.ribbon(0,end,w-4.95,.18,3.08,6,trim,door=4)
        self.ribbon(0,end,w-5.0,4.31,2.15,5,trim)
        x=-w*.19 if ice else w*.186
        r=min(w*.194,d*.204)
        self.post(x,end+.82,r,0,3.6,None,True,32)
        self.curved_rooms(x,end+.82,r,0,3.67,paint,trim)
        self.post(x,end+.82,r+.39,.9,.21,IVORY,sides=32)
        self.box(0,3.54,end+(self.front-end)/2,w-.22,.36,self.front-end+.73,trim,r=2.45)
        self.box(0,3.84,end+(self.front-end)/2,w-.12,.19,self.front-end+.81,WHITE,r=2.55)
        self.curved_rooms(x,end+.85,r+.45,4.02,3.07,paint,IVORY)
        self.post(x,end+.85,r+.84,7,.49,flavor,sides=32)
        self.anchor(x,7.49,end+.85,.79)
        for j in [-1,0,1]:
            self.col((w/2-2.04)*j,self.front-1.26,3.62,trim,.165)
        self.marquee(-x*.82,3.36,self.front-.99,w*.53,3.42,flavor,self.name,1.12)
        self.gallery(-x*1.14,end+.08,w*.419,4.02,1,4,trim,2.06)

    def shops(self):
        # Candy store and record shop. The island shop is a single-storey rotunda.
        w,d=self.w,self.d
        if self.role=='records':
            self.paving(CLAY,RED)
            self.box(0,0,-2.76,w-.63,4.46,5.99,RED,True,r=.87)
            self.ribbon(0,-5.76,11.62,.98,2.55,5,IVORY,2)
            self.cap(0,4.57,-2.78,w-.22,6.39,PINE)
            self.post(-.55,-.58,4.45,0,4.49,None,True,32)
            self.curved_rooms(-.55,-.58,4.45,0,3.88,RED,IVORY,28)
            for j,(r,c) in enumerate([(6.03,INK),(5.82,IVORY),(5.68,INK),(5.36,RED)]):
                self.post(-.55,-.58,r,3.79+.23*j,.24,c,sides=40)
            self.anchor(-.55,4.72,-.35,.77)
            self.marquee(0,3.12,4.32,8.13,2.8,INK,'唱 片 行',1.12)
            for s in [-1,1]:
                self.col(4.55*s,2.55,3.91,RED)
        else:
            self.paving(CLAY,IVORY)
            self.box(0,0,-2,w-.84,6.2,d-4.58,ROSE,True,r=1.37)
            self.cap(0,6.36,-2,w-.3,d-3.9,RUBY,1.53)
            # A second shopfront faces the market lane at the back of the confectioner.
            back=-2-(d-4.58)/2
            self.box(0,.18,-2,w-.629,.49,d-4.36,RUBY,r=1.41)
            self.box(0,.655,-2,w-.564,.083,d-4.31,'effc469',r=1.42)
            for u in (-5.32,0,5.32):
                self.ribbon(u,back,4.42,.89,2.32,3,RUBY,2)
                self.sunblind(u,back,4.64,3.58,2,'ee85254')
                self.ribbon(u,back,3.86,4.36,.926,4,IVORY,2)
                self.box(u,4.14,back-.186,4.15,.089,.42,RUBY)
            for u in (-7.98,-2.66,2.66,7.98):
                self.box(u,.16,back-.092,.24,5.82,.23,IVORY)
                self.box(u,.12,back-.151,.34,.702,.249,RUBY)
                self.box(u,3.09,back-.187,.33,.5,.191,'lffd484')
            self.ribbon(0,self.front-4.29,w-3.67,.19,3.33,7,RUBY,door=3)
            for s in [-1,1]:
                self.ribbon(s*(self.right-.42),-2,9.1,1.04,2.56,4,IVORY,s)
                self.box(6.65*s,0,4.95,5.68,6.22,6.16,IVORY,True,r=2.14)
                self.bullseye(6.65*s,4.82,8.04,1.18,RUBY)
                self.ribbon(6.65*s,8.03,2.44,.62,2.39,2,RUBY)
                self.cap(6.65*s,6.45,4.95,6.06,6.5,RED,2.08)
            self.marquee(0,3.37,5.68,9.89,5.75,RUBY,'糖 果 铺',1.46)
            self.box(0,4.5,3.52,8.22,2.78,5.65,LEMON,r=.61)
            self.cap(0,7.65,3.52,8.76,6.15,RED)
            self.anchor(0,7.66,3.53,.79)

    def radio(self):
        self.paving(TILE,LAGOON)
        self.box(0,0,-3.89,32.3,7.68,14.57,IVORY,True,r=1.45)
        self.cap(0,7.93,-3.89,32.79,14.95,PINE,1.66)
        # The beacon stands above the circular studio.
        self.post(0,0,3.3,7.88,2.27,PINE,sides=24)
        self.post(0,0,3.59,9.88,.34,GOLD,sides=24)
        self.ribbon(0,-11.175,28.6,4.2,2.61,11,PINE,2)
        for s in [-1,1]:
            self.ribbon(s*16.15,-3.9,10.98,1.1,2.35,4,TEAL,s)
            self.ribbon(s*16.15,-3.9,10.98,4.62,2.35,4,TEAL,s)
        self.ribbon(6.3,3.395,15.85,.12,3.51,7,PINE,door=3)
        self.ribbon(6.3,3.395,15.85,4.58,2.22,7,PINE)
        self.post(-8.84,3.76,6.94,0,8.3,None,True,32)
        for k in range(2):
            self.curved_rooms(-8.84,3.76,7.0,4.12*k,4.08,AQUA,PINE,32)
        self.post(-8.84,3.76,7.43,7.98,.41,RED,sides=40)
        self.post(-8.84,3.76,5.89,8.36,.49,IVORY,sides=32)
        self.anchor(-8.84,8.86,4.56,.8)
        self.marquee(6.03,3.54,6.03,18.97,6.4,PINE,'广 播 站',1.34)
        for x in [1.52,13.34]:
            self.col(x,8.01,3.61,RED,.24)
        for j in range(5):
            self.box(14.3-j*.81,4.4,4.02,.47,5.6-abs(j-2)*.84,1.71,RED if j==2 else GOLD,r=.22)

    def band(self):
        self.paving(CLAY,PINE)
        self.box(0,0,-3.35,21.15,8.1,18.45,AQUA,True,r=.62)
        self.cap(0,self.roof,-3.35,21.66,18.87,PINE)
        self.ribbon(0,-12.575,18.9,4.74,2.38,8,PINE,2)
        for side in [-1,1]:
            self.ribbon(side*10.575,-3.35,16.62,4.87,2.23,7,IVORY,side)
        self.ribbon(0,5.875,18.6,.12,3.57,7,PINE,door=3)
        for j,x in enumerate([-7,0,7]):
            self.vault(x,7.16,7.02,10.84,4.78,2.59,[TEAL,RED,TEAL][j])
            self.bullseye(x,6.37,6.03,1.39,RED)
        for x in [-10.49,-3.5,3.5,10.49]:
            self.box(x,0,8.73,.34,4.9,7.22,IVORY,True)
            self.box(x,.72,12.34,.37,4.12,.42,PINE)
        self.marquee(0,3.8,11.12,7.9,3.31,PINE,'乐队排练房',1.18)
        self.anchor(-4.67,self.roof,3.78,.84)

    def screen(self):
        # Twin projection bays beside the memorial lanes with a sunken-in central porch.
        self.paving(TILE,RED)
        self.box(0,0,-3.43,25.25,7.95,18.44,LEMON,True,r=.45)
        self.cap(0,self.roof,-3.45,25.86,18.91,RED)
        self.ribbon(0,-12.65,21.81,4.79,2.24,8,RUBY,2)
        for s in [-1,1]:
            self.ribbon(12.625*s,-3.43,16.3,4.67,2.44,6,RUBY,s)
            self.ribbon(12.625*s,-3.43,16.3,.93,2.21,6,IVORY,s)
            self.box(s*8.45,0,8.91,7.94,7.88,7.44,PEACH,True,r=1.23)
            self.cap(s*8.45,8.26,8.78,8.49,7.98,RUBY,1.48)
            self.bullseye(s*8.45,5.22,12.69,2.12,RUBY)
            self.ribbon(s*8.45,12.63,5.36,.56,2.04,3,IVORY)
        self.ribbon(0,5.79,8.33,.15,3.65,4,PINE,door=1)
        self.marquee(0,3.78,9.0,10.66,7.08,RED,'放 映 间',1.42)
        self.box(0,5.12,8.18,9.97,2.82,6.09,IVORY)
        for k in range(3):
            self.box(0,5.56+k*.8,11.23,9.45,.34,.35,LAGOON)
        self.cap(0,8.24,8.39,10.51,6.31,RED)
        self.anchor(0,8.24,8.72,.83)

    def rink(self):
        # This is a roller skate shop facing its practice court, distinct from the big island oval.
        self.paving(TILE,LAGOON)
        self.box(0,0,-7.84,28.18,7.88,8.82,SEA,True,r=.71)
        self.cap(0,8.22,-7.79,28.73,9.26,PINE)
        self.ribbon(0,-3.43,26.05,.12,3.45,9,PINE,door=4)
        self.ribbon(0,-3.43,26.05,4.65,2.36,10,IVORY)
        self.ribbon(0,-12.25,25.95,.8,2.44,9,IVORY,2)
        self.marquee(0,3.41,-2.02,27.08,5.03,LAGOON,'轮 滑 行',1.25)
        self.anchor(-6.46,8.22,-5.74,.92)
        for s in [-1,1]:
            self.box(12.72*s,0,3.07,3.11,3.94,15.38,LEMON,True,r=1.1)
            self.cap(12.72*s,4.05,3.07,3.52,15.86,RED,1.21)
            self.ribbon(11.165*s,3.24,12.45,.83,2.65,5,PINE,-s)
            self.ribbon(14.275*s,3.24,12.45,.83,2.65,5,PINE,s)
            self.bullseye(12.72*s,2.35,10.79,.96,LAGOON)
            self.box(7.42*s,0,11.07,7.78,.69,.28,LAGOON,True)
            self.box(7.42*s,.63,11.07,7.97,.15,.41,GOLD)
        self.box(0,.023,5.37,20.71,.01,10.29,TEAL,r=3.9)
        self.ring(0,.036,5.37,20.15,9.67,3.86,.14,WHITE)
        self.ring(0,.036,5.37,13.69,3.2,1.57,.19,GOLD)
        self.box(0,.038,5.37,.12,.009,9.44,IVORY)
        self.ring(0,.051,5.37,5.6,5.6,2.8,.15,IVORY)

    def ballroom(self):
        self.paving(CLAY,GOLD)
        self.box(0,0,-4.51,22.84,9.95,12.6,ROSE,True,r=1.64)
        self.cap(0,10.26,-4.44,23.19,12.91,RUBY,1.44)
        self.ribbon(0,-10.81,18.29,4.28,3.98,7,IVORY,2)
        self.post(0,.32,7.06,0,10.75,RUBY,True,36)
        self.curved_rooms(0,.32,7.16,0,4.71,LAGOON,GOLD,32)
        self.curved_rooms(0,.32,7.28,4.71,5.96,RED,IVORY,32)
        for k in range(3):
            self.post(0,.32,8.23-.5*k,10.5+.47*k,.51,[RUBY,IVORY,RED][k],sides=40)
        self.anchor(0,11.95,3.48,1.0)
        for s in [-1,1]:
            self.ribbon(11.42*s,-4.53,8.8,1.28,3.09,3,IVORY,s)
            self.ribbon(11.42*s,-4.53,8.8,5.67,3.09,3,IVORY,s)
            for j in range(3):
                x=(8.63+.98*j)*s
                h=13.71-1.48*j
                self.box(x,0,3.92,.93,h,6.75,[RED,LEMON,RED][j],True,r=.36)
                self.box(x,1.26,7.32,.24,h-1.82,.19,WHITE,r=.09)
            self.col(7.58*s,8.14,4.63,RUBY,.28)
        self.marquee(0,4.26,7.24,18.14,6.95,RUBY,'舞   厅',1.68)
        for k in range(3):
            self.ring(0,.024+k*.002,5.49,16-k,10.08-k,4.83-k*.5,.18,[IVORY,RED,IVORY][k])

    def pitch(self,x,z,w,d,y,rise,paint):
        self.profile([(x-w/2,y),(x+w/2,y),(x,y+rise)],z,d,IVORY)
        tile='r'+paint[1:]
        for s in [-1,1]:
            dx=s*(w*.5+.38)
            verts=[(x,y+rise),(x+dx,y-.24),(x+dx,y+.055),(x,y+rise+.30)]
            self.profile(verts if s>0 else verts[::-1],z,d+.85,tile)
            self.box(x+dx,y-.18,z,.16,.14,d+.96,ZINC,r=.04)
        self.box(x,y+rise+.19,z,.28,.21,d+1.14,tile,r=.10)

    def pines(self):
        # Two offset wings open into a mountain forecourt, mirrored across the road.
        w,d=self.w,self.d
        s=1 if self.i==56 else -1
        trim=PINE if s==1 else RED
        self.paving(CLAY,IVORY)
        self.box(0,0,-3.32,w-.98,7.31,9.82,'pf2dcad',True)
        for side in (-1,1):
            for base in (1.11,4.57):
                for u in (-5.88,-2.11):
                    self.ribbon(side*(w-.98)/2,u,2.51,base,1.73,2,trim,side)
        self.pitch(0,-3.32,w-.98,9.82,7.31,3.39,trim)
        self.ribbon(0,-8.23,w-2.24,1.18,1.66,6,IVORY,2)
        self.ribbon(0,-8.23,w-2.24,4.52,1.66,6,IVORY,2)
        self.ribbon(0,1.59,w-2.54,.11,3.12,6,trim,door=2)
        self.ribbon(0,1.59,w-2.54,4.27,2.2,6,trim)
        self.bullseye(0,8.61,1.62,.95,trim)
        x=s*(w*.5-4.32)
        self.box(x,0,4.30,7.20,6.97,7.52,IVORY,True)
        self.pitch(x,4.30,7.26,7.52,6.97,2.63,trim)
        for y in [1.0,4.3]:
            self.ribbon(x,8.06,6.41,y,1.88,3,trim)
            if y==1.0:
                self.sunblind(x,8.06,6.51,3.04,0,'p3e877d' if s==1 else 'pbe5848')
            for sign in [-1,1]:
                self.ribbon(x+sign*3.60,4.54,5.91,y,1.9,3,trim,sign)
        self.gallery(x,8.07,6.54,3.91,1,4,trim,.83)
        self.marquee(-s*3.92,3.29,3.29,w-8.67,4.67,trim,'山 口 旅 店',1.08)
        self.gallery(-s*3.89,1.64,w-9.00,4.28,1,5,trim,1.04)
        for dx in [-1,1]:
            self.col(-s*3.92+dx*(w-10.33)/2,4.78,3.29,trim,.19)

    def windows(self,x,z,w,d,y,height,front=True,variant=0):
        # Paired apartment windows with wider, quieter stair bays at the rear.
        hh=min(1.99,height-.98)
        count=max(2,round(w/(4.05 if variant else 3.5)))
        for s in [-1,1]:
            if s>0 and not front:
                continue
            for j,u in enumerate(divisions(x,w-1.23,count)):
                wid=min(2.67,(w-1.23)/count-.56)
                self.ribbon(u,z+s*d/2,wid,y+.64,hh,2,IVORY,0 if s>0 else 2)
                if s==1 and variant and j%2==0:
                    self.box(u,y+.694+hh,z+d/2+.19,wid+.24,.105,.49,self.trim)
                    if wid>1.9 and (w-1.23)/count-wid>.81:
                        # Occasional timber shutters keep the rhythm varied
                        # without covering every opening with hardware.
                        for side in [-1,1]:
                            sx=u+side*(wid*.5+.225)
                            self.box(sx,y+.67,z+d/2+.082,.356,hh-.045,.157,self.trim)
                            self.box(sx,y+.774,z+d/2+.17,.26,hh-.253,.045,'w966e4e')
                            for hy in (.21,.70):
                                self.box(sx,y+.67+hh*hy,z+d/2+.197,.326,.058,.035,BRONZE)
        for s in [-1,1]:
            num=max(1,round((d-1.5)/4.0))
            for v in divisions(z,d-1.35,num):
                self.ribbon(x+s*w/2,v,min(2.45,(d-1.35)/num-.55),y+.61,hh,2,IVORY,s)

    def lower(self,x,z,w,d,h,dye,trim):
        self.box(x,0,z,w,h,d,dye,True,r=.43)
        self.box(x,.249,z,w+.14,.234,d+.14,LIMESTONE,r=.5)
        self.box(x,.468,z,w+.16,.073,d+.16,trim,r=.51)
        # Keep the shop bays clear of the glazed corner drum.
        inset=getattr(self,'drum_width',0)
        self.domestic_bays(x-inset/2,z+d*.5,w-abs(inset),h,entry=True)
        self.domestic_bays(x,z-d*.5,w-.57,h,2)
        for s in (-1,1):
            cut=abs(inset)*.54 if s*inset>0 else 0
            self.domestic_bays(x+s*w/2,z-cut/2,d-cut,h,s)

    def quay_house_06(self):
        """A stepped, three-storey seaside townhouse with a glazed corner bay."""
        w,d=self.w-.87,self.d-.82
        front=d*.5
        lower_front=front-3.2*.5-2.2
        middle_front=front-5.3*.5-2.85
        upper_front=front-7.7*.5-3.65
        warm_stone='pfff0d7'
        sea_glaze='e489a8f'
        dark_glaze='g31556a'
        roof_tile='eb84a50'
        brass='effb632'

        self.paving('pcde2d7',warm_stone)
        # The lower shop floor is broad and sheltered, with the upper two floors
        # stepping back so the silhouette reads as a real coastal townhouse.
        self.box(0,0,-2.2,w,3.76,d-3.2,PEACH,True,r=.24)
        self.box(0,3.745,-2.85,w-.62,3.595,d-5.3,IVORY,True,r=.22)
        self.box(0,7.325,-3.65,w-2.1,3.735,d-7.7,IVORY,True,r=.2)
        self.box(0,0,-2.2,w+.24,.72,d-3.0,warm_stone,True,r=.2)

        # Limestone bands articulate each floor and protect the projecting ledges.
        self.cap(0,3.78,-2.2,w+.26,d-3.0,sea_glaze,.28,.24)
        self.cap(0,7.38,-2.85,w-.28,d-5.0,PEACH,.25,.22)
        self.cap(0,11.13,-3.65,w-1.55,d-7.1,sea_glaze,.26,.28)

        # Preserve the stepped silhouette around No. 06. Its exposed side
        # and rear elevations have the same bays as the front upper rooms.
        for level,(cx,cz,span,depth,base) in enumerate((
                (0,-2.2,w,d-3.2,0),(0,-2.85,w-.62,d-5.3,3.76),
                (0,-3.65,w-2.1,d-7.7,7.34))):
            if not level:
                self.domestic_bays(cx,cz-depth*.5,span-.87,3.76,2)
            else:
                for u in divisions(cx,span-1.33,5):
                    self.ribbon(u,cz-depth*.5,2.18,base+.77,1.85,2,IVORY,2)
            for side in (-1,1):
                cut=2.82 if side==1 else 0
                for v in divisions(cz-cut/2,depth-1.73-cut,3):
                    self.ribbon(cx+side*span/2,v,2.4,base+.806,1.857,2,IVORY,side)
        # Deep storefront glazing sits behind a continuous shaded canopy.
        self.ribbon(0,lower_front+.09,w-2.25,.72,2.57,7,IVORY,door=3,deep=True)
        for x in [-w*.5+1.05,*divisions(0,w-2.1,6),w*.5-1.05]:
            self.col(x,lower_front+.48,3.48,sea_glaze,.12)
        self.box(0,3.38,lower_front+.34,w-.18,.3,1.12,sea_glaze,r=.14)
        self.box(0,3.312,lower_front+.76,w-.38,.077,.222,LIMESTONE)
        self.box(0,3.64,lower_front+.36,w-.48,.08,.88,brass,r=.12)

        # Five framed upper windows, split into two short balconies.
        for idx,x in enumerate(divisions(0,w-3.4,5)):
            self.ribbon(x,middle_front+.09,2.78,4.35,2.28,2,IVORY,deep=True)
            self.arch(x,middle_front+.1,2.8,6.34,.53,6.93,.25,sea_glaze,IVORY)
            if idx in (0,2):
                self.sunblind(x,middle_front+.14,2.75,6.67,0,'pb85546')
            if idx in (1,3):
                self.gallery(x,middle_front+.01,3.35,4.02,1,3,sea_glaze,.72)

        # A quieter third-floor rhythm and a projecting bay give the roofline depth.
        for x in divisions(0,w-4.2,4):
            self.ribbon(x,upper_front+.09,2.68,8.08,2.11,2,IVORY,deep=True)
            self.arch(x,upper_front+.1,2.7,10.02,.47,10.57,.23,sea_glaze,IVORY)
        bay_x=w*.5-3.1
        bay_z=lower_front-1.05
        self.post(bay_x,bay_z,2.02,0,10.82,warm_stone,True,8)
        for y in (3.77,7.38,10.78):
            self.post(bay_x,bay_z,2.14,y,.15,sea_glaze,sides=8)
        for y in (1.02,4.73,8.24):
            self.box(bay_x,y,bay_z+1.89,1.2,1.88,.18,dark_glaze,r=.18)
            self.box(bay_x,y,bay_z+2.0,1.31,.12,.08,brass,r=.04)

        # Terracotta roof, small dormers and a restrained brass ridge cap.
        self.pitch(0,-3.65,w-2.0,d-7.6,11.18,2.18,roof_tile)
        for x in (-4.45,0,4.45):
            self.box(x,11.22,3.27,2.18,1.22,.66,PEACH,True,r=.16)
            self.box(x,11.49,3.63,1.47,.58,.12,dark_glaze,r=.12)
            self.box(x,12.1,3.31,2.4,.16,.74,IVORY,r=.08)
        self.box(0,13.35,-3.65,.34,.2,d-6.8,brass,r=.08)
        self.box(-w*.5+2.0,4.12,lower_front+.73,.9,.47,.12,IVORY,r=.1)
        self.label('06',-w*.5+2.0,4.21,lower_front+.81,.58,.28,sea_glaze)

    def street(self):
        i,w,d,top=self.i,self.w-.87,self.d-.82,self.roof
        front=d/2
        trim,wall,accent=self.trim,self.wall,self.accent
        if i==6:
            self.quay_house_06()
            return
        # Keep full bearing under track feet and keep new terraces inside the coping.
        bearing=i in {14,17,33,43,45,52}
        through=i in {9,15,22,28,32,34,38,47,51,55}
        bend=i in {6,12,16,18,21,25,27,30,35,42,46,49,53}
        loggia=i in {11,13,17,23,26,31,37,43,48}
        if i in {57,58}:
            self.paving()
            self.lower(0,-1.42,w,d-2.84,3.8,wall,trim)
            if i==57:
                self.pitch(0,-1.42,w,d-2.84,3.8,2.85,trim)
            else:
                self.cap(0,4.19,-1.42,w+.4,d-2.44,trim)
                self.mount=[0,4.21,-1.42]
            self.cap(0,3.53,front-1.63,w-.31,3.74,accent)
            for x in divisions(0,w,4):
                self.col(x,front-.59,3.25,trim)
            return
        h=3.65+.13*((i-1)%3)
        delta=(top-h-.21)/(self.floors-1)
        self.paving(TILE if 26<i<37 or loggia else 'pf1d6b2',IVORY)
        if through:
            gap=min(5.16,w*.26)
            for s in [-1,1]:
                dx=s*(w+gap)*.25
                self.lower(dx,0,(w-gap)/2,d,h,wall if s<0 else IVORY,trim)
            for v in [-front+.17,front-.17]:
                self.arch(0,v,gap,2.34,1.18,h,.42,trim,IVORY)
            self.box(0,.024,0,gap-.09,.011,d-.06,'a'+CLAY[1:])
            for x in [gap*.37,-gap*.37]:
                self.box(x,.037,0,.14,.008,d-.12,IVORY)
        elif loggia:
            setback=min(d*.29,4.01)
            self.lower(0,-setback/2,w,d-setback,h,IVORY,trim)
            self.arcade(0,front-.31,w-.55,max(3,round(w/4.55)),h,wall,trim,.9)
        else:
            setback=3.56 if bend else 2.43
            if bend:
                self.drum_width=(-1 if i%2 else 1)*2*min(3.74,w*.224,d*.24)
            self.lower(0,-setback/2,w,d-setback,h,wall,trim)
            for x in divisions(0,w,4):
                self.col(x,front-.69,h-.24,trim,.135)
                self.post(x,front-.69,.236,h-.53,.132,LIMESTONE,sides=12)
                self.box(x,h-.405,front-.69,.574,.14,.574,STONE)
        self.cap(0,h+.05,0,w+.5,d+.5,trim,.61,.42)
        # Three-dimensional setback at the upper levels, plus the occasional corner rotunda.
        if bend:
            s=-1 if i%2 else 1
            r=min(3.74,w*.224,d*.24)
            x,z=s*(w*.5-r),front-r
            self.post(x,z,r,0,h,None,True,24)
            self.curved_rooms(x,z,r,0,h,wall,trim)
            self.box(0,h,-1.31,w-.16,top-h-.19,d-2.62,wall,r=.54)
            for k in range(self.floors-1):
                y=h+delta*k
                self.windows(0,-1.31,w-.16,d-2.62,y,delta,False)
                self.curved_rooms(x,z,r+.15,y,delta,wall,trim)
                length=w-2*r-1.51
                self.ribbon(-s*r,front-2.62,length,y+.46,delta-.95,max(2,round(length/2.6)),IVORY)
                # Cantilevered horizontal shades on the sunny upper galleries.
                self.box(-s*r,y+delta-.417,front-2.16,length+.24,.094,1.079,trim,r=.097)
                self.box(-s*r,y+delta-.327,front-1.655,length+.194,.058,.089,accent)
                for u in divisions(-s*r,length-.63,5):
                    self.box(u,y+delta-.594,front-2.35,.103,.218,.578,LIMESTONE)
                self.gallery(-s*r,front-2.6,length+.1,y+.1,1,4,trim,1.29)
            self.cap(0,top,-1.32,w+.24,d-2.16,trim)
            rotunda(self,x,top,z,r,trim)
        else:
            setback=.13 if bearing or loggia else min(2.23,d*.14)
            width=w if bearing else w-(1.8 if through else .42)
            for k in range(self.floors-1):
                y=h+delta*k
                cut=.0 if bearing else k*1.51
                ww=width-cut
                dd=d-setback-cut
                self.box(0,y-(.015 if k>0 else 0),-(setback+cut)/2,ww,delta+(.015 if k>0 else 0),dd,wall if k==0 or self.i%3 else IVORY)
                self.windows(0,-(setback+cut)/2,ww,dd,y,delta,True,i%2)
                if through or not loggia:
                    self.gallery(0,front-setback-cut,ww*.73,y+.01,1,max(3,int(ww/3.7)),trim,1.08)
                if k<self.floors-2:
                    self.cap(0,y+delta,-(setback+cut)/2,ww+.51,dd+.51,accent,.31,.24)
            self.cap(0,top,-(setback+cut)/2,ww+.58,dd+.58,trim,.42,.4)
        self.mount=[0,top+.015,-1.3 if bend else -(setback+cut)/2]


def build():
    glb=Export(ZONES/'zone_houses_base.glb')
    rooftops=Rooftops(ZONES)
    methods={'ice':'parlor','cafe':'parlor','records':'shops','candy':'shops','':'street'}
    for name in glb.nodes:
        if name.endswith('的屋顶'):
            continue
        i=int(name[:2])
        lot=Lot(i,name,houses[i-1])
        if build_central_lot(lot, glb.nodes[name]):
            lot.roof_reserved = True
        else:
            getattr(lot,methods.get(lot.role,lot.role))()
            lot.finish_facades()
        if lot.mount and lot.roof_edges:
            x,y,z,w,d=lot.roof_edges[-1]
            rooftops.add(glb.nodes[name],(x,y+.015,z),w,d,i,lot.trim,getattr(lot,'drum_width',0))
        dress_courts(lot,glb.nodes[name])
        glb.emit(name,lot)
    rooftops.save()
    from upper_walk import upper_field
    from bridge_returns import trim_returns
    trim_returns(ZONES)
    upper_field(ZONES)
    glb.save(ZONES/'zone_city_blocks.glb')
    manifest=ZONES.parent/'data/city_manifest.json'
    if manifest.exists():
        data=json.loads(manifest.read_text(encoding="utf-8"))
        align_manifest(data)
        manifest.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8")


if __name__=='__main__':
    build()

