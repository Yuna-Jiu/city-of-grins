"""Rebuild the main city's river procession from the original 115 s performance.
Run with Python + numpy. The source GLB remains usable by the standalone study.
"""
from pathlib import Path
from math import pi, cos, sin, atan2
import numpy as np
from block_geometry import Geometry, Export

ZONES = Path(__file__).resolve().parents[1] / "godot/assets/zones"
out = Export(ZONES / "zone_sky_festa.glb")
palette = out.out["materials"]
doc = out.out = out.old
out.buf = bytearray(out.bin)
out.mats = {key: out.add("materials", material) for key, material in zip(out.mats, palette)}
nodes = doc["nodes"]
anim, = doc["animations"]
channels, samples = anim["channels"], anim["samplers"]
tracks = {(c["target"]["node"], c["target"]["path"]): c for c in channels}
time_id, = {s["input"] for s in samples}
t = out.read(time_id).ravel().astype(float)
assert "空舞台" in nodes[152]["name"] and "桁梁" in nodes[88]["name"] and len(nodes) == 231
assert not any(n.get("children") for n in nodes)
T, R, S = "translation", "rotation", "scale"
X, Y, Z = np.eye(3)
cream, mint, dark, gold, red, lamp = "effe9bd", "e3bb4ab", "e245664", "ee4a547", "ede6449", "lffdc86"

def get(i, path=T):
    c = tracks.get((i, path))
    if c is None:
        d = {T: [0,0,0], R: [0,0,0,1], S: [1,1,1]}
        return np.tile(nodes[i].get(path, d[path]), (len(t),1)).astype(float)
    acc = doc["accessors"][samples[c["sampler"]]["output"]]
    v = doc["bufferViews"][acc["bufferView"]]
    offset = v.get("byteOffset",0) + acc.get("byteOffset",0)
    return np.frombuffer(out.bin,"<f4",len(t)*(4 if path==R else 3),offset).reshape(len(t),-1).astype(float)

def key(i, path, values):
    assert len(values)==len(t) and np.isfinite(values).all()
    nodes[i][path] = values[0].tolist()
    c = tracks.get((i,path))
    if c is None:
        c = {"target":{"node":i,"path":path}}
        channels.append(c)
    c["sampler"] = len(samples)
    samples.append({"input":time_id, "output":out.attribute(values,"<f4","VEC4" if path==R else "VEC3"),"interpolation":"LINEAR"})

def mesh(name, g, pos=None, yaw=None):
    prims = [out.primitive(m.xyz,m.normals,m.indices,out.mats[k],m.colors) for k,m in g.surfaces.items()]
    idx = out.add("meshes",{"name":name,"primitives":prims})
    obj = {"name":name,"mesh":idx}
    if pos is not None: obj[T] = list(pos)
    if yaw is not None: obj[R] = [0,sin(yaw/2),0,cos(yaw/2)]
    i = out.add("nodes",obj)
    doc["scenes"][0]["nodes"].append(i)
    return i

def norm(v):
    return np.linalg.norm(v,axis=-1,keepdims=True)

def unit(v):
    return v / np.maximum(norm(v),1e-9)

def smooth(x, a, b):
    u = np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)

def pulse(a,b,c,d):
    return (smooth(t,a,b)*smooth(t,d,c))[:,None]

def rod(g, a, b, r, color, sides=8, end=None):
    a,b = np.array(a),np.array(b)
    n = unit(b-a)
    u = unit(np.cross(n, X if abs(n[0]) < .8 else Z))
    v = np.cross(u,n)
    ring = [u*cos(j*2*pi/sides)+v*sin(j*2*pi/sides) for j in range(sides)]
    g.loft([a+p*r for p in ring],[b+p*(end or r) for p in ring],color)

def wheel(g, p, axle, radius):
    u = unit(np.cross(Y,axle))
    for r, width, color in [(1,.34,gold),(.84,.38,dark),(.66,.41,mint),(.29,.54,cream),(.14,.66,red)]:
        rod(g,p-axle*width,p+axle*width,r*radius,color,20)
    for j in range(8):
        c = p+radius*.74*(Y*cos(pi*j/4)+u*sin(pi*j/4))
        rod(g,c-.425*axle,c+.425*axle,.066*radius,lamp,6)

def cable(i, lower, offset, width):
    q = get(i,R)
    vec = get(i,S)[:,1,None]*Y
    v = 2*np.cross(q[:,:3],vec)
    oldtop = get(i)+vec+q[:,3,None]*v+np.cross(q[:,:3],v)
    delta = offset(oldtop)-lower
    length = norm(delta)
    assert length.min()>.001
    key(i,T,lower)
    key(i,R,unit(np.stack([delta[:,2],np.zeros(len(t)),-delta[:,0],(length+delta[:,1:2])[:,0]],axis=1)))
    key(i,S,np.hstack([width,length,width]))

# Short, telescopic crown on the spillway. The carriage advances before payout.
rise = pulse(4.4,20.8,107.8,114.7)
fold = .001+.999*pulse(16.0,26.8,107.5,110.8)
forward = pulse(27.2,37.1,103.1,107.5)
rider, heel = get(6),get(152)
base = np.array([0,31.1,-538.])
hook = base + Y*(6.7+48.2*rise)+Z*19*forward
deployed = pulse(37.25,40.45,100.55,103.05)
# Keep the hand-animated bounce, turns and swaying microphone.
stage = base + Y*(.48+6.22*fold) + Z*39*forward
stage += (heel - [0,32,-513])*[1,1,0]*pulse(37.3,37.8,103.1,103.6)
stage += (heel - [0,32,-513])*[0,0,1]*pulse(37.6,38.5,101.5,102.2)
stage -= 5.8*Y*deployed
for i in [82,83,*range(134,148),152,153,154,155,184,230]:
    key(i,T,stage+(get(i)-heel)*fold)
    key(i,S,get(i,S)*(fold if i!=152 else np.hstack([np.ones_like(t[:,None]),fold,np.ones_like(t[:,None])])))
for i in (4,6):
    key(i,T,hook)

for i in range(4):
    cable(i,stage+(get(i)-heel)*fold,
          lambda tip:hook+(tip-rider),fold)

# The five canopies retain their original hinges and pentagonal rendezvous.
# Leave their folded winches attached to each running trolley.
for i in range(40,44):
    key(i,T,hook - Z*19*forward + get(i)-rider)


def crown():
    foot = Geometry()
    for x in (-21,21):
        for radius,y,h,color in [(2.9,-1.1,1.25,dark),(2.55,.15,.57,cream),(2.33,.72,.25,gold),(2.19,.97,.27,mint)]:
            foot.post(x,0,radius,y,h,color,sides=20)
    # A full-width service cradle and sliding covers under the platform.
    foot.box(0,-.7,0,34,.97,17.4,dark,r=1.5)
    for z in (-8.32,8.32):
        foot.box(0,.27,z,33.2,.46,.54,gold,r=.2)
    for side in (-1,1):
        panel=Geometry()
        panel.box(0,.29,0,16.55,.37,15.95,mint,r=.18)
        for k in range(-3,4):
            panel.box(k*2.35,.66,0,.088,.087,15.73,cream)
        lid=mesh("SlidingCover"+str(side),panel)
        key(lid,T,base+side*X*8.29+Z*(-16.5*pulse(11,15.9,110.9,114.6)))
    mesh("WeirSockets",foot,base)
    for j in range(3):
        g = Geometry()
        r = 1.95-j*.38
        for x in (-21,21):
            g.post(x,0,r,0,19,mint if j==0 else cream,sides=16)
            for a in range(4):
                q = a*pi/2
                g.post(x+r*cos(q),r*sin(q),.105,0,18.5,gold)
            for y,h,c in [(17.6,.83,dark),(18.43,.38,gold),(18.81,.23,red)]:
                g.post(x,0,r+.23,y,h,c,sides=16)
        node=mesh("CrownRam"+str(j),g)
        # The top of each sleeve remains engaged in the next collar at all times.
        key(node,T,base+Y*(-17.02+1.74*j+(16.06*(j+1)-1.74*j)*rise))
    g = Geometry()
    for s in (-1,1):
        x = s*21
        g.box(x,0,0,3.8,3.9,4.2,cream,r=.55)
        wheel(g,np.array([x,2.08,2.25]),Z,1.88)
        rod(g,[x,0,0],[s*14,2.6,0],.4,mint)
        # The long stays and their sockets ride the same rigid head as the rails.
        # The tie is above the bogie and seats both rail heads behind the lamp bar.
        root=np.array([x,4.14,.36])
        tip=np.array([s*3.48,3.97,19.94])
        axis=unit(tip-root)
        rod(g,root,tip,.14,gold,12)
        for pivot,direction,y in [(root,axis,3.79),(tip,-axis,3.35)]:
            a,b,c=pivot
            g.box(a-.01*s,y,c,.76,b-y+.11,.86,mint,r=.16)
            rod(g,pivot,pivot+direction*.75,.245,dark,12)
            rod(g,pivot+direction*.62,pivot+direction*.84,.253,gold,12)
            g.post(a,c,.43,b-.12,.31,gold,sides=16)
            g.post(a,c,.325,b+.19,.075,dark,sides=16)
            g.post(a,c,.196,b+.265,.105,cream,sides=8)
        g.box(s*2.7,3.08,19.94,2.52,.47,.77,mint,r=.15)
        g.box(s*1.58,3.11,19.94,.76,.53,.9,dark,r=.1)
        g.box(s*1.58,3.64,19.94,.57,.07,.63,gold,r=.08)
        g.box(s*1.58,2.75,20.44,.52,.45,.64,mint,r=.08)
        rod(g,[s*3.45,3.32,19.84],[s*1.58,2.16,18.75],.14,mint)
        for z in (-1,1):
            g.box(s*10.5,2.3,z,21.1,1.08,.74,cream)
            g.box(s*10.5,3.38,z,21.1,.24,.84,gold)
        for y,h,w,c in [(1.75,.62,.52,mint),(2.37,.94,.32,cream),(3.31,.21,.53,gold)]:
            g.box(s*1.58,y,9,w,h,24,c)
        rod(g,[s*7,3.36,0],[s*1.58,3.36,7],.28,mint)
    for z in range(-2,22,4):
        g.box(0,2.72,z,4,.41,.48,mint,r=.11)
    g.box(0,3.08,19.94,2.62,.47,.77,mint)
    g.box(0,1.35,21,5,2.25,1,red,r=.34)
    for x in (-1.6,0,1.6): g.post(x,21,.32,3.58,.65,lamp)
    beam=mesh("CrownBridge",g)
    key(beam,T,base+Y*(5.3+48.2*rise))

def fix_legacy_coplanar():
    """Eliminate coplanar Z-fighting on legacy bleachers and float gold bands."""
    def write_pos(acc_idx, arr):
        acc = doc["accessors"][acc_idx]
        bv = doc["bufferViews"][acc["bufferView"]]
        off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
        raw = np.ascontiguousarray(arr, dtype="<f4").tobytes()
        out.buf[off:off+len(raw)] = raw
        acc["min"] = arr.min(axis=0).tolist()
        acc["max"] = arr.max(axis=0).tolist()

    for n in nodes:
        nm = n.get("name", "")
        if "mesh" not in n:
            continue
        m = doc["meshes"][n["mesh"]]
        if "水上看台" in nm:
            for p in m["primitives"]:
                mn = doc["materials"][p["material"]]["name"]
                if mn not in ("09 C", "09 M"):
                    continue
                pos_idx = p["attributes"]["POSITION"]
                v = out.read(pos_idx).copy()
                idx = out.read(p["indices"]).reshape(-1, 3)
                # Connected components via quantized position + triangles
                _, inv = np.unique(np.round(v, 4), axis=0, return_inverse=True)
                parent = list(range(len(v)))
                def find(a):
                    while parent[a] != a:
                        parent[a] = parent[parent[a]]; a = parent[a]
                    return a
                def union(a, b):
                    ra, rb = find(a), find(b)
                    if ra != rb: parent[ra] = rb
                first = {}
                for vi, ki in enumerate(inv):
                    if ki in first: union(vi, first[ki])
                    else: first[ki] = vi
                for a, b, c in idx:
                    union(int(a), int(b)); union(int(b), int(c))
                comps = {}
                for vi in range(len(v)):
                    comps.setdefault(find(vi), []).append(vi)
                for vis in comps.values():
                    pts = v[vis]
                    # Only adjust low bleacher step-trim boxes (leave tall flags untouched)
                    if pts[:, 1].max() < 2.65:
                        x0, x1 = pts[:, 0].min(), pts[:, 0].max()
                        y0, y1 = pts[:, 1].min(), pts[:, 1].max()
                        xm, ym = (x0 + x1) * 0.5, (y0 + y1) * 0.5
                        for vi in vis:
                            # Inset both X ends 10mm inside white concrete side walls & bay joints
                            if v[vi, 0] < xm: v[vi, 0] += 0.010
                            else: v[vi, 0] -= 0.010
                            # Raise top face 10mm proud of concrete tier top (was only 3mm)
                            if v[vi, 1] > ym: v[vi, 1] += 0.010
                write_pos(pos_idx, v)
        elif "围灯车架" in nm:
            for p in m["primitives"]:
                mn = doc["materials"][p["material"]]["name"]
                if mn != "09 Au":
                    continue
                pos_idx = p["attributes"]["POSITION"]
                v = out.read(pos_idx).copy()
                r = np.hypot(v[:, 0], v[:, 2])
                mask = r > 0.5
                v[mask, 0] += (v[mask, 0] / r[mask]) * 0.012
                v[mask, 2] += (v[mask, 2] / r[mask]) * 0.012
                write_pos(pos_idx, v)


fix_legacy_coplanar()
crown()

# The land-side rail is continuous. Sample by distance so eased starts do not
# accumulate hundreds of tiny sleepers. All returns follow the same route.
def resample(points, step):
    dist = np.r_[0,np.cumsum(norm(np.diff(points,axis=0)).ravel())]
    s = np.linspace(0,dist[-1],1+int(np.ceil(dist[-1]/step)))
    return np.array([np.interp(s,dist,a) for a in points.T]).T

def fixed_rail(g, line):
    v = unit(np.cross(np.gradient(line,axis=0),Y))
    for side in (-1,1):
        for dy, width, h, c in [(-1.52,.30,.43,mint),(-1.20,.41,.13,cream),(-1.73,.34,.10,gold)]:
            mid = line + v*side*1.58 + dy*Y
            edge = v*width/2
            loops = np.array([mid-edge-h*.5*Y,mid+edge-h*.5*Y,mid+edge+h*.5*Y,mid-edge+h*.5*Y]).transpose(1,0,2)
            for a,b in zip(loops,loops[1:]):
                g.loft(list(a),list(b),c,caps=False)
            g.face(list(loops[0]),c)
            g.face(list(loops[-1])[::-1],c)
    for j in range(0,len(line),3):
        p = line[j]-Y*1.74
        rod(g,p-1.93*v[j],p+1.93*v[j],.14,cream,6)
        if j%9==0:
            for s in (-1,1):
                q=p+1.62*v[j]*s
                g.post(q[0],q[2],.23,q[1]-.4,.36,lamp,sides=8)

def bearing(g, roof, line):
    # Each curved cantilever lifts the rails from above, out of the floats' path.
    x,y,z=roof
    base=np.array(roof)
    i=np.argmin(norm((line-base)*[1,0,1]))
    p=line[i]
    u=unit((p-base)*[1,0,1])
    cross=np.cross(u,Y)
    top=base+Y*(p[1]+6-y)
    foot=base+Y*1.44
    g.post(x,z,1.92,y-1.55,2.15,dark,sides=12,top=1.68)
    g.post(x,z,1.5,y+.6,.84,cream)
    rod(g,foot,top,.91,cream,12,.55)
    for height in (y+1.45,p[1]-8,p[1]+4.95):
        g.post(x,z,1.03,height,.65,mint)
        g.post(x,z,1.06,height+.65,.18,gold)
    tip=p+Y*6
    rod(g,top-u*2,tip+u*2,.57,mint,10,.36)
    rod(g,top,top+Y*4,.43,cream)
    for j in (-1,1):
        a=top-Y*9+cross*j*.48
        b=top-Y*1+cross*j*.48
        c=top+(tip-top)*.63+cross*j*.48
        for k in range(1,9):
            w=k/8
            d=(1-w)**2*(top-Y*9+cross*j*.48)+2*w*(1-w)*b+w*w*c
            rod(g,a,d,.21,gold)
            a=d
        rod(g,top+Y*3.5,tip+cross*j*.46,.096,dark)
        q=p+j*u*1.58
        rod(g,q-Y*1.36,q+Y*6,.145,dark)
        rod(g,q+Y*5.4,q+Y*6.5,.32,gold)
    wheel(g,top+Y*2.3,cross,1.56)
    g.post(x,z,.4,top[1]+3.98,.64,lamp)
    assert norm((p-base)*[1,0,1])[0] > 17, roof

def tongue(index,g,end,u,length,extension):
    # Two sliding stages stow in a sleeve. Body lengths are invariant.
    at=end-u*length
    yaw=atan2(-u[2],u[0])
    gap=length/2
    for side in (-1,1):
        off=side*1.58*np.cross(u,Y)
        rod(g,at+off-u*4.7-Y*1.55,at+off-Y*1.55,.77,dark,10)
        for s,c in [(4.7,gold),(3.9,cream),(.72,red),(.3,gold)]:
            rod(g,at+off-u*s-Y*1.55,at+off-u*(s-.29)-Y*1.55,.82,c,10)
        # Enamel cheeks and a brass sheave at the hydraulic socket.
        pivot=at+off-u*2.35-Y*1.5
        axle=side*np.cross(u,Y)
        rod(g,pivot,pivot+axle*1.1,.4,dark)
        wheel(g,pivot+axle*.93,axle,1.08)
        for sign in (-1,1):
            rod(g,pivot+axle*.58+u*2.07*sign,pivot+axle*.58-Y*.93,.16,gold)
    for j in range(2):
        part=Geometry()
        for s in (-1,1):
            # The resting position fits beneath the permanent pair.
            z=s*1.58
            part.box(-gap/2-.21,-2.16+j*.22,z,gap+.42,.49-j*.14,.51-j*.15,mint if j==0 else cream)
            part.box(-gap/2,-1.65+j*.08,z,gap,.21-j*.06,.37-j*.09,gold)
            part.box(-gap/2,-1.39+j*.1,z,gap,.19,.34,cream if j==0 else mint)
            part.box(-.55,-2.32+j*.16,z,1.11,.7,.72,red,r=.15)
            part.post(-.58,z,.235,-2.62,.34,lamp)
        part.box(-.48,-2.06,0,.51,.29,3.82,dark)
        for z in [-1,0,1]: part.post(-.48,z,.125,-2.27,.22,lamp)
        if j:
            for s in (-1,1):
                part.box(.23,-2.2,s*1.58,.63,1.16,.85,red,r=.16)
                part.post(.23,s*1.58,.27,-1.04,.37,lamp)
        idx=mesh(f"RiverSlide{index}_{j}",part,yaw=yaw)
        # Progressively expose the inner beam from within the outer channel.
        travel = gap*(1+j)*extension
        key(idx,T,at+travel*u - Y*(1-extension)*(.82+j*.56))
    return at

def bank(i, group, start, finish, length, roofs):
    orig=get(8*i+6)
    stop=orig[int(45*12)]
    west=i in (1,3)
    sign=-1 if west else 1
    line=orig.copy()
    n=-orig[:,2]
    if i<=2:
        u=unit(np.array([-sign,0,-.313]))
        dist=(sign*(orig[:,0]-stop[0]))/abs(u[0])
        mix=smooth(dist,75,44)
    else:
        u=unit(np.array([-sign*.82,0,-1.]))
        dist=(-stop[2]-n)/abs(u[2])
        mix=smooth(n,361 if west else 377,407)
        if west:
            line[:,0]-=28*smooth(n,268,350)
        else:
            line[:,0]+=13*smooth(n,236,304)*smooth(n,383,315)
    direction=stop-dist[:,None]*u
    line+=(direction-line)*mix[:,None]
    delta=line-orig
    # Prevent the two rear floats from grazing the dam's new gate masonry.
    away=Z*6.7*mix[:,None] if i<=2 else np.zeros_like(line)
    for j in group:
        key(j,T,get(j)+delta+away)
    for j in range(8*i,8*i+4):
        cable(j,get(j)+delta+away,lambda p:p+delta,np.ones_like(t[:,None]))
    for j in [8*i+4,8*i+6,*range(40+i*4,44+i*4)]:
        key(j,T,get(j)+delta)
    # Keep the bogie tangent to the route even in reverse.
    entry=np.arange(len(t))<int(start*12)
    a=np.gradient(line[entry],axis=0)
    good=norm(a).ravel()>.02
    ang=np.unwrap(np.arctan2(-a[good,2],a[good,0]))
    order=np.where(good)[0]
    # The train turns its wheels back, not the whole carriage.
    travel=np.r_[0,np.cumsum(norm(np.diff(line,axis=0)).ravel())]
    arc=np.where(t<60,travel,travel[-1]-travel)
    yaw=np.interp(arc,travel[order],ang)
    key(8*i+6,R,np.stack([yaw*0,np.sin(yaw/2),yaw*0,np.cos(yaw/2)],axis=1))
    g=Geometry()
    extension=pulse(*finish)
    dock=t[(dist<length+5)]
    print(i,"load interval",dock.min(),dock.max())
    assert np.all(extension[dist<length+5]>.999)
    seam=tongue(i,g,stop,u,length,extension)
    pts=resample(np.vstack([line[entry & (dist>length)],seam]),2.9)
    fixed_rail(g,pts)
    for roof in roofs: bearing(g,roof,pts)
    mesh(("West" if west else "East")+"Bank"+str(i),g)

bank(1,[85,114,151],34.95,(4.45,11.6,104,110),31,[(-106,9.55,-509)])
bank(2,[78,148,185],36.4,(7.4,14.8,104.8,111.3),32,[(115,13,-504)])
bank(3,[81,133],32.2,(10.2,18.7,103,110.2),39,
     [(-99.51,11.0,-229.12),(-110.05,11.0,-296.47),(-113.17,11.04,-396.49)])
bank(4,[91,156,157],33.58,(12.4,21.1,103,111.5),39,
     [(87.4,11.44,-192.88),(83,11.41,-301.28),(24.54,11,-339.95),(91.13,11,-406.49)])

# Strip the previous mountain run, gantry and its controls. Compact referenced
# buffers so Godot never imports two generations of the same geometry.
discard={8*i+k for i in range(5) for k in (5,7)}|{79,80,88,89,90,*range(93,102),*range(115,130)}
def subset(items,keep):
    ids=sorted(set(keep))
    return [items[i] for i in ids],{k:v for v,k in enumerate(ids)}

doc["nodes"],remap=subset(nodes,set(range(len(nodes)))-discard)
scene=doc["scenes"][0]
scene["nodes"]=[remap[i] for i in scene["nodes"] if i in remap]
anim["channels"]=[c for c in channels if c["target"]["node"] in remap]
anim["samplers"],ids=subset(samples,[c["sampler"] for c in anim["channels"]])
for c in anim["channels"]:
    c["target"]["node"]=remap[c["target"]["node"]]
    c["sampler"]=ids[c["sampler"]]
doc["meshes"],ids=subset(doc["meshes"],[n["mesh"] for n in doc["nodes"]])
for n in doc["nodes"]: n["mesh"]=ids[n["mesh"]]
refs=[(s,k) for s in anim["samplers"] for k in ("input","output")]
for item in doc["meshes"]:
    for p in item["primitives"]:
        refs.append((p,"indices"))
        refs.extend((p["attributes"],k) for k in p["attributes"])
doc["accessors"],ids=subset(doc["accessors"],[d[k] for d,k in refs])
for d,k in refs: d[k]=ids[d[k]]
assert not doc.get("images")
doc["bufferViews"],ids=subset(doc["bufferViews"],[a["bufferView"] for a in doc["accessors"]])
for a in doc["accessors"]: a["bufferView"]=ids[a["bufferView"]]
data=bytearray()
for v in doc["bufferViews"]:
    start=v.get("byteOffset",0)
    v["byteOffset"]=len(data)
    data.extend(out.buf[start:start+v["byteLength"]])
    data.extend(b"\0"*(-len(data)%4))
out.buf=data
out.save(ZONES/"zone_festa_banks.glb")
print(len(doc["nodes"]),"objects,",len(anim["channels"]),"channels",len(data),"bytes")
