layer('00  ·  VIEWS  /  取景与日光')
cams={}
def camera(i,n,eye,look,flen=30,shift=0,focus=0,fstop=5.6):
    data=bpy.data.cameras.new(n)
    ob=link(bpy.data.objects.new('%02d  /  '%i+n,data))
    ob.location=eye
    ob.rotation_euler=(V(look)-V(eye)).to_track_quat('-Z','Y').to_euler()
    data.lens=flen;data.sensor_width=36;data.shift_y=shift;data.clip_start=.035;data.clip_end=2000
    data.display_size=.55
    data.passepartout_alpha=1.
    if focus:
        data.dof.use_dof=True;data.dof.focus_distance=focus;data.dof.aperture_fstop=fstop;data.dof.aperture_blades=8
    cams[i]=ob
    return ob
camera(1,'Inlet · 从小艇望去',(7.8,-45,.29),(-1.5,4,2.12),31.5)
camera(2,'Sundaze · 滨海大道',(20.28,-9.32,1.76),(-1.76,4.9,4.68),26.5,.061)
camera(3,'P-07 · 树下',(14.521,.773,1.74),(12.796,3.7,1.23),30.2,.0,3.43,7.1)
camera(4,'Walkway · 林荫道',(21.3,-.15,1.75),(9.8,3.1,2.75),31,.03)
camera(5,'Table · 伞下看海',(-.166,3.768,1.418),(-1.8,-12.4,.49),24)
camera(6,'Canopy · 岸边',(-12.98,-9.148,1.73),(-1.64,3.84,5.662),21.,.042)
camera(7,'Flange · 插芯',(14.288,2.246,1.334),(12.935,3.811,.773),29.75,.0,1.878,10.)
camera(8,'Veranda · 海景阳台',(-1.277,5.348,8.312),(3.239,-12.3,2.731),23.5)
camera(9,'Railing · 海堤全景',(6.384,-9.798,1.74),(-2.391,5.83,5.977),21.3,.05)
scene.camera=cams[2]
