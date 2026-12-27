"""Print shop for the two banks. Pillow on Windows, then run build.py in Blender."""
from functools import lru_cache
from pathlib import Path
import json, math, os, random
from PIL import Image, ImageDraw, ImageFont

OUT=Path(__file__).resolve().parents[2]/'work/central'
OUT.mkdir(parents=True,exist_ok=True)
FONTS=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
BOLD,REG,SONG,KAI='msyhbd.ttc','msyh.ttc','simsun.ttc','simkai.ttf'
SERIF,MONO='georgiab.ttf','consolab.ttf'
paper,cream,teal,navy='#fff4d6','#fffbed','#116e6a','#143f4c'
mint,soft,red,peach='#4dbda5','#c3e6d7','#d83e30','#fc9053'
gold,burg,claret,brown='#f8c365','#511c2b','#882d3b','#5f3328'
marine,tomato,amber='#086b9b','#eb482d','#e89228'
tiles={}

@lru_cache(None)
def font(name,h):
    return ImageFont.truetype(str(FONTS/name),h)

def tile(name,w,h,bg):
    global im,d,W,H
    W,H=w,h
    im=Image.new('RGB',(w,h),bg)
    d=ImageDraw.Draw(im)
    tiles[name]=im

def rect(x,y,w,h,col,edge=None,t=2,r=0):
    d.rounded_rectangle((x,y,x+w,y+h),r,col,edge,t)

def rule(x,y,x2,y2,c,t=2):
    d.line((x,y,x2,y2),c,t)

def dot(x,y,r,col,edge=None,t=2):
    d.ellipse((x-r,y-r,x+r,y+r),col,edge,t)

def flare(x,y,r,c,n=4):
    d.polygon([(x+math.cos(i*math.pi/n)*r*(1 if i%2==0 else .32),
                y+math.sin(i*math.pi/n)*r*(1 if i%2==0 else .32)) for i in range(n*2)],c)

def text(line,x,y,h,c=navy,f=BOLD,limit=None,align='center',stroke=0):
    if not line:return
    fn=font(f,max(60,round(h*1.5)))
    l,t,r,b=fn.getbbox(line,stroke_width=stroke)
    mask=Image.new('L',(r-l+6,b-t+6))
    ImageDraw.Draw(mask).text((3-l,3-t),line,font=fn,fill=255,stroke_width=stroke,stroke_fill=255)
    mask=mask.crop(mask.getbbox())
    w=round(h*mask.width/mask.height)
    h=round(h)
    if limit:w=min(w,int(limit))
    mask=mask.resize((w,h),Image.Resampling.LANCZOS)
    im.paste(c,(round(x-(w/2 if align=='center' else 0)),round(y-h/2)),mask)

def sign(key,cn,bg,fg,w,h,kind=BOLD,rel=.65):
    tile(key,w,h,bg)
    text(cn,w/2,h/2,rel*h,fg,kind,.925*w)

def plus(x,y,w,c):
    rect(x-w/2,y-w*.155,w,.31*w,c)
    rect(x-w*.155,y-w/2,.31*w,w,c)

def clinic():
    sign('dispense','快 乐 物 质',teal,cream,804,144)
    sign('take','每 人 一 份    ·    即 取 即 用',cream,teal,542,74)
    sign('press','领 取',red,cream,155,65)
    sign('pack','快乐物质',peach,cream,192,64)
    sign('cases','不快乐门诊   /   病例摘录',teal,cream,832,106)
    sign('files','病 案 室',teal,cream,336,88)
    sign('hall','家庭辅导    →',cream,teal,475,104)
    sign('desk','接  待',teal,cream,248,80)
    sign('talk','您 说 的 话   ｜   仅 限 本 室',cream,teal,722,91,REG)
    sign('doctor','辅  导  员',teal,cream,279,77)
    sign('ward','治 疗 室',cream,teal,301,84)
    sign('seat','候  诊',cream,teal,218,82)
    sign('queue','0 4 1 6','#153634','#ffb369',304,98,MONO)
    sign('call','请 按 号 入 室',teal,cream,376,64)
    # The office measures the relief of the person who filed the complaint.
    # Keep the return visit and the disposition legible at normal eye height.
    entries=[
        ('0047','丧亲随访',
         ('“我妈已经去世了。', '求你们别再让她打电话来了。”'),
         ('保留其母生前的录音。','每次拨出前，更换来电号码。'),
         ('本周致电七次，均已接听。',),
         '下次致电　明早七时','好转'),
        ('0113','亲子疏离',
         ('“我去学校接儿子，','他从来不肯抱我一下。”'),
         ('在校门安装合影机。','父子相拥满十秒，闸门开启。'),
         ('第三天，父亲还没走近，','孩子就张开了双臂。'),
         '下周起在全市小学施行','已推广'),
        ('0258','睡眠障碍',
         ('妻子提出离婚。','丈夫已连续三夜未眠。'),
         ('收治妻子。','出院须经丈夫签字同意。'),
         ('丈夫已连续安睡三十夜。',),
         '妻子第六次出院申请已退回','治愈'),
        ('0416','探视焦虑',
         ('每逢探视结束，','孩子都抱着母亲哭，不肯走。'),
         ('请母亲照着告别卡逐字念。','“妈妈不要你了。”'),
         ('念到第三遍，','孩子自己松了手。'),
         '告别卡用毕请交回护士站','一次见效')]
    for j,(no,title,issue,plan,result,note,stamp) in enumerate(entries):
        tile('case'+str(j),824,672,'#fffbed')
        rect(19,18,786,636,None,teal,3,7)
        plus(73,70,51,teal)
        text(title,123,68,46,teal,BOLD,None,'left')
        text('NO. '+no,642,69,36,red,MONO)
        rule(20,119,804,119,teal,5)
        for name,lines,y,t in [('主诉',issue,122,143),('治疗',plan,265,153),('回访',result,418,143)]:
            rect(22,y,128,t,soft)
            text(name,86,y+t/2,34,teal)
            for k,line in enumerate(lines):
                cy=y+t/2+56*(k-(len(lines)-1)*.5)
                text(line,176,cy,39,navy,REG,606,'left')
            rule(22,y+t-1,802,y+t-1,'#83aba0',2)
        rule(150,122,150,559,'#83aba0',2)
        text(note,49,606,29,teal,REG,516,'left')
        w=43*len(stamp)+51
        rect(775-w,574,w,64,None,red,4,6)
        rect(782-w,581,w-14,50,None,red,1,3)
        text(stamp,775-w/2,605,34,red)
    tile('clinicPoster',456,646,'#fdf4d9')
    text('今天的快乐',228,72,63,teal)
    text('无  需  说  明  原  因',228,144,36,teal,REG)
    for j in range(6):
        a=342-j*46
        rect(47+j*65,a,33,579-a,mint if j<4 else peach,r=16)
        dot(63+j*65,a,17,paper)
    for x,y,r in [(84,265,24),(282,237,14),(171,224,19)]:flare(x,y,r,red)
    rect(0,535,456,112,teal)
    plus(66,590,55,cream)
    text('随 到 随 领',260,590,46,cream)
    tile('family',520,286,paper)
    rect(12,12,496,262,None,teal,3)
    text('家庭关系沟通辅导室',260,58,41,teal)
    rule(37,105,481,105,teal,3)
    text('第 ０３ 室',260,182,69,teal)
    tile('order',560,354,cream)
    text('03  /  追 问 单',202,56,49,teal)
    text('071',476,54,40,red,MONO)
    rule(26,106,533,106,teal,4)
    text('请她把那封信',35,161,44,navy,REG,None,'left')
    text('当着孩子的面念完。',35,229,44,navy,REG,None,'left')
    rect(357,271,170,65,None,red,5,5)
    text('已  照  办',442,304,39,red)
    tile('sheet',304,396,cream)
    plus(37,44,33,teal)
    text('家庭辅导记录',166,44,30,teal)
    for i in range(9):rule(24,86+i*33,280,86+i*33,teal if i<1 else '#94b3ae',3 if not i else 1)
    for i in range(3):
        d.line([(30+j*5,112+i*33-((j*7+i*3)%13)) for j in range(36-i*9)],navy,2)

def suit(x,y,r,k,c):
    if k=='D':
        d.polygon([(x,y-r),(x+r*.73,y),(x,y+r),(x-r*.73,y)],c)
    elif k=='C':
        for a,b in [(0,-.49),(-.48,.24),(.48,.24)]:dot(x+r*a,y+r*b,.46*r,c)
        d.polygon([(x,y-.18*r),(x-.35*r,y+r),(x+.35*r,y+r)],c)
    else:
        s=1 if k=='H' else -1
        for a in (-1,1):dot(x+a*r*.42,y-s*r*.31,r*.51,c)
        d.polygon([(x-r*.9,y-s*.13*r),(x+r*.9,y-s*.13*r),(x,y+s*.94*r)],c)
        if s<0:d.polygon([(x,y),(x-.33*r,y+r),(x+.33*r,y+r)],c)

def casino():
    sign('cash','筹 码 兑 换',burg,gold,588,103)
    sign('suite','贵 宾 侧 厅',burg,cream,576,114)
    sign('watch','家 庭 辅 导     /     ０３ 室',burg,gold,830,102)
    sign('spark','添 一 把 火',burg,gold,476,100)
    sign('stoke','另投一枚筹码，辅导员代为追问',burg,cream,738,76,REG)
    sign('chute','收 讫    0 7 1',claret,cream,298,76)
    sign('desk3','03',burg,gold,170,128,SERIF)
    sign('private','辅导室   ０３',claret,cream,440,97)
    tile('stub',524,276,'#f8deb0')
    rect(12,12,500,252,None,burg,2)
    text('03    添火存根',180,58,39,burg)
    text('071',431,58,44,claret,MONO)
    rule(12,102,514,102,burg,3)
    text('请她把那封信',36,149,38,burg,REG,None,'left')
    text('当着孩子的面念完。',36,213,38,burg,REG,None,'left')
    tile('bets',1740,608,'#11524b')
    for i in (12,24):rect(i,i,W-i*2,H-i*2,None,gold,3,22)
    for j,(label,opts) in enumerate([('离席时间',['半小时内离开','两小时内离开']),('现场情况',['争吵','哭泣','打斗'])]):
        y=39+j*269
        rect(38,y,239,255,'#0d413d',gold,3,9)
        for t in range(2):text(label[t*2:t*2+2],158,y+73+t*103,72,gold)
        w=1428//len(opts)
        for i,opt in enumerate(opts):
            x=286+i*w
            rect(x,y,w-10,255,None,cream,3,9)
            text(opt,x+w/2-5,y+96,77,cream,BOLD,w-65)
            for z in (-1,0,1):dot(x+w/2+z*147,y+199,38,None,'#a2ccab',3)
    tile('poker',910,486,'#095649')
    for i in (11,21):rect(i,i,W-2*i,H-2*i,None,'#ddb571',3,138)
    for j,k in enumerate('CSDH'):suit(304+j*103,98,29,k,gold)
    text('二 十 一 点',455,180,58,cream)
    rule(130,243,780,243,gold,3)
    text('庄家十七点停牌',455,289,33,gold,REG)
    for j in range(5):
        dot(171+j*142,386,45,None,cream,3)
        dot(171+j*142,386,38,None,cream,1)
    tile('wheel',1104,407,'#165444')
    for i in range(12):
        for j in range(3):
            v=i*3+3-j
            x,y=84+i*84,22+j*94
            rect(x,y,84,94,claret if v in (1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36) else '#18333a',cream,3)
            text(str(v),x+42,y+47,39,cream,SERIF)
    text('0',44,162,53,cream,SERIF)
    for i,n in enumerate(['单','红','1 – 18','19 – 36','黑','双']):
        rect(84+i*168,304,168,80,None,cream,2)
        text(n,168+i*168,344,33,cream)
    for label in ['AS','KH','QD','7C','9H','4D','8S','2C']:
        rank,k=label
        c=red if k in 'HD' else '#171c2b'
        tile(label,124,176,cream)
        text(rank,21,24,27,c,SERIF)
        suit(21,50,10,k,c)
        suit(62,88,36,k,c)
        im.paste(im.crop((0,0,39,66)).rotate(180),(85,110))
    tile('reverse',124,176,cream)
    rect(7,7,110,162,claret)
    for i in range(6):
        for j in range(9):flare(17+i*18,16+j*18,6,gold)
    tile('crest',392,555,burg)
    for i in (9,18):rect(i,i,W-2*i,H-2*i,None,gold,2,77)
    for j in range(24):
        a=math.pi*j/12
        rule(196+93*math.sin(a),275+93*math.cos(a),196+153*math.sin(a),275+168*math.cos(a),gold,3)
    for y in (80,470):flare(196,y,28,gold)
    suit(196,272,78,'S',gold)

def library():
    sign('quiet','请 保 持 安 静',cream,brown,682,96,SONG)
    sign('reading','阅  览  室',paper,brown,516,126,SONG)
    sign('finish','还  书  口',brown,cream,460,95)
    sign('readnext','阅 后 请 归 还',paper,brown,520,89,SONG)
    sign('boxes','还 书 整 理',brown,cream,457,102)
    sign('up','二楼看台   ↑',brown,cream,388,86)
    sign('link','游 戏 厅',marine,cream,402,99)
    for i,(title,colour,fg) in enumerate((('文学',tomato,paper),('地理',marine,paper),
        ('园艺',teal,cream),('科学',amber,brown),('报刊',burg,paper),('工具书',navy,cream))):
        sign('shelf'+str(i),title,colour,fg,190,65)
    for i,(name,tint,sub) in enumerate((('甲',tomato,'远航记'),('乙',marine,'候鸟图志'))):
        sign('lane'+str(i),name+'  桌    /    发  书',tint,cream,544,102)
        sign('start'+str(i),'发  书',tint,cream,181,69)
        tile('cover'+str(i),356,462,tint)
        for u in (16,26):
            rect(u,u,W-u*2,H-u*2,None,paper,2,3)
        text(sub,178,99,62,cream,SONG,274,stroke=2)
        dot(178,248,92,gold)
        if not i:
            d.polygon([(58,286),(302,278),(239,331),(118,331)],burg)
            d.polygon([(171,167),(171,276),(68,276)],cream)
            d.polygon([(187,147),(187,273),(289,266)],paper)
            for j in range(6):
                rule(37+23*(j%3),317+j*11,269+25*(j%3),317+j*11,cream,4)
        else:
            for x,y,s in ((175,246,1),(104,316,.56),(225,188,.49),(231,309,.388)):
                d.polygon([(x+u*s,y+v*s) for u,v in [(-111,-17),(-51,-21),(0,-1),(63,-41),(134,-39),(54,-11),(3,39),(-46,4)]],cream)
        text('赛书图书馆藏',178,404,24,cream,REG)
    tile('borrow',386,498,paper)
    rect(13,13,360,472,None,brown,3)
    text('借 阅 卡',193,64,53,brown,SONG)
    text('归还时间',118,142,33,brown,SONG)
    text('页 数',292,142,29,brown,SONG)
    for j in range(7):
        rule(13,107+j*62,373,107+j*62,brown,1)
    rule(231,107,231,484,brown)
    for j,no in enumerate(['00.07.16','00.05.72','00.04.41','00.03.93']):
        text(no,120,200+j*62,33,red if j%2 else navy,MONO)
        text('0',293,200+j*62,28,red if j%2 else navy,MONO)
    tile('print',241,337,cream)
    text('海 风',120,53,26,brown,SONG)
    for j in range(16):
        x=26 if j%5 else 52
        rule(x,96+j*13,213 if j%7 else 128,96+j*13,'#997b56',3)
    tile('fast',532,734,paper)
    for i in range(12):
        a=68+i*34
        b=515-abs(i-6)*7
        d.polygon([(a,b),(a+63,132),(a+88,113),(a+22,b+28)],marine if i<6 else tomato)
    for i in range(4):
        x,y=98+i*98,148-i*16
        d.polygon([(x,y),(x+65,y-15),(x+53,y+22),(x-10,y+40)],brown)
        d.polygon([(x,y-13),(x+64,y-27),(x+53,y+12),(x-10,y+27)],cream)
    rect(0,504,W,230,paper)
    text('阅 读 提 速',266,570,72,brown)
    text('借阅用时从短，借阅册数从多',266,666,32,brown,REG,483)

def museum():
    sign('museum','弹 珠 博 物 馆',burg,cream,904,138,SONG)
    sign('master','镇 馆 之 宝',burg,paper,604,122,SONG)
    sign('marbles','珍 藏 展 厅',burg,cream,572,112,SONG)
    sign('visitors','参 观 留 言',burg,gold,488,94,SONG)
    sign('exits','通 往 游 戏 厅',burg,paper,558,104)
    sign('next','镇馆之宝    楼上  →',burg,gold,596,90)
    sign('preserve','恒 温    ２ １ . ０ ０    度',burg,paper,532,82)
    sign('loop','第  一  展  厅',burg,cream,502,92,SONG)
    sign('clock','请 勿 振 动 展 柜',paper,burg,420,81,SONG)
    artefacts=[
        ('不肯进洞的弹珠','洞口抛光次数','1 866 次'),
        ('击中它的那粒灰','展柜自重','1 274.06 kg'),
        ('全城最圆的方弹珠','颁奖握手用时','7.38 秒'),
        ('替补弹珠的替补','候场椅坐面厚度','31.46 mm'),
        ('冠军咬过的铅笔','决赛当日相对湿度','61.07 %'),
        ('第一次落空的洞','开馆时向东偏转','0.026 度'),
        ('被挤扁的加油喇叭','掌声中途停顿','1.04 秒'),
        ('拦住一场决赛的纽扣','解说员领带长度','132.07 cm'),
        ('最后一枚观众席螺帽','闭馆前门宽','217.64 cm'),
        ('弹珠走过的那段弯路','地毯绒高','4.003 mm')]
    for j,(title,attr,val) in enumerate(artefacts):
        tile('item'+str(j),620,272,paper)
        rect(8,8,603,255,None,brown,2,4)
        text('馆 藏  /  '+('%03d'%(j+1)),34,45,26,burg,BOLD,None,'left')
        flare(570,48,18,burg)
        rule(29,78,590,78,burg,2)
        text(title,31,135,49,brown,BOLD,558,'left')
        text(attr,34,216,31,burg,REG,326,'left')
        text(val,469,215,31,burg,REG,224)
    for j,(author,sentences) in enumerate([
        ('庆典主持人',['“各位，容我再说一遍！','   光凭这一件，今晚的庆典','   就值得重来一回！”']),
        ('观众席  /  第六排',['“前面的人一直站着。','   好在我来得早，','   看见了开头。太好了！”']),
        ('观众席  /  第一排',['“我把两只手都拍肿了！','   明天能不能还坐这儿？”']),
        ('观众席  /  末排',['“他们把我抬起来的时候，','   正好赶上最精彩的地方！”'])]):
        tile('tribute'+str(j),730,394,'#ffeac0')
        for i in [9,15]:rect(i,i,W-2*i,H-2*i,None,brown,2 if i==9 else 1,8)
        for i,line in enumerate(sentences):text(line,42,81+i*76,46,burg,SONG,645,'left',1)
        rule(40,294,688,294,brown,2)
        text(author,475,336,31,brown,BOLD,391)
        flare(67,332,16,burg)
    for j in range(3):
        dark,light=[(burg,red),('#513529',amber),('#1c4547',teal)][j]
        tile('banner'+str(j),337,799,dark)
        rect(13,14,310,772,None,gold,3)
        for t in range(7):
            w=240-28*t
            rect(168-w/2,90+t*24,w,610-48*t,None,light if t%2 else gold,7,w//2)
        for x,y in ((168,140+j*59),(168,652-j*59),(168,396)):
            r=87 if y==396 else 35
            dot(x,y,r,dark,gold,3)
            dot(x,y,r-9,gold)
            dot(x+5,y+6,r*.755,light)
            dot(x-r*.32,y-r*.374,r*.217,cream)
        for y in (52,741):flare(168,y,23,cream)

def export():
    # Bottom-left skyline subdivision, with gutters through the first mip levels.
    size=4096
    dst=Image.new('RGB',(size,size),'#cbb89e')
    uv={}
    skyline=[0]*size
    pad=10
    for key,t in sorted(tiles.items(),key=lambda pair:-pair[1].width):
        w,h=t.size
        step=w+pad*2
        y,x=min((max(skyline[i:i+step]),i) for i in range(0,size-step+1,8))
        assert y+h+2*pad<=size,(key,y,h)
        skyline[x:x+step]=[y+h+pad*2]*step
        dst.paste(t.resize((step,h+2*pad)),(x,y))
        x+=pad
        y+=pad
        dst.paste(t,(x,y))
        uv[key]=[(x+.6)/size,1-(y+h-.6)/size,(x+w-.6)/size,1-(y+.6)/size]
    dst.save(OUT/'Print.png')
    (OUT/'print.json').write_text(json.dumps(uv,ensure_ascii=False,indent=1),'utf-8')
    print(len(uv),'panels, height',max(skyline))

if __name__=='__main__':
    clinic()
    casino()
    library()
    museum()
    export()
