"""Batched Blender geometry for the town's fitted interiors.
Coordinates are right, toward the viewer, up. Each part is an editable local
mesh, with a shared sRGB livery and one printed texture for its signage.
"""
from math import sin, cos, pi, tau
from contextlib import contextmanager
from functools import lru_cache
from mathutils import Vector
import bpy

mats,cols,uv={},{},{}
def prepare(title, artwork, layout):
    global scene, prefix, atlas
    scene=bpy.context.scene
    prefix,atlas=title,artwork
    cols.clear()
    uv.clear()
    uv.update(layout)
    mats.clear()
    mats.update({r[0]:shader(*r) for r in [
        ('-','Enamel',.32,.085),('^','Metal',.245,.78),('!','Bulbs',.22,.045,2.25),
        ('@','Acrylic',.14,.08,0,.058),('%','Display',.32,.04,1.05),('#','Vinyl',.48,.04,.25),
        ('=','Floor',.265,.14),('~','Shell',.68,0),('?','Frost',.34,.1,.06,.56)]})

sides=(-1,1)
@lru_cache(None)
def rgb(dye):
    return tuple(((int(dye[i:i+2],16)/255+.055)/1.055)**2.4 if int(dye[i:i+2],16)>10 else int(dye[i:i+2],16)/3294.6 for i in (0,2,4))
def swatch(dye):
    cat=dye[0] if dye[0] in '^!@%#=~?' else '-'
    return cat,rgb(dye[-6:])
def shader(cat,name,rough,metal,emit=0,alpha=1):
    m=bpy.data.materials.new(prefix+'_'+name)
    m.use_nodes=True
    t=m.node_tree
    b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    b.inputs['Alpha'].default_value=alpha
    if alpha<1:m.surface_render_method=next(i.identifier for i in m.bl_rna.properties['surface_render_method'].enum_items if 'BLEND' in i.identifier)
    if cat in '#%':
        a=t.nodes.new('ShaderNodeTexImage')
        a.image=atlas
    else:
        a=t.nodes.new('ShaderNodeVertexColor')
        a.layer_name='Livery'
    a.location=(-480,240)
    t.links.new(a.outputs[0],b.inputs['Base Color'])
    if emit:
        b.inputs['Emission Strength'].default_value=emit
        t.links.new(a.outputs[0],b.inputs['Emission Color'])
    return m
def collection(name):
    if name not in cols:
        cols[name]=bpy.data.collections.new(name)
        scene.collection.children.link(cols[name])
    return cols[name]
def B(p):return (p[0],-p[1],p[2])
def grid(w,d,r,n=5):
    r=max(.00005,min(w*.4999,d*.4999,r))
    if r<.00015:return [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
    return [(x+r*cos(a),y+r*sin(a)) for j,(x,y) in enumerate(((w/2-r,d/2-r),(-w/2+r,d/2-r),(-w/2+r,-d/2+r),(w/2-r,-d/2+r))) for k in range(n+1) for a in [(j+k/n)*pi/2]]
def angles(n):return [tau*i/n for i in range(n)]
def lerp(a,b,t):return tuple(x*(1-t)+y*t for x,y in zip(a,b))
class Part:
    def __init__(self,name,group,origin=(0,0,0),yaw=0,parent=None):
        self.name,self.group,self.p,self.yaw,self.parent=name,group,origin,yaw,parent
        self.v,self.f,self.paint,self.uvs,self.cats=[],[],[],[],[]
        self.obj=bpy.data.objects.new(name,None)
        collection(group).objects.link(self.obj)
        self.obj.location=B(origin)
        self.obj.rotation_euler.z=yaw
        if parent:self.obj.parent=parent.obj
    def add(self,verts,faces,color,coords=None):
        start=len(self.v)
        self.v.extend(B(v) for v in verts)
        cat,col=swatch(color)
        if cat not in self.cats:self.cats.append(cat)
        index=self.cats.index(cat)
        for face in faces:
            self.f.append(tuple(start+i for i in reversed(face)))
            self.paint.append((index,(*col,1)))
            self.uvs.append([coords[i] for i in reversed(face)] if coords else None)
    def finish(self):
        if not self.f:
            self.obj.empty_display_size=.08
            return
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(self.v,[],self.f)
        me.update()
        for c in self.cats:me.materials.append(mats[c])
        me.polygons.foreach_set('material_index',[m[0] for m in self.paint])
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        me.set_sharp_from_angle(angle=.61)
        col=me.color_attributes.new(name='Livery',type='BYTE_COLOR',domain='CORNER')
        col.data.foreach_set('color',[v for f,(_,rgb_) in zip(self.f,self.paint) for v in rgb_*len(f)])
        if any(self.uvs):
            u=me.uv_layers.new(name='Print')
            u.data.foreach_set('uv',[v for f,cs in zip(self.f,self.uvs) for p in (cs or [(0.,0.)]*len(f)) for v in p])
        # An empty cannot be converted in-place. Keep existing children in local space.
        old=self.obj
        ob=bpy.data.objects.new(self.name+'_mesh',me)
        collection(self.group).objects.link(ob)
        ob.parent=old.parent
        ob.matrix_basis=old.matrix_basis
        for k in old.keys():ob[k]=old[k]
        for child in list(old.children):child.parent=ob
        bpy.data.objects.remove(old,do_unlink=True)
        ob.name=self.name
        self.obj=ob
current=None
@contextmanager
def part(name,group=None,o=(0,0,0),yaw=0,sub=False):
    global current
    prior=current
    current=Part(name,group or prior.group,o,yaw,prior if sub else None)
    yield current.obj
    current.finish()
    current=prior
def child(name,o,yaw=0):return part(name,None,o,yaw,True)
def add(v,f,c,uvs=None):current.add(v,f,c,uvs)
def face(points,c,flip=False):
    order=list(range(len(points)))
    add(points,[order[::-1] if flip else order],c)
def loft(rows,c,caps=True,loop=False):
    n=len(rows[0])
    vs=[v for row in rows for v in row]
    fs=[]
    if caps:fs+=[list(reversed(range(n))),list(range(len(vs)-n,len(vs)))]
    for j in range(len(rows) if loop else len(rows)-1):
        u,t=j*n,((j+1)%len(rows))*n
        fs.extend((u+i,u+(i+1)%n,t+(i+1)%n,t+i) for i in range(n))
    add(vs,fs,c)
def ortho(v,axis):
    a,b,t=v
    if axis=='d':return (a,t,-b)
    if axis=='x':return (t,a,b)
    return v
def fixture(p,off,axis='h',tilt=0):
    x,d,h=p
    a,b,q=ortho(off,axis)
    if tilt:b,q=b*cos(tilt)-q*sin(tilt),q*cos(tilt)+b*sin(tilt)
    return x+a,d+b,h+q
def box(x,d,h,w,b,t,c,r=0,e=0,axis='h',tilt=0,n=4):
    """Rounded rectangle with a softer bevel at each cap, dims always in world order."""
    a,l,v={'h':(w,b,t),'x':(b,t,w),'d':(w,t,b)}[axis]
    e=min(e,min(w,b,t)*.47)
    if e:r=max(e+.0003,r)
    rings=[(-v/2,0),(v/2,0)] if not e else [(-v/2,e),(-v/2+e,0),(v/2-e,0),(v/2,e)]
    rows=[]
    for z,shr in rings:
        path=grid(a-2*shr,l-2*shr,max(r-shr,.00025) if e else r,n)
        rows.append([fixture((x,d,h),(i,j,z),axis,tilt) for i,j in path])
    loft(rows,c)
def plate(x,d,h,w,t,b,c,r=.03,e=.006,tilt=0,n=4):
    box(x,d,h,w,b,t,c,r,e,'d',tilt,n)
def lathe(p,profile,c,axis='h',n=24,tilt=0,caps=True,loop=False):
    pts=[(cos(a),sin(a)) for a in angles(n)]
    loft([[fixture(p,(r*x,r*y,z),axis,tilt) for x,y in pts] for r,z in profile],c,caps,loop)
def cyl(x,d,h,r,t,c,axis='h',n=20,e=0,tilt=0):
    v=t/2
    e=min(e,v*.88,r*.45)
    lathe((x,d,h),[(r-e,-v),(r,-v+e),(r,v-e),(r-e,v)] if e else [(r,-v),(r,v)],c,axis,n,tilt)
def disc(x,d,h,r,t,c,n=32,e=0,tilt=0):
    cyl(x,d,h,r,t,c,'d',n,e,tilt)
def torus(x,d,h,r,m,c,axis='d',n=36,bands=7,tilt=0):
    lathe((x,d,h),[(r+m*cos(a),m*sin(a)) for a in angles(bands)],c,axis,n,tilt,False,True)
def ball(x,d,h,r,c,n=14,bands=8,ratio=(1,1,1)):
    loft([[(x+r*ratio[0]*cos(a)*cos(b),d+r*ratio[1]*sin(a)*cos(b),h+r*ratio[2]*sin(b)) for a in angles(n)] for b in [(i/bands-.5)*3.13 for i in range(bands+1)]],c)
def pipe(points,r,c,n=8,loop=False):
    points=list(map(Vector,points))
    rows=[]
    vx=None
    for i,p in enumerate(points):
        tangent=(points[(i+1)%len(points)] if loop or i<len(points)-1 else p)-(points[i-1] if i or loop else p)
        normal=tangent.normalized()
        if not vx or abs(vx.dot(normal))>.96:vx=normal.orthogonal().normalized()
        vy=normal.cross(vx).normalized()
        vx=vy.cross(normal).normalized()
        rows.append([tuple(p+(vx*cos(a)+vy*sin(a))*r) for a in angles(n)])
    loft(rows,c,not loop,loop)
def rod(p,q,r,c,n=8):pipe([p,q],r,c,n)
def arch(x,d,h,r,a0,a1,th,c,n=28,axis='d'):
    pipe([fixture((x,d,h),(r*cos(a),-r*sin(a),0),axis) for a in [a0+(a1-a0)*i/n for i in range(n+1)]],th,c,8)
def strip(x,d,h,w,b,r,th,c,n=8):
    a=grid(w,b,r,n)
    z=grid(w-2*th,b-2*th,max(.0005,r-th),n)
    m=len(a)
    add([(x+i,d+j,h) for i,j in a+z],[(k,(k+1)%m,(k+1)%m+m,k+m) for k in range(m)],c)
def profile_x(x,d,h,w,points,c):
    # Extrusion through a d/h profile.
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))<0:points=points[::-1]
    loft([[(x+s*w/2,d+u,h+v) for u,v in points] for s in sides],c)
def decal(tag,x,d,h,w,t,tilt=0,lit=True,back=False):
    u,v,U,V=uv[tag]
    p=[(x+i*w/2,d-j*t/2*sin(tilt),h+j*t/2*cos(tilt)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    add(p,[(0,1,2,3) if back else (3,2,1,0)],'%ffffff' if lit else '#ffffff',[(u,v),(U,v),(U,V),(u,V)])
def star(x,d,h,r,c,ang=0,ratio=.54):
    pts=[(x,d,h)]
    for i in range(10):
        a=ang+i*pi/5
        k=r*(ratio if i%2 else 1)
        pts.append((x+sin(a)*k,d,h+cos(a)*k))
    add(pts,[(0,1+i,1+(i+1)%10) for i in range(10)],c)
def light(name,p,q,power,color,size,span=0):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.color=rgb(color)
    data.size=size
    if span:
        data.shape='RECTANGLE'
        data.size_y=span
    ob=bpy.data.objects.new(name,data)
    collection('90  |  柔光').objects.link(ob)
    ob.location=B(p)
    ob.rotation_euler=(Vector(B(q))-ob.location).to_track_quat('-Z','Y').to_euler()
    return ob
def cam(name,p,q,lens=21):
    data=bpy.data.cameras.new(name)
    data.lens=lens
    data.clip_start=.035
    c=bpy.data.objects.new(name,data)
    collection('99  |  玩家视角').objects.link(c)
    c.location=B(p)
    c.rotation_euler=(Vector(B(q))-c.location).to_track_quat('-Z','Y').to_euler()
    return c
def create_scene(title='Twenty two / house lights'):
    scene.world=bpy.data.worlds.new(title)
    scene.world.use_nodes=True
    bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.17,.23,.4,1)
    bg.inputs[1].default_value=.32
    try:scene.render.engine='CYCLES'
    except TypeError:pass
    scene.cycles.samples=32
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=5
    scene.cycles.sample_clamp_indirect=3.5
    scene.render.resolution_x=1600
    scene.render.resolution_y=900
    scene.render.resolution_percentage=100
    scene.view_settings.exposure=-.20
    try:scene.view_settings.look='AgX - Medium High Contrast'
    except (ValueError,TypeError):pass
