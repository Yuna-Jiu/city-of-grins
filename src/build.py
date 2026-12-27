"""Sundaze, an original 1:1 coastal environment study. Build in a clean background process."""
import bpy, bmesh, math, sys, os, random as R, time, argparse, json
from pathlib import Path
from math import pi, sin, cos, asin, acos, tan, atan2, radians as rad, sqrt, exp, floor, ceil, tau
from mathutils import Vector as V, Matrix as Mat, Quaternion as Q, Euler
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'src'
WORK=ROOT/'work'
VIEWS=ROOT/'views'
for path in (WORK,VIEWS):path.mkdir(exist_ok=True)
parser=argparse.ArgumentParser()
parser.add_argument('--save',action='store_true')
parser.add_argument('--shots',default='2')
parser.add_argument('--size',type=int,default=896)
parser.add_argument('--samples',type=int,default=6)
parser.add_argument('--skip',default='')
parser.add_argument('--tag',default='t')
parser.add_argument('--final',action='store_true')
parser.add_argument('--cpu',action='store_true')
parser.add_argument('--clay',action='store_true')
opts=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if not bpy.app.background:raise RuntimeError("Use --background. This generator is isolated from the live scene.")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name="Sundaze · 滨海街角"
scene.unit_settings.system='METRIC'
scene.render.engine='CYCLES'
scene.render.fps=24
scene.render.film_transparent=False
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_depth='8'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.compression=22
scene.render.resolution_percentage=100
scene.render.resolution_x=2560
scene.render.resolution_y=1440
scene.cycles.max_bounces=6
scene.cycles.diffuse_bounces=3
scene.cycles.glossy_bounces=3
scene.cycles.transparent_max_bounces=8
scene.cycles.transmission_bounces=4
scene.cycles.sample_clamp_indirect=4
scene.cycles.use_denoising=True
scene.cycles.use_preview_denoising=True
scene.cycles.samples=96
scene.cycles.preview_samples=16
scene.cycles.adaptive_threshold=0.013
scene.render.use_persistent_data=False
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-0.4
def gpu():
    if opts.cpu:return
    try:
        p=bpy.context.preferences.addons['cycles'].preferences
        for driver in ('OPTIX','CUDA'):
            if any(d.type==driver for d in p.get_devices_for_type(driver)):
                p.compute_device_type=driver
                for d in p.devices:d.use=d.type==driver
                scene.cycles.device='GPU'
                print('DEVICE',driver,flush=True)
                return
    except Exception as er:print(er)
gpu()
start=time.time()
def run(name):
    if name in opts.skip.split(','):return
    print('BUILD',name,round(time.time()-start,2),flush=True)
    p=SRC/(name+'.py')
    exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),globals())
for module in ['core','palette','climate','coast','lodge','marquee','avenue','assembly','garden','boat','setdress','festival','detail','shots','finish']:run(module)
