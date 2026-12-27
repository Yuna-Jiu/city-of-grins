"""Hall 22 / Blender master and game export. Run lettering.py first.
blender -b --factory-startup -P tools/arcade22/build.py
Coordinates below are (right, toward street, above arcade floor) in metres.
Separate batches keep draw calls low while retaining movable pieces and named machines.
"""
from pathlib import Path
from math import sin, cos, pi, tau, hypot
from mathutils import Vector
import bpy, json, random, sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'work'/'arcade22'
GLB=ROOT/'godot/assets/zones/zone_arcade22.glb'
uv=json.loads((OUT/'uv.json').read_text('utf-8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='22  /  游戏厅'
atlas=bpy.data.images.load(str(OUT/'A22.png'))
atlas.pack()
# Keep the capsule colours independent of the claw cabinet's geometry.
rng=random.Random(2201)
for _ in range(72):rng.random()  # Original offset in the palette sequence.
# sRGB enamel, satin metal, diffuser, lamps, glass and two-sided printed panels.
ink='0d1d38'
black='080f24'
deep='102862'
navy='123981'
blue='165eda'
sky='119ee7'
sea='00bccc'
mint='17d8b0'
white='f8f5de'
snow='d8eeff'
coral='f53550'
red='ba1935'
orange='fc6d21'
gold='ffb825'
lemon='ffe868'
pink='fb4982'
purple='8945df'
steel='^95afcf'
chrome='^daedfc'
gun='^344764'
ice='!91f8ff'
hot='!ff4767'
sun='!ffdb68'
milk='!fff8e3'
aqua='!09ccea'
glass='@9adbf7'
sys.path.insert(0,str(HERE.parent))
import blender_parts as parts
from blender_parts import (
    create_scene, box, plate, disc, cyl, lathe, ball, decal, profile_x, pipe,
    rod, angles, arch, torus, star, child, face, add, part, light, cam, strip,
    grid, lerp, mats, sides,
)
parts.prepare("A22",atlas,uv)

def render_view(c,name):
    scene.camera=c
    scene.render.resolution_percentage=60
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=80
    scene.render.filepath=str(OUT/(name+'.jpg'))
    scene.cycles.samples=10
    use_gpu()
    bpy.ops.render.render(write_still=True)
def use_gpu():
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type=next(i[0] for i in prefs.get_device_types(bpy.context) if 'OPTIX' in i[0])
        prefs.refresh_devices()
        for f in prefs.devices:f.use=f.type==prefs.compute_device_type
        if any(f.use for f in prefs.devices):scene.cycles.device='GPU'
    except Exception as exc:print('CPU preview:',exc)
create_scene()

# Shared construction for one-coin amusement cabinets.
def plinth(w,b,c):
    box(0,0,.07,w-.10,b-.07,.14,black,.085,.014)
    box(0,0,.152,w,b,.107,c,.08,.017)
    box(0,0,.193,w+.004,b+.006,.018,gun,.089)
    for s in sides:
        box(s*(w/2-.13),b/2-.036,.044,.13,.093,.068,gun,.015)
def coin(x,d,h):
    plate(x,d,h,.171,.285,.038,black,.019)
    plate(x,d+.025,h,.149,.26,.036,steel,.018)
    plate(x,d+.047,h+.032,.111,.145,.019,gun,.01)
    plate(x-.012,d+.058,h+.043,.021,.087,.009,black,.008,.001)
    plate(x+.034,d+.063,h+.04,.026,.071,.018,hot,.009,.002)
    plate(x,d+.049,h-.076,.094,.047,.016,black,.007,.002)
    disc(x,d+.06,h-.106,.011,.006,chrome,8)
    for s in sides:disc(x+.052*s,d+.046,h+.113,.007,.007,black,8)
def vent(x,d,h,w,n=5):
    for i in range(n):plate(x,d,h-.027*i,w,.014,.009,black,.006,0,n=2)
def button(x,d,h,col,r=.053):
    cyl(x,d,h,r*1.26,.027,black,n=16,e=.005)
    cyl(x,d,h+.014,r*1.07,.018,chrome,n=16)
    cyl(x,d,h+.035,r,.039,col,n=20,e=.009)
def stick(x,d,h,col=coral):
    lathe((x,d,h),[(.087,0),(.091,.02),(.067,.027),(.052,.037),(.039,.051)],black,n=16)
    cyl(x,d,h+.096,.017,.136,chrome,n=12)
    ball(x,d,h+.174,.063,col)
def marquee(x,d,h,w,t,col,tag):
    plate(x,d,h,w,t,.255,col,min(.11,t*.3),.023)
    plate(x,d+.126,h,w-.064,t-.054,.052,ink,.065,.009)
    plate(x,d+.154,h,w-.121,t-.091,.02,milk,.027,.003)
    decal('top_'+tag,x,d+.165,h,w-.149,t-.112)
def keys(x,d,h,c):
    stick(x-.21,d,h,c)
    for j in range(3):button(x+.014+j*.103,d+.039*cos(j*1.8),h,[hot,sun,ice][j],.038)
def screen(x,d,h,w,t,tag,tilt=.15):
    plate(x,d,h,w+.108,t+.118,.104,black,.057,.012,tilt)
    plate(x,d+.042*cos(tilt),h+.042*sin(tilt),w+.031,t+.03,.032,gun,.021,.005,tilt)
    decal('screen'+str(tag),x,d+.060*cos(tilt),h+.060*sin(tilt),w,t,tilt)
def standard(k):
    parts.current.obj['cartridge']=('surf','comet','bounce')[k]
    key,col,n,glow=[('surf',sky,0,ice),('comet',purple,1,hot),('bounce',mint,5,sun)][k]
    plinth(1.17,1.03,ink)
    # Molded kickplate, cantilever, setback at the screen, glare hood.
    profile=[(-.48,.185),(.447,.185),(.447,.53),(.35,.77),(.668,.895),(.65,1.036),(.348,1.083),(.18,1.86),(.38,1.93),(.39,2.20),(-.26,2.30),(-.48,2.18)]
    profile_x(0,0,0,1.02,profile,deep)
    for s in sides:
        profile_x(.537*s,0,0,.068,profile,col)
        pipe([(.542*s,a+.007,h) for a,h in profile[1:10]],.018,glow,7)
        plate(s*.45,.408,.437,.06,.37,.133,col,.02)
        profile_x(s*.567,0,0,.022,[(-.4,.286),(.14,.286),(.267,.635),(-.07,1.03),(-.38,1.48)],navy)
        for j in range(3):rod((s*.58,-.31,.63+j*.115),(s*.58,.13,.39+j*.115),.022,white)
    plate(0,.445,.44,.74,.42,.038,navy,.045)
    coin(.16,.464,.466)
    vent(-.166,.467,.516,.23,6)
    box(0,.47,.932,1.178,.50,.147,col,.092,.017)
    box(0,.48,1.01,1.096,.438,.03,ink,.058,.006)
    keys(0,.534,1.026,coral if k!=1 else gold)
    for s in sides:
        disc(s*.35,.72,.944,.028,.012,glow,12)
        disc(s*.455,.72,.944,.028,.012,glow,12)
    screen(0,.317,1.488,.875,.651,n,.207)
    plate(0,.31,1.934,1.12,.085,.243,black,.034)
    for s in sides:vent(s*.36,.435,1.948,.24,2)
    marquee(0,.284,2.154,1.227,.401,col,key)
    box(0,-.059,2.308,1.134,.545,.054,col,.03,.01)
def dial():
    plinth(1.345,1.17,coral)
    profile_x(0,0,0,1.03,[(-.53,.13),(.479,.13),(.365,.75),(.74,.92),(.60,1.017),(.06,1.03),(.12,1.79),(-.52,1.79)],red)
    for s in sides:
        box(s*.513,-.236,1.04,.096,.553,1.652,coral,.046,.011)
        plate(s*.537,.101,.579,.161,.69,.73,coral,.07,.01)
        rod((s*.543,.476,.275),(s*.543,.476,.813),.016,sun)
    plate(0,.437,.437,.798,.451,.116,ink,.056)
    coin(0,.5,.464)
    box(0,.376,.923,1.292,.775,.175,coral,.16,.02)
    box(0,.396,1.021,1.183,.656,.05,ink,.163,.009)
    button(0,.535,1.045,sun,.129)
    for s in sides:
        for j in range(3):
            button((.256+j*.071)*s,.499-j*.021,1.04,[hot,sun,ice][j],.026)
    decal('tick',0,.771,.935,.526,.105)
    for r,d,c,t in [(.71,-.093,red,.51),(.675,.168,white,.092),(.628,.221,gold,.079),(.583,.259,ink,.066),(.357,.297,navy,.022),(.241,.324,red,.025)]:
        disc(0,d,1.719,r,t,c,48,.009)
    for j,a in enumerate(angles(32)):
        s,cc=sin(a),cos(a)
        disc(.646*s,.268,1.719+.646*cc,.027,.025,milk if j%2 else sun,10)
        r=.406 if j%4==0 else .471
        rod((s*r,.31,1.719+cc*r),(s*.538,.31,1.719+cc*.538),.017,ice if j%4 else milk,6)
    arch(0,.337,1.719,.506,pi*.38,pi*.62,.055,'!3bff93',14)
    torus(0,.321,1.719,.36,.012,aqua)
    arch(0,.331,1.719,.285,pi*.38,pi*.62,.022,'!3bff93',12)
    star(0,.341,1.719,.227,gold)
    with child('DialNeedle',(0,.383,1.719)):
        rod((0,0,-.154),(0,0,.508),.025,hot,8)
        face([(-.075,.001,.441),(0,.001,.574),(.075,.001,.441)],milk)
        disc(0,0,0,.086,.121,gold,20,.012)
        disc(0,.07,0,.05,.03,milk,18)
    for s in sides:box(.39*s,-.091,2.331,.088,.143,.522,steel,.02)
    marquee(0,-.003,2.554,1.179,.367,orange,'dial')

def inside_scratches():
    # Each stroke follows a slightly different arc, with a blunt start and a
    # tapered end. Keep the central sightline to the moving claw clear.
    rough=random.Random(2237)
    def scratch(x,z,dx,dz,bow,width):
        points=[]
        catch=rough.uniform(.34,.67)
        slip=rough.uniform(.004,.013)*rough.choice((-1,1))
        profile=((0,.09),(.058,.95),(.18,1),(catch-.09,.62),(catch,.28),
                 (catch+.04,.83),(catch+.10,.64),(.84,.42),(.94,.29),(1,.04))
        for t,p in profile:
            drift=slip*min(1,max(0,(t-catch)/.04))
            u=x+t*dx+4*t*(1-t)*bow+drift+rough.uniform(-.0026,.0026)
            half=width*p*rough.uniform(.78,1.24)*.5
            points.extend([(u-half,.5725,z-dz*t),(u+half,.5725,z-dz*t)])
        add(points,[(i,i+1,i+3,i+2) for i in range(0,len(points)-2,2)],'?e2f6ff')
    # Right of the carriage, several long scores and a shorter second pass.
    scratch(.275,1.824,-.076,.216,.006,.0036)
    scratch(.322,1.89,-.118,.358,.014,.0053)
    scratch(.356,1.862,-.093,.312,.021,.0048)
    scratch(.404,1.798,-.072,.215,.012,.0034)
    scratch(.326,1.693,-.043,.119,.006,.0020)
    scratch(.378,1.542,-.031,.116,-.004,.0027)
    scratch(.424,1.586,-.05,.235,-.006,.0046)
    scratch(.475,1.606,-.064,.277,-.004,.0037)
    scratch(.513,1.542,-.046,.164,-.009,.0029)
    # Under the notice, a drag in the other direction and short traces below.
    scratch(-.532,1.606,.075,.134,-.008,.0025)
    scratch(-.505,1.712,.116,.27,-.006,.0043)
    scratch(-.46,1.734,.113,.312,-.019,.0049)
    scratch(-.411,1.674,.073,.193,-.014,.0034)
    scratch(-.412,1.535,.046,.089,-.006,.0023)
    scratch(-.229,1.412,.047,.088,-.003,.0023)
    scratch(-.204,1.449,.071,.153,-.011,.0036)
    scratch(-.163,1.427,.051,.118,-.002,.0027)

def crane():
    plinth(1.565,1.30,blue)
    box(0,0,.526,1.502,1.243,.764,snow,.113,.018)
    plate(0,.622,.489,1.307,.512,.045,sky,.074,.008)
    plate(-.272,.655,.464,.579,.382,.078,white,.112,.012)
    plate(-.272,.693,.464,.496,.312,.023,ink,.088,.004)
    plate(-.272,.708,.495,.436,.198,.013,deep,.044,.002)
    decal('out',-.272,.718,.572,.288,.064,lit=False)
    box(-.272,.733,.306,.544,.231,.059,blue,.035,.007)
    box(-.272,.761,.339,.476,.154,.015,ink,.025,.005)
    for s in sides:
        box(-.272+s*.248,.752,.36,.045,.186,.116,blue,.014,.006)
    coin(.36,.653,.516)
    box(0,.644,.866,1.271,.53,.189,blue,.135,.021)
    box(0,.658,.963,1.158,.44,.03,white,.129,.006)
    stick(-.31,.731,.98,pink)
    button(.31,.722,.98,hot,.078)
    plate(0,.913,.868,.45,.117,.02,ink,.019)
    decal('replay',0,.926,.867,.38,.081)
    for s in sides:
        for y in (-.579,.579):
            box(.694*s,y,1.584,.108,.103,1.461,blue,.039,.008)
            if y>0:
                rod((.694*s,.631,.951),(.694*s,.631,2.246),.018,ice)
        box(s*.707,0,1.59,.006,1.115,1.40,glass)
        box(s*.644,.006,2.191,.046,1.08,.063,steel)
    box(0,-.606,1.59,1.423,.05,1.457,blue,.012)
    decal('foil',0,-.578,1.57,1.337,1.337)
    box(0,0,.928,1.385,1.17,.071,cyan_base,.02)
    box(0,.012,2.327,1.534,1.295,.146,white,.10,.018)
    box(0,.019,2.418,1.63,1.341,.152,blue,.122,.021)
    box(0,.006,2.505,1.529,1.233,.041,sky,.079,.011)
    marquee(0,.587,2.372,1.621,.453,blue,'prize')
    for s in sides:
        rod((s*.48,-.556,2.25),(s*.48,.504,2.25),.025,milk)
    box(0,.576,1.598,1.323,.006,1.331,glass)
    # Back-printed label and hairline scuffs sit on the inside of the pane.
    plate(-.30,.573,1.891,.549,.145,.004,white,.008,.0)
    decal('notice',-.30,.581,1.891,.527,.127,lit=False)
    inside_scratches()
    # The chute and its clear fence sit on an empty shelf.
    box(-.456,.374,.965,.391,.359,.034,ink,.041)
    plate(-.445,.181,1.071,.422,.228,.02,glass)
    box(-.241,.37,1.073,.017,.405,.231,glass)
    for a,b in [((-.649,.18,1.186),(-.241,.18,1.186)),((-.241,.18,1.186),(-.241,.564,1.186))]:rod(a,b,.012,chrome)
    with child('CraneRail',(0,0,2.165)):
        for y in [-.056,.056]:rod((-.663,y,0),(.663,y,0),.021,chrome,10)
        for s in sides:box(s*.628,0,0,.092,.189,.089,ink,.012)
        with child('CraneCart',(-.34,0,0)):
            box(0,0,0,.204,.214,.15,orange,.03,.012)
            for s in sides:disc(s*.061,.111,0,.022,.017,gun,12)
            with child('CraneCord',(0,0,-.057)) as cable:
                cable.scale.z=.306
                cyl(0,0,-.5,.008,1,gun,n=8)
            with child('CraneHead',(0,0,-.363)):
                lathe((0,0,0),[(.076,-.084),(.09,-.038),(.089,.043),(.048,.078),(.023,.096)],chrome,n=16)
                cyl(0,0,0,.092,.044,blue,n=20)
                for j,a in enumerate(angles(3)):
                    with child('Tine'+str(j),(sin(a)*.049,cos(a)*.049,-.051),a):
                        rod((0,0,0),(0,.105,-.111),.017,gun)
                        rod((0,.105,-.111),(0,.117,-.229),.016,chrome)
                        rod((0,.117,-.229),(0,.065,-.261),.014,gun)
                        cyl(0,.105,-.111,.025,.045,blue,'x',10)
cyan_base='55d4fc'

def machine(name,loc,wh,func,yaw=0,group='20  |  技巧街机'):
    with part(name,group,(*loc,0),yaw) as o:
        o['box']=[float(x) for x in wh]
        func()
def north_bank():
    for k,x in enumerate((-2.81,-1.47,3.04,4.42,5.78)):
        machine('CoinNorth'+str(k),(x,-7.40),(1.15,1.34,.09),lambda:standard((1,0,2,1,0)[k]))
    machine('PrizePort',(.122,-7.332),(1.55,1.555,.144),crane,group='21  |  抓娃娃')
    machine('Dial',(1.684,-7.36),(1.34,1.361,.115),dial)
    with part('NorthBenchLights','02  |  室内'):
        for x in (-2.15,.12,1.68,3.67,5.62):
            box(x,-7.34,2.964,1.61,.38,.119,ink,.096,.014)
            box(x,-7.335,2.903,1.55,.29,.026,ice,.07,.004)
            for s in sides:
                box(x+s*.511,-7.641,2.994,.055,.668,.067,gun,.014)
                box(x+s*.511,-8.029,2.994,.088,.417,.146,steel,.016)
        box(1.47,-8.099,2.992,10.6,.178,.128,deep,.042,.008)
    light('Prize bank',(.12,-6.07,3.346),(.1,-7.3,1.391),161,'daefff',3.3,1)
    light('Cabinet left',(-2.187,-6.395,3.02),(-2.1,-7.358,1.5),92,'84bdff',2.45,.63)
    light('Cabinet right',(4.62,-6.088,3.219),(4,-7.36,1.492),151,'81d9ff',3.45,.64)
    light('Inside prize rack',(.13,-7.281,2.217),(.122,-7.411,1.023),9,'fff6db',.89,.48)
def preview_bank():
    north_bank()
    with part('wall','01'):
        box(0,-8.51,2.43,23,.39,4.96,deep)
        box(0,0,-.074,23,17.4,.15,'=213968')
        box(0,0,4.98,23,17.4,.22,deep)
    light('Front soft',(1,-4.12,3.2),(1,-7.4,1.3),217,'93d9ff',4.4,1.6)
    render_view(cam('Row',(1.612,-3.11,1.627),(.751,-7.32,1.375)),'bank')
    render_view(cam('Detail',(.479,-5.43,1.628),(.099,-7.26,1.529)),'crane')
if 'bank' in sys.argv:
    preview_bank()

# Lane with an inclined deck, a real lip, plywood rings, guard cage and a return.
def roll_lane(k):
    col=[sea,orange][k]
    for s in sides:
        x=s*.682
        profile_x(x,0,0,.101,[(-1.944,.03),(1.953,.03),(1.953,.766),(.171,.774),(-.318,1.14),(-1.431,1.933),(-1.944,1.94)],col)
        rod((x,1.903,.777),(x,.124,.794),.046,white)
        rod((x,.124,.794),(x,-1.759,1.945),.048,white)
        rod((x,.23,.801),(x,.23,1.982),.027,steel)
        rod((x,-1.601,2.211),(x,.231,1.982),.027,steel)
        for j in range(10):
            t=j/10
            rod((x,.211-1.771*t,.76+1.109*t),(x,.211-1.771*t,1.984+t*.218),.007,gun,5)
    box(0,0,.108,1.468,3.966,.178,ink,.089,.012)
    box(0,.028,.319,1.25,3.754,.462,deep)
    box(0,-1.774,1.277,1.358,.305,2.263,navy,.062,.025)
    marquee(0,-1.608,2.36,1.515,.489,col,'ball')
    plate(0,-1.457,2.002,1.305,.257,.145,ink,.051)
    for i in range(-4,5):disc(i*.133,-1.364,2.025,.044 if not i else .033,.029,sun if not i else milk,12)
    box(0,1.077,.557,1.264,1.689,.141,'fdc779',.012,.003,tilt=-.068)
    for s in sides:
        rod((.49*s,1.811,.591),(.49*s,.263,.69),.014,red)
        rod((.601*s,1.883,.668),(.601*s,.244,.768),.045,gun)
        for j in range(6):
            cyl(s*.55,.39+j*.215,.713-j*.014,.031,.024,ice,n=10)
    # arc at the end of the wooden ramp
    for j in range(6):
        u=j/6
        box(0,.229-.519*u,.688+.227*u*u,1.264,.113,.034,'ffc274',tilt=-.74*u)
    slope=-.51
    box(0,-.933,1.13,1.26,1.50,.144,ink,.03,.004,tilt=slope)
    for x,z,r,paint in [(-.39,-1.366,.152,red),(.39,-1.366,.152,red),(0,-1.239,.181,gold),(0,-.86,.23,col),(0,-.457,.164,white)]:
        h=1.228+(-.933-z)*.56
        cyl(x,z,h,r,.153,paint,n=32,tilt=slope)
        cyl(x,z+.05,h+.075,r*.83,.014,black,n=32,tilt=slope)
        torus(x,z+.05,h+.086,r*.96,.021,sun if paint==gold else milk,'h',28,6,slope)
    plate(0,1.934,.427,1.434,.486,.146,col,.065,.016)
    plate(-.132,2.017,.443,.86,.264,.039,ink,.055)
    for j in range(3):ball(-.372+j*.191,2.016,.428,.089,'fff5ca')
    coin(.473,2.013,.456)
    box(0,1.981,.651,1.43,.196,.136,ink,.059,.014)
    decal('go',0,2.083,.651,.774,.105)
    with child('RollBall'+str(k),(0,1.515,.697)):
        ball(0,0,0,.089,white,16,10)
        torus(0,0,0,.087,.006,coral,'h',18,5)
    # The bright runner is repeated where the player looks down the ramp.
    box(0,.947,.648,1.147,.151,.014,ink,.022,.002,tilt=-.068)
    box(0,.947,.657,.244,.126,.007,gold,.013,tilt=-.068)
    for s in sides:
        box(s*.393,.947,.657,.143,.126,.007,red,.013,tilt=-.068)
        for j in range(4):
            box(s*(.167+j*.043),.947,.659,.009,.066,.006,snow,tilt=-.068)
    with child('RollPointer'+str(k),(0,-1.343,1.939)):
        disc(0,0,0,.052,.03,hot,16)
        disc(0,.016,0,.029,.013,milk,16)
        box(0,2.29,-1.271,.077,.119,.014,ice,.028,.003,tilt=-.068)
        box(0,2.29,-1.259,.035,.109,.011,hot,.009,.002,tilt=-.068)
def flash():
    plinth(1.6,1.08,sea)
    box(0,-.096,1.146,1.405,.842,2.002,navy,.134,.015)
    plate(0,.24,1.423,1.578,1.293,.297,mint,.177,.019)
    plate(0,.414,1.428,1.455,1.207,.11,ink,.161,.017)
    # A two-sided island. Reading its back from the southern aisle still identifies the game.
    with child('Tap side panel',(0,-.521,0),pi):
        plate(0,0,1.172,1.167,1.708,.054,deep,.107,.008)
        plate(0,.031,1.721,1.043,.394,.021,mint,.055,.007)
        decal('top_tap',0,.046,1.72,.986,.286)
        disc(0,.051,1.151,.303,.028,blue,24)
        torus(0,.074,1.151,.289,.019,aqua,n=32)
        star(0,.067,1.151,.242,gold,.265)
        for s in sides:
            for j in range(3):rod((s*.301,.052,1.241-.087*j),(s*.514,.052,1.356-.087*j),.018,sea)
            vent(s*.241,.038,.69,.386,6)
            for h in (.413,1.419):disc(s*.484,.037,h,.017,.025,chrome,10)
    for s in sides:
        for i in range(3):
            rod((s*.706,-.381,.462+i*.121),(s*.706,.163,.787+i*.121),.022,sky if i else aqua)
        box(s*.71,-.313,1.468,.031,.067,.878,mint,.013)
    for j in range(6):
        x=(j%3-1)*.434
        h=1.202+(j//3)*.455
        disc(x,.481,h,.193,.054,gun,20,.009)
        disc(x,.514,h,.157,.028,sea,24,.009)
        disc(x,.54,h,.104,.047,navy,24,.006)
        star(x,.566,h,.102 if j==4 else .082,gold if j==4 else snow,.24)
    with child('FlashLamp',(-.434,.566,1.202)):
        torus(0,0,0,.153,.032,ice,'d',24)
        torus(0,0,0,.118,.009,milk,'d',24)
    box(0,.399,.803,1.549,.523,.122,sea,.114,.017)
    marquee(0,.151,2.205,1.596,.429,mint,'tap')
    coin(0,.337,.465)
    for s in sides:vent(.437*s,.335,.54,.356)

def drum():
    plinth(2.56,1.281,purple)
    box(0,-.17,1.304,2.305,.903,2.293,ink,.128,.021)
    for s in sides:
        x=1.071*s
        c=pink if s<0 else sky
        plate(x,.176,1.425,.49,2.449,.553,c,.213,.03)
        for z,r in [(.539,.184),(.97,.16),(2.14,.161),(2.451,.102)]:
            disc(x,.475,z,r,.082,black,24,.008)
            torus(x,.52,z,r*.927,.016,milk)
            disc(x,.524,z,r*.65,.022,gun,20)
            disc(x,.541,z,r*.364,.024,c,16,.002)
        box(x,.502,1.57,.108,.103,.611,ink,.014,.006,'d')
        for j in range(8):plate(x,.561,1.359+.061*j,.074,.032,.015,[sun,hot,ice][j%3],.008,.002)
    marquee(0,.141,2.598,2.415,.57,purple,'drum')
    screen(0,.316,1.644,1.553,1.139,3,.134)
    plate(0,.321,.519,1.522,.64,.155,deep,.098,.018)
    coin(0,.405,.504)
    box(0,.781,.109,2.11,1.215,.151,ink,.10,.01)
    for s in sides:
        x=.498*s
        c=pink if s<0 else sky
        cyl(x,.948,.457,.236,.638,gun,n=14,e=.016)
        cyl(x,.948,.35,.246,.052,ice,n=16)
        with child('DrumPad'+str(int(s>0)),(x,.953,.824)):
            lathe((0,0,0),[(.296,-.207),(.426,-.096),(.424,.112),(.384,.157)],c,n=32,tilt=-.382)
            torus(0,.041,.092,.412,.028,milk,'h',32,7,-.382)
            cyl(0,.066,.161,.37,.036,'fff1c7',n=32,e=.007,tilt=-.382)
            torus(0,.072,.169,.337,.009,red,'h',32,5,-.382)
            cyl(0,.068,.174,.065,.016,gold,n=16,tilt=-.382)
        # Beaters in small holsters at the sides of each drum.
        for j in (0,1):
            u=x+s*(.378+j*.056)
            cyl(u,.634,1.011,.036,.215,ink,n=10,e=.005)
            cyl(u,.634,1.094,.039,.037,chrome,n=10)
            v=(u+s*(.018+j*.054),.573,1.426-j*.041)
            rod((u,.634,1.054),v,.018,'fcc478')
            ball(*v,.027,white,8,5)
    with child('BeatCursor',(-.557,.473,1.932)):
        plate(0,0,0,.259,.044,.031,milk,.015,.003)
def race(k):
    col=orange if k==0 else sky
    glow=sun if k==0 else ice
    box(0,0,.148,1.779,3.257,.246,black,.19,.021)
    box(0,0,.249,1.76,3.096,.152,navy,.139,.014)
    for s in sides:
        box(.81*s,0,.35,.091,2.935,.07,glow,.031)
        profile_x(.723*s,0,0,.137,[(-1.35,.312),(1.371,.312),(1.528,.689),(1.13,.913),(.305,.864),(-.156,.561),(-.474,.587),(-.628,1.343),(-1.358,1.744)],col)
        rod((s*.798,-.109,.531),(s*.798,1.377,.618),.022,white)
        box(s*.73,-1.27,1.354,.17,.408,2.259,col,.08,.019)
    box(0,-1.253,1.224,1.513,.507,2.087,ink,.088,.017)
    screen(0,-.971,1.71,1.304,.891,2,.084)
    marquee(0,-1.103,2.436,1.701,.456,col,'race')
    box(0,-.793,1.031,1.549,.664,.212,ink,.09,.019)
    for s in sides:
        disc(.451*s,-.458,1.027,.095,.023,gun,20)
        torus(.451*s,-.43,1.027,.079,.011,glow)
        rod((.451*s,-.418,1.027),(.451*s+.04,-.418,1.068),.007,hot)
        box(s*.169,-.564,.459,.171,.09,.216,steel,.019,.004,tilt=.391)
    disc(0,-.373,1.053,.104,.229,gun)
    torus(0,-.208,1.051,.245,.031,black,'d',32,8,.31)
    for a in [.25,pi-.25,1.5*pi]:
        rod((0,-.208,1.051),(.245*cos(a),-.208-.075*sin(a),1.051+.233*sin(a)),.03,chrome)
    disc(0,-.177,1.051,.088,.103,col,20,.011,.31)
    stick(.501,-.244,.894,black)
    box(.501,-.244,.769,.261,.341,.25,gun,.044,.009)
    box(0,.85,.434,1.031,1.248,.345,col,.141,.02)
    box(0,.797,.682,.856,.932,.194,black,.139,.035)
    for s in sides:
        box(.403*s,.766,.765,.183,.856,.267,ink,.077,.032,tilt=-.09)
        box(.367*s,1.044,1.107,.203,.47,.951,col,.099,.02,axis='x',tilt=-.232)
    plate(0,1.198,1.197,.886,1.15,.297,col,.189,.04,-.22)
    plate(0,1.059,1.2,.632,1.079,.243,ink,.165,.027,-.22)
    plate(0,1.285,1.781,.561,.328,.277,black,.103,.033,-.17)
    for j in range(6):
        box(0,.886+j*.029,.896+.097*j,.503,.048,.04,gun,.018,.004,'d')
    for s in sides:
        plate(.261*s,1.419,1.271,.105,.477,.076,glow,.044,.012,-.22)
        box(s*.41,1.465,.577,.438,.12,.099,hot,.039,.006,'d')
    plate(0,1.382,1.32,.42,.53,.129,deep,.078,.017)
    star(0,1.459,1.319,.157,gold)

def team():
    # Air hockey. The offset puck and two paddles are left at rest.
    for s in sides:
        box(0,1.093*s,.37,1.406,.46,.731,deep,.076,.02)
        plate(0,1.331*s,.407,1.21,.294,.052,purple,.057,.006)
        for t in sides:box(t*.617,s*1.091,.055,.293,.534,.107,ink,.05,.009)
    box(0,0,.748,1.748,3.456,.25,blue,.171,.026)
    box(0,0,.884,1.793,3.494,.069,snow,.139,.009)
    box(0,0,.926,1.654,3.361,.038,'53d7ea',.122)
    strip(0,0,.947,1.544,3.246,.187,.028,white)
    torus(0,0,.958,.309,.021,white,'h',36)
    rod((-.77,0,.959),(.77,0,.959),.017,white)
    for s in sides:
        box(.854*s,0,.979,.109,3.36,.137,navy,.044,.014)
        box(.854*s,0,1.054,.043,3.306,.018,aqua,.012)
        box(0,s*1.686,.982,1.693,.103,.119,purple,.051,.011)
        box(0,s*1.658,.989,.692,.113,.083,ink,.019)
        arch(0,s*1.568,.961,.459,s*.05,s*(pi-.05),.015,coral if s>0 else blue,24,'h')
        x=s*.241
        d=s*1.213
        cyl(x,d,.975,.134,.052,red if s>0 else deep,n=24,e=.009)
        cyl(x,d,1.021,.096,.073,coral if s>0 else blue,n=16,e=.017)
        ball(x,d,1.095,.071,coral if s>0 else blue,12,6)
        rod((s*.832,0,1.012),(s*.832,0,2.117),.035,steel)
    cyl(.302,-.313,.978,.081,.034,gold,n=16,e=.008)
    marquee(0,0,2.222,1.921,.407,deep,'pair')
    decal('top_pair',0,-.129,2.222,-1.689,.294,back=False)
def vend(k):
    col=(gold,sky,coral)[k]
    plinth(.917,.901,ink)
    box(0,0,.528,.863,.833,.762,col,.093,.017)
    coin(.166,.421,.658)
    disc(-.168,.447,.614,.139,.096,white,24,.009)
    disc(-.168,.505,.614,.093,.042,blue,20)
    plate(-.168,.532,.614,.044,.166,.031,ink,.017,.007)
    plate(0,.419,.319,.366,.154,.054,ink,.064,.008)
    cyl(0,0,.924,.438,.116,navy,n=24,e=.013)
    cyl(0,0,1.375,.399,.855,glass,n=24)
    cyl(0,0,1.833,.436,.132,col,n=24,e=.025)
    cyl(0,0,1.904,.38,.04,milk,n=24,e=.008)
    for j in range(3):
        for i in range(9):
            a=i*tau/9+j*.44
            ball(.279*sin(a),.279*cos(a),1.061+j*.158,.098,rng.choice([pink,sea,mint,gold,coral,snow,purple]),9,5)
    marquee(0,-.04,2.041,.953,.308,col,'vend')
def island_pad(name,x,d,w,l,color):
    with part(name,'03  |  地面导向',(x,d,0)):
        box(0,0,.011,w,l,.023,'=103071',.41,.006,n=8)
        strip(0,0,.0237,w-.107,l-.107,.36,.025,color)
        strip(0,0,.024,w-.203,l-.203,.289,.011,sky)
def islands():
    # Free access to the west aisle from the book gallery and from both stair ends.
    island_pad('Roll rug',-9.014,-3.39,4.52,3.55,aqua)
    for k in range(2):
        machine('Lane'+str(k),(-9.081,-4.204+1.548*k),(1.468,4.038,.073),lambda:roll_lane(k),pi/2,'24  |  滚珠飞道')
    island_pad('Tap rug',-4.119,-.758,2.408,2.013,mint)
    machine('Flash',(-4.113,-.866),(1.597,1.24,.059),flash,pi,'25  |  眼疾手快')
    island_pad('Beat rug',-8.966,1.017,3.022,3.397,pink)
    machine('TwinBeat',(-9.357,1.028),(2.526,2.088,.378),drum,pi/2,'26  |  双鼓')
    for i in range(3):
        machine('DriftBank'+str(i),(-8.596+1.373*i,7.452),(1.15,1.34,.09),lambda:standard((i+1)%3),pi)
    for j in range(3):
        machine('Capsule'+str(j),(-4.401+j*.967,7.518),(.909,.953,.012),lambda:vend(j),pi,'27  |  扭蛋')
    # Right-hand race cars face the east wall, fronts visible from the side aisle.
    island_pad('Race rug',8.974,-2.015,3.97,4.38,orange)
    for i in range(2):
        machine('BayCar'+str(i),(9.052,-3.073+i*2.013),(1.796,3.252,0),lambda:race(i),-pi/2,'28  |  竞速')
    # A two-player table can be read from either side. Both gallery entrances stay clear.
    island_pad('Duo rug',6.835,1.93,4.244,2.387,purple)
    machine('Duo',(6.83,1.946),(1.815,3.54,0),team,-pi/2,'29  |  双人台')
    for j in range(2):
        machine('SideGame'+str(j),(10.261,-6.988+1.323*j),(1.15,1.34,.09),lambda:standard(j),-pi/2)
    light('Beat island',(-7.3,1.017,3.071),(-9.2,1.017,1.214),124,'ffa7cb',2.671,.842)
    light('Roll island',(-7.601,-3.414,3.118),(-9.3,-3.4,.861),113,'81e9fc',2.735,1.157)
    light('Skill island',(-3.99,-1.872,3.274),(-4.12,-.79,1.15),103,'91dcff',2.04)
    light('Circuit',(8.292,-2.856,3.459),(9.102,-1.977,.8),177,'ffaf6a',2.539)
    light('Counter',(-5.319,5.932,3.158),(-4.963,7.05,.803),159,'7cbaff',4.222,.891)
    light('Air hockey',(6.882,1.569,3.248),(6.828,1.989,.896),90,'6cfbff',2.92,.516)

inside='02  |  室内'
guides='03  |  地面导向'
portals='04  |  联络廊'
rig='05  |  顶灯'
def plan_ring(x,d,h,w,l,r,thick,c,n=8):
    pipe([(x+a,d+b,h) for a,b in grid(w,l,r,n)],thick,c,8,True)
def high_star(x,d,h,r,c):
    verts=[(x,d,h)]+[(x+cos(a)*r*(.33 if j%2 else 1),d+sin(a)*r*(.33 if j%2 else 1),h) for j,a in enumerate(angles(8))]
    add(verts,[(0,j+1,(j+1)%8+1) for j in range(8)],c)
def walkway():
    # Keep a continuous opening for the original flight. The last step meets the mat.
    with part('Resin',guides):
        for a,b,u,v in [(-11.4,-.05,-8.7,8.7),(3.05,11.4,-8.7,8.7),(-.05,3.05,-8.7,-1.72),(-.05,3.05,6.6,8.7)]:
            face([(x,d,.003) for x,d in [(a,u),(b,u),(b,v),(a,v)]],'=244576')
        # Inset joints on a 1.6 m grid. Keep the centre line out of the stairwell.
        for i in range(-8,7):
            x=1.5+i*1.6
            for a,b in ([(-8.66,-1.721),(6.601,8.66)] if not i else [(-8.66,8.66)]):
                box(x,(a+b)*.5,.004,.009,b-a,.001,'=183469')
        for j in range(-5,6):
            d=-.12+1.6*j
            for a,b in ([(-11.34,-.05),(3.05,11.34)] if -1.72<d<6.6 else [(-11.34,11.34)]):
                box((a+b)*.5,d,.004,b-a,.009,.001,'=183469')
    with part('Loop',guides):
        for dx,t,z,c in [(0,.524,.006,'=1957b4'),(.092,.04,.007,'=65d4ed'),(.41,.069,.008,'=56aeef'),(.518,.031,.009,aqua),(.881,.025,.01,'=52c0e0')]:
            strip(1.5,2.025,z,6.385-dx,11.705-dx,1.42-dx*.5,t,c,18)
        for i in range(9):
            for x in (-1.43,4.43):
                d=-1.98+i*1.08
                box(x,d,.012,.116,.48,.002,'=87c8ec',.056,n=3)
        for i in range(4):
            for s in sides:
                x=1.5+s*(.164+i*.234)
                box(x,-2.116,.01,.104,.44,.002,'=ffde71',.04)
    for name,p,yaw,dist,dye,gold_ in [('To 23',(-6.60,-8.7,0),0,3.8,'=3283c6',mint),('To 21',(11.4,5.25,0),-pi/2,6.85,'=367acb',gold)]:
        with part(name,guides,p,yaw):
            box(0,dist*.5,.007,1.725,dist,.006,dye,.047)
            for s in sides:
                box(.79*s,dist*.5,.011,.036,dist,.002,'=bbf4ff')
                box(.684*s,dist*.5,.011,.046,dist,.003,gold_)
                for i in range(3 if dist<5 else 5):
                    a=.82+i*1.134
                    u=.32*s
                    face([(0,a,.014),(u,a+.235,.014),(u,a+.382,.014),(0,a+.15,.014)],white,s<0)
    with part('Inlays',guides):
        for x,d in [(-4.4,4.16),(7,-5.56)]:
            for k in range(2):
                torus(x,d,.009,.63+.16*k,.012,'=54a3d8','h',44,5)
            high_star(x,d,.012,.481,'=54a3d8')
            high_star(x+.49,d-.541,.015,.25,'=a5ebff')
            high_star(x-.46,d+.343,.015,.174,'=7ee9ff')
            for i in range(6):
                a=tau*i/6
                cyl(x+.947*sin(a),d+.947*cos(a),.011,.036,.004,'=58bee2',n=8)
    # Both sides of the well have a continuous top rail, including above the descending handrail.
    with part('Balustrade',inside):
        for start,end,count in [((-.085,-1.685),(-.085,6.63),8),((3.085,-1.685),(3.085,6.63),8),((-.085,6.63),(3.085,6.63),3)]:
            a,b=start
            c,f=end
            for r,h,col in [(.067,.084,blue),(.029,.247,chrome),(.027,.872,steel),(.061,1.054,blue),(.026,1.1,ice)]:
                rod((a,b,h),(c,f,h),r,col,12)
            for j in range(count+1):
                if a!=c and j in [0,count]:continue
                x,d=lerp(start,end,j/count)
                cyl(x,d,.56,.052,1.06,navy,n=12)
                for z in (.14,.96):cyl(x,d,z,.068,.084,chrome,n=12)
                cyl(x,d,.065,.114,.129,ink,n=12,e=.011)
                if j==0:
                    cyl(x,d,1.055,.102,.164,blue,n=16,e=.017)
                    cyl(x,d,1.141,.088,.022,milk,n=16)
            for j in range(count):
                x,d=lerp(start,end,(j+.5)/count)
                h=hypot(a-c,b-f)/count-.139
                box(x,d,.552,h if a!=c else .029,h if a==c else .029,.55,glass,.011)
                for s in sides:
                    u,v=lerp(start,end,(j+.5+.35*s)/count)
                    for z in (.334,.771):cyl(u,v,z,.031,.055,steel,axis='d' if a!=c else 'x',n=8)
        for x in (-.11,3.11):
            box(x,2.441,-.127,.126,8.399,.273,blue)
            box(x,2.441,.061,.126,8.399,.097,deep)
            box(x,2.441,.111,.072,8.399,.012,aqua)
        box(1.5,6.663,-.113,3.211,.141,.233,blue)
        box(1.5,6.663,.046,3.211,.141,.084,navy)

def wall_bays(name,pos,yaw,w,window=False,pattern=False):
    with part(name,inside,pos,yaw):
        # A continuous dark lower kick rail and a padded blue acoustic lining.
        for h,t,b,z,col in [(.15,.295,.171,.016,deep),(1.835,3.126,.113,0,'~16368a'),
                           (3.349,.182,.193,.038,blue),(3.528,.239,.088,0,'~0d2762'),
                           (4.62,.832,.166,0,'~0d2762')]:
            box(0,z,h,w,b,t,col)
        if window:
            for h in (3.638,4.157):box(0,.045,h,w,.26,.107,ink)
            for i in range(3):box(0,.035,3.73+.16*i,w,.318,.05,gun,tilt=.28)
            for j in range(5):box(w*(j/4-.5),0,3.897,.062,.35,.495,deep)
        else:
            box(0,0,3.906,w,.103,.656,navy)
        for h,t,col in [(.317,.039,sky),(.378,.018,aqua),(3.212,.068,sky),(3.238,.023,ice),(4.34,.073,blue)]:
            box(0,.136,h,w,.044,t,col)
        n=max(1,round(w/1.53))
        for j in range(n):
            x=(j+.5-n/2)*w/n
            base=['~163b98','~1644a2','~1949a1','~163f96'][(j+1)%4]
            plate(x,.072,1.774,w/n-.027,2.77,.079,base,.061,.009,n=2)
            for h in (1.061,2.592):plate(x,.119,h,w/n-.055,.019,.015,navy,.004,0,n=2)
            if j%3==0:
                for i in range(7):
                    box(x,.119,.563+i*.053,w/n*.617,.031,.023,deep)
            else:
                for t in range(2):
                    plate(x+(t-.5)*.136,.119,.709,.084,.173,.027,navy,.011,.002,n=2)
            if pattern:
                u=w/n
                for m,col in enumerate((sky,blue,sea)):
                    p=[]
                    for i in range(11):
                        a=x+u*(i/10-.5)
                        h=1.752+.371*sin(a*1.1+m*.43)-.144*m
                        p.append((a,.133,h))
                    pipe(p,.022 if m==0 else .014,col,5)
                if j%3==1:
                    star(x,.144,2.201,.28,sky,.31)
                    star(x+.34,.146,2.357,.132,white,.28)
        for j in range(1,n,3):
            x=j*w/n-w/2
            box(x,.134,1.749,.139,.11,2.996,deep,.037)
            plate(x,.201,1.979,.045,1.513,.029,aqua,.02,.005)
            for k in range(3):
                plate(x,.193,1.113-.085*k,.082,.046,.017,sky,.012,.002,n=2)
def interior():
    wall_bays('North L',(-10.10,-8.351,0),0,2.60)
    wall_bays('North R',(3.5,-8.351,0),0,15.8)
    # South panels face inwards, high slit over the landing return only.
    wall_bays('South L',(-5.4,8.35,0),pi,12,pattern=True)
    wall_bays('South air',(2.92,8.35,0),pi,4.64,True,True)
    wall_bays('South R',(8.32,8.35,0),pi,6.16,pattern=True)
    wall_bays('West',(-11.049,0,0),pi/2,17.1,pattern=True)
    wall_bays('East N',(11.049,-2.729,0),-pi/2,11.558,pattern=True)
    wall_bays('East S',(11.049,7.99,0),-pi/2,1.08)
    with part('Wall stars',inside):
        for x,h,r in ((7.387,1.996,.461),(7.719,2.478,.129),(6.862,1.598,.216),(8.279,2.105,.257)):
            star(x,-8.141,h,r,sky,.24)
            star(x,-8.127,h,r*.693,navy,.24)
        for i in range(3):
            pipe([(6.041+j*.108,-8.189,1.073+.117*i+.353*sin(.159*j+.17*i)) for j in range(42)],.022,[sky,sea,blue][i],6)
    with part('Corner columns',inside):
        for x,d,r in [(-10.76,8.08,.995),(11.157,8.489,.481)]:
            cyl(x,d,2.391,r,4.81,navy,n=36)
            for h,c,t in [(.13,ink,.23),(.3,sky,.091),(.4,ice,.046),(2.93,blue,.11),(3.033,ice,.068),(3.22,blue,.244),(4.394,blue,.18)]:
                cyl(x,d,h,r+.031,t,c,n=36,e=.009)
    # Header seen ahead at the top step. Many small lamps but only one principal phrase.
    with part('Twenty four hours',inside,(1.446,-8.146,3.801)):
        plate(0,0,0,8.241,1.587,.246,ink,.32,.045,n=10)
        plate(0,.117,0,8.103,1.496,.153,blue,.257,.027,n=8)
        plate(0,.187,0,7.752,1.318,.12,aqua,.096,.018,n=6)
        plate(0,.245,0,7.668,1.278,.044,deep,.048,.009)
        decal('main',0,.273,0,7.608,1.257)
        for k in sides:
            for j in range(6):
                disc(k*3.959,.201,.456-j*.18,.052,.054,milk,12,.006)
            for j in range(3):
                u=4.16+j*.252
                rod((u*k,.063,-.418+j*.037),((u+.32)*k,.063,.418-j*.046),.046,[ice,aqua,sky][j])
        for k in (-1,0,1):
            box(k*2.813,.007,.898,.125,.11,.38,gun,.024)
            box(k*2.813,.007,1.093,.361,.297,.128,deep,.071)
def entrance(name,x,d,yaw,book):
    col=sea if book else orange
    lit='!41ffcf' if book else sun
    with part(name,portals,(x,d,0),yaw) as o:
        # The two tall control consoles physically flank the walkable screen.
        o['portal']=1
        for s in sides:
            u=s*2.17
            profile_x(u,0,0,.81,[(-.047,.015),(1.126,.015),(1.034,.837),(1.314,1.004),(1.272,1.211),(.879,1.291),(.446,3.076),(.976,3.24),(.943,4.319),(.356,4.585),(-.047,4.595)],deep)
            profile_x(s*2.514,0,0,.195,[(-.021,.034),(1.149,.034),(1.059,.857),(1.345,.996),(1.303,1.251),(.921,1.301),(.538,3.025),(1.035,3.233),(.995,4.412),(.519,4.619),(-.021,4.619)],blue)
            pipe([(s*2.509,a,b) for a,b in [(1.168,.112),(1.075,.869),(1.348,1.053),(1.322,1.255),(.93,1.325),(.55,3.038),(1.044,3.238),(1.021,4.37)]],.039,lit,10)
            plate(u,1.099,.561,.592,.727,.116,col,.084,.012)
            plate(u,1.168,.582,.436,.547,.096,ink,.057,.014)
            plate(u,1.226,.651,.133,.255,.035,steel,.046,.006)
            plate(u,1.253,.651,.042,.192,.019,black,.012,.002)
            decal('coin',u,1.229,.432,.341,.11,lit=False)
            box(u,1.042,1.161,.952,.947,.221,blue,.119,.019)
            box(u,1.031,1.291,.909,.905,.063,col,.093,.017)
            if s<0:
                lathe((u,1.073,1.316),[(.248,0),(.222,.087),(.137,.139),(.097,.168)],ink,n=24)
                rod((u,1.073,1.449),(u-.109,1.043,1.939),.053,chrome,16)
                ball(u-.129,1.034,1.962,.224,coral,24,12)
                torus(u,1.073,1.373,.234,.023,milk,'h',24)
            else:
                for j in [-1,1]:
                    button(u+.194*j,1.012-.109*j,1.344,hot if j<0 else sun,.141)
            # Illuminated inner bezel leads into the covered bridge.
            box(s*1.79,.356,1.558,.139,.932,3.109,blue,.061,.016)
            box(s*1.75,.841,1.528,.064,.06,3.041,lit,.027)
            for h in (1.5,1.685,1.87):
                plate(s*2.393,.942-(h-1.305)*.246,h,.108,.107,.074,lit,.035)
            box(s*1.981,.194,.033,.608,1.08,.067,navy,.102,.016)
        plate(0,.29,3.996,5.196,1.421,1.568,blue,.239,.045,n=8)
        plate(0,1.056,4.008,4.964,1.283,.171,col,.152,.025,n=6)
        plate(0,1.144,4.016,4.833,1.163,.095,ink,.118,.021)
        decal('books' if book else 'pin',0,1.197,4.016,4.611,1.013)
        plate(0,.372,3.179,3.879,.33,.939,ink,.135,.021,n=6)
        plate(0,.853,3.082,3.615,.096,.113,lit,.048,.013)
        for i in range(-8,9):
            disc(.187*i,.865,3.229,.041,.067,lit if i%2 else milk,12,.006)
        for s in sides:
            box(s*1.768,.268,3.029,.11,.978,.433,blue,.04,.021,axis='d',tilt=0)
        box(0,.226,3.524,4.409,.787,.899,navy)
        box(0,.282,4.814,4.372,.125,.438,'~112d72')
    # A local soft source gives the threshold an accent, not an outdoor sun shaft.
    n='Pages' if book else 'Pinball'
    light(n,(x+sin(yaw)*2.091,d+cos(yaw)*2.091,3.427),(x+sin(yaw)*.74,d+cos(yaw)*.74,.542),141,'58ffee' if book else 'ffb856',2.52,.776)

def hang(tag,x,d,h,yaw,colour,w=2.038):
    with part('Hanging '+tag,rig,(x,d,h),yaw):
        t=w*(.242 if tag=='exit' else .29375)
        for s in sides:
            box(s*w*.345,0,(4.856-h)/2,.041,.046,4.856-h,gun)
            box(s*w*.345,0,4.822-h,.247,.179,.104,navy,.037)
            box(s*w*.345,0,t*.54,.131,.104,.172,steel,.025)
        plate(0,0,0,w+.19,t+.209,.181,ink,.11,.015,n=5)
        for s in sides:
            plate(0,.086*s,0,w+.106,t+.107,.071,colour,.062,.015)
            decal(tag,0,.129*s,0,w*s,t)
        box(0,0,-t*.5-.108,w*.653,.106,.039,milk,.026,.008)
def ceiling():
    # Quiet navy baffles and cable trays above a floating oval of cool light.
    with part('Baffles',rig):
        box(0,0,4.955,22.69,17.33,.16,'~0b2150')
        for i in range(-18,19):
            x=i*.592
            box(x,0,4.809,.128,16.54,.166,'~16366e',.016,.005,n=2)
        for j in range(-3,4):
            d=j*2.293
            box(0,d,4.719,21.969,.201,.18,'~163274',.052,.008,n=2)
            for s in sides:
                x=-7.19 if s<0 else 8.263
                w=4.91 if s<0 else 3.301
                box(x,d,4.63,w,.346,.161,navy,.091,.012)
                box(x,d,4.536,w-.231,.141,.032,ice if j%2==0 else aqua,.066,.007)
        for i in range(-1,2):
            box(1.5+i*1.35,1.52,4.64,.577,8.929,.271,deep,.186,.018)
            for j in range(4):
                box(1.5+i*1.35,-1.883+2.219*j,4.479,.145,1.51,.067,'!9fd9ff' if not i else aqua,.049,.008)
    with part('Circuit canopy',rig):
        x,d=1.5,1.411
        for w,l,r,t,h,c in [(8.197,12.41,2.733,.29,4.307,navy),
                  (8.19,12.41,2.733,.167,4.089,blue),
                  (8.26,12.48,2.768,.071,3.98,ice),(7.231,11.444,2.251,.141,4.166,deep),
                  (7.224,11.437,2.247,.051,4.037,aqua),(8.641,12.858,2.954,.05,4.199,aqua)]:
            plan_ring(x,d,h,w,l,r,t,c,18)
        strip(x,d,4.102,8.361,12.581,2.815,.99,navy,18)
        strip(x,d,4.24,8.371,12.591,2.82,.991,blue,18)
        for s in sides:
            for j in range(6):
                a=x+3.839*s
                b=d+(j-2.5)*1.359
                box(a,b,4.556,.138,.151,.576,steel,.021)
                box(a,b,4.07,.221,.713,.129,deep,.078,.014)
                box(a,b,3.992,.123,.515,.044,milk,.047,.006)
            for j in [-1,0,1]:
                box(x+j*1.223,d+5.982*s,4.469,.16,.13,.599,steel,.034)
    # Flat-lit work zones with contrasting secondary accents.
    for j,(x,d,c,r) in enumerate([(-4.382,-.671,'!45fdbc',1.281),(-8.871,1.082,'!ff60b4',1.571),(8.122,-1.822,sun,1.704),(6.887,1.964,ice,1.3)]):
        with part('Pendant '+str(j),rig,(x,d,3.833)):
            torus(0,0,.11,r,.159,navy,'h',52,8)
            torus(0,0,.017,r+.049,.066,c,'h',60,8)
            torus(0,0,.003,r-.234,.032,ice,'h',48,6)
            for a in angles(4):
                rod((cos(a)*(r-.266),sin(a)*(r-.266),.061),(cos(a)*r,sin(a)*r,.061),.037,steel)
                rod((cos(a)*r,sin(a)*r,.117),(cos(a)*r,sin(a)*r,1.022),.019,chrome)
    hang('zone0',-4.696,-2.681,3.334,2.015,sun,1.988)
    hang('zone1',-7.672,1.643,3.302,1.078,hot,2.001)
    hang('zone2',7.854,-3.767,3.273,-1.081,ice,2.079)
    hang('zone3',6.572,2.817,3.152,-2.737,'!5fffd1',1.865)
    hang('exit',1.5,.137,3.399,pi,ice,2.21)
    for x in (-5.172,1.41,6.411):
        for d in (-4.741,.08,5.572):
            light('House',(x,d,3.885),(x,d,0),195 if x<0 else 211,'acd9ff',4.071,3.378)
    light('Landing',(1.5,-.681,3.863),(1.5,-3.952,.391),171,'94bcff',3.3,1.303)
    light('Door',(.481,6.388,3.692),(1.502,7.982,1.61),111,'649fff',4.5,1.105)

def build_hall():
    north_bank()
    islands()
    walkway()
    interior()
    entrance('Book race',-6.60,-8.70,0,True)
    entrance('Pinball',11.4,5.25,-pi/2,False)
    ceiling()
    return [
        (cam('Landing',(1.49,-1.874,1.662),(.621,-7.56,1.696),19.6),'landing'),
        (cam('West loop',(2.167,-4.408,1.63),(-6.623,-.331,1.519),17.9),'west'),
        (cam('Cross aisle',(-4.948,4.736,1.63),(2.101,-4.933,1.866),18.6),'cross'),
        (cam('North gate',(-3.561,-2.725,1.63),(-6.601,-8.717,2.069),18.6),'books'),
        (cam('East gate',(3.943,4.66,1.63),(11,5.21,1.876),18.1),'pin'),
        (cam('Approach to 01',(-5.319,-3.363,1.62),(-9.24,-3.551,1.22),20),'roll'),
        (cam('Seats',(5.087,-4.628,1.619),(8.811,-2.17,1.49),17.9),'seats'),
        (cam('The sign',(.466,-5.368,1.624),(.074,-7.26,1.539),22),'glass'),
        (cam('Entry',(1.494,.647,.353),(1.465,-6.29,1.766),19),'rise'),
        (cam('Beat',(-5.509,.342,1.623),(-9.294,1.205,1.438),19),'rhythm')]
def save_master(eye):
    scene.camera=eye
    scene.render.filepath='//Arcade22'
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.view_layer.update()
    for a in bpy.context.screen.areas:
        if a.type=='VIEW_3D':
            s=a.spaces.active
            s.region_3d.view_perspective='CAMERA'
            s.region_3d.view_camera_zoom=8
            s.overlay.show_overlays=False
            s.shading.color_type='VERTEX'
            s.shading.show_cavity=True
            s.shading.use_scene_lights=True
            s.shading.use_scene_world=False
            s.shading.studiolight_intensity=.46
            s.shading.type='MATERIAL'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Arcade22.blend'),compress=True)
def export_hall():
    bpy.ops.export_scene.gltf(filepath=str(GLB),export_format='GLB',export_extras=True,
        export_yup=True,export_animations=False,export_lights=False,export_cameras=False,
        export_vertex_color='ACTIVE',export_active_vertex_color_when_no_material=True,export_image_format='AUTO')
def bake_livery():
    """Add soft local occlusion and bounced colours to the game mesh only.
    Fixed shells sample Cycles. Moving parts keep their neutral enamel.
    The floor uses a separate, much denser light map."""
    import numpy as np
    use_gpu()
    scene.cycles.samples=32
    scene.cycles.max_bounces=3
    bpy.ops.object.select_all(action='DESELECT')
    targets=[]
    for ob in scene.objects:
        if ob.type!='MESH' or ob.parent or not ('box' in ob or 'portal' in ob):
            continue
        me=ob.data
        layer=me.color_attributes.new(name='Shade',type='FLOAT_COLOR',domain='CORNER')
        me.color_attributes.active_color=layer
        targets.append(ob)
        ob.select_set(True)
    bpy.context.view_layer.objects.active=targets[0]
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS',margin=0)
    for ob in targets:
        me=ob.data
        dst,src=me.color_attributes['Livery'],me.color_attributes['Shade']
        livery=np.empty((len(dst.data),4),np.float32)
        light=np.empty_like(livery)
        dst.data.foreach_get('color',livery.ravel())
        src.data.foreach_get('color',light.ravel())
        # Light at a vertex can be sampled just inside the next piece. Smooth
        # along each face, then apply a soft shoulder to outlying samples.
        radiance=np.nan_to_num(light[:,:3].clip(0,4))
        offsets=np.array([p.loop_start for p in me.polygons])
        counts=np.diff(np.r_[offsets,len(me.loops)])
        means=np.add.reduceat(radiance,offsets,axis=0)/counts[:,None]
        irradiance=radiance*.48+np.repeat(means,counts,axis=0)*.52
        weight=np.array([0 if m.name not in ('A22_Enamel','A22_Metal') else (1 if m.name=='A22_Enamel' else .4) for m in me.materials])
        mask=np.repeat(weight[[p.material_index for p in me.polygons]],counts)[:,None]
        illumination=.46+1.01*irradiance/(irradiance+.72)
        livery[:,:3]*=1.+mask*(illumination-1.)
        dst.data.foreach_set('color',livery.ravel())
        me.color_attributes.active_color=dst
        me.color_attributes.remove(src)
        ob.select_set(False)
    bpy.context.view_layer.objects.active=None

def bake_maps():
    """Local light maps. Eye-visible props still cast shadows and bounce light."""
    use_gpu()
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    scene.cycles.samples=32
    # One reflection environment. Keep the navigation artwork on real geometry.
    scene.camera=cam('Probe',(1.5,-2.39,.154),(1.5,-3.39,.154))
    scene.camera.data.type='PANO'
    scene.camera.data.panorama_type='EQUIRECTANGULAR'
    scene.render.resolution_x=1536
    scene.render.resolution_y=768
    scene.render.filepath=str(GLB.parent/'arcade22_room.png')
    bpy.ops.render.render(write_still=True)
    # An orthographic view of a diffuse, constant grey receiver isolates floor
    # irradiance, including coloured kick lights and soft contact shadows.
    for o in list(scene.objects):
        if o.type=='MESH':
            o.visible_camera=False
            if o.name in ['Resin','Inlays','Loop','To 21','To 23'] or o.name.endswith(' rug'):
                o.hide_render=True
    with part('Receiver',guides):
        box(0,0,-.031,23.4,17.6,.06,'~a4a4a4')
    next(n for n in mats['~'].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Roughness'].default_value=.99
    scene.camera=cam('Floor probe',(0,0,9),(0,0,0))
    scene.camera.rotation_euler=(0,0,0)
    scene.camera.data.type='ORTHO'
    scene.camera.data.ortho_scale=23.2
    scene.render.resolution_x=1392
    scene.render.resolution_y=1044
    scene.render.filepath=str(GLB.parent/'arcade22_pool.png')
    scene.view_settings.exposure=0
    scene.view_settings.look='None'
    scene.view_settings.view_transform='Standard'
    bpy.ops.render.render(write_still=True)
if 'bank' not in sys.argv:
    views=build_hall()
    arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    print('HALL',len(scene.objects),'objects',sum(len(m.polygons) for m in bpy.data.meshes),'faces',flush=True)
    if 'preview' not in arg:
        save_master(views[0][0])
    for c,tag in views:
        if tag in arg:render_view(c,tag)
    if 'preview' not in arg:
        bake_livery()
        export_hall()
    if not arg or 'bake' in arg:bake_maps()
