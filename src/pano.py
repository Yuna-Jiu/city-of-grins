"""Render level equirectangular views of the supplied still-camera stations in a fresh background process."""
import math,bpy,sys,json,os
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
width=int(args[0]); samples=int(args[1]);frames=[int(k) for k in args[2].split(',')]
scene=bpy.context.scene
if not bpy.app.background or not bpy.data.filepath:raise RuntimeError('Launch only in a background process with Sundaze.blend.')
p=bpy.context.preferences.addons['cycles'].preferences
if any(d.type=='OPTIX' for d in p.get_devices_for_type('OPTIX')):
    p.compute_device_type='OPTIX'
    for dev in p.devices:dev.use=dev.type=='OPTIX'
    scene.cycles.device='GPU'
scene.render.use_persistent_data=True
scene.render.resolution_x=width;scene.render.resolution_y=width//2
scene.render.resolution_percentage=100;scene.cycles.samples=samples
scene.cycles.adaptive_threshold=.023 if width>=4000 else .066
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.quality=94 if width>2400 else 80
views=ROOT/'work'/('panos' if width>2400 else 'pano-drafts')
views.mkdir(exist_ok=True,parents=True)
for number in frames:
    scene.frame_set(number)
    ob=next(m.camera for m in scene.timeline_markers if m.frame==number)
    scene.camera=ob;a=ob.data
    print('PANO',number,ob.name,ob.location,ob.rotation_euler,flush=True)
    ob.rotation_euler.x=math.pi*.5
    a.shift_x=0;a.shift_y=0;a.dof.use_dof=False
    a.type='PANO';a.panorama_type='EQUIRECTANGULAR'
    scene.render.filepath=str(views/('pano-%02d.jpg'%number))
    bpy.ops.render.render(write_still=True)

