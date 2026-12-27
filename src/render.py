"""Render any saved camera bookmark, without changing the .blend on disk."""
import bpy,sys,time
from pathlib import Path
if not bpy.app.background or not bpy.data.filepath:raise RuntimeError('Use --background with the saved scene.')
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
width,samples,frames,tag=int(args[0]),int(args[1]),args[2].split(','),args[3]
dest=root/('views' if width>=2560 else 'work')
dest.mkdir(exist_ok=True)
scene=bpy.context.scene
scene.render.resolution_x=width;scene.render.resolution_y=round(width*9/16)
scene.render.resolution_percentage=100
p=bpy.context.preferences.addons['cycles'].preferences
if any(d.type=='OPTIX' for d in p.get_devices_for_type('OPTIX')):
    p.compute_device_type='OPTIX'
    for dev in p.devices:dev.use=dev.type=='OPTIX'
    scene.cycles.device='GPU'
else:scene.cycles.device='CPU'
scene.render.use_persistent_data=True;scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_depth='16' if width>=2560 else '8'
scene.render.image_settings.compression=18
scene.cycles.samples=samples
scene.cycles.adaptive_min_samples=min(8,samples)
scene.cycles.adaptive_threshold=.016 if width>=2560 else .044
scene.cycles.use_denoising=True
clay=bpy.data.materials.new('Plaster · 形体验证')
clay.use_nodes=True
p=next(n for n in clay.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
p.inputs[0].default_value=(.465,.432,.385,1)
p.inputs['Roughness'].default_value=.706
for item in frames:
    white=item.endswith('C')
    i=int(item.rstrip('C'))
    scene.frame_set(i)
    scene.camera=next(s.camera for s in scene.timeline_markers if s.frame==i)
    bpy.context.view_layer.material_override=clay if white else None
    scene.render.filepath=str(dest/(tag+('%02d'%i)+('C' if white else '')+'.png'))
    print('START',time.strftime('%H:%M:%S'),width,samples,item,scene.camera.name,flush=True)
    bpy.ops.render.render(write_still=True)
    print('DONE',time.strftime('%H:%M:%S'),scene.render.filepath,flush=True)
