X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
def vec(v): return v if isinstance(v,V) else V(v)
def ortho(v):
    z=V(v).normalized()
    x=X if abs(z.x)<.9 else Y
    x=(x-z*x.dot(z)).normalized()
    return x,z.cross(x),z
def RZ(a):return Mat.Rotation(a,3,'Z')
def RX(a):return Mat.Rotation(a,3,'X')
def RY(a):return Mat.Rotation(a,3,'Y')
def rot(r):
    if r is None:return None
    if isinstance(r,Mat):return r
    if isinstance(r,Q):return r.to_matrix()
    if isinstance(r,(int,float)):return RZ(r)
    return Euler(r).to_matrix()
def basis(x,y,z):return Mat((x,y,z)).transposed()
def polar(a,r=1):return V((r*cos(a),r*sin(a),0))
def mix(a,b,t):return a+(b-a)*t
def sat(a):return min(1,max(0,a))
def arc(cx,cy,r,a0,a1,n):return [(cx+r*cos(mix(a0,a1,i/n)),cy+r*sin(mix(a0,a1,i/n))) for i in range(n+1)]
def orderXY(points):
    p=list(points)
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))<0:p.reverse()
    return p
def rr(w,h,r,n=5):
    pts=[]
    for i,(px,py) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        pts+=arc((w*.5-r)*px,(h*.5-r)*py,r,i*pi/2,(i+1)*pi/2,n)
    return pts
def bz(a,b,c,d,n=12):
    a,b,c,d=map(V,(a,b,c,d))
    return [a*((1-i/n)**3)+b*(3*(1-i/n)**2*(i/n))+c*(3*(1-i/n)*(i/n)**2)+d*((i/n)**3) for i in range(n+1)]
def spline(p,n=8):
    v=list(map(V,p))
    a=[v[0]]+v+[v[-1]]
    return sum([bz(a[i+1],a[i+1]+(a[i+2]-a[i])/6,a[i+2]-(a[i+3]-a[i+1])/6,a[i+2],n)[:-1] for i in range(len(v)-1)],[])+[v[-1]]
def collection(name,parent=None):
    c=bpy.data.collections.get(name)
    if c is None:
        c=bpy.data.collections.new(name)
        (parent or scene.collection).children.link(c)
    return c
def layer(name,parent=None):
    global C
    C=collection(name,parent)
    return C
camcol=layer('00  ·  VIEWS  /  取景与日光')
mats={}
def rgb(c):
    if type(c)!=str:return tuple(c[:3])+(1,)
    c=c.replace('#','')
    def cv(v):return ((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
    return tuple(cv(int(c[i:i+2],16)/255.) for i in (0,2,4))+(1.,)
def node(t,kind,x=0,y=0,**kw):
    a=t.nodes.new(kind);a.location=(x,y)
    for k,v in kw.items():setattr(a,k,v)
    return a
def wire(t,out,inp):
    if isinstance(out,bpy.types.NodeSocket):t.links.new(out,inp)
    else:inp.default_value=out
def mnode(t,op,a,b,x=0,y=0):
    f=node(t,'ShaderNodeMath',x,y,operation=op)
    wire(t,a,f.inputs[0]);wire(t,b,f.inputs[1]);return f.outputs[0]
def vmult(t,a,b,x=0,y=0):
    f=node(t,'ShaderNodeVectorMath',x,y,operation='MULTIPLY')
    wire(t,a,f.inputs[0]);wire(t,b,f.inputs[1]);return f.outputs[0]
def blend(t,a,b,v,x=0,y=0,mode='MIX'):
    f=node(t,'ShaderNodeMixRGB',x,y,blend_type=mode)
    wire(t,v,f.inputs[0]);wire(t,a,f.inputs[1]);wire(t,b,f.inputs[2])
    return f.outputs[0]
def mr(t,f,lo,hi,a,b,x=0,y=0):
    n=node(t,'ShaderNodeMapRange',x,y);wire(t,f,n.inputs[0])
    for i,e in enumerate((lo,hi,a,b),1):n.inputs[i].default_value=e
    return n.outputs[0]
def noise(t,inp,scale,d=3,r=.58,x=0,y=0):
    n=node(t,'ShaderNodeTexNoise',x,y)
    wire(t,inp,n.inputs['Vector'])
    n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=r
    return n.outputs['Fac']
def bump(t,bsdf,fac,distance,strength,x=0,y=0,other=None):
    bn=node(t,'ShaderNodeBump',x,y)
    wire(t,fac,bn.inputs['Height'])
    wire(t,distance,bn.inputs['Distance']);wire(t,strength,bn.inputs['Strength'])
    if other:wire(t,other,bn.inputs['Normal'])
    if bsdf:wire(t,bn.outputs['Normal'],bsdf.inputs['Normal'])
    return bn.outputs['Normal']
def getP(m):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def atmos(t,p,out,den=.003,col=(.71,1.17,1.75,1),init=22):
    view=node(t,'ShaderNodeCameraData',110,610)
    f=mr(t,view.outputs['View Distance'],init,init+4/den,0.,-4.,310,610)
    trans=mnode(t,'EXPONENT',f,0,520,610)
    e=node(t,'ShaderNodeEmission',490,250);wire(t,col,e.inputs[0])
    q=node(t,'ShaderNodeMixShader',770,155)
    wire(t,trans,q.inputs[0]);wire(t,e.outputs[0],q.inputs[1]);wire(t,p.outputs[0],q.inputs[2])
    wire(t,q.outputs[0],out.inputs[0]);out.location=(1010,110)
def make(key,col,rough=.5,metal=0,grain=0,b=0,stretch=(1,1,1),wash=0,emit=0,coat=0,fog=0,glaze=0):
    ma=bpy.data.materials.new(key);ma.use_nodes=True
    mats[key]=ma
    t=ma.node_tree;p=getP(ma);p.location=(150,100)
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');out.location=(520,100)
    a=rgb(col);ma.diffuse_color=a;ma.roughness=rough;ma.metallic=metal
    for k,v in [('Base Color',a),('Roughness',rough),('Metallic',metal),('Coat Weight',coat),('Coat Roughness',.17),('Transmission Weight',glaze),('Emission Color',a),('Emission Strength',emit)]:p.inputs[k].default_value=v
    if wash or grain:
        geo=node(t,'ShaderNodeNewGeometry',-1310,100).outputs['Position']
        pos=vmult(t,geo,stretch,-1100,110) if stretch!=(1,1,1) else geo
        color=a
        if wash:
            nf=noise(t,pos,1.45,4,.65,-920,480)
            nf=mr(t,nf,.2,.76,0.,1.,-640,480)
            color=blend(t,tuple([k*(1-wash) for k in a[:3]]+[1]),tuple([k*(1+wash*.38) for k in a[:3]]+[1]),nf,-385,410)
        if grain:
            n=noise(t,pos,grain,3.6,.68,-925,-70)
            color=blend(t,color,n,min(.38,.09+wash),-140,350,'MULTIPLY')
            if b:bump(t,p,n,b,.53,-365,-135)
            wire(t,mr(t,n,.2,.8,max(rough-.11,.05),min(rough+.12,1),-375,110),p.inputs['Roughness'])
        wire(t,color,p.inputs[0])
    if fog:atmos(t,p,out,fog)
    return ma
def material(a):return mats[a] if isinstance(a,str) else a
def link(obj,c=None):
    (c or C).objects.link(obj)
    return obj
def bevel(o,r,n=2):
    if r>0:
        m=o.modifiers.new('Edge rolls','BEVEL')
        m.width=r;m.segments=n;m.limit_method='ANGLE';m.angle_limit=.52;m.harden_normals=True
        wn=o.modifiers.new('Face weighting','WEIGHTED_NORMAL');wn.keep_sharp=True
    return o
def meshob(name,vs,fs,matlist,idxs=None,sm=False,r=0,loc=(0,0,0),c=None):
    me=bpy.data.meshes.new(name)
    me.from_pydata(vs,[],fs)
    for m in matlist:me.materials.append(material(m))
    if idxs is not None and len(matlist)>1:me.polygons.foreach_set('material_index',np.asarray(idxs,dtype=np.int32))
    if isinstance(sm,list):me.polygons.foreach_set('use_smooth',np.array(sm,dtype=np.bool_))
    elif sm:me.polygons.foreach_set('use_smooth',np.ones(len(fs),dtype=np.bool_))
    me.update()
    o=link(bpy.data.objects.new(name,me),c);o.location=loc
    return bevel(o,r)
def copyat(obj,pt,r=None,sc=1,name=None,col=None):
    n=link(bpy.data.objects.new(name or obj.name,obj.data),col)
    n.location=pt
    if r is not None:n.rotation_euler=rot(r).to_euler()
    if sc!=1:n.scale=(sc,)*3 if isinstance(sc,(int,float)) else sc
    return n
class Geo:
    """Batch parts by assembly, retain a mesh per editable component."""
    def __init__(self):
        self.v=[];self.f=[];self.m=[];self.idx=[];self.sm=[]
    def slot(self,m):
        if m not in self.m:self.m.append(m)
        return self.m.index(m)
    def add(self,v,f,m,sm=False):
        base=len(self.v);self.v.extend(v)
        self.f.extend([tuple(base+i for i in face) for face in f])
        self.idx.extend([self.slot(m)]*len(f))
        if type(sm)==list:self.sm.extend(sm)
        else:self.sm.extend([sm]*len(f))
    def face(self,v,m,sm=False):self.add(v,[tuple(range(len(v)))],m,sm)
    def box(self,p,sz,m,r=None):
        a,b,c=[i/2 for i in sz];p=V(p)
        vs=[V((x,y,z)) for z in (-c,c) for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]]
        if r is None:vs=[p+v for v in vs]
        else:
            M=rot(r);vs=[p+M@v for v in vs]
        self.add(vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def extr(self,poly,h,m,p=O,r=None,sm=False):
        poly=orderXY(poly);n=len(poly);M=rot(r) if r is not None else Mat.Identity(3)
        vs=[V(p)+M@V((x,y,z)) for z in (-h/2,h/2) for x,y in poly]
        fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        fs.extend([(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
        self.add(vs,fs,m,[False,False]+[sm]*n)
    def cyl(self,a,b,ra,m,n=24,rb=None,sm=True,offset=0,cap=True):
        a=V(a);b=V(b);rb=ra if rb is None else rb
        x,y,z=ortho(b-a)
        ring=[x*cos(tau*i/n+offset)+y*sin(tau*i/n+offset) for i in range(n)]
        vs=[p+r*d for p,r in ((a,ra),(b,rb)) for d in ring]
        fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        if cap:fs+=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        self.add(vs,fs,m,[sm]*n+([False]*2 if cap else []))
    def disk(self,p,r,h,m,n=32,d=Z):
        q=V(d).normalized()*(h*.5)
        self.cyl(V(p)-q,V(p)+q,r,m,n)
    def path(self,points,r,m,n=10,loop=False,sm=True,cap=True):
        ps=list(map(V,points));s=len(ps)
        if s<2:return
        vs=[];fs=[]
        if isinstance(r,(float,int)):r=[r]*s
        for j,p in enumerate(ps):
            d=(ps[(j+1)%s] if (j<s-1 or loop) else p)-(ps[j-1] if j!=0 or loop else p)
            z=d.normalized()
            if j==0 or abs(x.dot(z))>.998:x,y,z=ortho(z)
            else:
                x=(x-x.dot(z)*z).normalized();y=z.cross(x)
            for i in range(n):vs.append(p+r[j]*(x*cos(tau*i/n)+y*sin(tau*i/n)))
        for j in range(s if loop else s-1):
            b=n*j;e=n*((j+1)%s)
            fs.extend([(b+i,b+(i+1)%n,e+(i+1)%n,e+i) for i in range(n)])
        smooth=[sm]*len(fs)
        if cap and not loop:
            fs.extend([tuple(range(n-1,-1,-1)),tuple(range(n*(s-1),n*s))])
            smooth.extend([False,False])
        self.add(vs,fs,m,smooth)
    def hoop(self,p,r,wire,m,d=Z,n=36,k=8):
        x,y,z=ortho(d);p=V(p)
        vs=[p+(x*cos(tau*i/n)+y*sin(tau*i/n))*(r+wire*cos(tau*j/k))+z*(wire*sin(tau*j/k)) for i in range(n) for j in range(k)]
        fs=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)]
        self.add(vs,fs,m,True)
    def ball(self,p,r,m,n=16,h=9,q=None,sm=True):
        if isinstance(r,(int,float)):r=(r,r,r)
        a,b,c=r;vs=[V((0,0,-c))]
        for j in range(1,h):
            ph=pi*(j/h-.5)
            vs.extend([V((a*cos(ph)*cos(tau*i/n),b*cos(ph)*sin(tau*i/n),c*sin(ph))) for i in range(n)])
        vs.append(V((0,0,c)))
        fs=[(0,(i+1)%n+1,i+1) for i in range(n)]
        for k in range(h-2):
            t=k*n+1;fs+=[(t+i,t+(i+1)%n,t+(i+1)%n+n,t+i+n) for i in range(n)]
        base=1+(h-2)*n;fs+=[(base+i,base+(i+1)%n,len(vs)-1) for i in range(n)]
        p=V(p)
        if q is not None:
            M=rot(q);vs=[p+M@v for v in vs]
        else:vs=[p+v for v in vs]
        self.add(vs,fs,m,sm)
    def obj(self,name,be=0,loc=O,r=None,pivot=None,col=None):
        if not self.v:return
        if pivot is not None:
            p=V(pivot);self.v=[V(v)-p for v in self.v];loc=V(loc)+p
        o=meshob(name,self.v,self.f,self.m,self.idx,self.sm,be,loc,col)
        if r is not None:o.rotation_euler=rot(r).to_euler()
        return o
def box(name,p,s,m,be=0,r=None):
    g=Geo();g.box(O,s,m);return g.obj(name,be,p,r)
def cyl(name,a,b,r,m,n=32,be=0,rb=None):
    g=Geo();g.cyl(a,b,r,m,n,rb)
    return g.obj(name,be,pivot=(V(a)+V(b))*.5)
def facebox(name,p,sz,dist,m,be=0,r=None):
    w,h,t=sz;g=Geo();g.extr(rr(w,h,dist),t,m)
    return g.obj(name,be,p,(rot(r) if r is not None else Mat.Identity(3))@RX(pi/2))
def tube(name,ps,r,m,n=12,loop=False):
    g=Geo();g.path(ps,r,m,n,loop);return g.obj(name,pivot=ps[0])
fonts={}
def label(name,string,pos,h,m,font='arialbd',width=None,depth=.006,edge=.001,yaw=0,spacing=1.06,plane=None):
    d=bpy.data.curves.new(name,'FONT')
    d.body=string;d.align_x='CENTER';d.align_y='CENTER';d.space_character=spacing
    if font:
        if font not in fonts:
            fp=Path('C:/Windows/Fonts')/(font+'.ttf')
            if fp.exists():fonts[font]=bpy.data.fonts.load(str(fp))
        if font in fonts:d.font=fonts[font]
    d.size=1.;d.resolution_u=8;d.fill_mode='BOTH';d.extrude=.5*depth/max(.005,h)*.7
    d.bevel_depth=edge/max(.005,h)*.7;d.bevel_resolution=2
    o=link(bpy.data.objects.new(name,d))
    me=bpy.data.meshes.new_from_object(o)
    bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(d)
    v=np.empty(len(me.vertices)*3,dtype=np.float32);me.vertices.foreach_get("co",v)
    v=v.reshape(-1,3);lo=v.min(axis=0);hi=v.max(axis=0);dims=np.maximum(hi-lo,1e-6)
    sy=h/dims[1];sx=sy if width==None else width/dims[0]
    v-=(lo+hi)/2;v*=np.array([sx,sy,(depth+edge*2)/dims[2]])
    me.vertices.foreach_set('co',v.ravel());me.update()
    ob=link(bpy.data.objects.new(name,me));ob.location=pos
    me.materials.append(material(m));ob.rotation_euler=(RZ(yaw)@RX(pi/2) if plane is None else plane).to_euler()
    return ob
def orient(o,point,angle):
    o.location=V(point)+RZ(angle)@o.location
    o.rotation_euler=(RZ(angle)@o.rotation_euler.to_matrix()).to_euler()
    return o

