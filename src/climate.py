world=bpy.data.worlds.new('Salt air • 海湾夏日')
scene.world=world;world.use_nodes=True
t=world.node_tree;t.nodes.clear()
out=node(t,'ShaderNodeOutputWorld',1600,0)
bg=node(t,'ShaderNodeBackground',1370,0)
wire(t,bg.outputs[0],out.inputs[0])
coord=node(t,'ShaderNodeTexCoord',-1700,250).outputs['Generated']
sep=node(t,'ShaderNodeSeparateXYZ',-1450,470);wire(t,coord,sep.inputs[0]);z=sep.outputs[2]
ramp=node(t,'ShaderNodeValToRGB',-800,590)
wire(t,z,ramp.inputs[0])
cr=ramp.color_ramp;cr.interpolation='EASE'
cr.elements[0].color=(1.42,2.21,2.81,1)
cr.elements[1].color=(.043,.258,.68,1)
for k,col in [(0.12,(.42,1.29,2.27,1)),(.34,(.094,.698,1.72,1)),(.61,(.046,.44,1.16,1))]:
    e=cr.elements.new(k);e.color=col
flat=node(t,'ShaderNodeVectorMath',-1260,10,operation='SCALE')
wire(t,coord,flat.inputs[0]);wire(t,mnode(t,'DIVIDE',1,mnode(t,'MAXIMUM',z,.05,-1520,-40),-1460,-210),flat.inputs['Scale'])
cl=noise(t,flat.outputs[0],.61,6,.59,-1000,50)
cl2=noise(t,coord,7,6,.56,-1000,-400)
cf=mnode(t,'ADD',cl,mnode(t,'MULTIPLY',cl2,.49,-740,-355),-490,-140)
cf=mr(t,cf,.795,.9,0,1,-230,0)
cf=mnode(t,'MULTIPLY',cf,mr(t,z,.33,.1,0.05,.94,-220,-270),40,-130)
cf=mnode(t,'MULTIPLY',cf,mr(t,z,.015,.075,0.,1.,40,-340),275,-150)
sky=blend(t,ramp.outputs[0],(3.3,3.5,3.56,1),cf,550,330)
lp=node(t,'ShaderNodeLightPath',535,-215)
fac=mnode(t,'MAXIMUM',lp.outputs['Is Camera Ray'],lp.outputs['Is Glossy Ray'],774,-60)
wire(t,blend(t,(.724,.976,1.31,1),sky,fac,1110,0),bg.inputs[0])
sun=bpy.data.lights.new('Midday · 晴空','SUN')
sun.energy=5.75;sun.color=(1.,.889,.734);sun.angle=rad(2.2)
light=link(bpy.data.objects.new('Key  /  午后阳光',sun),camcol)
light.location=(24,-33,29.5)
light.rotation_euler=(-light.location).to_track_quat('-Z','Y').to_euler()
# Deep turquoise, near-surface ripples and directional wind chop.
ma=make('tide','037788',.157,.21,coat=.164)
t=ma.node_tree;p=getP(ma)
pos=node(t,'ShaderNodeNewGeometry',-1430,160).outputs['Position']
scale=vmult(t,pos,(.73,1.82,1),-1150,30)
d1=noise(t,scale,1.56,3,.52,-875,-90)
d2=noise(t,scale,12.,2,.53,-870,-460)
d3=noise(t,pos,.09,3,.58,-850,406)
m1=bump(t,None,d1,.035,.75,-500,-100)
bump(t,p,d2,.0054,.55,-140,-195,m1)
col=blend(t,rgb('004A63'),rgb('0BC3B1'),mr(t,d3,.16,.82,0,1,-590,395),-353,395)
cd=node(t,'ShaderNodeCameraData',-585,737)
col=blend(t,col,rgb('115178'),mr(t,cd.outputs['View Distance'],15,90,0,.91,-336,713),-104,466)
wire(t,col,p.inputs[0]);p.inputs['IOR'].default_value=1.336
out=next(a for a in t.nodes if a.type=='OUTPUT_MATERIAL')
atmos(t,p,out,.0013,(.36,.81,1.21,1),52)
# A directional wave spectrum over a smoothly varying grid spacing. No tiled normal maps.
def stretch_grid(radius,step,count):
    p=np.arange(count,dtype=np.float32)*step
    u=p/(step*count)
    return p+u**5*(min(radius*.14,140.))+u**17*(radius-min(radius*.14,140.)-step*count)
p=stretch_grid(1840.,.158,529)
xx=np.r_[-p[:0:-1],p];yy=-stretch_grid(1880.,.139,889)[::-1]-9.
nx=len(xx);ny=len(yy)
xp,yp=np.meshgrid(xx,yy)
randomsea=np.random.default_rng(3244)
height=np.full(xp.shape,sea,dtype=np.float32)
for j,amp in enumerate([.046,.038,.025,.017,.01,.007,.004]):
    for k in range(7):
        r=randomsea.uniform(.82,1.27)*17.52*(.637**j)
        th=randomsea.uniform(.03,2.94)
        off=randomsea.random()*tau;wc=randomsea.uniform(.31,1.16)*amp*.71
        height+=np.sin((xp*cos(th)+yp*sin(th))*(tau/r)+off)*wc
coords=np.stack((xp,yp,height),axis=-1).astype(np.float32).reshape(-1,3)
idx=np.arange(nx*ny,dtype=np.int32).reshape((ny,nx))[:-1,:-1].reshape(-1)
faces=np.column_stack([idx,idx+1,idx+nx+1,idx+nx]).astype(np.int32)
me=bpy.data.meshes.new('Coast · 多方向涌浪')
me.vertices.add(len(coords));me.vertices.foreach_set('co',coords.ravel())
me.loops.add(faces.size);me.loops.foreach_set('vertex_index',faces.ravel())
me.polygons.add(len(faces))
me.polygons.foreach_set('loop_start',np.arange(0,faces.size,4,dtype=np.int32))
me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=np.bool_))
me.materials.append(ma)
me.update(calc_edges=True)
o=link(bpy.data.objects.new('Ocean  /  近岸细浪',me),layer('01  ·  WATERLINE  /  水面与天空'))
del coords,faces,xp,yp,height,idx
