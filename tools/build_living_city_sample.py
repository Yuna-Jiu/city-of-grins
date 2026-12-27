"""
Build Direction 3 Two-Zone High-Craft Realistic Everyday-City Sample ("人刚离开不久的阳光海滨小城"):
  - Built natively in Blender 5.3 via living_craft_kit.py (real bevels, 28-36 seg revolved lathes,
    twist-free Catmull-Rom swept curves, 3D V-midrib sculpted botanical leaves & smooth normals!).
  - Calibrated to 嗤笑之城's exact world scale (~1.22x-1.26x heroic coastal scale matching the
    city's 0.95m benches, 1.42m folding drying rack, and TownPlayer's 1.627m / 22.5mm camera!).
  - Verified with orthographic top-down plan views + first-person 22.5mm close-ups + three-views!

  Sample Zone 1 — West Riverside Boulevard & Apartment Row (n in [328, 366], ZERO cars on road):
    - Coastal Bus Stop Shelter (滨河七号站) with beveled steel frame, curved swept roof ribs,
      clear tempered glass canopy & windscreens, 1-Line route map lightbox, oiled-teak bench
      (lathed straw sunhat + stacked folded 《海滨晨报》), trash bin, bus flag & commuter bicycle
    - Glazed Community Noticeboard Vitrine (滨河社区公告栏) cleanly clear of benches & trees
    - Lathed Cast-Iron Pillar Postbox, Lathed Bolted Fire Hydrant, Beveled Galvanized Utility Box,
      Apartment Side-Alley Mailboxes, Lathed Terracotta Planters, Louvered AC Units & Ortho-Verified
      Coastal Rooftop Skyline (Water Tanks, Solar Water Heaters & Yagi TV Antennas)

  Sample Zone 2 — Center Island Quiet Residential Back-Alley ("水岸内巷", ZERO cars):
    - Strictly aligned to BOTH exact curved building facades (水阶南·冰橙 +6.0 deg, 33·街屋 +5.0 deg)
    - West blank peach back-wall: flush downspouts, blue enamel "水岸内巷" plaque, 2 asymmetric
      stone planter troughs + timber climbing-vine trellises (winding woody stems + 3D leaf clusters),
      beveled wall utility meter cabinet with clamped conduits & glass dial, cast-iron hose saddle
      with smooth spline-swept rubber garden hose, brass bibcock faucet & brass spray nozzle,
      cast-iron pedestal café bistro table + 2 curved bent-iron/teak chairs (hollow lathed porcelain
      coffee cup & saucer + espresso + brass spoon + stacked 《海滨晨报》), gooseneck wall lanterns,
      and flush AC units
    - East windowed yellow wall: open breathable sidewalk (zero fences across windows!), lathed
      terracotta planters with sculpted broadleaf shrubs under solid piers, flush wall mailboxes,
      slatted wooden milk crate with 4 lathed milk bottles, commuter bicycle with fenders & wicker
      basket, 1.34m city-scale folding wooden drying rack with draped towels, flush AC & downspouts,
      plus subtle roof-eave overhead utility wires & ortho-verified rooftop water tanks/solar heaters!

Outputs:
  - godot/assets/modules/living_city_sample.glb
  - godot/assets/data/living_city_colliders.json
  - work/promenade_sample/living_city_sample.blend
"""

import json
import math
import os
import random
import sys
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from living_craft_kit import CraftBucket, enc_col, enc_srgb_for_nursery
from living_city_props_ext import (
    build_harbor_bollard_and_rope,
    build_coastal_lifebuoy_stand,
    build_ferry_tide_board,
    build_drinking_fountain,
    build_cinema_poster_vitrine,
    build_bike_parking_rack,
    build_sports_sideline_bench,
    build_vending_machine,
    build_gardening_potting_bench,
    build_skate_lacing_bench,
    build_vinyl_crate_and_chalkboard,
    build_street_phone_booth,
    build_wooden_ladder_and_crates,
    build_rooftop_hvac_unit,
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TERRAIN_GLB = os.path.join(ROOT, "godot", "assets", "zones", "zone_terrain_river.glb")
BLOCKS_GLB  = os.path.join(ROOT, "godot", "assets", "zones", "zone_city_blocks.glb")
ROOFS_GLB   = os.path.join(ROOT, "godot", "assets", "modules", "roof_gardens.glb")
FESTA_GLB   = os.path.join(ROOT, "godot", "assets", "zones", "zone_festa_banks.glb")
SCOPES_GLB  = os.path.join(ROOT, "godot", "assets", "zones", "zone_island_scopes.glb")
OUT_GLB     = os.path.join(ROOT, "godot", "assets", "modules", "living_city_sample.glb")
OUT_COLS    = os.path.join(ROOT, "godot", "assets", "data", "living_city_colliders.json")
WORK_DIR    = os.path.join(ROOT, "work", "promenade_sample")
os.makedirs(WORK_DIR, exist_ok=True)

GROUND_Y = 2.00


def build_roof_safety_probe():
    """Load city_blocks + roof_gardens + festa_banks into BVHTrees to find 100% flat, obstacle-free concrete roof spots!"""
    def glb_to_bvh(path, skip_names=()):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=path)
        bm = bmesh.new()
        for obj in bpy.data.objects:
            if obj.type != "MESH" or any(sk in obj.name for sk in skip_names):
                continue
            tmp = bmesh.new()
            tmp.from_mesh(obj.data)
            bmesh.ops.transform(tmp, matrix=obj.matrix_world, verts=tmp.verts)
            vmap = {v: bm.verts.new(v.co) for v in tmp.verts}
            for f in tmp.faces:
                try:
                    bm.faces.new([vmap[v] for v in f.verts])
                except ValueError:
                    pass
            tmp.free()
        bm.normal_update()
        n_faces = len(bm.faces)
        bvh = BVHTree.FromBMesh(bm)
        bm.free()
        return bvh, n_faces

    bvh_blocks, nf_b = glb_to_bvh(BLOCKS_GLB, skip_names=("footprint", "T20_"))
    bvh_roof_obs, nf_r = glb_to_bvh(ROOFS_GLB)
    bvh_festa, nf_f = glb_to_bvh(FESTA_GLB)
    bvh_scopes, nf_s = glb_to_bvh(SCOPES_GLB)
    print(f"[ROOF] BVH faces: blocks={nf_b}, roofs={nf_r}, festa={nf_f}, scopes={nf_s}")

    # Also store building bounding boxes so we can search open corners cleanly!
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=BLOCKS_GLB)
    bldg_boxes = {}
    for obj in bpy.data.objects:
        if obj.type != "MESH" or "footprint" in obj.name or "T20_" in obj.name:
            continue
        mw = obj.matrix_world
        pts = np.array([(mw @ v.co) for v in obj.data.vertices])
        if len(pts) < 20:
            continue
        mn, mx = pts.min(0), pts.max(0)
        bldg_boxes[obj.name] = (float(mn[0]), float(mx[0]), float(mn[1]), float(mx[1]), float(mx[2]))

    def probe_spot(x, n, rad=1.15, margin=1.90):
        """Return exact flat roof_z if (x,n) is 100% open flat concrete clear of all roof_gardens, scopes & festa obstacles, else None."""
        down = Vector((0.0, 0.0, -1.0))
        zs = []
        # 5-point flatness test on building mesh
        for dx, dn in ((0, 0), (-rad, -rad), (rad, -rad), (rad, rad), (-rad, rad)):
            hit, nrm, _, _ = bvh_blocks.ray_cast(Vector((x + dx, n + dn, 28.0)), down, 30.0)
            if hit is None or abs(nrm.z) < 0.96 or hit.z < 7.2:
                return None
            zs.append(hit.z)
        if max(zs) - min(zs) > 0.08:
            return None
        rz = sum(zs) / len(zs)
        deck_z = rz
        # 9-point clearance check against ALL roof_gardens obstacles (pergolas/skylights/planters/railings/stairs), telescopes & festa roof mounts!
        # Note: roof_gardens.glb includes flat roof paving slabs (within +0.18m of rz), which are valid floor surfaces (not obstacles)!
        for dx in (-margin, 0.0, margin):
            for dn in (-margin, 0.0, margin):
                h_obs, n_obs, _, _ = bvh_roof_obs.ray_cast(Vector((x + dx, n + dn, 28.0)), down, 28.0 - rz + 0.5)
                if h_obs is not None:
                    if h_obs.z >= rz + 0.18:
                        return None
                    if h_obs.z > deck_z - 0.02 and abs(n_obs.z) > 0.96:
                        deck_z = max(deck_z, h_obs.z)
                h_fs, _, _, _ = bvh_festa.ray_cast(Vector((x + dx, n + dn, 28.0)), down, 28.0 - rz + 0.5)
                if h_fs is not None and (rz + 0.18 <= h_fs.z <= rz + 5.5):
                    return None
                h_sc, _, _, _ = bvh_scopes.ray_cast(Vector((x + dx, n + dn, 28.0)), down, 28.0 - rz + 0.5)
                if h_sc is not None and (rz + 0.15 <= h_sc.z <= rz + 6.0):
                    return None
        return round(deck_z, 3)

    def find_open_roof_spot(bldg_name, pref_corner="SW", rad=1.15, avoid_pts=()):
        """Automatically find a verified flat, obstacle-free open concrete spot on bldg_name near preferred corner!"""
        box = bldg_boxes.get(bldg_name)
        if not box:
            return None
        x0, x1, n0, n1, _ = box
        cx, cn = 0.5 * (x0 + x1), 0.5 * (n0 + n1)
        px = (x0 + 3.2) if "W" in pref_corner else ((x1 - 3.2) if "E" in pref_corner else cx)
        pn = (n0 + 3.2) if "S" in pref_corner else ((n1 - 3.2) if "N" in pref_corner else cn)
        cands = []
        gx = x0 + 2.4
        while gx <= x1 - 2.4:
            gn = n0 + 2.4
            while gn <= n1 - 2.4:
                if all(math.hypot(gx - ax, gn - an) > 4.2 for ax, an in avoid_pts):
                    cands.append((math.hypot(gx - px, gn - pn), gx, gn))
                gn += 1.2
            gx += 1.2
        cands.sort(key=lambda t: t[0])
        for _, gx, gn in cands:
            rz = probe_spot(gx, gn, rad=rad)
            if rz is not None:
                return (round(gx, 2), round(gn, 2), rz)
        return None

    return find_open_roof_spot


def sample_west_wall():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=TERRAIN_GLB)
    buckets = {}
    for obj in bpy.data.objects:
        if obj.type == "MESH" and obj.name.startswith("岸墙与分色") and obj.name.endswith("1"):
            mw = obj.matrix_world
            for v in obj.data.vertices:
                p = mw @ v.co
                if abs(p.z - 1.62) < 0.035 and 180 <= round(p.y) <= 465:
                    buckets.setdefault(round(p.y), []).append(p.x)
    ns = np.array(sorted(buckets.keys()), dtype=np.float64)
    xs = np.array([sum(buckets[int(k)]) / len(buckets[int(k)]) for k in ns], dtype=np.float64)

    def wx1(n_val: float) -> float:
        return float(np.interp(n_val, ns, xs))

    def road_yaw(n_val: float) -> float:
        dx = wx1(n_val + 1.0) - wx1(n_val - 1.0)
        return math.atan2(-dx, 2.0)

    return wx1, road_yaw


# -----------------------------------------------------------------------------
# High-Craft City-Scale Prop Builders (Blender Bevels, Lathes & Swept Curves!)
# -----------------------------------------------------------------------------
def build_bus_stop_shelter(B, origin, yaw, colliders, with_hat=True):
    """High-craft coastal bus stop shelter (L=4.8m, H=2.76m, bench seat=0.50m matching city scale!)."""
    metal, wood, clay, satin, glass = B["metal"], B["wood"], B["clay"], B["satin"], B["glass"]
    sign_bus, sign_plq = B["busmap"], B["plaques"]
    c_steel = (0.14, 0.25, 0.26)
    c_dark  = (0.10, 0.14, 0.15)
    c_alu   = (0.66, 0.68, 0.70)
    c_wood  = (0.74, 0.58, 0.40)

    # 1. Chamfered precast concrete kerb plinth
    clay.add_bevel_box(origin, yaw, (0.0, 0.0, 0.035), (1.92, 4.78, 0.07), color=(0.76, 0.74, 0.70), bevel=0.014, segs=2, uv_scale=0.9)

    # 2. 3 beveled structural steel uprights + bolted floor flanges + swept arched cantilever ribs!
    for py in (-2.08, 0.04, 2.08):
        metal.add_bevel_box(origin, yaw, (-0.72, py, 0.085), (0.24, 0.24, 0.045), color=c_dark, bevel=0.008, segs=1)
        metal.add_bevel_box(origin, yaw, (-0.72, py, 1.40), (0.105, 0.105, 2.62), color=c_steel, bevel=0.012, segs=2)
        rib_pts = [(-0.88 + s * 0.40, py, 2.64 + 0.17 * math.sin((s / 5.0) * math.pi)) for s in range(6)]
        metal.add_swept_tube(origin, yaw, rib_pts, radius=0.038, segs=12, samples_per_seg=4, color=c_steel)

    # Transom rails, rain gutters & rear downspout
    metal.add_bevel_box(origin, yaw, (-0.72, 0.0, 0.36), (0.065, 4.26, 0.06), color=c_steel, bevel=0.008)
    metal.add_bevel_box(origin, yaw, (-0.72, 0.0, 2.34), (0.065, 4.26, 0.06), color=c_steel, bevel=0.008)
    metal.add_bevel_box(origin, yaw, ( 1.12, 0.0, 2.63), (0.075, 4.62, 0.08), color=c_steel, bevel=0.010)
    metal.add_bevel_box(origin, yaw, (-0.88, 0.0, 2.63), (0.075, 4.62, 0.08), color=c_steel, bevel=0.010)
    metal.add_cyl(origin, yaw, (-0.82, 2.15, 0.07), (-0.82, 2.15, 2.64), 0.028, segs=14, color=c_alu)

    # 3. Arched tempered glass canopy + clear back windscreens
    for s in range(8):
        t0, t1 = s / 8.0, (s + 1) / 8.0
        x0, x1 = -0.86 + t0 * 1.96, -0.86 + t1 * 1.96
        z0 = 2.69 + 0.17 * math.sin(t0 * math.pi)
        z1 = 2.69 + 0.17 * math.sin(t1 * math.pi)
        glass.add_quad_uv(origin, yaw, [(x0, -2.28, z0), (x1, -2.28, z1), (x1, 2.28, z1), (x0, 2.28, z0)], [(0,0),(1,0),(1,1),(0,1)], color=(0.86, 0.91, 0.90), smooth=True)
    glass.add_box(origin, yaw, (-0.72, -1.02, 1.35), (0.018, 1.96, 1.90), color=(0.82, 0.90, 0.90))
    glass.add_box(origin, yaw, (-0.72,  1.06, 1.35), (0.018, 1.88, 1.90), color=(0.82, 0.90, 0.90))

    # 4. Glazed Transit Route Map Lightbox at south end (clean beveled aluminum/steel vitrine)
    metal.add_bevel_box(origin, yaw, (0.12, -2.10, 1.34), (1.34, 0.15, 1.78), color=c_steel, bevel=0.016, segs=2)
    metal.add_bevel_box(origin, yaw, (0.12, -2.10, 0.25), (0.18, 0.13, 0.42), color=c_dark, bevel=0.008)
    sign_bus.add_quad_uv(origin, yaw, [(-0.49, -2.18, 0.58), (0.73, -2.18, 0.58), (0.73, -2.18, 2.10), (-0.49, -2.18, 2.10)], [(0,0),(1,0),(1,1),(0,1)])
    sign_bus.add_quad_uv(origin, yaw, [(0.73, -2.02, 0.58), (-0.49, -2.02, 0.58), (-0.49, -2.02, 2.10), (0.73, -2.02, 2.10)], [(0,0),(1,0),(1,1),(0,1)])

    # 5. City-Scale Oiled-Teak Slatted Waiting Bench (seat H=0.50m, back H=0.96m matching 岸边的长凳!)
    for ly in (-0.98, 0.12, 1.22):
        metal.add_bevel_box(origin, yaw, (-0.18, ly, 0.27), (0.54, 0.06, 0.44), color=c_dark, bevel=0.008)
        metal.add_bevel_box(origin, yaw, (-0.42, ly, 0.70), (0.055, 0.06, 0.50), color=c_dark, bevel=0.008, tilt_y=-0.12)
    for k in range(5):
        wood.add_bevel_box(origin, yaw, (-0.36 + k * 0.11, 0.12, 0.505), (0.09, 2.52, 0.036), color=c_wood, bevel=0.007, segs=2, uv_scale=2.2)
    for k in range(3):
        wood.add_bevel_box(origin, yaw, (-0.45 - k * 0.014, 0.12, 0.67 + k * 0.12), (0.032, 2.52, 0.095), color=c_wood, bevel=0.007, segs=2, uv_scale=2.2, tilt_y=-0.12)

    # Lathed realistic woven straw sunhat (only on primary stop to keep stops varied!) + folded newspaper
    if with_hat:
        hat_prof = [
            (0.24, 0.002), (0.23, 0.015), (0.16, 0.025), (0.118, 0.030),
            (0.115, 0.095), (0.105, 0.122), (0.075, 0.130), (0.00, 0.126),
        ]
        wood.add_lathe(origin, yaw, (-0.12, 0.96, 0.525), hat_prof, segs=28, color=(0.86, 0.76, 0.54), uv_scale=4.0)
        satin.add_lathe(origin, yaw, (-0.12, 0.96, 0.553), [(0.120, 0.0), (0.119, 0.028)], segs=28, color=(0.18, 0.30, 0.40))
    # Beveled stacked folded 《海滨晨报》 newspaper
    satin.add_bevel_box(origin, yaw, (-0.10, 0.52, 0.533), (0.34, 0.25, 0.018), color=(0.91, 0.88, 0.80), bevel=0.005, segs=2)
    sign_plq.add_quad_uv(origin, yaw, [(-0.26, 0.405, 0.543), (0.06, 0.405, 0.543), (0.06, 0.635, 0.543), (-0.26, 0.635, 0.543)], [(0.51, 0.02), (0.99, 0.02), (0.99, 0.48), (0.51, 0.48)])

    # 6. Lathed Cast-Iron Coastal Street Trash Bin tucked neatly at north-rear end
    bin_prof = [(0.0, 0.02), (0.24, 0.02), (0.23, 0.08), (0.22, 0.12), (0.245, 0.86), (0.265, 0.89), (0.265, 0.96), (0.21, 0.99), (0.16, 0.99), (0.16, 0.82)]
    metal.add_lathe(origin, yaw, (-0.18, 2.52, 0.0), bin_prof, segs=24, color=c_dark)
    satin.add_lathe(origin, yaw, (-0.18, 2.52, 0.86), [(0.268, 0.0), (0.268, 0.05)], segs=24, color=c_steel)

    # 7. Enamel Bus Stop Flag Pole ("1 路 公交站 · 滨河七号站") at NORTH-FRONT corner!
    metal.add_lathe(origin, yaw, (0.92, 2.64, 0.0), [(0.11, 0.0), (0.105, 0.08), (0.075, 0.16), (0.044, 0.24), (0.042, 2.86), (0.058, 2.90), (0.0, 2.94)], segs=20, color=c_steel)
    metal.add_bevel_box(origin, yaw, (0.92, 2.64, 2.44), (0.048, 0.74, 0.40), color=c_steel, bevel=0.008, segs=2)
    sign_plq.add_quad_uv(origin, yaw, [(0.946, 2.29, 2.26), (0.946, 2.99, 2.26), (0.946, 2.99, 2.62), (0.946, 2.29, 2.62)], [(0.51, 0.52), (0.99, 0.52), (0.99, 0.98), (0.51, 0.98)])
    sign_plq.add_quad_uv(origin, yaw, [(0.894, 2.99, 2.26), (0.894, 2.29, 2.26), (0.894, 2.29, 2.62), (0.894, 2.99, 2.62)], [(0.51, 0.52), (0.99, 0.52), (0.99, 0.98), (0.51, 0.98)])

    # Surgical walk-in bus shelter colliders (back windscreen + south lightbox + bench; open front stays 100% walkable!)
    cy_b, sy_b = math.cos(yaw), math.sin(yaw)
    def _bs_col(nm, lx, ly, sx, sz, sy_h):
        wx = origin[0] + lx * cy_b - ly * sy_b
        wn = origin[1] + lx * sy_b + ly * cy_b
        colliders.append({"name": nm, "x": round(wx, 3), "z": round(-wn, 3), "sx": sx, "sz": sz, "sy": sy_h, "yaw": yaw})
    _bs_col("BusShelter_Back",    -0.68,  0.00, 0.24, 4.40, 2.65)
    _bs_col("BusShelter_Lightbox", 0.12, -2.10, 1.38, 0.24, 2.50)
    _bs_col("BusShelter_Bench",   -0.18,  0.12, 0.62, 2.56, 0.96)


def build_noticeboard(B, origin, yaw, colliders):
    """Glazed Community Noticeboard Vitrine (滨河社区公告栏) with beveled cedar cabinet & zinc rain hood."""
    metal, wood, clay, glass, sign_nb = B["metal"], B["wood"], B["clay"], B["glass"], B["notice"]
    c_steel = (0.16, 0.24, 0.24)
    c_cedar = (0.54, 0.38, 0.24)
    for py in (-1.08, 1.08):
        clay.add_bevel_box(origin, yaw, (0.0, py, 0.09), (0.32, 0.32, 0.18), color=(0.74, 0.72, 0.68), bevel=0.018, segs=2)
        metal.add_bevel_box(origin, yaw, (0.0, py, 1.24), (0.09, 0.09, 2.34), color=c_steel, bevel=0.010, segs=2)
    wood.add_bevel_box(origin, yaw, (0.0, 0.0, 1.58), (0.17, 2.14, 1.52), color=c_cedar, bevel=0.014, segs=2, uv_scale=2.2)
    for py in (-1.03, 1.03):
        wood.add_bevel_box(origin, yaw, (0.085, py, 1.58), (0.048, 0.08, 1.52), color=c_cedar, bevel=0.008, segs=2, uv_scale=2.2)
    for pz in (0.86, 2.30):
        wood.add_bevel_box(origin, yaw, (0.085, 0.0, pz), (0.048, 2.14, 0.08), color=c_cedar, bevel=0.008, segs=2, uv_scale=2.2)
    metal.add_bevel_box(origin, yaw, (0.04, 0.0, 2.40), (0.48, 2.36, 0.05), color=(0.45, 0.48, 0.50), bevel=0.010, segs=2, tilt_y=0.20)
    sign_nb.add_quad_uv(origin, yaw, [(0.088, -0.99, 0.90), (0.088, 0.99, 0.90), (0.088, 0.99, 2.26), (0.088, -0.99, 2.26)], [(0,0),(1,0),(1,1),(0,1)])
    glass.add_quad_uv(origin, yaw, [(0.106, -0.99, 0.90), (0.106, 0.99, 0.90), (0.106, 0.99, 2.26), (0.106, -0.99, 2.26)], [(0,0),(1,0),(1,1),(0,1)], color=(0.90, 0.94, 0.94))
    colliders.append({"name": "Noticeboard", "x": origin[0], "z": -origin[1], "sx": 0.48, "sz": 2.35, "sy": 2.4, "yaw": yaw})


def build_postbox(B, origin, yaw, colliders):
    """Smooth 28-segment lathed cast-iron bottle-green coastal pillar postbox (H=1.56m!)."""
    satin, clay = B["satin"], B["clay"]
    c_post = (0.11, 0.30, 0.21)
    c_dark = (0.08, 0.13, 0.11)
    c_brass = (0.74, 0.58, 0.24)
    # Stone kerb pad
    clay.add_lathe(origin, yaw, (0, 0, 0.0), [(0.34, 0.0), (0.33, 0.05), (0.30, 0.075), (0.0, 0.075)], segs=24, color=(0.74, 0.72, 0.68))
    # Smooth turned cast-iron plinth & fluted pillar body + domed weather cap!
    satin.add_lathe(origin, yaw, (0, 0, 0.075), [(0.27, 0.0), (0.27, 0.12), (0.24, 0.18), (0.23, 0.20)], segs=28, color=c_dark)
    body_prof = [
        (0.23, 0.27), (0.228, 1.14), (0.245, 1.18), (0.245, 1.24), (0.285, 1.27),
        (0.285, 1.32), (0.265, 1.37), (0.21, 1.44), (0.12, 1.49), (0.045, 1.505),
    ]
    satin.add_lathe(origin, yaw, (0, 0, 0.0), body_prof, segs=28, color=c_post)
    satin.add_lathe(origin, yaw, (0, 0, 1.505), [(0.045, 0.0), (0.052, 0.025), (0.035, 0.05), (0.0, 0.072)], segs=20, color=c_brass)
    # Curved mail-slot rain hood, recessed letter aperture & collection schedule plate
    satin.add_bevel_box(origin, yaw, (0.232, 0.0, 1.08), (0.08, 0.25, 0.065), color=c_dark, bevel=0.012, segs=2, tilt_y=0.32)
    satin.add_bevel_box(origin, yaw, (0.235, 0.0, 0.78), (0.026, 0.19, 0.24), color=(0.90, 0.87, 0.78), bevel=0.005, segs=1)
    colliders.append({"name": "Postbox", "x": origin[0], "z": -origin[1], "sx": 0.60, "sz": 0.60, "sy": 1.58, "yaw": 0.0})


def build_fire_hydrant(B, origin, yaw):
    """Smooth 28-segment lathed bolted cast-iron coastal fire hydrant (H=0.92m)."""
    satin = B["satin"]
    c_red = (0.58, 0.16, 0.13)
    c_cap = (0.68, 0.66, 0.62)
    prof = [
        (0.20, 0.0), (0.19, 0.07), (0.15, 0.11), (0.132, 0.15), (0.125, 0.66),
        (0.165, 0.68), (0.165, 0.73), (0.138, 0.76), (0.11, 0.83), (0.06, 0.86), (0.042, 0.87),
    ]
    satin.add_lathe(origin, yaw, (0, 0, 0.0), prof, segs=28, color=c_red)
    satin.add_lathe(origin, yaw, (0, 0, 0.87), [(0.042, 0.0), (0.042, 0.055), (0.0, 0.055)], segs=6, color=c_cap)
    # Flanged side hose nozzles & main steamer port with hex caps
    for side in (-1.0, 1.0):
        satin.add_lathe(origin, yaw, (0, side * 0.12, 0.52), [(0.060, 0.0), (0.054, 0.06), (0.066, 0.07), (0.066, 0.095), (0.0, 0.098)], segs=16, color=c_cap, axis='Y' if side > 0 else 'Y')
    satin.add_cyl(origin, yaw, (0, -0.20, 0.52), (0, 0.20, 0.52), 0.054, segs=16, color=c_cap)
    satin.add_cyl(origin, yaw, (0, 0, 0.48), (0.19, 0, 0.48), 0.072, segs=18, color=c_cap)
    # Flange bolts around bonnet ring
    for k in range(8):
        ang = 2.0 * math.pi * k / 8.0
        satin.add_cyl(origin, yaw, (0.145 * math.cos(ang), 0.145 * math.sin(ang), 0.72), (0.145 * math.cos(ang), 0.145 * math.sin(ang), 0.755), 0.012, segs=6, color=c_cap)


def build_utility_box(B, origin, yaw, colliders):
    """Beveled galvanized roadside electrical distribution cabinet on chamfered concrete plinth."""
    metal, clay, satin = B["metal"], B["clay"], B["satin"]
    clay.add_bevel_box(origin, yaw, (0, 0, 0.075), (0.76, 1.24, 0.15), color=(0.70, 0.68, 0.64), bevel=0.016, segs=2)
    metal.add_bevel_box(origin, yaw, (0, 0, 0.86), (0.62, 1.08, 1.44), color=(0.64, 0.66, 0.65), bevel=0.016, segs=2)
    metal.add_bevel_box(origin, yaw, (0.02, 0.0, 1.61), (0.70, 1.16, 0.06), color=(0.56, 0.58, 0.58), bevel=0.010, segs=2, tilt_y=0.06)
    satin.add_bevel_box(origin, yaw, (0.312, 0.0, 0.86), (0.014, 0.022, 1.34), color=(0.24, 0.26, 0.26), bevel=0.003)
    for k in range(5):
        metal.add_bevel_box(origin, yaw, (0.314, -0.26, 0.40 + k * 0.055), (0.018, 0.34, 0.025), color=(0.35, 0.37, 0.37), bevel=0.004)
        metal.add_bevel_box(origin, yaw, (0.314,  0.26, 0.40 + k * 0.055), (0.018, 0.34, 0.025), color=(0.35, 0.37, 0.37), bevel=0.004)
    satin.add_bevel_box(origin, yaw, (0.320, 0.055, 0.92), (0.03, 0.045, 0.14), color=(0.20, 0.22, 0.22), bevel=0.006)
    satin.add_bevel_box(origin, yaw, (0.315, -0.26, 1.18), (0.012, 0.18, 0.14), color=(0.84, 0.68, 0.16), bevel=0.003)
    colliders.append({"name": "UtilityBox", "x": origin[0], "z": -origin[1], "sx": 0.78, "sz": 1.26, "sy": 1.65, "yaw": yaw})


def build_vintage_bicycle(B, origin, yaw, frame_color=(0.18, 0.32, 0.34), lean_deg=9.0):
    """High-craft city-scale vintage cruiser bicycle (wheel dia=0.74m, handlebar H=1.14m) with mudguards, chainring, lamp & wicker basket!"""
    satin, wood = B["satin"], B["wood"]
    c_tire   = (0.08, 0.085, 0.09)
    c_chrome = (0.78, 0.80, 0.82)
    c_seat   = (0.38, 0.22, 0.12)
    c_wicker = (0.74, 0.57, 0.35)
    c_brass  = (0.76, 0.60, 0.24)

    lean = math.radians(lean_deg)
    cl, sl = math.cos(lean), math.sin(lean)
    def L(x, y, z):
        return (x * cl - z * sl, y, x * sl + z * cl)

    wheel_r = 0.37
    # Front (+0.58) & Rear (-0.58) smooth swept tires, alloy rims, 12 spokes & curved coastal mudguards!
    for wy, fend_start, fend_end in ((-0.58, 0.18, 1.15), (0.58, 0.12, 1.05)):
        t_pts = [L(0.0, wy + wheel_r * math.cos(2 * math.pi * i / 28), wheel_r + wheel_r * math.sin(2 * math.pi * i / 28)) for i in range(28)]
        satin.add_swept_tube(origin, yaw, t_pts, radius=0.028, segs=10, samples_per_seg=1, color=c_tire, closed=True)
        r_rim = wheel_r - 0.028
        r_pts = [L(0.0, wy + r_rim * math.cos(2 * math.pi * i / 28), wheel_r + r_rim * math.sin(2 * math.pi * i / 28)) for i in range(28)]
        satin.add_swept_tube(origin, yaw, r_pts, radius=0.012, segs=8, samples_per_seg=1, color=c_chrome, closed=True)
        # Curved matching painted fender (mudguard) arcing cleanly over wheel top!
        f_r = wheel_r + 0.042
        f_pts = [L(0.0, wy + f_r * math.cos(math.pi * (fend_start + (fend_end - fend_start) * k / 12.0)),
                   wheel_r + f_r * math.sin(math.pi * (fend_start + (fend_end - fend_start) * k / 12.0))) for k in range(13)]
        satin.add_swept_tube(origin, yaw, f_pts, radius=0.022, segs=8, samples_per_seg=1, color=frame_color, cap=True)
        # Hub + 12 spokes
        satin.add_cyl(origin, yaw, L(-0.052, wy, wheel_r), L(0.052, wy, wheel_r), 0.020, segs=10, color=c_chrome)
        for sp in range(12):
            ang = 2.0 * math.pi * sp / 12.0
            satin.add_cyl(origin, yaw, L(0.0, wy, wheel_r), L(0.0, wy + (wheel_r - 0.032) * math.cos(ang), wheel_r + (wheel_r - 0.032) * math.sin(ang)), 0.004, segs=4, color=c_chrome, cap=False)

    # Welded step-through cruiser frame tubes
    bb = L(0, -0.06, 0.33)
    st = L(0, -0.21, 0.88)
    ht_b = L(0, 0.42, 0.72)
    ht_t = L(0, 0.38, 0.99)
    satin.add_cyl(origin, yaw, bb, st, 0.019, segs=10, color=frame_color)
    satin.add_swept_tube(origin, yaw, [bb, L(0, 0.16, 0.44), ht_b], radius=0.020, segs=10, samples_per_seg=4, color=frame_color)
    satin.add_swept_tube(origin, yaw, [L(0, -0.17, 0.74), L(0, 0.12, 0.76), ht_t], radius=0.017, segs=10, samples_per_seg=4, color=frame_color)
    satin.add_cyl(origin, yaw, ht_b, ht_t, 0.022, segs=10, color=frame_color)
    for sx in (-0.054, 0.054):
        satin.add_cyl(origin, yaw, L(sx * 0.5, -0.06, 0.33), L(sx, -0.58, wheel_r), 0.012, segs=8, color=frame_color)
        satin.add_cyl(origin, yaw, L(sx * 0.4, -0.21, 0.84), L(sx, -0.58, wheel_r), 0.011, segs=8, color=frame_color)
        satin.add_cyl(origin, yaw, L(sx * 0.5,  0.42, 0.72), L(sx,  0.58, wheel_r), 0.013, segs=8, color=frame_color)

    # Chainring, crank arms, pedals & kickstand!
    satin.add_cyl(origin, yaw, L(0.038, -0.06, 0.33), L(0.050, -0.06, 0.33), 0.105, segs=20, color=c_chrome)
    satin.add_cyl(origin, yaw, L(0.052, -0.06, 0.33), L(0.056, -0.06, 0.18), 0.011, segs=6, color=c_chrome)
    satin.add_bevel_box(origin, yaw, L(0.11, -0.06, 0.18), (0.10, 0.075, 0.026), color=c_tire, bevel=0.005)
    satin.add_cyl(origin, yaw, L(-0.052, -0.06, 0.33), L(-0.056, -0.06, 0.48), 0.011, segs=6, color=c_chrome)
    satin.add_bevel_box(origin, yaw, L(-0.11, -0.06, 0.48), (0.10, 0.075, 0.026), color=c_tire, bevel=0.005)
    satin.add_cyl(origin, yaw, L(-0.03, -0.14, 0.31), L(-0.25, -0.26, 0.01), 0.010, segs=6, color=c_tire)

    # Swept chrome cruiser handlebars, leather grips, brass bell & retro front headlamp!
    stem = L(0, 0.36, 1.13)
    satin.add_cyl(origin, yaw, ht_t, stem, 0.015, segs=10, color=c_chrome)
    for sx in (-1.0, 1.0):
        hb_pts = [stem, L(sx * 0.18, 0.38, 1.14), L(sx * 0.31, 0.32, 1.12), L(sx * 0.34, 0.18, 1.09)]
        satin.add_swept_tube(origin, yaw, hb_pts, radius=0.012, segs=8, samples_per_seg=4, color=c_chrome)
        satin.add_cyl(origin, yaw, L(sx * 0.33, 0.25, 1.105), L(sx * 0.34, 0.16, 1.085), 0.017, segs=10, color=c_seat)
    satin.add_lathe(origin, yaw, L(0.18, 0.37, 1.155), [(0.026, 0.0), (0.025, 0.014), (0.016, 0.026), (0.0, 0.029)], segs=14, color=c_brass)  # brass bell!
    satin.add_cyl(origin, yaw, L(0.0, 0.45, 0.78), L(0.0, 0.54, 0.78), 0.038, 0.044, segs=14, color=c_chrome)  # retro bullet headlamp!

    # Sculpted leather saddle + chrome rear luggage rack
    satin.add_cyl(origin, yaw, st, L(0, -0.23, 1.01), 0.014, segs=8, color=c_chrome)
    satin.add_bevel_box(origin, yaw, L(0, -0.25, 1.04), (0.20, 0.29, 0.068), color=c_seat, bevel=0.024, segs=2)
    satin.add_bevel_box(origin, yaw, L(0, -0.58, 0.82), (0.17, 0.42, 0.022), color=c_chrome, bevel=0.005)

    # Open-top beveled woven wicker basket + rolled morning paper & citrus!
    wood.add_bevel_box(origin, yaw, L(0, 0.58, 0.83), (0.32, 0.25, 0.020), color=c_wicker, bevel=0.005)
    for sx in (-0.15, 0.15):
        wood.add_bevel_box(origin, yaw, L(sx, 0.58, 0.94), (0.020, 0.25, 0.23), color=c_wicker, bevel=0.005)
    for sy in (0.465, 0.695):
        wood.add_bevel_box(origin, yaw, L(0, sy, 0.94), (0.32, 0.020, 0.23), color=c_wicker, bevel=0.005)
    for sy in (0.46, 0.70):
        wood.add_bevel_box(origin, yaw, L(0, sy, 1.055), (0.34, 0.030, 0.028), color=(0.62, 0.45, 0.26), bevel=0.008)
    satin.add_cyl(origin, yaw, L(-0.05, 0.58, 0.86), L(-0.07, 0.60, 1.18), 0.034, segs=12, color=(0.91, 0.88, 0.80))
    satin.add_lathe(origin, yaw, L(0.06, 0.56, 0.88), [(0.0, 0.0), (0.044, 0.015), (0.052, 0.045), (0.042, 0.076), (0.0, 0.088)], segs=14, color=(0.92, 0.50, 0.14))


def build_ac_unit(B, origin, yaw):
    """High-craft beveled wall-mounted AC condenser unit with concentric wire fan grille & smooth swept copper pipes."""
    metal, satin = B["metal"], B["satin"]
    c_body = (0.82, 0.81, 0.78)
    c_dark = (0.14, 0.16, 0.18)
    c_pipe = (0.78, 0.76, 0.72)
    # Bolted steel L-brackets (wall at X=0, unit faces +X)
    for py in (-0.34, 0.34):
        metal.add_bevel_box(origin, yaw, (0.025, py, -0.16), (0.045, 0.045, 0.40), color=(0.54, 0.56, 0.58), bevel=0.006)
        metal.add_bevel_box(origin, yaw, (0.21, py, -0.02), (0.42, 0.045, 0.045), color=(0.54, 0.56, 0.58), bevel=0.006)
    # Beveled sheet-metal casing (0.36m deep x 0.92m wide x 0.64m tall)
    metal.add_bevel_box(origin, yaw, (0.21, 0.0, 0.32), (0.36, 0.92, 0.64), color=c_body, bevel=0.018, segs=2)
    # Recessed dark fan cavity + 3 angled internal fan blades + 7 grille bars + outer wire ring!
    satin.add_cyl(origin, yaw, (0.382, -0.14, 0.32), (0.398, -0.14, 0.32), 0.24, segs=24, color=c_dark)
    for k in range(7):
        satin.add_bevel_box(origin, yaw, (0.402, -0.14, 0.12 + k * 0.066), (0.012, 0.48, 0.014), color=(0.68, 0.68, 0.66), bevel=0.003)
    # Smooth swept insulated refrigerant conduit looping neatly back into wall!
    p_pts = [(0.18, 0.46, 0.16), (0.20, 0.56, 0.16), (0.16, 0.58, 0.36), (0.08, 0.58, 0.58), (-0.02, 0.58, 0.62)]
    satin.add_swept_tube(origin, yaw, p_pts, radius=0.026, segs=10, samples_per_seg=4, color=c_pipe)


def build_rooftop_water_tank(B, origin, yaw):
    """Galvanized coastal rooftop water tank (Caixa d'água) on bolted steel angle trestle."""
    metal, satin = B["metal"], B["satin"]
    c_steel = (0.30, 0.35, 0.36)
    c_galv  = (0.68, 0.71, 0.73)
    for lx, ly in ((-0.58, -0.58), (0.58, -0.58), (0.58, 0.58), (-0.58, 0.58)):
        metal.add_bevel_box(origin, yaw, (lx, ly, 0.60), (0.075, 0.075, 1.20), color=c_steel, bevel=0.008)
    metal.add_bevel_box(origin, yaw, (0.0, 0.0, 1.22), (1.36, 1.36, 0.085), color=c_steel, bevel=0.010)
    metal.add_cyl(origin, yaw, (-0.58, -0.58, 0.10), (0.58, -0.58, 1.14), 0.022, segs=8, color=c_steel)
    metal.add_cyl(origin, yaw, ( 0.58, -0.58, 0.10), (-0.58, -0.58, 1.14), 0.022, segs=8, color=c_steel)
    metal.add_cyl(origin, yaw, (-0.58,  0.58, 0.10), (0.58,  0.58, 1.14), 0.022, segs=8, color=c_steel)
    # Lathed corrugated galvanized drum + conical roof lid + top vent cap
    tank_prof = [
        (0.0, 1.26), (0.66, 1.26), (0.66, 1.50), (0.69, 1.53), (0.66, 1.56),
        (0.66, 1.92), (0.69, 1.95), (0.66, 1.98), (0.66, 2.34), (0.69, 2.37),
        (0.66, 2.40), (0.65, 2.66), (0.70, 2.68), (0.14, 2.94), (0.0, 2.95),
    ]
    metal.add_lathe(origin, yaw, (0, 0, 0.0), tank_prof, segs=28, color=c_galv)
    metal.add_cyl(origin, yaw, (0.36, 0.36, 0.0), (0.36, 0.36, 1.28), 0.038, segs=10, color=c_steel)
    satin.add_swept_tube(origin, yaw, [(0.65, 0.0, 2.46), (0.80, 0.0, 2.46), (0.82, 0.0, 2.32), (0.82, 0.0, 0.0)], radius=0.025, segs=10, samples_per_seg=4, color=c_steel)


def build_solar_heater_and_antenna(B, origin, yaw):
    """Tilted rooftop vacuum-tube solar water heater + slender aluminum Yagi TV antenna."""
    metal, satin = B["metal"], B["satin"]
    c_alu = (0.74, 0.76, 0.78)
    for py in (-0.86, 0.86):
        metal.add_bevel_box(origin, yaw, (-0.54, py, 0.58), (0.05, 0.05, 1.16), color=(0.42, 0.45, 0.47), bevel=0.006)
        metal.add_bevel_box(origin, yaw, ( 0.66, py, 0.13), (0.05, 0.05, 0.26), color=(0.42, 0.45, 0.47), bevel=0.006)
        metal.add_cyl(origin, yaw, (-0.54, py, 1.12), (0.66, py, 0.22), 0.030, segs=8, color=(0.42, 0.45, 0.47))
    satin.add_cyl(origin, yaw, (-0.56, -1.00, 1.28), (-0.56, 1.00, 1.28), 0.23, segs=22, color=(0.82, 0.84, 0.85))
    for k in range(11):
        ty = -0.78 + k * (1.56 / 10.0)
        satin.add_cyl(origin, yaw, (-0.44, ty, 1.16), (0.62, ty, 0.24), 0.032, segs=10, color=(0.12, 0.18, 0.26))
    # Yagi TV antenna mast
    ax, ay = -0.72, 1.72
    metal.add_cyl(origin, yaw, (ax, ay, 0.0), (ax, ay, 2.95), 0.024, 0.017, segs=10, color=c_alu)
    metal.add_cyl(origin, yaw, (ax - 0.68, ay, 2.70), (ax + 0.76, ay, 2.70), 0.013, segs=8, color=c_alu)
    for k, ex in enumerate((-0.58, -0.26, 0.06, 0.36, 0.64)):
        half_len = 0.56 - k * 0.068
        metal.add_cyl(origin, yaw, (ax + ex, ay - half_len, 2.70), (ax + ex, ay + half_len, 2.70), 0.008, segs=6, color=c_alu)


def build_terracotta_pot_cluster(B, origin, yaw, seed=1, count=3):
    """City-scale 28-seg lathed terracotta & glazed ceramic planters with drainage saucers & sculpted broadleaf plants!"""
    clay, satin, foliage = B["clay"], B["satin"], B["foliage"]
    rng = random.Random(seed)
    # Generous city scale (H = 0.34..0.44m, dia = 0.36..0.48m!), selectable count (1, 2, or 3) to avoid clutter!
    all_pots = [
        ( 0.00,  0.00, 0.24, 0.44, (0.72, 0.40, 0.27), False),  # aged terracotta (clay PBR)
        (-0.38,  0.22, 0.18, 0.33, (0.28, 0.48, 0.48), True),   # glazed coastal teal ceramic (satin!)
        ( 0.50,  0.18, 0.19, 0.35, (0.64, 0.36, 0.25), False),  # medium weathered terracotta
    ]
    pots = all_pots[:max(1, min(3, count))]
    c_stem = enc_srgb_for_nursery((0.20, 0.38, 0.17))[:3]
    leaf_bases = [
        enc_srgb_for_nursery((0.17, 0.38, 0.16))[:3],
        enc_srgb_for_nursery((0.22, 0.45, 0.19))[:3],
    ]
    leaf_tips = [
        enc_srgb_for_nursery((0.29, 0.53, 0.23))[:3],
        enc_srgb_for_nursery((0.34, 0.57, 0.26))[:3],
    ]

    for px, py, rad, h, col, is_glazed in pots:
        bkt = satin if is_glazed else clay
        # Matching lathed drainage saucer resting on pavement
        saucer_prof = [(0.0, 0.0), (rad * 0.78, 0.0), (rad * 0.90, 0.048), (rad * 0.85, 0.052), (rad * 0.74, 0.015), (0.0, 0.015)]
        bkt.add_lathe(origin, yaw, (px, py, 0.0), saucer_prof, segs=26, color=(col[0]*0.88, col[1]*0.88, col[2]*0.88), uv_scale=2.2)
        # Lathed curved classic Mediterranean planter pot with mid-collar & thick rolled lip!
        pot_prof = [
            (0.0, 0.016), (rad * 0.68, 0.016), (rad * 0.74, h * 0.25), (rad * 0.88, h * 0.62),
            (rad * 0.96, h * 0.82), (rad * 1.08, h * 0.85), (rad * 1.10, h * 0.96),
            (rad * 1.03, h), (rad * 0.92, h), (rad * 0.88, h - 0.06),
        ]
        bkt.add_lathe(origin, yaw, (px, py, 0.0), pot_prof, segs=28, color=col, uv_scale=2.2)
        # Domed dark garden potting soil
        clay.add_lathe(origin, yaw, (px, py, h - 0.055), [(rad * 0.88, 0.0), (rad * 0.60, 0.022), (0.0, 0.032)], segs=20, color=(0.22, 0.17, 0.12))

        # Sculptural multi-stemmed broadleaf coastal potted plant (18-24 arching V-midrib leaves!)
        n_stems = 6 if rad > 0.20 else 5
        for sk in range(n_stems):
            ang = 2.0 * math.pi * sk / n_stems + rng.uniform(-0.25, 0.25)
            s_len = rng.uniform(0.18, 0.34) * (rad / 0.22)
            out_r = rng.uniform(0.06, 0.14) * (rad / 0.22)
            p0 = (px + math.cos(ang) * 0.02, py + math.sin(ang) * 0.02, h - 0.04)
            p1 = (px + math.cos(ang) * out_r * 0.55, py + math.sin(ang) * out_r * 0.55, h + s_len * 0.55)
            p2 = (px + math.cos(ang) * out_r, py + math.sin(ang) * out_r, h + s_len)
            foliage.add_swept_tube(origin, yaw, [p0, p1, p2], radius=0.011, radius_end=0.005, segs=6, samples_per_seg=3, color=c_stem, cap=False)
            # 3-4 gracefully arching midrib-folded broadleaf blades radiating from each stem!
            for lk in range(3):
                la = ang + (lk - 1) * 0.72 + rng.uniform(-0.22, 0.22)
                elev = rng.uniform(0.28, 0.72) if lk == 1 else rng.uniform(0.05, 0.42)
                l_len = rng.uniform(0.20, 0.32) * (rad / 0.22)
                l_wid = l_len * rng.uniform(0.42, 0.54)
                bp = p2 if lk == 1 else p1
                foliage.add_sculpted_leaf(origin, yaw, bp, la, elev, l_len, l_wid, arch=0.32,
                                          color_base=rng.choice(leaf_bases), color_tip=rng.choice(leaf_tips))


def build_courtyard_bistro_nook(B, origin, yaw):
    """High-craft city-scale cast-iron pedestal café table (H=0.86m, dia=1.06m) + 2 curved bent-iron/teak chairs (seat=0.50m, back=0.96m) + hollow porcelain mug & saucer!"""
    wood, satin, sign_plq = B["wood"], B["satin"], B["plaques"]
    c_tk    = (0.64, 0.47, 0.30)
    c_iron  = (0.14, 0.16, 0.18)
    c_brass = (0.72, 0.56, 0.26)
    c_porc  = (0.94, 0.92, 0.87)
    c_espr  = (0.16, 0.09, 0.05)

    # --- 1. CAST-IRON PEDESTAL CAFÉ TABLE (H = 0.86m, dia = 1.06m — rock solid 3-scroll tripod base!) ---
    # Turned cast-iron center column with molded collars
    col_prof = [
        (0.0, 0.08), (0.11, 0.08), (0.10, 0.14), (0.068, 0.18), (0.052, 0.24),
        (0.048, 0.46), (0.066, 0.50), (0.048, 0.54), (0.046, 0.74), (0.095, 0.79), (0.14, 0.818), (0.0, 0.818),
    ]
    satin.add_lathe(origin, yaw, (0, 0, 0.0), col_prof, segs=24, color=c_iron)
    # 3 gracefully scrolled cast-iron tripod legs (120 deg apart) + brass leveling feet + under-table brackets!
    for k in range(3):
        ang = 2.0 * math.pi * k / 3.0 + 0.35
        ca, sa = math.cos(ang), math.sin(ang)
        leg_pts = [
            (ca * 0.06, sa * 0.06, 0.26),
            (ca * 0.16, sa * 0.16, 0.17),
            (ca * 0.28, sa * 0.28, 0.09),
            (ca * 0.36, sa * 0.36, 0.022),
        ]
        satin.add_swept_tube(origin, yaw, leg_pts, radius=0.022, radius_end=0.015, segs=10, samples_per_seg=5, color=c_iron)
        satin.add_lathe(origin, yaw, (ca * 0.36, sa * 0.36, 0.0), [(0.032, 0.0), (0.030, 0.018), (0.020, 0.024)], segs=14, color=c_brass)
        # Under-table scroll bracket supporting perimeter steel apron
        br_pts = [(ca * 0.05, sa * 0.05, 0.65), (ca * 0.20, sa * 0.20, 0.74), (ca * 0.39, sa * 0.39, 0.815)]
        satin.add_swept_tube(origin, yaw, br_pts, radius=0.013, segs=8, samples_per_seg=4, color=c_iron)
    # Circular steel under-apron ring
    ap_pts = [(0.41 * math.cos(2 * math.pi * i / 28), 0.41 * math.sin(2 * math.pi * i / 28), 0.805) for i in range(28)]
    satin.add_swept_tube(origin, yaw, ap_pts, radius=0.015, segs=8, samples_per_seg=1, color=c_iron, closed=True)

    # Smooth 36-segment beveled solid teak tabletop (dia = 1.06m, z = 0.818..0.860) + rolled antique-brass rim band!
    top_prof = [(0.0, 0.818), (0.522, 0.818), (0.530, 0.826), (0.530, 0.852), (0.520, 0.860), (0.0, 0.860)]
    wood.add_lathe(origin, yaw, (0, 0, 0.0), top_prof, segs=36, color=c_tk, uv_scale=2.6)
    rim_prof = [(0.528, 0.822), (0.536, 0.828), (0.536, 0.852), (0.528, 0.858)]
    satin.add_lathe(origin, yaw, (0, 0, 0.0), rim_prof, segs=36, color=c_brass)

    # --- 2. HOLLOW LATHED PORCELAIN COFFEE CUP + SAUCER + ESPRESSO + SPOON (Living_Satin_Craft — ZERO stucco bump!) ---
    mx, my, mz = 0.18, 0.12, 0.860
    # Lathed curved porcelain saucer (dia = 0.19m)
    saucer_p = [(0.0, 0.0), (0.048, 0.0), (0.088, 0.015), (0.095, 0.022), (0.088, 0.024), (0.046, 0.008), (0.0, 0.008)]
    satin.add_lathe(origin, yaw, (mx, my, mz), saucer_p, segs=28, color=c_porc)
    # Lathed hollow porcelain coffee mug with real inner wall & rolled sipping lip!
    cup_p = [
        (0.0, 0.009), (0.036, 0.009), (0.046, 0.045), (0.052, 0.096), (0.054, 0.106),
        (0.049, 0.109), (0.044, 0.105), (0.041, 0.072), (0.032, 0.024), (0.0, 0.024),
    ]
    satin.add_lathe(origin, yaw, (mx, my, mz), cup_p, segs=28, color=c_porc)
    # Glossy dark espresso liquid surface inside the hollow cup!
    satin.add_lathe(origin, yaw, (mx, my, mz + 0.086), [(0.0, 0.0), (0.041, 0.0), (0.042, 0.003)], segs=22, color=c_espr)
    # Smooth Bezier-swept porcelain D-handle attached cleanly to mug side!
    h_pts = [
        (mx + 0.046, my, mz + 0.088),
        (mx + 0.080, my, mz + 0.086),
        (mx + 0.086, my, mz + 0.056),
        (mx + 0.074, my, mz + 0.032),
        (mx + 0.040, my, mz + 0.032),
    ]
    satin.add_swept_tube(origin, yaw, h_pts, radius=0.0068, segs=10, samples_per_seg=5, color=c_porc)
    # Brass teaspoon resting neatly on the saucer rim!
    satin.add_swept_tube(origin, yaw, [(mx - 0.072, my + 0.042, mz + 0.022), (mx - 0.032, my + 0.068, mz + 0.018), (mx + 0.015, my + 0.082, mz + 0.023)], radius=0.0035, segs=6, samples_per_seg=3, color=c_brass)

    # --- 3. BEVELED STACKED FOLDED 《海滨晨报》 NEWSPAPER (0.36m x 0.27m x 0.018m) ---
    satin.add_bevel_box(origin, yaw, (-0.14, -0.07, mz + 0.009), (0.36, 0.27, 0.018), color=(0.91, 0.88, 0.80), bevel=0.005, segs=2)
    sign_plq.add_quad_uv(origin, yaw, [(-0.31, -0.195, mz + 0.019), (0.03, -0.195, mz + 0.019), (0.03, 0.055, mz + 0.019), (-0.31, 0.055, mz + 0.019)], [(0.51, 0.02), (0.99, 0.02), (0.99, 0.48), (0.51, 0.48)])

    # --- 4. TWO REALISTIC 4-LEGGED COASTAL BISTRO CHAIRS (seat H=0.50m, W=0.50m, back top H=0.96m!) ---
    for cx, cy, cyaw in ((0.0, -0.84, 0.26), (0.08, 0.88, math.pi - 0.20)):
        ca, sa = math.cos(yaw), math.sin(yaw)
        co = (origin[0] + cx * ca - cy * sa, origin[1] + cx * sa + cy * ca, origin[2])
        ay = yaw + cyaw
        # Left & right continuous bent tubular steel side frames (front leg -> horizontal seat rail -> reclined backrest upright!)
        for sx in (-0.23, 0.23):
            # Continuous front leg + seat rail + gently swept backrest upright!
            f_pts = [
                (sx,  0.22, 0.012),
                (sx,  0.21, 0.24),
                (sx,  0.20, 0.46),
                (sx,  0.14, 0.485),
                (sx, -0.16, 0.485),
                (sx, -0.21, 0.54),
                (sx, -0.25, 0.76),
                (sx, -0.28, 0.96),
            ]
            satin.add_swept_tube(co, ay, f_pts, radius=0.014, segs=10, samples_per_seg=4, color=c_iron)
            # Splayed rear leg welding smoothly into seat frame!
            r_pts = [(sx, -0.27, 0.012), (sx, -0.23, 0.26), (sx, -0.18, 0.48)]
            satin.add_swept_tube(co, ay, r_pts, radius=0.014, segs=10, samples_per_seg=4, color=c_iron)
            # Foot ferrules
            for fy in (0.22, -0.27):
                satin.add_cyl(co, ay, (sx, fy, 0.0), (sx, fy, 0.022), 0.017, segs=10, color=(0.08, 0.08, 0.09))
        # Horizontal tubular cross-stretchers (front/rear under seat + lower H-brace + top arch tie)
        satin.add_cyl(co, ay, (-0.23,  0.18, 0.46), (0.23,  0.18, 0.46), 0.011, segs=8, color=c_iron)
        satin.add_cyl(co, ay, (-0.23, -0.17, 0.46), (0.23, -0.17, 0.46), 0.011, segs=8, color=c_iron)
        satin.add_cyl(co, ay, (-0.23, -0.23, 0.22), (0.23, -0.23, 0.22), 0.010, segs=8, color=c_iron)
        satin.add_cyl(co, ay, (-0.23,  0.21, 0.22), (0.23,  0.21, 0.22), 0.010, segs=8, color=c_iron)
        # 5 beveled contoured oiled-teak seat slats resting cleanly ON TOP OF the seat rails (z=0.505m)!
        for k in range(5):
            sy_slat = -0.16 + k * 0.085
            wood.add_bevel_box(co, ay, (0.0, sy_slat, 0.506), (0.49, 0.068, 0.024), color=c_tk, bevel=0.006, segs=2, uv_scale=2.4)
        # 2 ergonomic beveled teak backrest slats mounted squarely on the FRONT (+Y) face of the reclined backrest uprights!
        for bz, by in ((0.73, -0.232), (0.89, -0.258)):
            wood.add_bevel_box(co, ay, (0.0, by, bz), (0.49, 0.024, 0.115), color=c_tk, bevel=0.007, segs=2, uv_scale=2.4, tilt_x=0.14)


def build_wall_meter_and_hose(B, origin, yaw):
    """High-craft beveled wall utility meter cabinet with glass dial & clamped conduits + cast-iron hose saddle, brass faucet & smooth swept rubber garden hose!"""
    metal, satin, glass = B["metal"], B["satin"], B["glass"]
    c_galv  = (0.64, 0.67, 0.67)
    c_dark  = (0.22, 0.24, 0.26)
    c_brass = (0.74, 0.58, 0.24)
    c_hose  = (0.16, 0.36, 0.34)
    c_iron  = (0.14, 0.16, 0.18)

    # --- 1. BEVELED GALVANIZED WALL METER CABINET (0.56m W x 0.74m H x 0.24m D, z=1.24..1.98m, flush at X=0!) ---
    metal.add_bevel_box(origin, yaw, (0.12, 0.0, 1.61), (0.24, 0.56, 0.74), color=c_galv, bevel=0.014, segs=2)
    # Sloped overhanging weather hood + 4 wall-bolted corner mounting ears!
    metal.add_bevel_box(origin, yaw, (0.14, 0.0, 1.995), (0.29, 0.60, 0.036), color=(0.56, 0.59, 0.60), bevel=0.008, segs=2, tilt_y=0.10)
    for ey in (-0.31, 0.31):
        for ez in (1.34, 1.88):
            metal.add_bevel_box(origin, yaw, (0.015, ey, ez), (0.024, 0.065, 0.065), color=(0.48, 0.50, 0.52), bevel=0.004)
    # Recessed hinged front door border + left hinge barrels + brass padlock latch
    metal.add_bevel_box(origin, yaw, (0.242, 0.0, 1.61), (0.018, 0.48, 0.64), color=(0.58, 0.61, 0.62), bevel=0.008, segs=2)
    for hz in (1.42, 1.80):
        satin.add_cyl(origin, yaw, (0.248, -0.25, hz - 0.03), (0.248, -0.25, hz + 0.03), 0.012, segs=10, color=c_dark)
    satin.add_bevel_box(origin, yaw, (0.258, 0.21, 1.61), (0.028, 0.038, 0.11), color=c_brass, bevel=0.006)
    # Recessed circular kWh inspection window (dark recessed dial chamber + white kWh meter register + glass pane!)
    satin.add_cyl(origin, yaw, (0.244, 0.0, 1.72), (0.256, 0.0, 1.72), 0.095, segs=22, color=c_dark)
    satin.add_bevel_box(origin, yaw, (0.257, 0.0, 1.73), (0.006, 0.10, 0.036), color=(0.90, 0.90, 0.86), bevel=0.002)
    glass.add_cyl(origin, yaw, (0.258, 0.0, 1.72), (0.262, 0.0, 1.72), 0.088, segs=20, color=(0.86, 0.92, 0.92))

    # Clamped galvanized conduit pipes with wall saddle straps!
    for dy in (-0.14, 0.14):
        metal.add_cyl(origin, yaw, (0.055, dy, 0.0), (0.055, dy, 1.26), 0.022, segs=12, color=(0.52, 0.55, 0.56))
        for cz in (0.35, 0.90):
            satin.add_bevel_box(origin, yaw, (0.048, dy, cz), (0.055, 0.075, 0.026), color=c_dark, bevel=0.004)
    metal.add_cyl(origin, yaw, (0.055, 0.0, 1.98), (0.055, 0.0, 3.65), 0.024, segs=12, color=(0.52, 0.55, 0.56))
    for cz in (2.45, 3.15):
        satin.add_bevel_box(origin, yaw, (0.048, 0.0, cz), (0.058, 0.082, 0.026), color=c_dark, bevel=0.004)

    # --- 2. BRASS WALL FAUCET + CAST-IRON HOSE SADDLE + SMOOTH SPLINE-SWEPT RUBBER HOSE + BRASS NOZZLE! ---
    # Brass bibcock faucet mounted cleanly at y = 0.56, z = 0.86m
    fy, fz = 0.54, 0.86
    satin.add_lathe(origin, yaw, (0.0, fy, fz), [(0.046, 0.0), (0.042, 0.018), (0.020, 0.024), (0.018, 0.14)], segs=16, color=c_brass, axis='X')
    satin.add_swept_tube(origin, yaw, [(0.13, fy, fz), (0.17, fy, fz - 0.01), (0.19, fy, fz - 0.06)], radius=0.016, segs=10, samples_per_seg=4, color=c_brass)
    satin.add_cyl(origin, yaw, (0.11, fy, fz + 0.01), (0.11, fy, fz + 0.075), 0.011, segs=10, color=c_brass)
    # Red cast-iron cross-wheel tap handle on top of valve stem!
    w_pts = [(0.11 + 0.042 * math.cos(2 * math.pi * i / 16), fy + 0.042 * math.sin(2 * math.pi * i / 16), fz + 0.078) for i in range(16)]
    satin.add_swept_tube(origin, yaw, w_pts, radius=0.008, segs=8, samples_per_seg=1, color=(0.66, 0.18, 0.15), closed=True)
    satin.add_cyl(origin, yaw, (0.07, fy, fz + 0.078), (0.15, fy, fz + 0.078), 0.007, segs=6, color=(0.66, 0.18, 0.15))
    satin.add_cyl(origin, yaw, (0.11, fy - 0.04, fz + 0.078), (0.11, fy + 0.04, fz + 0.078), 0.007, segs=6, color=(0.66, 0.18, 0.15))

    # Curved semicircular cast-iron hose saddle hanger bolted cleanly at y = 0.94, z = 1.24m!
    hy, hz = 0.96, 1.22
    satin.add_bevel_box(origin, yaw, (0.018, hy, hz - 0.04), (0.028, 0.24, 0.26), color=c_iron, bevel=0.006)
    sad_pts = [(0.10, hy + 0.15 * math.cos(math.pi * k / 10.0), hz + 0.11 * math.sin(math.pi * k / 10.0)) for k in range(11)]
    satin.add_swept_tube(origin, yaw, sad_pts, radius=0.028, segs=10, samples_per_seg=2, color=c_iron)
    # Curved front retaining lip so the coiled hose rests securely inside the cast-iron saddle!
    lip_pts = [(0.19, hy + 0.15 * math.cos(math.pi * k / 10.0), hz + 0.02 + 0.12 * math.sin(math.pi * k / 10.0)) for k in range(11)]
    satin.add_swept_tube(origin, yaw, lip_pts, radius=0.014, segs=8, samples_per_seg=2, color=c_iron)

    # Smooth continuous 3D rubber hose: Catmull-Rom hanging U-loop from brass faucet -> 4.35 lush teardrop loops -> brass nozzle!
    from living_craft_kit import _catmull_rom
    lead_ctrl = [
        (0.19, fy, fz - 0.055),
        (0.19, fy + 0.02, fz - 0.16),
        (0.18, fy + 0.10, fz - 0.22),
        (0.15, hy - 0.22, fz - 0.16),
        (0.12, hy - 0.24, hz - 0.02),
    ]
    hose_pts = [(p.x, p.y, p.z) for p in _catmull_rom(lead_ctrl, samples_per_seg=6)]
    n_turns = 4.35
    steps_per_turn = 26
    total_steps = int(n_turns * steps_per_turn)
    for i in range(total_steps + 1):
        u = i / steps_per_turn
        ang = math.pi * 0.90 - 2.0 * math.pi * u  # smoothly meets lead-in tangent on left side of saddle!
        rx = 0.068 + 0.022 * u + 0.008 * math.sin(ang * 2.0)
        ry_r = 0.225 + 0.009 * math.sin(u * 2.1)
        rz_r = 0.265 if math.sin(ang) < 0 else 0.165
        py_h = hy + ry_r * math.cos(ang)
        pz_h = hz - 0.04 + rz_r * math.sin(ang)
        hose_pts.append((rx, py_h, pz_h))
    # Smooth hanging tail curve down to lathed brass spray nozzle
    lp = hose_pts[-1]
    tail_ctrl = [lp, (lp[0] + 0.015, lp[1] + 0.02, lp[2] - 0.06), (lp[0] + 0.02, lp[1] + 0.025, lp[2] - 0.16)]
    hose_pts.extend([(p.x, p.y, p.z) for p in _catmull_rom(tail_ctrl, samples_per_seg=4)[1:]])
    noz_p = hose_pts[-1]
    satin.add_swept_tube(origin, yaw, hose_pts, radius=0.015, segs=12, samples_per_seg=1, color=c_hose)
    satin.add_lathe(origin, yaw, noz_p, [(0.020, 0.0), (0.022, -0.02), (0.014, -0.08), (0.018, -0.10), (0.012, -0.125)], segs=14, color=c_brass)


def build_wall_mailboxes(B, origin, yaw, on_post=False):
    """Beveled brushed-aluminum 4-unit apartment letterboxes with envelopes peeking out."""
    metal, satin = B["metal"], B["satin"]
    if on_post:
        metal.add_cyl(origin, yaw, (0.09, 0.0, 0.0), (0.09, 0.0, 1.24), 0.036, segs=14, color=(0.16, 0.18, 0.20))
        metal.add_bevel_box(origin, yaw, (0.09, 0.0, 0.025), (0.20, 0.20, 0.05), color=(0.14, 0.16, 0.18), bevel=0.008)
    metal.add_bevel_box(origin, yaw, (0.10, 0.0, 1.44), (0.19, 0.62, 0.50), color=(0.68, 0.71, 0.73), bevel=0.012, segs=2)
    for r in range(2):
        for c in range(2):
            py = -0.15 + c * 0.30
            pz = 1.32 + r * 0.24
            satin.add_bevel_box(origin, yaw, (0.198, py, pz + 0.065), (0.014, 0.22, 0.026), color=(0.18, 0.20, 0.22), bevel=0.003)
            satin.add_cyl(origin, yaw, (0.194, py + 0.08, pz - 0.02), (0.206, py + 0.08, pz - 0.02), 0.013, segs=10, color=(0.72, 0.58, 0.26))
    satin.add_bevel_box(origin, yaw, (0.235, -0.15, 1.62), (0.09, 0.16, 0.010), color=(0.94, 0.91, 0.84), bevel=0.002, tilt_y=0.14)
    satin.add_bevel_box(origin, yaw, (0.226,  0.15, 1.38), (0.07, 0.14, 0.010), color=(0.92, 0.88, 0.78), bevel=0.002, tilt_y=-0.10)


def build_milk_crate(B, origin, yaw):
    """City-scale beveled wooden milk delivery crate (0.42x0.42x0.30m) with 4 lathed creamy glass milk bottles!"""
    wood, satin, glass = B["wood"], B["satin"], B["glass"]
    c_cr = (0.64, 0.48, 0.31)
    # Beveled slatted hardwood crate with corner posts & bottle dividers
    wood.add_bevel_box(origin, yaw, (0, 0, 0.018), (0.42, 0.42, 0.028), color=c_cr, bevel=0.005)
    for cx in (-0.19, 0.19):
        for cy in (-0.19, 0.19):
            wood.add_bevel_box(origin, yaw, (cx, cy, 0.145), (0.034, 0.034, 0.27), color=(0.56, 0.41, 0.26), bevel=0.005)
    for sx in (-0.20, 0.20):
        for sz in (0.08, 0.22):
            wood.add_bevel_box(origin, yaw, (sx, 0, sz), (0.022, 0.42, 0.092), color=c_cr, bevel=0.005, uv_scale=2.2)
    for sy in (-0.20, 0.20):
        for sz in (0.08, 0.22):
            wood.add_bevel_box(origin, yaw, (0, sy, sz), (0.42, 0.022, 0.092), color=c_cr, bevel=0.005, uv_scale=2.2)
    wood.add_bevel_box(origin, yaw, (0, 0, 0.15), (0.38, 0.014, 0.14), color=c_cr, bevel=0.003)
    wood.add_bevel_box(origin, yaw, (0, 0, 0.15), (0.014, 0.38, 0.14), color=c_cr, bevel=0.003)

    # 4 smooth 24-segment lathed milk bottles (creamy satin milk body + clear glass shoulder/neck + crimped foil cap!)
    milk_prof = [(0.0, 0.032), (0.050, 0.032), (0.053, 0.05), (0.053, 0.21), (0.048, 0.25), (0.0, 0.25)]
    neck_prof = [(0.050, 0.245), (0.032, 0.295), (0.028, 0.335), (0.032, 0.345), (0.025, 0.348)]
    cap_prof  = [(0.031, 0.332), (0.033, 0.348), (0.028, 0.362), (0.0, 0.362)]
    for bx in (-0.095, 0.095):
        for by in (-0.095, 0.095):
            satin.add_lathe(origin, yaw, (bx, by, 0.0), milk_prof, segs=22, color=(0.95, 0.94, 0.89))
            glass.add_lathe(origin, yaw, (bx, by, 0.0), neck_prof, segs=20, color=(0.92, 0.95, 0.94))
            satin.add_lathe(origin, yaw, (bx, by, 0.0), cap_prof, segs=18, color=(0.82, 0.85, 0.88))


def build_wall_vine_trellis(B, origin, yaw, length=3.8, height=3.2, seed=1, colliders=None):
    """Beveled stone planter trough + beveled cedar trellis + sinuous climbing woody vines & sculpted 3D leaves!"""
    wood, clay, foliage = B["wood"], B["clay"], B["foliage"]
    c_stone = (0.83, 0.80, 0.74)
    c_cope  = (0.76, 0.73, 0.67)
    c_wood  = (0.56, 0.41, 0.26)
    c_stem  = (0.32, 0.24, 0.16)
    depth = 0.66
    clay.add_bevel_box(origin, yaw, (depth * 0.5, 0.0, 0.24), (depth, length, 0.48), color=c_stone, bevel=0.016, segs=2, uv_scale=1.0)
    clay.add_bevel_box(origin, yaw, (depth * 0.52, 0.0, 0.50), (depth + 0.07, length + 0.07, 0.06), color=c_cope, bevel=0.014, segs=2, uv_scale=1.0)
    clay.add_bevel_box(origin, yaw, (depth * 0.46, 0.0, 0.47), (depth - 0.14, length - 0.14, 0.06), color=(0.23, 0.18, 0.13), bevel=0.005)

    # Beveled cedar wall trellis
    n_vert = max(4, int(round(length / 0.72)) + 1)
    for k in range(n_vert):
        py = -length * 0.44 + k * (length * 0.88 / max(1, n_vert - 1))
        wood.add_bevel_box(origin, yaw, (0.065, py, 0.48 + height * 0.5), (0.04, 0.045, height), color=c_wood, bevel=0.006, uv_scale=2.0)
    for k in range(6):
        pz = 0.84 + k * ((height - 0.48) / 5.0)
        wood.add_bevel_box(origin, yaw, (0.09, 0.0, pz), (0.028, length * 0.90, 0.036), color=c_wood, bevel=0.005, uv_scale=2.0)

    rng = random.Random(seed)
    leaf_bases = [
        enc_srgb_for_nursery((0.16, 0.36, 0.16))[:3],
        enc_srgb_for_nursery((0.20, 0.42, 0.18))[:3],
    ]
    leaf_tips = [
        enc_srgb_for_nursery((0.26, 0.49, 0.22))[:3],
        enc_srgb_for_nursery((0.32, 0.54, 0.25))[:3],
    ]
    bloom_col = enc_srgb_for_nursery((0.86, 0.44, 0.46))[:3]

    # Lush sculpted broadleaf sprays along trough soil base (thriving coastal greenery!)
    n_tufts = max(18, int(round(length * 5.2)))
    for k in range(n_tufts):
        ty = -length * 0.44 + k * (length * 0.88 / max(1, n_tufts - 1)) + rng.uniform(-0.06, 0.06)
        tx = rng.uniform(0.18, 0.50)
        tz = rng.uniform(0.50, 0.68)
        for bk in range(6):
            ang = rng.uniform(-1.35, 1.35)
            foliage.add_sculpted_leaf(origin, yaw, (tx, ty, tz), ang, rng.uniform(0.05, 0.65),
                                      rng.uniform(0.20, 0.30), rng.uniform(0.10, 0.15), arch=0.30,
                                      color_base=rng.choice(leaf_bases), color_tip=rng.choice(leaf_tips))

    # 7 sinuous spline-swept woody climbing vine stems + lush sculpted leaves & coastal bougainvillea sprays!
    for runner in range(7):
        y_cur = -length * 0.41 + runner * (length * 0.136) + rng.uniform(-0.12, 0.12)
        h_target = rng.uniform(height * 0.62, height * 0.98)
        drift = rng.uniform(-0.30, 0.30)
        ctrl = []
        for s in range(10):
            t = s / 9.0
            zn = 0.48 + t * h_target
            yn = max(-length * 0.45, min(length * 0.45, y_cur + drift * t + math.sin(t * 6.5 + runner * 1.8) * 0.20))
            xn = 0.11 + 0.04 * math.sin(t * 8.0 + runner)
            ctrl.append((xn, yn, zn))
        wood.add_swept_tube(origin, yaw, ctrl, radius=0.016, radius_end=0.005, segs=6, samples_per_seg=3, color=c_stem, cap=False)
        for s in range(1, len(ctrl)):
            xn, yn, zn = ctrl[s]
            n_l = 7 if s < 7 else 5
            for lk in range(n_l):
                ang = rng.uniform(-1.40, 1.40)
                foliage.add_sculpted_leaf(origin, yaw, (xn + 0.025, yn + rng.uniform(-0.07, 0.07), zn + rng.uniform(-0.06, 0.06)),
                                          ang, rng.uniform(-0.25, 0.58), rng.uniform(0.14, 0.22), rng.uniform(0.08, 0.125), arch=0.28,
                                          color_base=rng.choice(leaf_bases), color_tip=rng.choice(leaf_tips))
            if s >= 3 and rng.random() < 0.48:
                for bk in range(3):
                    foliage.add_sculpted_leaf(origin, yaw, (xn + 0.06, yn + rng.uniform(-0.06, 0.06), zn + rng.uniform(-0.02, 0.06)),
                                              rng.uniform(-1.2, 1.2), rng.uniform(-0.1, 0.48), 0.105, 0.068, arch=0.22,
                                              color_base=bloom_col, color_tip=(min(1.0, bloom_col[0]*1.08), bloom_col[1]*1.06, bloom_col[2]*1.06))

    if colliders is not None:
        ca_y, sa_y = math.cos(yaw), math.sin(yaw)
        wx_c = origin[0] + (depth * 0.5) * ca_y
        wn_c = origin[1] + (depth * 0.5) * sa_y
        colliders.append({"name": "WallPlanter", "x": round(wx_c, 2), "z": round(-wn_c, 2), "sx": round(depth + 0.08, 2), "sz": round(length + 0.06, 2), "sy": 0.95, "yaw": yaw})


def build_wall_gooseneck_lantern(B, origin, yaw):
    """Smooth spline-swept cast-iron gooseneck coastal wall lamp + lathed enamel shade & frosted globe."""
    satin, glass = B["satin"], B["glass"]
    c_iron = (0.14, 0.17, 0.19)
    satin.add_lathe(origin, yaw, (0.0, 0.0, 0.0), [(0.10, 0.0), (0.09, 0.025), (0.04, 0.035)], segs=18, color=c_iron, axis='X')
    arm_pts = [(0.02, 0.0, 0.0), (0.18, 0.0, 0.14), (0.38, 0.0, 0.21), (0.54, 0.0, 0.16), (0.60, 0.0, 0.03)]
    satin.add_swept_tube(origin, yaw, arm_pts, radius=0.016, segs=10, samples_per_seg=4, color=c_iron)
    shade_prof = [(0.035, 0.03), (0.06, 0.0), (0.19, -0.09), (0.21, -0.105), (0.19, -0.11), (0.05, -0.02)]
    satin.add_lathe(origin, yaw, (0.60, 0.0, 0.0), shade_prof, segs=24, color=(0.15, 0.24, 0.25))
    glass.add_lathe(origin, yaw, (0.60, 0.0, -0.06), [(0.048, 0.0), (0.072, -0.05), (0.066, -0.11), (0.038, -0.145), (0.0, -0.155)], segs=18, color=(0.98, 0.95, 0.84))


def build_folding_drying_rack(B, origin, yaw):
    """City-scale beveled wooden folding coastal drying rack (H=1.34m, W=1.24m matching 折叠晾架·条纹浴巾!) with smooth-draped towels."""
    wood, satin, cloth = B["wood"], B["satin"], B["cloth"]
    c_wd = (0.66, 0.50, 0.34)
    c_br = (0.72, 0.58, 0.26)
    # Beveled hardwood A-frame legs + brass pivot hinge pins + spreaders
    for sy in (-0.56, 0.56):
        wood.add_cyl(origin, yaw, (-0.38, sy, 0.0), ( 0.32, sy, 1.32), 0.019, segs=10, color=c_wd)
        wood.add_cyl(origin, yaw, ( 0.38, sy, 0.0), (-0.32, sy, 1.32), 0.019, segs=10, color=c_wd)
        satin.add_cyl(origin, yaw, (0.0, sy - 0.03, 0.72), (0.0, sy + 0.03, 0.72), 0.014, segs=10, color=c_br)
        wood.add_cyl(origin, yaw, (-0.28, sy, 0.32), (0.28, sy, 0.32), 0.013, segs=8, color=c_wd)
    for rx, rz in ((-0.30, 1.28), (-0.15, 1.31), (0.0, 1.33), (0.15, 1.31), (0.30, 1.28), (-0.19, 0.94), (0.19, 0.94)):
        wood.add_cyl(origin, yaw, (rx, -0.62, rz), (rx, 0.62, rz), 0.013, segs=10, color=c_wd)

    # Smooth subdivided draped cotton bath towels wrapping softly over the top wooden dowels!
    for bar_x, bar_z, y0, y1, drop_h, t_col in (
        (-0.30, 1.28, -0.46, 0.16, 0.62, (0.91, 0.88, 0.81)),
        ( 0.30, 1.28, -0.10, 0.48, 0.54, (0.64, 0.74, 0.81)),
    ):
        # 5x6 smooth draped cloth mesh wrapping smoothly across the dowel top (u along Y, v from -1 -> 0 crown -> +1)
        ny_s = 6
        profile_xz = [
            (-0.048, -drop_h), (-0.038, -drop_h * 0.55), (-0.026, -0.08),
            (-0.018, 0.008), (0.0, 0.020), (0.018, 0.008),
            ( 0.026, -0.08), ( 0.038, -drop_h * 0.55), ( 0.048, -drop_h),
        ]
        # UV.y = 0 at top bar crown (becomes 1.0 after glTF V-flip -> pinned!), 0.55 at bottom hem (gentle breeze!)
        v_uvs = [0.55, 0.28, 0.05, 0.0, 0.0, 0.0, 0.05, 0.28, 0.55]
        verts = []
        for ip, (dx_p, dz_p) in enumerate(profile_xz):
            row = []
            for iy in range(ny_s + 1):
                uf = iy / ny_s
                ly = y0 + uf * (y1 - y0)
                ripple = 0.012 * math.sin(uf * math.pi * 3.0) * v_uvs[ip]
                pt = (bar_x + dx_p + ripple, ly, bar_z + dz_p)
                row.append(cloth.bm.verts.new(cloth._xform(pt, origin, yaw)))
            verts.append(row)
        c4 = enc_col(t_col)
        for ip in range(len(profile_xz) - 1):
            for iy in range(ny_s):
                f = cloth.bm.faces.new((verts[ip][iy], verts[ip][iy + 1], verts[ip + 1][iy + 1], verts[ip + 1][iy]))
                f.smooth = True
                uvs = [(iy / ny_s, v_uvs[ip]), ((iy + 1) / ny_s, v_uvs[ip]), ((iy + 1) / ny_s, v_uvs[ip + 1]), (iy / ny_s, v_uvs[ip + 1])]
                for li, l in enumerate(f.loops):
                    l[cloth.uv].uv = uvs[li]
                    if cloth.col:
                        l[cloth.col] = c4


def build_roof_catenary_wire(B, p_start, p_end, sag=0.42):
    """Slender coastal overhead utility wire linking building eaves."""
    metal = B["metal"]
    p0, p1 = Vector(p_start), Vector(p_end)
    for xp in (p0, p1):
        metal.add_cyl((xp.x, xp.y, xp.z), 0.0, (0, 0, -0.05), (0, 0, 0.12), 0.018, segs=8, color=(0.24, 0.26, 0.28))
    pts = []
    for i in range(13):
        t = i / 12.0
        a = p0.lerp(p1, t)
        a.z -= sag * 4.0 * t * (1.0 - t)
        pts.append(a)
    metal.add_swept_tube((0, 0, 0), 0.0, pts, radius=0.006, segs=6, samples_per_seg=1, color=(0.18, 0.20, 0.22), cap=False)


def finalize_bucket(col, root, bucket, mat, recalc=False):
    if len(bucket.bm.faces) == 0:
        bucket.bm.free()
        return None
    if recalc:
        bmesh.ops.recalc_face_normals(bucket.bm, faces=bucket.bm.faces)
    mesh = bpy.data.meshes.new(bucket.name)
    bucket.bm.to_mesh(mesh)
    bucket.bm.free()
    mesh.materials.append(mat)
    if bucket.col and mesh.color_attributes:
        mesh.color_attributes.active_color_index = 0
        mesh.color_attributes.render_color_index = 0
    obj = bpy.data.objects.new(bucket.name, mesh)
    col.objects.link(obj)
    obj.parent = root
    return obj


def make_materials():
    mats = {}
    def pbr(name, linear_color, metallic=0.0, roughness=0.68, wire_vcol=True):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        if wire_vcol:
            vc = nt.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = "Col"
            nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
        else:
            bsdf.inputs["Base Color"].default_value = (*linear_color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        mats[name] = m
        return m

    pbr("Living_Metal",      (0.5, 0.5, 0.5), 0.35, 0.50, wire_vcol=True)
    pbr("Living_Wood",       (0.6, 0.45, 0.3), 0.0, 0.72, wire_vcol=True)
    pbr("Living_PlasterClay",(0.75, 0.70, 0.62), 0.0, 0.80, wire_vcol=True)
    pbr("Living_Satin",      (0.85, 0.85, 0.85), 0.15, 0.28, wire_vcol=True)
    pbr("Living_Cloth",      (0.88, 0.86, 0.82), 0.0, 0.90, wire_vcol=True)
    pbr("Living_Glass",      (0.82, 0.90, 0.90), 0.0, 0.12, wire_vcol=True)
    pbr("Living_Foliage",    (0.24, 0.46, 0.24), 0.0, 0.76, wire_vcol=True)
    pbr("Living_Sign_Notice",(0.9, 0.9, 0.85), 0.0, 0.35, wire_vcol=False)
    pbr("Living_Sign_Bus",   (0.9, 0.9, 0.85), 0.0, 0.30, wire_vcol=False)
    pbr("Living_Sign_Plaque",(0.9, 0.9, 0.85), 0.0, 0.35, wire_vcol=False)
    pbr("Living_Sign_District",(0.9, 0.9, 0.85), 0.0, 0.34, wire_vcol=False)
    return mats


def main():
    wx1, road_yaw = sample_west_wall()
    find_open_roof_spot = build_roof_safety_probe()

    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = bpy.data.collections.new("LivingCitySample")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("LivingCitySampleRoot", None)
    col.objects.link(root)

    mats = make_materials()
    B = {
        "metal":    CraftBucket("Living_Metal_PBR",       with_vcol=True),
        "wood":     CraftBucket("Living_Wood_PBR",        with_vcol=True),
        "clay":     CraftBucket("Living_PlasterClay_PBR", with_vcol=True),
        "satin":    CraftBucket("Living_Satin_Craft",     with_vcol=True),
        "cloth":    CraftBucket("Living_Cloth_Sway",      with_vcol=True),
        "glass":    CraftBucket("Living_Glass_Frosted",   with_vcol=True),
        "foliage":  CraftBucket("Living_Foliage",         with_vcol=True),
        "notice":   CraftBucket("Living_Sign_Noticeboard",with_vcol=False),
        "busmap":   CraftBucket("Living_Sign_BusMap",     with_vcol=False),
        "plaques":  CraftBucket("Living_Sign_Plaques",    with_vcol=False),
        "district": CraftBucket("Living_Sign_District",   with_vcol=False),
    }
    colliders = []

    # =========================================================================
    # SAMPLE ZONE 1: WEST RIVERSIDE BOULEVARD & APARTMENT ROW (n in [328, 366])
    # =========================================================================
    n_bus = 353.8
    yaw_bus = road_yaw(n_bus)
    build_bus_stop_shelter(B, (wx1(n_bus) - 11.45, n_bus, GROUND_Y), yaw_bus, colliders)
    build_noticeboard(B, (-36.9, 349.1, GROUND_Y), yaw_bus - 0.16, colliders)
    build_postbox(B, (wx1(349.4) - 10.65, 349.4, GROUND_Y), yaw_bus, colliders)
    build_fire_hydrant(B, (wx1(343.2) - 9.75, 343.2, GROUND_Y), yaw_bus)
    build_utility_box(B, (-46.8, 333.2, GROUND_Y), -math.pi * 0.5, colliders)

    build_vintage_bicycle(B, (wx1(357.2) - 11.2, 357.2, GROUND_Y), yaw_bus + 0.35, frame_color=(0.16, 0.30, 0.32), lean_deg=10.0)
    build_vintage_bicycle(B, (-44.6, 348.7, GROUND_Y), 1.48, frame_color=(0.48, 0.20, 0.18), lean_deg=-8.0)

    build_wall_mailboxes(B, (-44.1, 348.7, GROUND_Y), math.pi * 0.5)
    build_terracotta_pot_cluster(B, (-44.8, 349.6, GROUND_Y), 0.4, seed=11)
    build_terracotta_pot_cluster(B, (-44.2, 334.0, GROUND_Y), 1.2, seed=12)
    build_ac_unit(B, (-46.2, 348.7, GROUND_Y + 2.65), math.pi * 0.5)
    build_ac_unit(B, (-47.8, 333.6, GROUND_Y + 2.55), -math.pi * 0.5)

    # Ortho-verified open concrete rooftop skyline (ZERO pergola/skylight overlap!)
    build_rooftop_water_tank(B, (-56.2, 336.8, 8.77), 0.10)
    build_solar_heater_and_antenna(B, (-48.2, 344.8, 8.77), 0.05)
    build_rooftop_water_tank(B, (-56.4, 353.0, 9.26), -0.08)
    build_solar_heater_and_antenna(B, (-56.2, 362.5, 9.26), 0.0)
    build_rooftop_water_tank(B, (-52.8, 319.5, 10.07), 0.0)

    # =========================================================================
    # SAMPLE ZONE 2: CENTER ISLAND QUIET RESIDENTIAL BACK-ALLEY ("水岸内巷")
    # =========================================================================
    def xw_peach(n_val: float) -> float:
        return 6.593 + 0.10538 * (n_val - 321.077)
    yaw_w = -0.1050

    def xe_33(n_val: float) -> float:
        return 15.690 + 0.08824 * (n_val - 331.000)
    yaw_e = math.pi - 0.0880

    # --- A. WEST BLANK PEACH BACK-WALL (水阶南·冰橙, flush at xw_peach(n), yaw_w!) ---
    for dn_p in (321.45, 344.15):
        B["metal"].add_cyl((xw_peach(dn_p) + 0.04, dn_p, GROUND_Y), 0.0, (0, 0, 0.0), (0, 0, 10.6), 0.046, segs=14, color=(0.56, 0.59, 0.61))
    n_plq = 323.8
    B["metal"].add_bevel_box((xw_peach(n_plq), n_plq, GROUND_Y + 2.68), yaw_w, (0.02, 0.0, 0.0), (0.036, 0.78, 0.36), color=(0.12, 0.22, 0.36), bevel=0.006)
    B["plaques"].add_quad_uv((xw_peach(n_plq), n_plq, GROUND_Y + 2.68), yaw_w, [(0.042, -0.37, -0.16), (0.042, 0.37, -0.16), (0.042, 0.37, 0.16), (0.042, -0.37, 0.16)], [(0.02, 0.52), (0.48, 0.52), (0.48, 0.98), (0.02, 0.98)])

    build_wall_vine_trellis(B, (xw_peach(327.8), 327.8, GROUND_Y), yaw_w, length=3.8, height=3.3, seed=301, colliders=colliders)
    build_wall_vine_trellis(B, (xw_peach(340.0), 340.0, GROUND_Y), yaw_w, length=4.2, height=3.5, seed=302, colliders=colliders)
    build_wall_meter_and_hose(B, (xw_peach(331.2), 331.2, GROUND_Y), yaw_w)
    build_courtyard_bistro_nook(B, (xw_peach(334.8) + 1.25, 334.8, GROUND_Y), yaw_w + 0.08)
    build_vintage_bicycle(B, (xw_peach(324.4) + 0.58, 324.4, GROUND_Y), yaw_w + 0.06, frame_color=(0.24, 0.36, 0.28), lean_deg=10.0)
    build_terracotta_pot_cluster(B, (xw_peach(337.1) + 0.50, 337.1, GROUND_Y), yaw_w + 0.3, seed=21, count=2)
    build_ac_unit(B, (xw_peach(332.6), 332.6, GROUND_Y + 3.65), yaw_w)
    build_ac_unit(B, (xw_peach(342.8), 342.8, GROUND_Y + 3.65), yaw_w)
    build_wall_gooseneck_lantern(B, (xw_peach(324.4), 324.4, GROUND_Y + 3.35), yaw_w)
    build_wall_gooseneck_lantern(B, (xw_peach(335.0), 335.0, GROUND_Y + 3.35), yaw_w)

    # --- B. EAST WINDOWED YELLOW WALL (33·街屋 already has native blue-grey corner downspouts — zero duplicates!) ---
    build_ac_unit(B, (xe_33(331.6), 331.6, GROUND_Y + 3.45), yaw_e)
    build_ac_unit(B, (xe_33(348.5), 348.5, GROUND_Y + 3.45), yaw_e)
    build_wall_gooseneck_lantern(B, (xe_33(331.8), 331.8, GROUND_Y + 3.15), yaw_e)
    build_wall_gooseneck_lantern(B, (xe_33(348.2), 348.2, GROUND_Y + 3.15), yaw_e)
    build_wall_mailboxes(B, (xe_33(331.32), 331.32, GROUND_Y), yaw_e, on_post=False)
    build_milk_crate(B, (xe_33(331.38) - 0.48, 331.38, GROUND_Y), yaw_e + 0.14)
    build_terracotta_pot_cluster(B, (xe_33(335.6) - 0.55, 335.6, GROUND_Y), yaw_e + 0.4, seed=22, count=1)
    build_vintage_bicycle(B, (xe_33(338.8) - 0.66, 338.8, GROUND_Y), yaw_e - 0.10, frame_color=(0.30, 0.34, 0.44), lean_deg=9.0)
    build_folding_drying_rack(B, (xe_33(345.6) - 0.96, 345.6, GROUND_Y), yaw_e + 0.12)

    # --- C. ORTHO-VERIFIED ROOFTOPS FOR BENCHMARK ZONE 2 ---
    build_rooftop_water_tank(B, (18.8, 314.5, 9.79), 0.0)
    build_solar_heater_and_antenna(B, (21.5, 338.8, 10.10), 0.25)
    build_rooftop_water_tank(B, (18.8, 333.2, 10.10), -0.1)
    build_rooftop_water_tank(B, (4.8, 334.0, 13.26), 0.0)

    # =========================================================================
    # DISTRICT 3: SOUTH COAST SEAWALL, FERRY QUAY & SEASIDE CINEMA (n = 171..208)
    #   Context: Harbor ferry pier + seaside flower/ice-cream front + retro 07 Cinema!
    # =========================================================================
    # A. Ferry Pier East Seawall: 3 Harbor Bollards + Mooring Rope, Lifebuoy Stand & Ferry Tide Board
    build_harbor_bollard_and_rope(B, (-55.0, 171.6, GROUND_Y), 0.25, with_rope=True)
    build_harbor_bollard_and_rope(B, (-49.2, 171.6, GROUND_Y), -0.4, with_rope=False)
    build_harbor_bollard_and_rope(B, (-43.4, 171.6, GROUND_Y), 0.80, with_rope=True)
    build_coastal_lifebuoy_stand(B, (-62.0, 172.8, GROUND_Y), -math.pi * 0.5)
    # Placed cleanly on open waterfront quay well clear of the 自助洗衣 laundry arcade (5.2m corridor!)
    build_ferry_tide_board(B, (-52.2, 174.2, GROUND_Y), -math.pi * 0.5 - 0.10, colliders)
    # South Boulevard Bus Stop #2 (渡口南站, n = 203.5, d = 11.45m, open sidewalk east of ferry building!)
    n_bus2 = 203.5
    build_bus_stop_shelter(B, (wx1(n_bus2) - 11.45, n_bus2, GROUND_Y), road_yaw(n_bus2), colliders, with_hat=False)
    build_fire_hydrant(B, (wx1(194.5) - 9.8, 194.5, GROUND_Y), road_yaw(194.5))

    # B. South Island Waterfront (04 花店 & 05 冰淇淋屋 seafront): Public Drinking Fountain & South Postbox
    build_drinking_fountain(B, (1.8, 179.0, GROUND_Y), -math.pi * 0.5)
    build_postbox(B, (-11.6, 181.2, GROUND_Y), -math.pi * 0.5, colliders)

    # C. East Seaside Cinema Plaza (06 街屋 & 07 海边电影馆): Art-Deco Film Poster Vitrine & U-Loop Bike Rack!
    build_cinema_poster_vitrine(B, (73.4, 178.4, GROUND_Y), -math.pi * 0.5 + 0.16, colliders)
    build_bike_parking_rack(B, (58.6, 181.8, GROUND_Y), -math.pi * 0.5, n_loops=4)
    build_vintage_bicycle(B, (57.9, 181.9, GROUND_Y), 0.08, frame_color=(0.46, 0.22, 0.20), lean_deg=6.0)
    build_vintage_bicycle(B, (59.35, 181.8, GROUND_Y), -0.06, frame_color=(0.18, 0.34, 0.36), lean_deg=-5.0)

    # =========================================================================
    # DISTRICT 4: WEST BASKETBALL COURT & SWIMMING POOL SPORTS CORNER (x=-105..-65, n=340..392)
    #   Context: Outdoor community basketball court + Swimming Pool + 16·街屋 south facade!
    # =========================================================================
    # Sideline player bench (basketball + towel + thermos) & drinking fountain right on open south center sideline (N=352.0)!
    build_sports_sideline_bench(B, (-86.8, 352.0, GROUND_Y), math.pi * 0.5, colliders)
    build_drinking_fountain(B, (-82.8, 352.0, GROUND_Y), math.pi * 0.5)
    # Retro Cold-Drink Vending Machine ("海风冰饮") FLUSH on 16·街屋 blank blue pier between the two windows!
    x_v1 = -77.00
    n_v1 = 390.94 + 0.1055 * (x_v1 + 73.34)
    yaw_16s = math.atan2(-0.995, 0.105)
    build_vending_machine(B, (x_v1, n_v1, GROUND_Y), yaw_16s, colliders)
    # Swimming Pool East Plaza Bike Rack + 2 Commuter Bicycles (well clear of pool entry at -99.35!)
    build_bike_parking_rack(B, (-66.5, 341.2, GROUND_Y), 0.0, n_loops=4)
    build_vintage_bicycle(B, (-66.4, 340.5, GROUND_Y), math.pi * 0.5 + 0.08, frame_color=(0.24, 0.38, 0.30), lean_deg=6.0)
    build_vintage_bicycle(B, (-66.5, 341.9, GROUND_Y), math.pi * 0.5 - 0.06, frame_color=(0.30, 0.35, 0.46), lean_deg=-5.0)

    # =========================================================================
    # DISTRICT 5: EAST BANK GARDENING QUARTER (Blooms & Bowls / 永青纪念园) & 44·轮滑行 SKATE QUARTER
    #   Context: Outdoor florist/garden potting bench on 41·放映间 blank EAST masonry wall + 44·轮滑行 skate bench + 46·街屋!
    # =========================================================================
    # Park Gardener's Potting Bench + Galvanized Watering Can + Broom FLUSH on 41·放映间 7.5m blank pink EAST wall facing the park lawn!
    n_pot = 294.80
    x_pot = 96.21 - 0.08749 * (n_pot - 298.42)
    build_gardening_potting_bench(B, (x_pot, n_pot, GROUND_Y), 0.0873, colliders)
    build_postbox(B, (58.2, 323.5, GROUND_Y), math.pi, colliders)
    build_fire_hydrant(B, (54.4, 386.8, GROUND_Y), math.pi)
    # (Removed old skate-lacing bench at (63.8, 379.5) — Plot 44 is now 「轻装寄存处 · 烦恼托管与彩纸工坊」!)
    # Retro Cold-Drink Vending Machine #2 FLUSH on 46·街屋 wide 6.2m blank pink south wall (X=[57.9..64.1], ZERO window overlap!)
    x_v2 = 61.20
    n_v2 = 398.19 + 0.2867 * (x_v2 - 66.50)
    yaw_46s = math.atan2(-0.961, 0.276)
    build_vending_machine(B, (x_v2, n_v2, GROUND_Y), yaw_46s, colliders)

    # =========================================================================
    # DISTRICT 6: CENTER ISLAND VINYL RECORD PLAZA (36·唱片行) & SOUTH BACK-LANE (27·街屋)
    #   Context: Vinyl Shop musical corner + canal phone booth + quiet service alley between 27 & 28!
    # =========================================================================
    # Oak Vinyl Record Crate Stand + A-Frame Chalkboard ("今日推荐黑胶") FLUSH on 35·街屋 wide 6.1m blank blue north wall (X=[6.1..12.17])!
    x_vin = 9.80
    n_vin = 408.05 + 0.0875 * (x_vin - 11.44) + 0.42
    yaw_35n = math.atan2(0.996, -0.087)
    build_vinyl_crate_and_chalkboard(B, (x_vin, n_vin, GROUND_Y), yaw_35n, colliders)
    # (Removed freestanding phone booth at (2.4, 396.5) per holistic-review: keeps Center Island north-axis sightline toward Twin Towers Dam wide and uncluttered!)
    # South Island Back-Lane (27·街屋 true outer east wall X = 5.40): Ladder centered cleanly on solid vertical masonry pier N=[230.98..231.97]!
    build_wooden_ladder_and_crates(B, (5.41, 231.48, GROUND_Y), 0.0)
    build_bike_parking_rack(B, (6.25, 228.0, GROUND_Y), 0.0, n_loops=2)
    build_vintage_bicycle(B, (6.30, 227.65, GROUND_Y), math.pi * 0.5 + 0.06, frame_color=(0.22, 0.34, 0.38), lean_deg=5.0)
    build_ac_unit(B, (5.40, 224.52, GROUND_Y + 3.45), 0.0)
    build_wall_gooseneck_lantern(B, (5.40, 228.00, GROUND_Y + 3.25), 0.0)

    # =========================================================================
    # DISTRICT 7: CITY-WIDE AUTO-BVH VERIFIED ROOFTOP SKYLINE (ZERO skylight/pergola/rail overlap!)
    #   Varied non-repetitive mix: Galvanized Water Tanks + Solar/Yagi Antennas + Commercial HVAC Chillers!
    # =========================================================================
    roof_plan = [
        # West Bank South & North
        ("09 · 街屋 · 主体", "SE", "hvac",  0.10),
        ("11 · 街屋 · 主体", "NE", "tank",  0.00),
        ("13 · 街屋 · 主体", "SW", "solar", 0.05),
        ("14 · 街屋 · 主体", "NW", "hvac",  0.00),
        ("16 · 街屋 · 主体", "NW", "tank", -0.08),
        ("16 · 街屋 · 主体", "SE", "hvac",  0.10),
        ("17 · 街屋 · 主体", "NW", "solar", 0.00),
        ("18 · 街屋 · 主体", "SW", "tank",  0.12),
        # Center Island
        ("27 · 街屋 · 主体", "NW", "tank",  0.00),
        ("31 · 街屋 · 主体", "SW", "solar", 0.08),
        ("34 · 街屋 · 主体", "NE", "hvac",  0.00),
        ("35 · 街屋 · 主体", "SW", "tank", -0.06),
        # East Bank South, Mid & North
        ("37 · 街屋 · 主体", "NW", "tank",  0.00),
        ("38 · 街屋 · 主体", "SE", "hvac",  0.06),
        ("42 · 街屋 · 主体", "SW", "solar", 0.00),
        ("43 · 街屋 · 主体", "NE", "tank", -0.10),
        ("45 · 街屋 · 主体", "SE", "hvac",  0.00),
        ("46 · 街屋 · 主体", "NW", "tank",  0.12),
        ("47 · 街屋 · 主体", "SW", "solar", 0.05),
        ("48 · 街屋 · 主体", "NW", "hvac",  0.00),
        ("48 · 街屋 · 主体", "SE", "tank", -0.08),
        ("51 · 街屋 · 主体", "NE", "solar", 0.00),
    ]
    placed_roofs = []
    for b_nm, corner, kind, ryaw in roof_plan:
        rad = 1.35 if kind in ("hvac", "solar") else 1.15
        spot = find_open_roof_spot(b_nm, pref_corner=corner, rad=rad, avoid_pts=placed_roofs)
        if spot is None:
            print(f"[ROOF] skipped {b_nm} ({kind}) — no unobstructed flat deck found")
            continue
        rx, rn, rz = spot
        placed_roofs.append((rx, rn))
        if kind == "tank":
            build_rooftop_water_tank(B, (rx, rn, rz), ryaw)
        elif kind == "solar":
            build_solar_heater_and_antenna(B, (rx, rn, rz), ryaw)
        else:
            build_rooftop_hvac_unit(B, (rx, rn, rz), ryaw)
        print(f"[ROOF] placed {kind:5s} cleanly on {b_nm} at ({rx:.2f}, {rn:.2f}, z={rz:.2f})")

    mat_map = {
        "metal":    mats["Living_Metal"],
        "wood":     mats["Living_Wood"],
        "clay":     mats["Living_PlasterClay"],
        "satin":    mats["Living_Satin"],
        "cloth":    mats["Living_Cloth"],
        "glass":    mats["Living_Glass"],
        "foliage":  mats["Living_Foliage"],
        "notice":   mats["Living_Sign_Notice"],
        "busmap":   mats["Living_Sign_Bus"],
        "plaques":  mats["Living_Sign_Plaque"],
        "district": mats["Living_Sign_District"],
    }
    for key, bucket in B.items():
        # Preserve exact smooth normals & outward winding (avoid flipping open cups/saucers/signs!)
        finalize_bucket(col, root, bucket, mat_map[key], recalc=False)

    with open(OUT_COLS, "w", encoding="utf-8") as f:
        json.dump(colliders, f, ensure_ascii=False, indent=2)

    bpy.ops.object.select_all(action="DESELECT")
    for obj in col.objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=True,
        export_vertex_color="MATERIAL",
    )
    print(f"[LIVING] Exported HIGH-CRAFT Direction 3 GLB -> {OUT_GLB} ({os.path.getsize(OUT_GLB):,} bytes), colliders={len(colliders)}")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK_DIR, "living_city_sample.blend"))


if __name__ == "__main__":
    main()
