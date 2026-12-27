"""Small static mesh builder for the street block export. Metres, +Y up, +Z shopfront."""
from collections import defaultdict
from math import atan2, cos, hypot, pi, sin, sqrt
from pathlib import Path
import json
import struct

import numpy as np


class Surface:
    def __init__(self, with_uv=False):
        self.xyz, self.normals, self.colors, self.indices = [], [], [], []
        self.uvs = [] if with_uv else None
        self.pane_data = [] if with_uv else None

    def face(self, vertices, dye, uvs=None):
        a,b,c = vertices[:3]
        u,v,w = b[0]-a[0], b[1]-a[1], b[2]-a[2]
        i,j,k = c[0]-a[0], c[1]-a[1], c[2]-a[2]
        x,y,z = v*k-w*j, w*i-u*k, u*j-v*i
        length = sqrt(x*x+y*y+z*z)
        if length < 1e-8:
            return
        start, n = len(self.xyz), len(vertices)
        self.xyz.extend(vertices)
        self.normals.extend([(x/length,y/length,z/length)]*n)
        self.colors.extend([dye]*n)
        # Street sweeps supply metric coordinates. Glazing projects each
        # individual pane along its horizontal tangent, including curves.
        if uvs is not None:
            assert len(uvs)==n and len(self.uvs)==start
            self.uvs.extend(uvs)
        elif self.uvs is not None:
            along=[a*z-c*x for a,_,c in vertices]
            heights=[p[1] for p in vertices]
            u0,v0=min(along),min(heights)
            du,dv=max(max(along)-u0,1e-7),max(max(heights)-v0,1e-7)
            self.uvs.extend(((u-u0)/du,(v-v0)/dv) for u,v in zip(along,heights))
            # One stable blind position and tint per glass face, both triangles.
            cx=sum(p[0] for p in vertices)/n
            cz=sum(p[2] for p in vertices)/n
            seed=sin(5.35*cx+cz*3.69+v0*7.13+du*5.7)
            pair=((seed*531.81)%1.,(sin(seed*173.1)*239.2)%1.)
            self.pane_data.extend([pair]*n)
        for p in range(start+1,start+n-1):
            self.indices.extend((start,p,p+1))


class Geometry:
    def __init__(self):
        self.surfaces = defaultdict(Surface)
        self.body = Surface()
        self.anchors = []

    def face(self, vertices, dye, solid=False, uvs=None):
        if dye:
            kind, rgb = dye[0], bytes.fromhex(dye[1:])
            if (kind=='g' or uvs is not None) and kind not in self.surfaces:
                self.surfaces[kind]=Surface(with_uv=True)
            self.surfaces[kind].face(vertices,tuple(rgb),uvs)
        if solid:
            self.body.face(vertices,(255,255,255))

    def loft(self, lower, upper, dye, solid=False, caps=True):
        if caps:
            self.face(lower,dye,solid)
            self.face(upper[::-1],dye,solid)
        for i in range(len(lower)):
            self.face([lower[i],lower[i-1],upper[i-1],upper[i]],dye,solid)

    def slab(self, pts, y, height, dye, solid=False):
        # Counterclockwise in x,z. The lower face points down.
        self.loft([(x,y,z) for x,z in pts],[(x,y+height,z) for x,z in pts],dye,solid)

    @staticmethod
    def outline(x,z,w,d,r=0,segments=5):
        hx,hz=w/2,d/2
        if r<0.002:
            return [(x-hx,z-hz),(x+hx,z-hz),(x+hx,z+hz),(x-hx,z+hz)]
        r=min(hx,hz,r)
        path=[]
        for j,(px,pz) in enumerate(((hx-r,hz-r),(r-hx,hz-r),(r-hx,r-hz),(hx-r,r-hz))):
            for k in range(segments+1):
                a=(j+k/segments)*pi/2
                p=(x+px+cos(a)*r,z+pz+sin(a)*r)
                if not path or hypot(p[0]-path[-1][0],p[1]-path[-1][1])>1e-6:
                    path.append(p)
        if hypot(path[0][0]-path[-1][0],path[0][1]-path[-1][1])<1e-6:
            path.pop()
        return path

    def box(self,x,y,z,w,h,d,dye,solid=False,r=0,angle=0):
        # y is the sill, never the centre. Angles use Godot's positive Y rotation.
        pts=self.outline(x,z,w,d,r)
        if angle:
            c,s=cos(angle),sin(angle)
            pts=[(x+(i-x)*c+(k-z)*s,z-(i-x)*s+(k-z)*c) for i,k in pts]
        self.slab(pts,y,h,dye,solid)

    def profile(self,pts,z,d,dye,solid=False):
        # Extrude an x,y polygon centred on z. Points are CCW as seen from the street.
        self.loft([(x,y,z+d/2) for x,y in pts],[(x,y,z-d/2) for x,y in pts],dye,solid)

    def post(self,x,z,r,y,h,dye,solid=False,sides=12,top=None,shift=0):
        def loop(rad,offset,height):
            return [(x+offset+rad*cos(2*pi*j/sides),height,z+rad*sin(2*pi*j/sides)) for j in range(sides)]
        self.loft(loop(r,0,y),loop(top or r,shift,y+h),dye,solid)

    def span(self,p,q,y,h,thickness,dye,solid=False):
        x,z=p
        u,v=q
        self.box((x+u)*.5,y,(z+v)*.5,hypot(u-x,v-z)+.008,h,thickness,dye,solid,angle=atan2(z-v,u-x))

    def strip(self,outer,inner,y,dye):
        assert len(outer)==len(inner)
        for i in range(len(outer)):
            self.face([(x,y,z) for x,z in (outer[i-1],inner[i-1],inner[i],outer[i])],dye)

    def ring(self,x,y,z,w,d,r,t,dye):
        self.strip(self.outline(x,z,w,d,r,10),self.outline(x,z,w-2*t,d-2*t,r-t,10),y,dye)

    def label(self,text,x,y,z,width,height,color,angle=0):
        self.anchors.append((text,[x,y,z],width,height,color[1:],angle))


class Export:
    def __init__(self, source):
        # Read layout and mesh data without copying the old shells.
        raw=Path(source).read_bytes()
        n=struct.unpack_from('<I',raw,12)[0]
        self.old=json.loads(raw[20:20+n])
        self.bin=raw[28+n:]
        self.nodes={n["name"]:n for n in self.old["nodes"] if "mesh" in n}
        self.buf=bytearray()
        self.out={"asset":{"version":"2.0","generator":"City / street blocks"},"scene":0,
                  "scenes":[{"nodes":[]}],"nodes":[],"meshes":[],"materials":[],
                  "accessors":[],"bufferViews":[]}
        self.mats={}
        for k,name in (('p','BlockStucco'),('e','BlockGlaze'),('g','BlockWindow'),('l','BlockOpal'),
                       ('s','BlockStone'),('w','BlockWood'),('b','BlockMetal'),('r','BlockRoof'),
                       ('a','BlockPorch'),('f','BlockForecourt'),('u','BlockWalk'),
                       ('t','Glass'),('m','ConsultationMirror'),('c','Collision')):
            self.mats[k]=self.add("materials",{"name":name,"doubleSided":k!='m',
                      "pbrMetallicRoughness":{"metallicFactor":0,"roughnessFactor":.64}})

    def add(self,category,entry):
        array=self.out[category]
        array.append(entry)
        return len(array)-1

    def read(self,i):
        a=self.old["accessors"][i]
        v=self.old["bufferViews"][a["bufferView"]]
        dt={5126:"<f4",5123:"<u2",5125:"<u4",5121:"u1"}[a["componentType"]]
        n={"SCALAR":1,"VEC3":3,"VEC2":2}[a["type"]]
        return np.frombuffer(self.bin,dt,a["count"]*n,offset=v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(-1,n)

    def attribute(self,values,fmt,typ,position=False):
        arr=np.asarray(values,dtype=fmt)
        view=self.add("bufferViews",{"buffer":0,"byteLength":arr.nbytes,"byteOffset":len(self.buf)})
        self.buf.extend(arr.tobytes())
        self.buf.extend(b'\0'*(-len(self.buf)%4))
        info={"bufferView":view,"componentType":{"<f4":5126,"<u4":5125,"<u2":5123,"u1":5121}[fmt],
              "count":len(arr),"type":typ}
        if position:
            info.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
        if fmt=='u1':
            info["normalized"]=True
        return self.add("accessors",info)

    def primitive(self,vertices,normals,indices,material,colors=None,uvs=None):
        attrs={"POSITION":self.attribute(vertices,"<f4","VEC3",True),"NORMAL":self.attribute(normals,"<f4","VEC3")}
        if uvs is not None:
            attrs['TEXCOORD_0']=self.attribute(uvs,'<f4','VEC2')
        if colors is not None:
            rgba=np.full((len(colors),4),255,'u1')
            rgba[:,:3]=colors
            attrs["COLOR_0"]=self.attribute(rgba,'u1','VEC4')
        return {"attributes":attrs,"material":material,
                "indices":self.attribute(indices,'<u2' if len(vertices)<65536 else '<u4','SCALAR')}

    def emit(self,name,building):
        original=self.nodes[name]
        display=original["name"]
        nodes=[]
        def child(tag,prims):
            idx=self.add("meshes",{"name":tag,"primitives":prims})
            nodes.append(self.add("nodes",{"mesh":idx,"name":tag}))
        def surface(k,m):
            primitive=self.primitive(m.xyz,m.normals,m.indices,self.mats[k],m.colors if k!='c' else None,m.uvs)
            if k=='g' and len(m.pane_data)==len(m.xyz):
                primitive['attributes']['TEXCOORD_1']=self.attribute(m.pane_data,"<f4","VEC2")
            return primitive
        child(display+" · 主体",[surface(k,s) for k,s in building.surfaces.items()])
        for tag,piece in getattr(building,"moving",{}).items():
            child(tag,[surface(k,s) for k,s in piece.surfaces.items()])
        if building.body.indices:
            child("footprint-colonly",[surface('c',building.body)])
        for caption,pos,w,h,rgb,ang in building.anchors:
            nodes.append(self.add("nodes",{"name":"Fascia "+caption,"translation":pos,
                "rotation":[0,sin(ang/2),0,cos(ang/2)],"extras":{"caption":caption,"width":w,"height":h,"ink":rgb}}))
        root={k:original[k] for k in ("name","translation","rotation") if k in original}
        root["children"]=nodes
        if building.mount:
            root["extras"]={"roof_mount":building.mount}
        elif getattr(building,"roof_reserved",False):
            root["extras"]={"roof_reserved":True}
        self.out["scenes"][0]["nodes"].append(self.add("nodes",root))

    def save(self,path):
        self.out["buffers"]=[{"byteLength":len(self.buf)}]
        desc=json.dumps(self.out,ensure_ascii=False,separators=(',',':')).encode()
        desc+=b' '*(-len(desc)%4)
        data=struct.pack("<4sIII4s",b"glTF",2,len(desc)+len(self.buf)+28,len(desc),b"JSON")
        data+=desc+struct.pack("<I4s",len(self.buf),b"BIN\0")+self.buf
        Path(path).write_bytes(data)
        print(f"{len(self.out['scenes'][0]['nodes'])} lots, {len(data)/1048576:.2f} MiB -> {path}")

