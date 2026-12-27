"""Save a non-destructive viewport proxy edition. Every added modifier is disabled for F12."""
from pathlib import Path
import bpy, numpy as np
if not bpy.app.background or not bpy.data.filepath:raise RuntimeError('Use a background process with a saved copy.')
orig=Path(bpy.data.filepath).resolve()
root=Path(__file__).resolve().parents[1]
target=root/'Sundaze-Edit.blend'
assert orig!=target
def report():
    scene=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    count={};tot=0
    for it in dg.object_instances:
        o=it.object
        if o.type!='MESH':continue
        k=it.parent.name if it.parent else 'scene'
        count[k]=count.get(k,0)+len(o.data.loop_triangles)
        tot+=len(o.data.loop_triangles)
    print('CENSUS',tot,count,flush=True)
report()
def link(t,out,inp):
    t.links.new(out,inp)
def use_mesh(g,geo,label):
    m=g.modifiers.new('仅视窗 · '+label,'NODES')
    m.show_render=False
    t=bpy.data.node_groups.new('Edit · '+label,'GeometryNodeTree')
    t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    go=t.nodes.new('NodeGroupOutput');go.location=(275,0)
    info=t.nodes.new('GeometryNodeObjectInfo');info.location=(-144,0)
    info.inputs['Object'].default_value=geo;info.inputs['As Instance'].default_value=False
    link(t,info.outputs['Geometry'],go.inputs[0]);m.node_group=t
def old_name(o):return o.name.split(' · ')[0]
# Preserve the original point cloud positions, material assignments and RNG.
# Substitute only lightweight instances on the viewport branch of the graph.
def create_lod(o,factor):
    temp=bpy.data.objects.new('reduce '+o.name,o.data)
    bpy.context.scene.collection.objects.link(temp)
    m=temp.modifiers.new('Surface','DECIMATE')
    m.ratio=factor;m.use_collapse_triangulate=True
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    reduced=bpy.data.meshes.new_from_object(temp.evaluated_get(dg))
    reduced.name='Preview · '+o.name
    result=bpy.data.objects.new('L · '+o.name,reduced)
    bpy.data.objects.remove(temp,do_unlink=True)
    return result
def override(ob,source,amount):
    ref=source.node_group
    ci=next(n for n in ref.nodes if n.type=='COLLECTION_INFO')
    full=ci.inputs['Collection'].default_value
    # Retain the full library in the original modifier. Only the preview branch changes.
    light=bpy.data.collections.new('Lite · '+ob.name)
    for o in full.objects:light.objects.link(create_lod(o,amount))
    co=ref.nodes.new('GeometryNodeCollectionInfo');co.location=(-485,1010)
    co.inputs['Collection'].default_value=light
    co.inputs['Separate Children'].default_value=True;co.inputs['Reset Children'].default_value=True
    cond=ref.nodes.new('GeometryNodeIsViewport');cond.location=(-732,1325)
    use=ref.interface.new_socket(name='Full detail',in_out='INPUT',socket_type='NodeSocketBool')
    use.default_value=False
    gi=next(n for n in ref.nodes if n.type=='GROUP_INPUT')
    gate=ref.nodes.new('FunctionNodeBooleanMath');gate.operation='AND';gate.location=(-489,1297)
    neg=ref.nodes.new('FunctionNodeBooleanMath');neg.operation='NOT';neg.location=(-735,1148)
    link(ref,gi.outputs['Full detail'],neg.inputs[0]);link(ref,cond.outputs[0],gate.inputs[0]);link(ref,neg.outputs[0],gate.inputs[1])
    switch=ref.nodes.new('GeometryNodeSwitch');switch.input_type='GEOMETRY';switch.location=(-224,761)
    link(ref,gate.outputs[0],switch.inputs['Switch'])
    link(ref,ci.outputs['Instances'],switch.inputs['False'])
    link(ref,co.outputs['Instances'],switch.inputs['True'])
    pts=next(n for n in ref.nodes if n.type=='INSTANCE_ON_POINTS')
    link(ref,switch.outputs[0],pts.inputs['Instance'])
mods=[(o,m) for o in bpy.context.scene.objects for m in o.modifiers if m.type=='NODES']
for o,m in mods:
    amount=.16
    for k,f in [('Far hills',.063),('Near ridge',.122),('Broadleaf',.189),('Palm fans',.28),('Sea ginger',.24),('Wild grass',.23)]:
        if k in o.name:amount=f
    print('LOD',o.name,amount,flush=True);override(o,m,amount)
sea=next(o for o in bpy.context.scene.objects if o.name.startswith('Ocean  /'))
vs=np.empty(len(sea.data.vertices)*3,dtype=np.float32)
sea.data.vertices.foreach_get('co',vs)
vs=vs.reshape(-1,3);nx=int(np.sum(vs[:,1]==vs[0,1]));ny=len(vs)//nx
mask=vs.reshape(ny,nx,3)[::4,::4,:];ny,nx=mask.shape[:2]
verts=mask.reshape(-1,3)
idx=np.arange(nx*ny,dtype=np.int32).reshape(ny,nx)[:-1,:-1].reshape(-1)
face=np.column_stack([idx,idx+1,idx+nx+1,idx+nx]).astype(np.int32)
me=bpy.data.meshes.new('Low tide')
me.from_pydata(verts.tolist(),[],face.tolist());me.materials.append(sea.data.materials[0])
me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=np.bool_))
me.update(calc_edges=True)
use_mesh(sea,bpy.data.objects.new('L · 近海网格',me),'水面')
# Cavity shading can be costly in an interactive viewport.
for w in bpy.data.screens:
    for a in w.areas:
        if a.type=='VIEW_3D':a.spaces.active.shading.show_cavity=False
bpy.context.view_layer.update()
report()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
