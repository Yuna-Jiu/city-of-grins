"""Build the collection master and its Godot insert. Run print_shop.py first.
blender -b --factory-startup --python-exit-code 1 -P tools/central/build.py -- bake
"""
import sys, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from fittings import *
import west,books,museum

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='两岸 / 四馆内装'
art=bpy.data.images.load(str(OUT/'Print.png'))
art.pack()
bp.prepare('CB',art,json.loads((OUT/'print.json').read_text('utf-8')))
bp.create_scene('Summer / interior fill')
scene.world.color=(.5,.64,.7)
bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value=(.62,.84,1,1)
bg.inputs[1].default_value=.42
scene.view_settings.exposure=-.38
SIZE=2048

def light_uvs():
    # The floors and wall linings of both banks share a single occlusion map.
    pad=6
    for ppm in range(28,11,-1):
        skyline=[0]*SIZE
        layout=[]
        for name,idx,w,h in sorted(receivers,key=lambda s:-s[3]):
            width,height=round(ppm*w)+pad*2,round(ppm*h)+pad*2
            y,x=min((max(skyline[k:k+width]),k) for k in range(0,SIZE-width+1,4))
            if y+height>SIZE:break
            skyline[x:x+width]=[y+height]*width
            layout.append((name,idx,x+pad,y+pad,width-2*pad,height-2*pad))
        else:break
    assert len(layout)==len(receivers)
    print('Diffuse UV',ppm,'pixels/m,',len(layout),'panels')
    for name,idx,x,y,w,h in layout:
        me=bpy.data.objects[name].data
        uv=me.uv_layers.active
        for i,(s,t) in zip(me.polygons[idx].loop_indices,((0,0),(1,0),(1,1),(0,1))):
            uv.data[i].uv=((x+s*w)/SIZE,(y+t*h)/SIZE)

def diffuse_bake():
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for device in ('OPTIX','CUDA','HIP'):
        try:
            prefs.compute_device_type=device
            prefs.get_devices()
            for dev in prefs.devices:dev.use=dev.type==device
            if any(dev.use for dev in prefs.devices):
                scene.cycles.device='GPU'
                break
        except (TypeError,RuntimeError):pass
    scene.cycles.samples=20
    scene.cycles.max_bounces=3
    scene.cycles.sample_clamp_indirect=2.2
    scene.cycles.use_adaptive_sampling=True
    # Only single-material architectural panels receive UV light. Other props
    # occlude them and lend their colours without any game-time lights.
    art=bpy.data.images.new('Window light',width=SIZE,height=SIZE,float_buffer=True)
    mat=bp.mats['=']
    img=mat.node_tree.nodes.new('ShaderNodeTexImage')
    img.image=art
    mat.node_tree.nodes.active=img
    for ob in bpy.context.selected_objects:ob.select_set(False)
    for name in {s[0] for s in receivers}:
        ob=scene.objects[name]
        assert len(ob.data.materials)==1 and ob.data.materials[0]==mat,name
        ob.select_set(True)
        bpy.context.view_layer.objects.active=ob
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=5)
    import numpy as np
    arr=np.empty((SIZE,SIZE,4),dtype=np.float32)
    art.pixels.foreach_get(arr.ravel())
    val=np.nan_to_num(arr[:,:,:3].clip(0,8))
    # Low-pass a little Monte Carlo noise. Compress peaks before PNG encoding.
    for i in (0,1,0,1):val=val*.5+.25*(np.roll(val,-1,i)+np.roll(val,1,i))
    print('Median / high irradiance',np.percentile(val[val>.005],[10,50,90,99]))
    arr[:,:,:3]=val/(val+1.28)
    arr[:,:,3]=1
    art.pixels.foreach_set(arr.ravel())
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.view_settings.exposure=0
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    art.save_render(str(ZONE/'banks_light.png'),scene=scene)

def context_shells():
    """Keep the insert editable against the doorways actually used in the game.
    The town exporter already ships these meshes. They stay in Blender only."""
    from central_banks import hospital, casino, library, museum, Frame
    from block_geometry import Geometry
    for name,make in (('医院',hospital),('赌场',casino),('赛书图书馆',library),('弹珠博物馆',museum)):
        raw=Geometry()
        make(Frame(raw))
        with part('外壳 / '+name,'00    建筑参照 ｜ 仅母版'):
            for kind,source in raw.surfaces.items():
                category={'l':'!','t':'@','p':'~'}.get(kind,'')
                for j in range(0,len(source.indices),3):
                    ids=source.indices[j:j+3]
                    # The geometry source is in Godot order, with one colour per face.
                    dye=category+bytes(source.colors[ids[0]]).hex()
                    face([(source.xyz[u][0],source.xyz[u][2],source.xyz[u][1]) for u in ids],dye,True)
    return bp.collection('00    建筑参照 ｜ 仅母版')

def build():
    west.clinic()
    west.counselling()
    west.parlour()
    west.club()
    books.library()
    museum.museum()
    light_uvs()
    shell=context_shells()
    scene.camera=cameras[0]
    scene.render.filepath='//TwoBanks'
    bpy.context.preferences.filepaths.save_version=0
    for a in bpy.context.screen.areas:
        if a.type=='VIEW_3D':
            s=a.spaces.active
            s.region_3d.view_perspective='CAMERA'
            s.region_3d.view_camera_zoom=6
            s.overlay.show_overlays=False
            s.shading.color_type='VERTEX'
            s.shading.show_cavity=True
            s.shading.use_scene_lights=True
            s.shading.use_scene_world=False
            s.shading.studiolight_intensity=.46
            s.shading.type='MATERIAL'
    bpy.context.view_layer.update()
    print('FITTINGS',len(scene.objects),'objects',sum(len(m.polygons) for m in bpy.data.meshes),'faces')
    if 'check' in sys.argv:return
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'TwoBanks.blend'),compress=True)
    shell.hide_viewport=True
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(ZONE/'zone_banks.glb'),export_format='GLB',use_visible=True,
        export_extras=True,export_yup=True,export_animations=False,export_lights=False,
        export_cameras=False,export_vertex_color='ACTIVE',export_active_vertex_color_when_no_material=True)
    shell.hide_viewport=False
    if 'bake' in sys.argv:diffuse_bake()

build()
