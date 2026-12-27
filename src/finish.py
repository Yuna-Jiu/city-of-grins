scene.render.filepath='//views/Sundaze_'
scene.frame_start=1;scene.frame_end=len(cams)
for i in cams:
    marker=scene.timeline_markers.new(cams[i].name,frame=i)
    marker.camera=cams[i]
scene.frame_set(2)
scene.camera=cams[2]
for w in bpy.data.screens:
    for a in w.areas:
        if a.type!='VIEW_3D':continue
        s=a.spaces.active
        s.overlay.show_overlays=False;s.shading.color_type='MATERIAL'
        s.shading.light='STUDIO';s.shading.show_cavity=True;s.shading.cavity_type='WORLD'
        s.clip_start=.025;s.clip_end=2000
        s.region_3d.view_perspective='CAMERA'
        s.region_3d.view_camera_zoom=6
scene.cursor.location=(0,0,0)
for font in list(bpy.data.fonts):
    if font.filepath and font.filepath!='<builtin>':bpy.data.fonts.remove(font,do_unlink=True)
print('SCENE',len(scene.objects),'objects,',len(bpy.data.meshes),'unique meshes,',sum(len(me.polygons) for me in bpy.data.meshes),'unique faces, %.2fs'%(time.time()-start),flush=True)
if opts.save:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Sundaze.blend'),compress=True)
if opts.clay:
    bpy.context.view_layer.material_override=make('porcelain study','C2BCB5',.7)
scene.render.resolution_x=opts.size;scene.render.resolution_y=round(opts.size*9/16)
scene.cycles.samples=opts.samples
scene.cycles.adaptive_threshold=.012 if opts.final else .062
scene.cycles.adaptive_min_samples=min(8,opts.samples-1)
scene.render.use_persistent_data=True
scene.render.image_settings.color_depth='16' if opts.final else '8'
for i in [int(k) for k in opts.shots.split(',') if k]:
    scene.frame_set(i);scene.camera=cams[i]
    scene.render.filepath=str((VIEWS if opts.final else WORK)/('%s%02d.png'%(opts.tag,i)))
    print('RENDER',scene.render.filepath,flush=True)
    bpy.ops.render.render(write_still=True)
print('COMPLETE in',round(time.time()-start,2),flush=True)
