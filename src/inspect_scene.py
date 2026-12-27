"""Validate a freshly loaded .blend in the background without saving."""
import bpy,math,numpy as np,sys,collections
from mathutils import Vector as V
scene=bpy.context.scene
if not bpy.app.background:raise RuntimeError()
print('Scene',scene.name,'External references',bpy.utils.blend_paths(absolute=True,packed=False))
print('Meshes',len(bpy.data.meshes),'objects',len(scene.objects),'linked GN',len([o for o in bpy.data.objects if len(o.modifiers) and o.modifiers[0].type=='NODES']))
print('types',dict(collections.Counter(o.type for o in scene.objects)))
print('Cameras',[(m.frame,m.camera.name) for m in scene.timeline_markers])
for m in scene.timeline_markers:
    scene.frame_set(m.frame)
    assert m.camera==scene.camera,'timeline'
print('keyframes passed')
d=bpy.context.evaluated_depsgraph_get()
for sun in [(24,-33,29.5),(24,-33,26.5),(19,-36,27),(28,-35,27),(14,-36,31.)]:
    for xyz in [(13.25,3.55,.64),(12.89,3.53,1.179),(12.85,3.57,1.891),(12.63,3.45,.72),(13.58,3.69,.68)]:
        b,p,n,i,ob,M=scene.ray_cast(d,V(xyz),V(sun).normalized(),distance=44)
        print(sun,xyz,ob.name if b else 'SUN', [(round(k,2)) for k in p])
if 'full' in sys.argv:
    bad=[];tiny=[]
    for m in bpy.data.meshes:
        v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v)
        if not np.isfinite(v).all():bad.append(m.name)
        if m.validate(verbose=False,clean_customdata=False):bad.append(m.name)
        sizes=np.empty(len(m.polygons),dtype=np.float32);m.polygons.foreach_get('area',sizes)
        if np.any(sizes<1e-11):tiny.append((m.name,int(np.sum(sizes<1e-11))))
    print('invalid',bad,'zero areas',tiny[:24],len(tiny))
    assert len(bpy.utils.blend_paths(absolute=True,packed=False))==0
    assert not bad

