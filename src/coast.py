bay=layer('03  ·  PROMONTORY  /  三面山林')
R.seed(509)
for i,col in enumerate(['335633','557330','53752B','345F3A','346A46','6A8131','496F38','698B3A','829B40','5F712B']):
    make('grove%d'%i,col,.84,grain=.89,b=.20,wash=.58,fog=.0027)
make('foothill','55652C',.83,grain=.84,b=.25,wash=.59,fog=.0027)
make('uplift','887258',.89,grain=2,b=.06,wash=.69,stretch=(.7,.7,2.6),fog=.0028)
make('far','314D4C',.92,grain=.29,b=.48,wash=.62,fog=.0041)
def little_noise(x,y):
    return sin(x*.7+sin(y*.47))*sin(y*.47)+.54*cos(y*.82+x*.59)+.44*sin(x*1.83+y*.88)
def tanlimit(k):return math.tanh(k)
def hills(x,y):
    # three flanks; road set on low, level narrow shelf
    east=x>0
    away=abs(x)+y*.062
    side=100+23*sin(y*.023)+19*sin(y*.011)+7*cos(y*.077)
    q=y-20.-5.3*sin(.084*x)-3.47*cos(x*.152)
    sideq=(away-side)*1.21
    q=max(q,sideq)
    if y<-8: q=min(q,sideq)
    if q<0:return -6.+.11*sin(x)
    h1=(.146+.036*cos(.022*x-1.31)+.031*cos(.033*x+1.47+sin(.026*y))+.019*sin(y*.032+.028*x))
    if y<-8:h1*=.43
    f=1.
    if y<-60:f=1.-sat((-y-(178 if east else 242))/72.)
    hh=max(.16,q*h1)
    hh+=min(q*.039,2.8)*(sin(.071*y-.096*x)*.97+.56*sin(.129*x+.108*y)+.28*sin(.24*y+.38*x))
    hh+=min(1,q*.049)*little_noise(x,y)
    if y<-12:hh+=sin(x*.16+y*.13)*2
    return 95*tanlimit(hh/95)*f-1.1
# Mesh seed layers carry scale and rotation into GN instances.
def inst_points(name,proto_list,pts,coll=None,tag='林木'):
    if not pts:return
    ob=meshob(name,[p[0] for p in pts],[],[],c=coll or C)
    me=ob.data
    for k,idx,kind in [('size_m',1,'FLOAT_VECTOR'),('heading',2,'FLOAT_VECTOR'),('variant',3,'INT')]:
        at=me.attributes.new(k,kind,'POINT')
        if kind=='INT':at.data.foreach_set('value',np.array([p[idx] for p in pts],dtype=np.int32))
        else:at.data.foreach_set('vector',np.asarray([p[idx] for p in pts],dtype=np.float32).reshape(-1))
    ng=bpy.data.node_groups.new(name+' · '+tag,'GeometryNodeTree')
    ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    for n1,mn,mx,dd in [('Size',.05,3,1.)]:
        d=ng.interface.new_socket(name=n1,in_out='INPUT',socket_type='NodeSocketFloat');d.default_value=dd;d.min_value=mn;d.max_value=mx
    gi=node(ng,'NodeGroupInput',-775,505);go=node(ng,'NodeGroupOutput',320,300)
    ins=node(ng,'GeometryNodeInstanceOnPoints',20,290)
    wire(ng,gi.outputs['Geometry'],ins.inputs['Points'])
    wire(ng,ins.outputs[0],go.inputs[0]);ins.inputs['Pick Instance'].default_value=True
    ca=bpy.data.collections.new('Library · '+name)
    for ob0 in proto_list:
        for source in list(ob0.users_collection):source.objects.unlink(ob0)
        ca.objects.link(ob0)
    ci=node(ng,'GeometryNodeCollectionInfo',-475,330)
    ci.inputs['Collection'].default_value=ca
    ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True
    wire(ng,ci.outputs['Instances'],ins.inputs['Instance'])
    for i,(prop,k,fmt) in enumerate([('variant','Instance Index','INT'),('heading','Rotation','FLOAT_VECTOR'),('size_m','Scale','FLOAT_VECTOR')]):
        a=node(ng,'GeometryNodeInputNamedAttribute',-705 if i<2 else -493,-16-175*i,data_type=fmt)
        a.inputs[0].default_value=prop
        if i<2:wire(ng,a.outputs[0],ins.inputs[k])
        else:
            s=node(ng,'ShaderNodeVectorMath',-243,-135,operation='SCALE')
            wire(ng,a.outputs[0],s.inputs[0]);wire(ng,gi.outputs['Size'],s.inputs['Scale']);wire(ng,s.outputs[0],ins.inputs[k])
    mod=ob.modifiers.new('Forest density · 尺寸与轮廓','NODES')
    mod.node_group=ng
    return ob
def terrain(px,py,name,surface,mats):
    nx=len(px);ny=len(py)
    vv=[];ff=[];mm=[]
    for j,y in enumerate(py):
        for i,x in enumerate(px):
            h=surface(x,y)
            vv.append((x,y,h))
            if i and j:
                a=j*nx+i-nx-1
                f=(a,a+1,a+nx+1,a+nx);ff.append(f)
                slope=max(vv[q][2] for q in f)-min(vv[q][2] for q in f)
                mm.append(1 if len(mats)>1 and (slope>2.92 or h<.75) else 0)
    meshob(name,vv,ff,mats,mm,True)
axis=np.arange(-415.,417.,2.36)
terrain(axis,np.arange(-309.,393.,2.36),'山体 · 海岬与山脊',hills,['foothill','uplift'])
def tuft(g,p,rx,ry,rz,c,n=8,seg=5,ruff=.18):
    vs=[]
    for j in range(seg):
        h=-pi*.42+j*(pi*.84/(seg-1))
        for i in range(n):
            a=tau*(i+(j%2)*.45)/n
            v=V((rx*cos(a)*cos(h),ry*sin(a)*cos(h),rz*sin(h)))*R.uniform(1-ruff,1+ruff)
            vs.append(V(p)+v)
    fs=[tuple(range(n-1,-1,-1)),tuple(range(n*(seg-1),n*seg))]
    for j in range(1,seg):
        for i in range(n):
            a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
            fs += [(a,b,b+n),(a,b+n,a+n)]
    g.add(vs,fs,c,True)
# varying heights give distinct crowns in silhouette and an irregular shadow line
def bushmass(i,detail):
    g=Geo();h=R.uniform(.89,1.38)
    c=R.choice([0,1,2,3,4,6,7,9]);pal=R.choice(([1,5,2,9],[0,4,3,6],[5,6,7,8]))
    g.cyl((0,0,-.82),(.015,0,h*.81),.101,'grove0',6,.054)
    tuft(g,(0,0,h*.79),.79,.8,h*.73,'grove%d'%c,10,7,.116)
    for m in range(23 if detail else 14):
        offset=tau*m*.618
        ph=R.uniform(-.62,1.514)
        pt=polar(offset,cos(ph)*.733)+Z*h*(.87+sin(ph)*.71)
        a=R.uniform(.365,.631)
        tuft(g,pt,a*.89,a,a*1.12,'grove%d'%R.choice(pal),7 if detail else 6,5 if detail else 4,.155)
        for j in range(19 if detail else 10):
            au=R.random()*tau
            op=pt+polar(au,a*R.uniform(.71,1.14))+Z*(a*R.uniform(-.5,.93))
            k=(op-pt).normalized();s=polar(au+pi/2,.146)
            g.add([op-s,op+Z*.141,op+s,op+k*.168,op-Z*.111],[(0,1,3),(1,2,3),(2,4,3),(4,0,3)],'grove%d'%R.choice(pal),True)
    return g.obj('Crown '+str(i))
pts=[[],[]]
for x in np.arange(-315,315,4.78):
    for y in np.arange(-284,340,4.78):
        xx=x+R.uniform(-1.88,1.88);yy=y+R.uniform(-1.94,1.94)
        if yy<21 and abs(xx)<89:continue
        h=hills(xx,yy);dist=sqrt(xx**2+yy**2)
        if h<-.11 or dist>325 or (dist>152 and R.random()<.33):continue
        sz=R.uniform(1.85,3.32)*(1.12 if dist>150 else 1)
        typ=int(dist<100)
        pts[typ].append(((xx,yy,h),(sz,sz,sz*R.uniform(.75,1.18)),(0,0,R.random()*tau),R.randrange(12)))
for k in (0,1):
    trees=[bushmass(i,k) for i in range(12)]
    inst_points(('海岬林冠 · Far hills','山脚树丛 · Near ridge')[k],trees,pts[k])
# lower slope, seams hidden by beach granite
g=Geo()
for i in range(350):
    x=R.choice((-1,1))*R.uniform(79,162)
    y=R.uniform(-150,42)
    if hills(x,y)>.25:continue
    a=R.uniform(1.5,6.5)
    tuft(g,(x,y,-1.93),a*.73,a,a*.49,'uplift',8,5)
g.obj('Reef · 岸礁')
