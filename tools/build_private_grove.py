"""
Build 「翠岭私享 · 山林包场处」 & High-Craft Artificial Mountain Grove (replacing 58 · 街屋 at upstream pass):
  - Built natively in Blender 5.3 using living_craft_kit.py (real bevels, 28-36 seg revolved lathes,
    twist-free Catmull-Rom swept curves, sculpted 3D V-midrib botanical leaves & smooth normals!).
  - Exact BVH raycasting against zone_terrain_river.glb guarantees 100% grounded hillside tree stumps,
    mountain steps, and overlook piers with ZERO floating roots or cliff clipping.
  - Design Direction A ("零缺陷定制山林"):
      1. Low-slung open-air Art-Deco Coastal Resort Reservation Pavilion replacing 58 · 街屋
         (X=[24.6..38.4], N=[623.0..636.0], opening a huge 16.5m sunlit riverside plaza!).
         Features roof crown sign ("翠岭私享 · 山林包场处 / 把一整面盛夏，只留给您"), coral/cream
         striped awning, 4 iconic turquoise columns, oiled-teak walk-up counter + brass bell + ledger,
         glazed 3-swatch canopy showcase ("盛夏翠 / 庆典金 / 落霞粉"), deadpan resort service menu board,
         and live booking schedule board (all 12 slots cheerfully stamped "已约满").
      2. Open Mountain-Foot Check-In Archway ("翠岭入口 · 今日全山已约满 · 凭证入林") with swung-open
         turnstile allowing effortless walking up onto the mountain.
      3. Walkable Mountain-Foot Stepped Stone Path & Mid-Slope Scenic Overlook Deck (N=643.8..655.2)
         with smooth continuous ramp collider + coastal railing & teak bench.
      4. 7 Hero Artificial-Tree & Varnished-Stump Setpieces:
         - Hero Servicing Tree G-07 (Sundaze-03 benchmark craft: varnished sawn old-growth stump with
           real annual rings, 8-bolt festival-red/galvanized base flange, unbolted curved fiberglass
           bark shell leaning beside the trunk, hollow galvanized steel core pipe, square bolted branch
           socket, G-07 brass serial tag, loose bolts & chrome torque wrench, detached spare modular
           branch with square pin-socket end lying on the ground + massive realistic botanical canopy!)
         - Empty Varnished Stumps G-12 ("已腾景") & G-15 ("预留桩") with empty bolted base flanges,
           upward guide pins & a tidy maintenance parts crate stacked with spare green & pink leaf sprays!
         - 5 Full Lush Grounded Artificial Trees (G-01, G-04, G-09, G-11, G-14) climbing the BVH-verified
           open exposed hillside with deeply grounded varnished stumps, bolted flanges, and lush multi-tier
           sculpted botanical canopies that fool the eye from afar.

Outputs:
  - godot/assets/modules/private_grove.glb
  - godot/assets/data/private_grove_colliders.json
  - work/promenade_sample/private_grove.blend
"""

import json
import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from living_craft_kit import CraftBucket, enc_col, enc_srgb_for_nursery
from pass_b_mountain_foot import (
    build_grounded_hillside_terrace,
    build_river_gorge_integration,
    build_upstream_mountain_foot_belt,
)
from pass_c_winding_trail import build_winding_mountain_trail

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TERRAIN_GLB = os.path.join(ROOT, "godot", "assets", "zones", "zone_terrain_river.glb")
OUT_GLB     = os.path.join(ROOT, "godot", "assets", "modules", "private_grove.glb")
OUT_COLS    = os.path.join(ROOT, "godot", "assets", "data", "private_grove_colliders.json")
OUT_TRAIL   = os.path.join(ROOT, "godot", "assets", "data", "private_grove_trail_walk.json")
WORK_DIR    = os.path.join(ROOT, "work", "promenade_sample")
os.makedirs(WORK_DIR, exist_ok=True)

TERRACE_Z = 10.00


def build_terrain_probe():
    """Load zone_terrain_river.glb into a BVHTree for exact hillside height & normal queries."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=TERRAIN_GLB)
    bm = bmesh.new()
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        if not any(k in obj.name for k in ("铺地", "山林合拢", "东山 · 脊线", "西山 · 脊线")):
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
    bvh = BVHTree.FromBMesh(bm)
    bm.free()

    def ground_z(x: float, n: float) -> float:
        hit, _, _, _ = bvh.ray_cast(Vector((x, n, 120.0)), Vector((0.0, 0.0, -1.0)), 130.0)
        return float(hit.z) if hit is not None else TERRACE_Z

    return ground_z


def add_uv_box_top(bucket: CraftBucket, origin, yaw, cx, cy, z_top, radius, segs=32, color=(0.95, 0.92, 0.86)):
    """Flat circular top cap with planar [0..1] radial UVs for stump_rings_albedo.png!"""
    c4 = enc_col(color)
    v_c = bucket.bm.verts.new(bucket._xform((cx, cy, z_top), origin, yaw))
    ring = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        wob = 1.0 + 0.032 * math.sin(a * 3.0 + 0.4) + 0.022 * math.sin(a * 5.0 - 1.1)
        px = cx + radius * wob * math.cos(a)
        py = cy + radius * wob * math.sin(a)
        ring.append((bucket.bm.verts.new(bucket._xform((px, py, z_top), origin, yaw)), a, wob))
    for i in range(segs):
        v1, a1, w1 = ring[i]
        v2, a2, w2 = ring[(i + 1) % segs]
        f = bucket.bm.faces.new((v_c, v1, v2))
        f.smooth = False
        u1 = 0.5 + 0.47 * w1 * math.cos(a1)
        v1_uv = 0.5 + 0.47 * w1 * math.sin(a1)
        u2 = 0.5 + 0.47 * w2 * math.cos(a2)
        v2_uv = 0.5 + 0.47 * w2 * math.sin(a2)
        uvs = [(0.5, 0.5), (u1, v1_uv), (u2, v2_uv)]
        for li, l in enumerate(f.loops):
            l[bucket.uv].uv = uvs[li]
            if bucket.col:
                l[bucket.col] = c4


def build_varnished_real_stump(B, origin, yaw, ground_z_fn=None, top_r=0.72, height=0.46, is_hillside=False, seed=101, connect_to_foot=False):
    """Organic buttress-flared sawn old-growth tree stump.
    - Flat plaza (`is_hillside=False`): full sturdy grounded stump sitting flush on paved ground.
    - Steep hillside (`is_hillside=True`): Pass B architecturally grounded battered stone tree-well
      + deeply embedded coastal bedrock shoulders plunging -1.35m inside the hillside + lush fern
      apron (ZERO floating rock-potato silhouettes!)."""
    if is_hillside:
        return build_grounded_hillside_terrace(
            B, origin, yaw, ground_z_fn, top_r=top_r, seed=seed, connect_to_foot=connect_to_foot
        )

    wood, rings = B["wood"], B["rings"]
    c_bark = (0.30, 0.22, 0.16)
    c_bark_dk = (0.24, 0.17, 0.12)
    segs = 32

    ox, on, oz = origin
    cy, sy = math.cos(yaw), math.sin(yaw)

    ring_terr_z = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        wob = 1.0 + 0.032 * math.sin(a * 3.0 + 0.4) + 0.022 * math.sin(a * 5.0 - 1.1)
        lx, ly = top_r * 1.12 * wob * math.cos(a), top_r * 1.12 * wob * math.sin(a)
        wx = ox + lx * cy - ly * sy
        wn = on + lx * sy + ly * cy
        tz = ground_z_fn(wx, wn) if ground_z_fn is not None else oz
        ring_terr_z.append(tz - oz)

    z_top = max(height, max(ring_terr_z) + 0.22)

    fracs = [(0.0, 1.12, 0.05), (0.25, 1.08, 0.04), (0.65, 1.03, 0.025), (1.0, 1.00, 0.015)]
    rows = []
    for frac, r_mult, flute in fracs:
        row = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            wob = 1.0 + 0.032 * math.sin(a * 3.0 + 0.4) + 0.022 * math.sin(a * 5.0 - 1.1) + flute * math.sin(a * 7.0 + 0.9)
            r_l = top_r * r_mult * wob
            zb = ring_terr_z[i] - 0.30
            zl = zb + frac * (z_top - zb)
            row.append(wood.bm.verts.new(wood._xform((r_l * math.cos(a), r_l * math.sin(a), zl), origin, yaw)))
        rows.append((frac, row))

    c4_top = enc_col(c_bark)
    c4_bot = enc_col(c_bark_dk)
    for ri in range(len(rows) - 1):
        f0, r0 = rows[ri]
        f1, r1 = rows[ri + 1]
        c4 = c4_bot if ri == 0 else c4_top
        for i in range(segs):
            ni = (i + 1) % segs
            f = wood.bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
            f.smooth = True
            u0, u1 = i / segs * 3.0, (i + 1) / segs * 3.0
            for li, l in enumerate(f.loops):
                l[wood.uv].uv = [(u0, f0), (u1, f0), (u1, f1), (u0, f1)][li]
                if wood.col:
                    l[wood.col] = c4

    add_uv_box_top(rings, origin, yaw, 0.0, 0.0, z_top + 0.003, top_r * 0.99, segs=segs)
    return z_top


def build_industrial_flange_base(B, origin, yaw, z_base, empty=False, plaque_uv=None):
    """Heavy bolted galvanized steel & festival-red flange screwed straight into the real tree stump rings!"""
    metal, satin, signs = B["metal"], B["satin"], B["signs"]
    c_galv   = (0.64, 0.67, 0.69)
    c_steel  = (0.20, 0.23, 0.25)
    c_red    = (0.80, 0.22, 0.16)
    c_gold   = (0.86, 0.66, 0.22)
    c_bolt   = (0.34, 0.37, 0.39)

    # 1. Wide galvanized anchor flange plate (dia = 1.06m, thick 0.055m)
    metal.add_lathe(origin, yaw, (0, 0, z_base), [
        (0.53, 0.00), (0.53, 0.048), (0.51, 0.056), (0.44, 0.056), (0.44, 0.08),
    ], segs=28, color=c_galv)
    # 2. Stepped cheerful festival-red flange collar + golden accent ring!
    satin.add_lathe(origin, yaw, (0, 0, z_base + 0.055), [
        (0.45, 0.00), (0.44, 0.095), (0.39, 0.135), (0.36, 0.14), (0.36, 0.20), (0.33, 0.21),
    ], segs=28, color=c_red)
    satin.add_lathe(origin, yaw, (0, 0, z_base + 0.145), [
        (0.415, 0.00), (0.415, 0.030), (0.395, 0.036),
    ], segs=28, color=c_gold)

    # 3. 8 crisp hexagonal steel anchor bolts + washers screwed into the varnished wood rings!
    for i in range(8):
        a = 2.0 * math.pi * i / 8.0 + 0.2
        bx, by = 0.475 * math.cos(a), 0.475 * math.sin(a)
        metal.add_cyl(origin, yaw, (bx, by, z_base + 0.054), (bx, by, z_base + 0.068), 0.036, segs=12, color=c_galv)
        satin.add_cyl(origin, yaw, (bx, by, z_base + 0.068), (bx, by, z_base + 0.115), 0.025, segs=6, color=c_steel)
        # 8 structural gusset ribs tying collar to plate
        gx0, gy0 = 0.37 * math.cos(a + math.pi / 8.0), 0.37 * math.sin(a + math.pi / 8.0)
        gx1, gy1 = 0.48 * math.cos(a + math.pi / 8.0), 0.48 * math.sin(a + math.pi / 8.0)
        satin.add_bevel_box(origin, yaw, (0.5 * (gx0 + gx1), 0.5 * (gy0 + gy1), z_base + 0.10),
                            (0.11, 0.028, 0.11), color=c_red, bevel=0.004, tilt_y=0.0)

    if empty:
        # Hollow dark center steel receiver socket + 4 vertical galvanized alignment dowel pins!
        satin.add_lathe(origin, yaw, (0, 0, z_base + 0.055), [
            (0.32, 0.21), (0.24, 0.21), (0.24, 0.04), (0.0, 0.04),
        ], segs=24, color=(0.14, 0.16, 0.18))
        for i in range(4):
            a = 2.0 * math.pi * i / 4.0 + math.pi * 0.25
            px, py = 0.285 * math.cos(a), 0.285 * math.sin(a)
            metal.add_cyl(origin, yaw, (px, py, z_base + 0.20), (px, py, z_base + 0.44), 0.024, segs=10, color=c_galv)
            satin.add_cyl(origin, yaw, (px, py, z_base + 0.43), (px, py, z_base + 0.47), 0.026, segs=10, color=c_gold)
        if plaque_uv is not None:
            # Crisp upright brass serial plate bolted right onto the front rim of the empty stump (face cleanly in front of backing!)
            u0, v0, u1, v1 = plaque_uv
            satin.add_bevel_box(origin, yaw, (0.58, 0.0, z_base + 0.09), (0.036, 0.34, 0.17), color=c_gold, bevel=0.005)
            signs.add_quad_uv(origin, yaw,
                              [(0.606, -0.155, z_base + 0.015), (0.606, 0.155, z_base + 0.015),
                               (0.606,  0.155, z_base + 0.165), (0.606, -0.155, z_base + 0.165)],
                              [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def add_lush_canopy_cluster(B, origin, yaw, center, radius, seed=1, color_mode="green", n_leaves=34):
    """Lush 3D V-midrib botanical leaf spray cloud (matches street_nursery.glb foliage quality — ZERO icospheres!)."""
    foliage = B["foliage"]
    rng = random.Random(seed)
    if color_mode == "gold":
        bases = [enc_srgb_for_nursery((0.56, 0.44, 0.14))[:3], enc_srgb_for_nursery((0.64, 0.50, 0.16))[:3]]
        tips  = [enc_srgb_for_nursery((0.78, 0.62, 0.22))[:3], enc_srgb_for_nursery((0.86, 0.68, 0.25))[:3]]
    elif color_mode == "pink":
        bases = [enc_srgb_for_nursery((0.64, 0.32, 0.36))[:3], enc_srgb_for_nursery((0.72, 0.38, 0.42))[:3]]
        tips  = [enc_srgb_for_nursery((0.86, 0.50, 0.54))[:3], enc_srgb_for_nursery((0.92, 0.58, 0.60))[:3]]
    elif color_mode == "warm_green":
        bases = [enc_srgb_for_nursery((0.20, 0.42, 0.16))[:3], enc_srgb_for_nursery((0.26, 0.48, 0.18))[:3]]
        tips  = [enc_srgb_for_nursery((0.36, 0.58, 0.22))[:3], enc_srgb_for_nursery((0.46, 0.62, 0.24))[:3]]
    else:
        bases = [enc_srgb_for_nursery((0.15, 0.36, 0.16))[:3], enc_srgb_for_nursery((0.19, 0.42, 0.19))[:3]]
        tips  = [enc_srgb_for_nursery((0.26, 0.50, 0.22))[:3], enc_srgb_for_nursery((0.33, 0.56, 0.26))[:3]]

    cx, cy, cz = center
    for _ in range(n_leaves):
        # Distribute on outer shell of slightly flattened organic bough ellipsoid
        th = rng.uniform(0.0, math.tau)
        ph = rng.uniform(-0.45 * math.pi, 0.48 * math.pi)
        rr = radius * rng.uniform(0.45, 1.02)
        lx = cx + rr * math.cos(ph) * math.cos(th)
        ly = cy + rr * math.cos(ph) * math.sin(th)
        lz = cz + rr * 0.78 * math.sin(ph)
        l_len = radius * rng.uniform(0.42, 0.68)
        l_wid = l_len * rng.uniform(0.55, 0.78)
        foliage.add_sculpted_leaf(
            origin, yaw, (lx, ly, lz),
            th + rng.uniform(-0.45, 0.45),
            ph * 0.65 + rng.uniform(-0.25, 0.35),
            l_len, l_wid, arch=rng.uniform(0.18, 0.34),
            color_base=rng.choice(bases), color_tip=rng.choice(tips),
        )


def build_artificial_tree(B, origin, yaw, ground_z_fn=None, scale=1.0, exposed_bay=False, plaque_uv=None, seed=101, color_mode="green", colliders=None, is_hillside=False, connect_to_foot=False):
    """
    High-craft artificial mountain tree on a real sawn varnished old-growth stump + bolted industrial flange!
    - From 15m+: lush forked dark-bark crown with ~780 sculpted 3D botanical leaves (100% indistinguishable from real trees!).
    - Up close: varnished annual-ring stump, 8-bolt festival-red/galvanized flange, subtle mid-trunk seam ring.
    """
    wood, metal, satin, signs = B["wood"], B["metal"], B["satin"], B["signs"]
    c_bark   = (0.36, 0.25, 0.17)
    c_galv   = (0.64, 0.67, 0.69)
    c_steel  = (0.20, 0.23, 0.25)
    c_red    = (0.80, 0.22, 0.16)
    c_gold   = (0.86, 0.66, 0.22)
    c_fiber  = (0.84, 0.78, 0.66)

    stump_r = (0.58 if is_hillside else 0.72) * scale
    stump_h = build_varnished_real_stump(B, origin, yaw, ground_z_fn=ground_z_fn, top_r=stump_r, height=0.46 * scale, is_hillside=is_hillside, seed=seed, connect_to_foot=connect_to_foot)
    build_industrial_flange_base(B, origin, yaw, stump_h, empty=False)

    z0 = stump_h + 0.19 * scale
    trunk_h = 3.55 * scale
    tr_r0 = 0.33 * scale
    tr_r1 = 0.27 * scale

    if exposed_bay:
        bay_z0 = z0
        bay_z1 = z0 + 1.48 * scale
        # 1. Inner hollow galvanized steel core column inside the open inspection bay!
        metal.add_lathe(origin, yaw, (0, 0, bay_z0 - 0.04), [
            (0.215 * scale, 0.0), (0.215 * scale, 1.56 * scale),
        ], segs=24, color=c_galv)
        # Yellow & black hazard/alignment bands at top of steel core
        satin.add_lathe(origin, yaw, (0, 0, bay_z1 - 0.20 * scale), [(0.222 * scale, 0.0), (0.222 * scale, 0.045 * scale)], segs=24, color=c_gold)
        satin.add_lathe(origin, yaw, (0, 0, bay_z1 - 0.13 * scale), [(0.222 * scale, 0.0), (0.222 * scale, 0.045 * scale)], segs=24, color=c_steel)
        # Top red/dark steel bay clamp ring right above the open inspection cutout!
        satin.add_lathe(origin, yaw, (0, 0, bay_z1), [
            (0.36 * scale, 0.0), (0.36 * scale, 0.075 * scale), (0.35 * scale, 0.115 * scale), (0.33 * scale, 0.12 * scale),
        ], segs=28, color=c_red)
        satin.add_lathe(origin, yaw, (0, 0, bay_z1 + 0.075 * scale), [(0.365 * scale, 0.0), (0.365 * scale, 0.036 * scale)], segs=28, color=c_steel)

        # 2. Bolted Square Galvanized Branch Socket protruding from the steel core (+X front!)
        sock_z = 0.5 * (bay_z0 + bay_z1)
        metal.add_bevel_box(origin, yaw, (0.24 * scale, 0.0, sock_z), (0.12 * scale, 0.34 * scale, 0.34 * scale), color=c_galv, bevel=0.008)
        satin.add_bevel_box(origin, yaw, (0.30 * scale, 0.0, sock_z), (0.06 * scale, 0.22 * scale, 0.22 * scale), color=c_gold, bevel=0.006)
        satin.add_bevel_box(origin, yaw, (0.325 * scale, 0.0, sock_z), (0.025 * scale, 0.145 * scale, 0.145 * scale), color=(0.06, 0.07, 0.08), bevel=0.002)
        for sy in (-0.12, 0.12):
            for sz in (-0.12, 0.12):
                satin.add_cyl(origin, yaw, (0.28 * scale, sy * scale, sock_z + sz * scale),
                              (0.325 * scale, sy * scale, sock_z + sz * scale), 0.018 * scale, segs=6, color=c_steel)

        # 3. Remaining 230° rear curved fiberglass bark shell around the open bay (thick walled!)
        arc_segs = 18
        a_start = math.radians(62.0)
        a_end   = math.radians(298.0)
        r_out = tr_r0 * 1.03
        r_in  = tr_r0 * 0.87
        for i in range(arc_segs):
            a0 = a_start + (a_end - a_start) * i / arc_segs
            a1 = a_start + (a_end - a_start) * (i + 1) / arc_segs
            # Outer brown bark wall
            p00 = (r_out * math.cos(a0), r_out * math.sin(a0), bay_z0)
            p10 = (r_out * math.cos(a1), r_out * math.sin(a1), bay_z0)
            p11 = (r_out * math.cos(a1), r_out * math.sin(a1), bay_z1)
            p01 = (r_out * math.cos(a0), r_out * math.sin(a0), bay_z1)
            wood.add_quad_uv(origin, yaw, [p00, p10, p11, p01], [(0, 0), (0.3, 0), (0.3, 2.0), (0, 2.0)], color=c_bark)
            # Inner raw pale fiberglass liner!
            q00 = (r_in * math.cos(a0), r_in * math.sin(a0), bay_z0)
            q10 = (r_in * math.cos(a1), r_in * math.sin(a1), bay_z0)
            q11 = (r_in * math.cos(a1), r_in * math.sin(a1), bay_z1)
            q01 = (r_in * math.cos(a0), r_in * math.sin(a0), bay_z1)
            satin.add_quad_uv(origin, yaw, [q10, q00, q01, q11], [(0, 0), (1, 0), (1, 1), (0, 1)], color=c_fiber)
        # Side vertical cut-edge strips + steel latch ears on both sides of the open bay!
        for ang_e in (a_start, a_end):
            mx = 0.5 * (r_out + r_in) * math.cos(ang_e)
            my = 0.5 * (r_out + r_in) * math.sin(ang_e)
            wood.add_bevel_box(origin, yaw, (mx, my, 0.5 * (bay_z0 + bay_z1)), (0.06 * scale, 0.06 * scale, bay_z1 - bay_z0), color=c_fiber, bevel=0.004)
            for fz in (0.22, 0.52, 0.82):
                metal.add_bevel_box(origin, yaw, (mx + 0.02 * scale, my * 0.92, bay_z0 + fz * (bay_z1 - bay_z0)),
                                    (0.05 * scale, 0.08 * scale, 0.07 * scale), color=c_galv, bevel=0.004)

        # 4. Upper solid artificial bark trunk above bay_z1!
        wood.add_lathe(origin, yaw, (0, 0, bay_z1 + 0.08 * scale), [
            (tr_r0, 0.0), (tr_r0 * 0.96, 0.8 * scale), (tr_r1, trunk_h - 1.50 * scale),
        ], segs=24, color=c_bark)

        # 5. Removed Curved Fiberglass Bark Shell Panel leaning neatly beside the stump (left-front)!
        pan_o = wood._xform((0.52 * scale, -0.82 * scale, 0.0), origin, yaw)
        pan_yaw = yaw + 0.42
        wood.add_bevel_box(pan_o, pan_yaw, (0.0, 0.0, 0.68 * scale), (0.065 * scale, 0.44 * scale, 1.38 * scale), color=c_fiber, bevel=0.010, tilt_x=0.34)
        wood.add_bevel_box(pan_o, pan_yaw, (-0.036 * scale, 0.0, 0.68 * scale), (0.028 * scale, 0.44 * scale, 1.38 * scale), color=c_bark, bevel=0.006, tilt_x=0.34)
        for lz in (0.28, 0.68, 1.08):
            metal.add_bevel_box(pan_o, pan_yaw, (0.042 * scale, -0.15 * scale, lz * scale), (0.04 * scale, 0.08 * scale, 0.065 * scale), color=c_galv, bevel=0.003, tilt_x=0.34)
            metal.add_bevel_box(pan_o, pan_yaw, (0.042 * scale,  0.15 * scale, lz * scale), (0.04 * scale, 0.08 * scale, 0.065 * scale), color=c_galv, bevel=0.003, tilt_x=0.34)

        # 6. Loose Hex Bolts + Forged Chrome Torque Wrench resting on the varnished wood rings!
        satin.add_cyl(origin, yaw, (0.56 * scale, 0.14 * scale, stump_h + 0.02), (0.66 * scale, 0.19 * scale, stump_h + 0.02), 0.016 * scale, segs=6, color=c_steel)
        satin.add_cyl(origin, yaw, (0.58 * scale, -0.06 * scale, stump_h + 0.02), (0.66 * scale, -0.13 * scale, stump_h + 0.02), 0.016 * scale, segs=6, color=c_steel)
        # Chrome wrench handle + open jaw
        metal.add_bevel_box(origin, yaw, (0.59 * scale, -0.24 * scale, stump_h + 0.022), (0.035 * scale, 0.34 * scale, 0.016 * scale), color=(0.78, 0.80, 0.82), bevel=0.003)
        metal.add_cyl(origin, yaw, (0.59 * scale, -0.41 * scale, stump_h + 0.012), (0.59 * scale, -0.41 * scale, stump_h + 0.034), 0.042 * scale, segs=12, color=(0.78, 0.80, 0.82))

        # 7. Detached Spare Modular Branch lying on the ground (square steel pin-socket + red/gold collar + bark + lush leaf spray!)
        br_o = wood._xform((0.92 * scale, 0.65 * scale, 0.12 * scale), origin, yaw)
        br_yaw = yaw - 0.55
        # Square galvanized steel plug end with pin hole
        metal.add_bevel_box(br_o, br_yaw, (-0.22 * scale, 0.0, 0.0), (0.34 * scale, 0.135 * scale, 0.135 * scale), color=c_galv, bevel=0.006)
        satin.add_cyl(br_o, br_yaw, (-0.30 * scale, -0.072 * scale, 0.0), (-0.30 * scale, 0.072 * scale, 0.0), 0.022 * scale, segs=10, color=(0.08, 0.09, 0.10))
        # Red + gold modular collar sleeve
        satin.add_lathe(br_o, br_yaw, (-0.05 * scale, 0.0, 0.0), [(0.115 * scale, 0.0), (0.115 * scale, 0.18 * scale)], segs=18, color=c_red, axis='X')
        satin.add_lathe(br_o, br_yaw, (0.04 * scale, 0.0, 0.0), [(0.120 * scale, 0.0), (0.120 * scale, 0.045 * scale)], segs=18, color=c_gold, axis='X')
        # Fiberglass bark branch shaft + lush attached green artificial leaf spray!
        wood.add_swept_tube(br_o, br_yaw, [(0.12 * scale, 0, 0), (0.65 * scale, 0.04 * scale, 0.02 * scale), (1.28 * scale, 0.12 * scale, 0.08 * scale)],
                            radius=0.105 * scale, radius_end=0.048 * scale, segs=12, samples_per_seg=4, color=c_bark)
        add_lush_canopy_cluster(B, br_o, br_yaw, (1.22 * scale, 0.14 * scale, 0.14 * scale), 0.52 * scale, seed=seed + 77, color_mode="green", n_leaves=26)

    else:
        # Seamless full artificial trunk with subtle bolted mid-seam collar ring!
        wood.add_lathe(origin, yaw, (0, 0, z0), [
            (tr_r0, 0.0), (tr_r0 * 0.96, 1.4 * scale), (tr_r0 * 0.91, 2.5 * scale), (tr_r1, trunk_h),
        ], segs=24, color=c_bark)
        # Subtle flush galvanized maintenance seam ring at z = 1.95m (barely noticed from afar, unmistakable up close!)
        metal.add_lathe(origin, yaw, (0, 0, z0 + 1.55 * scale), [
            (tr_r0 * 0.985, 0.0), (tr_r0 * 0.985, 0.055 * scale),
        ], segs=24, color=(0.48, 0.50, 0.52))

    # Optional bolted brass serial plaque (e.g. G-07, G-04) on front of upper trunk!
    if plaque_uv is not None:
        u0, v0, u1, v1 = plaque_uv
        pz = z0 + (1.76 * scale if exposed_bay else 1.28 * scale)
        pr = tr_r0 + 0.012
        satin.add_bevel_box(origin, yaw, (pr, 0.0, pz), (0.032, 0.34 * scale, 0.17 * scale), color=c_gold, bevel=0.005)
        signs.add_quad_uv(origin, yaw,
                          [(pr + 0.019, -0.155 * scale, pz - 0.072 * scale),
                           (pr + 0.019,  0.155 * scale, pz - 0.072 * scale),
                           (pr + 0.019,  0.155 * scale, pz + 0.072 * scale),
                           (pr + 0.019, -0.155 * scale, pz + 0.072 * scale)],
                          [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

    # --- LUSH MULTI-BRANCH BOTANICAL CROWN (~500 sculpted 3D V-midrib leaves -> 100% realistic from afar!) ---
    rng = random.Random(seed)
    crown_z = z0 + trunk_h
    bough_tips = []
    # 5 main curving structural boughs radiating organically upward & outward
    for bi in range(5):
        ang = bi * (math.tau / 5.0) + rng.uniform(-0.22, 0.22)
        reach = rng.uniform(1.55, 2.25) * scale
        rise  = rng.uniform(1.55, 2.35) * scale
        p0 = (0.0, 0.0, crown_z - 0.30 * scale)
        p1 = (reach * 0.45 * math.cos(ang), reach * 0.45 * math.sin(ang), crown_z + rise * 0.48)
        p2 = (reach * math.cos(ang), reach * math.sin(ang), crown_z + rise)
        wood.add_swept_tube(origin, yaw, [p0, p1, p2], radius=0.145 * scale, radius_end=0.048 * scale, segs=10, samples_per_seg=4, color=c_bark)
        bough_tips.append((p2, rng.uniform(1.15, 1.48) * scale))
        # Forked secondary sub-branch for rich natural crown volume
        ang2 = ang + rng.choice((-0.55, 0.55))
        p2b = (p1[0] + reach * 0.62 * math.cos(ang2), p1[1] + reach * 0.62 * math.sin(ang2), crown_z + rise * 0.85)
        wood.add_swept_tube(origin, yaw, [p1, p2b], radius=0.085 * scale, radius_end=0.032 * scale, segs=8, samples_per_seg=3, color=c_bark)
        bough_tips.append((p2b, rng.uniform(0.95, 1.25) * scale))
    # Central upper crown leader boughs
    for ci in range(3):
        ang = ci * (math.tau / 3.0) + 0.5
        p_top = (0.68 * scale * math.cos(ang), 0.68 * scale * math.sin(ang), crown_z + 2.55 * scale)
        wood.add_swept_tube(origin, yaw, [(0, 0, crown_z - 0.1 * scale), p_top], radius=0.11 * scale, radius_end=0.04 * scale, segs=8, samples_per_seg=3, color=c_bark)
        bough_tips.append((p_top, 1.32 * scale))
    bough_tips.append(((0.0, 0.0, crown_z + 2.95 * scale), 1.55 * scale))
    bough_tips.append(((0.0, 0.0, crown_z + 1.65 * scale), 1.65 * scale))  # Inner lush crown heart so canopy matches Grove 121..123 fullness!

    for ti, (tip_pos, cl_r) in enumerate(bough_tips):
        add_lush_canopy_cluster(B, origin, yaw, tip_pos, cl_r, seed=seed * 17 + ti * 13, color_mode=color_mode, n_leaves=56)

    if colliders is not None:
        colliders.append({
            "name": "GroveTree",
            "x": round(origin[0], 2), "y": round(origin[2], 2), "z": round(-origin[1], 2),
            "sx": round(1.38 * scale, 2), "sy": round(3.8 * scale, 2), "sz": round(1.38 * scale, 2),
            "yaw": yaw,
        })


def build_maintenance_crate(B, origin, yaw, colliders=None):
    """Tidy oiled-wood & steel groundskeeping crate stacked with spare green & peach-pink artificial foliage sprays!"""
    wood, metal = B["wood"], B["metal"]
    c_wd = (0.58, 0.43, 0.27)
    c_st = (0.20, 0.26, 0.28)
    wood.add_bevel_box(origin, yaw, (0, 0, 0.03), (0.96, 1.42, 0.05), color=c_wd, bevel=0.008)
    for cx in (-0.45, 0.45):
        for cy in (-0.68, 0.68):
            metal.add_bevel_box(origin, yaw, (cx, cy, 0.34), (0.05, 0.05, 0.64), color=c_st, bevel=0.006)
    for sz in (0.14, 0.34, 0.54):
        for sx in (-0.46, 0.46):
            wood.add_bevel_box(origin, yaw, (sx, 0, sz), (0.028, 1.40, 0.14), color=c_wd, bevel=0.005)
        for sy in (-0.69, 0.69):
            wood.add_bevel_box(origin, yaw, (0, sy, sz), (0.94, 0.028, 0.14), color=c_wd, bevel=0.005)
    # Spare artificial foliage sprays peeking neatly out of the crate (Summer Green + Sunset Pink!)
    add_lush_canopy_cluster(B, origin, yaw, (0.0, -0.32, 0.62), 0.40, seed=901, color_mode="green", n_leaves=28)
    add_lush_canopy_cluster(B, origin, yaw, (0.0,  0.34, 0.62), 0.38, seed=902, color_mode="pink",  n_leaves=26)
    if colliders is not None:
        colliders.append({"name": "PartsCrate", "x": round(origin[0], 2), "y": round(origin[2], 2), "z": round(-origin[1], 2),
                          "sx": 1.02, "sy": 0.85, "sz": 1.48, "yaw": yaw})


def build_resort_pavilion(B, colliders):
    """
    Scheme 2: Low-slung Art-Deco Coastal Resort Reservation Pavilion replacing 58 · 街屋,
    positioned dead-center at the north end of the East River Promenade facing STRAIGHT SOUTH
    toward 06 · 山涧桥!
    Centered at (17.2, 632.8, 10.00):
      - Footprint: X=[10.9..23.5], N=[626.2..639.4] (leaves 5.9m sunlit riverfront promenade
        leading to the River Headgate on the West, and opens the East flank to the Mountain Archway!).
      - Local frame: yaw = -pi/2 -> local +X = SOUTH (-N world), local +Y = EAST (+X world), +Z = UP!
    """
    clay, wood, metal, satin, glass, signs = B["clay"], B["wood"], B["metal"], B["satin"], B["glass"], B["signs"]
    origin = (17.2, 632.8, TERRACE_Z)
    yaw = -math.pi * 0.5  # Local +X points SOUTH toward 06 · 山涧桥, local +Y points EAST!

    c_stone  = (0.86, 0.83, 0.77)
    c_cream  = (0.94, 0.90, 0.82)
    c_teal   = (0.11, 0.42, 0.44)
    c_teal_d = (0.08, 0.28, 0.30)
    c_coral  = (0.84, 0.34, 0.28)
    c_gold   = (0.84, 0.66, 0.24)
    c_teak   = (0.52, 0.35, 0.21)
    c_terra  = (0.76, 0.56, 0.44)

    # 1. Raised Warm Travertine Plinth Deck (13.2m E-W x 12.6m N-S, H=0.24m -> ZERO Z-fighting!)
    clay.add_bevel_box(origin, yaw, (0.0, 0.0, 0.12), (13.2, 12.6, 0.24), color=c_stone, bevel=0.025, segs=2, uv_scale=0.6)
    # Welcoming wide front-west entrance steps (2 crisp steps down to plaza Z=10.0)
    clay.add_bevel_box(origin, yaw, (6.95, 0.0, 0.06), (0.76, 10.4, 0.12), color=(0.82, 0.79, 0.73), bevel=0.018, segs=2, uv_scale=0.6)
    # Subtle terracotta perimeter border band
    clay.add_bevel_box(origin, yaw, (0.0, 0.0, 0.242), (12.8, 12.2, 0.016), color=(0.90, 0.87, 0.80), bevel=0.005, uv_scale=0.8)

    # 2. Rear/East Enclosed Reception Building Core (local x in [-5.8, +2.0], y in [-5.3, +5.3], H=3.85m)
    clay.add_bevel_box(origin, yaw, (-1.9, 0.0, 2.16), (7.8, 10.6, 3.84), color=c_cream, bevel=0.08, segs=3, uv_scale=0.7)
    # Warm lower stone/terracotta wainscot base wrapping the body
    clay.add_bevel_box(origin, yaw, (-1.9, 0.0, 0.64), (7.92, 10.72, 0.80), color=c_terra, bevel=0.025, segs=2, uv_scale=0.9)
    # Teal architectural stringcourse bands (upper & mid Art-Deco horizontal trim)
    satin.add_bevel_box(origin, yaw, (-1.9, 0.0, 1.06), (7.98, 10.78, 0.08), color=c_teal, bevel=0.012)
    satin.add_bevel_box(origin, yaw, (-1.9, 0.0, 3.82), (7.98, 10.78, 0.14), color=c_teal, bevel=0.015)

    # 3. Sweeping Deep-Teal Cantilevered Coastal Canopy Roof (extends 5.0m forward over the open veranda!)
    satin.add_bevel_box(origin, yaw, (0.35, 0.0, 4.22), (13.8, 13.0, 0.30), color=c_teal, bevel=0.055, segs=3)
    # Brushed brass Art-Deco fascia band + warm cream roof soffit ceiling + coral accent trim
    satin.add_bevel_box(origin, yaw, (0.35, 0.0, 4.22), (13.90, 13.10, 0.07), color=c_gold, bevel=0.012)
    satin.add_bevel_box(origin, yaw, (0.35, 0.0, 4.41), (13.3, 12.5, 0.10), color=c_coral, bevel=0.025)
    clay.add_bevel_box(origin, yaw, (0.35, 0.0, 4.04), (13.3, 12.5, 0.06), color=c_cream, bevel=0.010)
    # Flat light-grey weatherproof roof deck inside parapet + crisp low coastal reception skylight monitor (viewable from Overlook!)
    clay.add_bevel_box(origin, yaw, (0.35, 0.0, 4.46), (12.8, 12.0, 0.04), color=(0.82, 0.83, 0.81), bevel=0.008)
    satin.add_bevel_box(origin, yaw, (-1.85, 0.0, 4.58), (3.40, 4.60, 0.22), color=c_teal, bevel=0.025, segs=2)
    satin.add_bevel_box(origin, yaw, (-1.85, 0.0, 4.71), (3.52, 4.72, 0.05), color=c_gold, bevel=0.010)
    glass.add_bevel_box(origin, yaw, (-1.85, 0.0, 4.73), (3.16, 4.36, 0.04), color=(0.76, 0.90, 0.90), bevel=0.004)
    for my_s in (-1.45, 0.0, 1.45):
        satin.add_bevel_box(origin, yaw, (-1.85, my_s, 4.75), (3.20, 0.07, 0.07), color=c_teal_d, bevel=0.006)
    satin.add_bevel_box(origin, yaw, (-1.85, 0.0, 4.75), (0.07, 4.40, 0.07), color=c_teal_d, bevel=0.006)

    # 4. 4 Iconic Coastal Columns supporting the West Veranda Canopy (local x=+6.2, y=-4.9,-1.7,+1.7,+4.9)
    for cy in (-4.9, -1.7, 1.7, 4.9):
        clay.add_bevel_box(origin, yaw, (6.2, cy, 0.50), (0.48, 0.48, 0.54), color=c_stone, bevel=0.022, segs=2)
        satin.add_lathe(origin, yaw, (6.2, cy, 0.76), [
            (0.22, 0.0), (0.22, 0.09), (0.175, 0.12), (0.155, 3.16), (0.21, 3.24), (0.22, 3.30),
        ], segs=24, color=c_teal)
        satin.add_lathe(origin, yaw, (6.2, cy, 0.78), [(0.23, 0.0), (0.23, 0.075)], segs=24, color=c_gold)
        satin.add_lathe(origin, yaw, (6.2, cy, 3.88), [(0.21, 0.0), (0.21, 0.075)], segs=24, color=c_gold)
    # Side north/south mid-columns at local x=+2.2
    for cy in (-4.9, 4.9):
        clay.add_bevel_box(origin, yaw, (2.2, cy, 0.50), (0.46, 0.46, 0.54), color=c_stone, bevel=0.020, segs=2)
        satin.add_lathe(origin, yaw, (2.2, cy, 0.76), [(0.20, 0.0), (0.16, 0.10), (0.15, 3.22), (0.20, 3.30)], segs=20, color=c_teal)

    # 5. Rooftop Crown Signboard ("翠岭私享 · 山林包场处 / 把一整面盛夏，只留给您" — TL quadrant: u=0..0.5, v=0.5..1.0!)
    #    Note: glTF flips image V (image top y=0 -> UV v=1.0, bottom y=1024 -> UV v=0.0)!
    #    Wait: let's verify living_sign.gdshader UV convention! In build_living_city_sample.py:
    #    noticeboard used [(0,0),(1,0),(1,1),(0,1)] bottom-to-top, and street_plaques top half was v=0.52..0.98!
    #    YES!! Top half of PNG = UV v in [0.50, 1.00], Bottom half of PNG = UV v in [0.00, 0.50]!
    sx_c, sz_c = 6.55, 5.42
    satin.add_bevel_box(origin, yaw, (sx_c, 0.0, sz_c), (0.24, 5.96, 1.88), color=c_teal_d, bevel=0.030, segs=2)
    satin.add_bevel_box(origin, yaw, (sx_c, 0.0, sz_c + 0.98), (0.30, 6.12, 0.10), color=c_gold, bevel=0.015)
    for py in (-2.55, 0.0, 2.55):
        metal.add_cyl(origin, yaw, (sx_c, py, 4.35), (sx_c, py, 4.55), 0.055, segs=12, color=c_teal_d)
    # Front (facing West +X) & Back (facing East -X) sign faces!
    signs.add_quad_uv(origin, yaw,
                      [(sx_c + 0.13, -2.86, sz_c - 0.84), (sx_c + 0.13,  2.86, sz_c - 0.84),
                       (sx_c + 0.13,  2.86, sz_c + 0.84), (sx_c + 0.13, -2.86, sz_c + 0.84)],
                      [(0.005, 0.505), (0.495, 0.505), (0.495, 0.995), (0.005, 0.995)])
    signs.add_quad_uv(origin, yaw,
                      [(sx_c - 0.13,  2.86, sz_c - 0.84), (sx_c - 0.13, -2.86, sz_c - 0.84),
                       (sx_c - 0.13, -2.86, sz_c + 0.84), (sx_c - 0.13,  2.86, sz_c + 0.84)],
                      [(0.005, 0.505), (0.495, 0.505), (0.495, 0.995), (0.005, 0.995)])

    # 6. Cheerful Coral-and-Cream Striped Canopy Awning above West Walk-Up Reception Counter & Showcase!
    n_stripes = 12
    aw_len = 8.4
    st_w = aw_len / n_stripes
    for si in range(n_stripes):
        sy = -aw_len * 0.5 + (si + 0.5) * st_w
        col_s = c_coral if si % 2 == 0 else c_cream
        satin.add_bevel_box(origin, yaw, (2.68, sy, 3.24), (1.36, st_w + 0.008, 0.08), color=col_s, bevel=0.010, tilt_y=0.28)
        # Cute scalloped hanging front valance
        satin.add_bevel_box(origin, yaw, (3.32, sy, 2.94), (0.05, st_w + 0.006, 0.22), color=col_s, bevel=0.008)

    # 7. Walk-Up Reception Counter, Visible Concierge Key-Tag Wall, Brass Service Bell & Crystal Glass Window!
    #    Core wall front sits at local x=+2.00; mount the recessed interior backdrop & 24 brass key tags cleanly IN FRONT
    #    of x=+2.00 (at x=+2.01..+2.065) behind crystal glass at x=+2.11 so they read crisply right behind the glass!
    satin.add_bevel_box(origin, yaw, (2.012, 0.50, 2.08), (0.028, 4.24, 1.72), color=(0.18, 0.31, 0.32), bevel=0.004)
    # Warm teak concierge key-tag board framed in brushed gold right inside the reception window!
    satin.add_bevel_box(origin, yaw, (2.034, 0.50, 2.12), (0.024, 3.68, 1.24), color=c_gold, bevel=0.006)
    wood.add_bevel_box(origin, yaw, (2.044, 0.50, 2.12), (0.024, 3.56, 1.14), color=c_teak, bevel=0.006)
    # 3 rows x 8 columns (clean 4+4 split straddling the center window mullion at y=0.50 — ZERO clipped tags!)
    key_ys = [-1.06, -0.66, -0.26, 0.14, 0.86, 1.26, 1.66, 2.06]
    empty_slots = {(0, 6), (1, 3), (1, 6)}
    for kr in range(3):
        for kc, ky in enumerate(key_ys):
            kz = 2.48 - kr * 0.34
            # Tiny horizontal slot strip & brass peg stud
            satin.add_bevel_box(origin, yaw, (2.060, ky, kz + 0.085), (0.014, 0.16, 0.026), color=c_cream, bevel=0.002)
            metal.add_cyl(origin, yaw, (2.055, ky, kz + 0.045), (2.082, ky, kz + 0.045), 0.009, segs=8, color=c_gold)
            if (kr, kc) not in empty_slots:
                # Gleaming hanging brass hotel fob key-tag with tiny circular hole accent
                satin.add_bevel_box(origin, yaw, (2.070, ky, kz - 0.055), (0.016, 0.12, 0.18), color=c_gold, bevel=0.004)
                satin.add_bevel_box(origin, yaw, (2.079, ky, kz - 0.075), (0.006, 0.075, 0.055), color=c_coral if (kr == 0 and kc % 3 == 0) else c_teal_d, bevel=0.001)
    # Crystal glass pane & oiled-teak window frame/mullions cleanly in front of the key-tag board!
    glass.add_quad_uv(origin, yaw,
                      [(2.115, -1.60, 1.24), (2.115, 2.60, 1.24), (2.115, 2.60, 2.92), (2.115, -1.60, 2.92)],
                      [(0, 0), (1, 0), (1, 1), (0, 1)], color=(0.86, 0.96, 0.96))
    for my in (-1.65, 0.50, 2.65):
        wood.add_bevel_box(origin, yaw, (2.10, my, 2.08), (0.14, 0.10, 1.88), color=c_teak, bevel=0.010)
    wood.add_bevel_box(origin, yaw, (2.10, 0.50, 2.96), (0.16, 4.48, 0.12), color=c_teak, bevel=0.012)
    # Oiled-teak walk-up counter top + slatted front apron!
    wood.add_bevel_box(origin, yaw, (2.36, 0.50, 1.22), (0.76, 4.65, 0.09), color=c_teak, bevel=0.014, segs=2, uv_scale=2.0)
    wood.add_bevel_box(origin, yaw, (2.28, 0.50, 0.72), (0.56, 4.45, 0.96), color=c_cream, bevel=0.014)
    for k in range(13):
        wood.add_bevel_box(origin, yaw, (2.57, -1.55 + k * 0.34, 0.72), (0.035, 0.08, 0.88), color=c_teak, bevel=0.005)
    # Lathed brass hotel/resort service call bell + open leather reservation ledger on the counter!
    satin.add_lathe(origin, yaw, (2.50, 1.15, 1.265), [
        (0.085, 0.0), (0.082, 0.018), (0.072, 0.024), (0.068, 0.065), (0.035, 0.092), (0.016, 0.102), (0.018, 0.118), (0.0, 0.120),
    ], segs=22, color=c_gold)
    satin.add_bevel_box(origin, yaw, (2.46, 0.40, 1.28), (0.36, 0.50, 0.032), color=(0.24, 0.38, 0.36), bevel=0.006)
    satin.add_bevel_box(origin, yaw, (2.46, 0.40, 1.30), (0.31, 0.44, 0.014), color=c_cream, bevel=0.003)

    # 8. Glazed 3-Color "Canopy Swatch" Showcase Window (local x=+2.25, y in [-4.5, -2.0] = NORTH side of veranda!)
    wood.add_bevel_box(origin, yaw, (2.30, -3.25, 0.72), (0.68, 2.58, 0.96), color=c_teak, bevel=0.016, segs=2)
    clay.add_bevel_box(origin, yaw, (2.30, -3.25, 1.22), (0.74, 2.66, 0.06), color=c_cream, bevel=0.010)
    # Glass vitrine hood over the 3 artificial canopy swatches
    glass.add_bevel_box(origin, yaw, (2.30, -3.25, 1.72), (0.66, 2.54, 0.94), color=(0.86, 0.94, 0.94), bevel=0.006)
    # 3 miniature 3D artificial foliage canopy samples on lathed brass museum pedestals + swatch plaques!
    sw_uvs = [
        ("green", (0.508, 0.512, 0.662, 0.610)), # 01 · 盛夏翠
        ("gold",  (0.670, 0.512, 0.824, 0.610)), # 02 · 庆典金
        ("pink",  (0.832, 0.512, 0.986, 0.610)), # 03 · 落霞粉
    ]
    for si, (cmode, (u0, v0, u1, v1)) in enumerate(sw_uvs):
        sy = -4.05 + si * 0.80
        satin.add_lathe(origin, yaw, (2.30, sy, 1.25), [(0.11, 0.0), (0.09, 0.03), (0.032, 0.05), (0.030, 0.24), (0.055, 0.26)], segs=18, color=c_gold)
        add_lush_canopy_cluster(B, origin, yaw, (2.30, sy, 1.72), 0.27, seed=810 + si, color_mode=cmode, n_leaves=28)
        # Crisp swatch label plate mounted on front teak cabinet apron directly beneath each swatch!
        signs.add_quad_uv(origin, yaw,
                          [(2.655, sy - 0.30, 0.86), (2.655, sy + 0.30, 0.86),
                           (2.655, sy + 0.30, 1.06), (2.655, sy - 0.30, 1.06)],
                          [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

    # 9. Wall-Mounted Live Booking Schedule Board ("今日山坡包场排期 · 实时看板" — BR quadrant: u=0.5..1.0, v=0..0.5!)
    #    Mounted cleanly on the sunlit south end of the west veranda wall (local x=+2.08, y=+3.95, Z=1.35..2.55)
    wood.add_bevel_box(origin, yaw, (2.06, 3.95, 1.98), (0.10, 1.92, 1.08), color=c_teak, bevel=0.012, segs=2)
    signs.add_quad_uv(origin, yaw,
                      [(2.12, 3.04, 1.48), (2.12, 4.86, 1.48), (2.12, 4.86, 2.48), (2.12, 3.04, 2.48)],
                      [(0.505, 0.005), (0.995, 0.005), (0.995, 0.495), (0.505, 0.495)])

    # 10. Large Freestanding Angled Service Menu & Custom Options Board ("山林私人包场 · 定制选配" — BL quadrant: u=0..0.5, v=0..0.5!)
    #     Placed cleanly at (13.8, 623.0) well clear of the riverfront park bench (X~8.2) & opening a wide path to the River Headgate!
    mb_o = (13.8, 623.0, TERRACE_Z)
    mb_yaw = -math.pi * 0.5 - 0.14  # Facing South-South-West straight toward 06 · 山涧桥!
    for py in (-0.98, 0.98):
        clay.add_bevel_box(mb_o, mb_yaw, (0.0, py, 0.10), (0.34, 0.34, 0.20), color=c_stone, bevel=0.018, segs=2)
        satin.add_bevel_box(mb_o, mb_yaw, (0.0, py, 1.24), (0.09, 0.09, 2.34), color=c_teal_d, bevel=0.010, segs=2)
    wood.add_bevel_box(mb_o, mb_yaw, (0.0, 0.0, 1.62), (0.16, 2.08, 1.18), color=c_teak, bevel=0.016, segs=2)
    satin.add_bevel_box(mb_o, mb_yaw, (0.04, 0.0, 2.26), (0.48, 2.24, 0.055), color=c_teal, bevel=0.010, tilt_y=0.18)
    signs.add_quad_uv(mb_o, mb_yaw,
                      [(0.088, -0.98, 1.08), (0.088, 0.98, 1.08), (0.088, 0.98, 2.16), (0.088, -0.98, 2.16)],
                      [(0.005, 0.005), (0.495, 0.005), (0.495, 0.495), (0.005, 0.495)])
    colliders.append({"name": "GroveMenuBoard", "x": 13.8, "y": TERRACE_Z, "z": -623.0, "sx": 0.45, "sy": 2.3, "sz": 2.25, "yaw": mb_yaw})

    # 11. Side Windows on West & East Facades so the building looks architecturally finished from all 360°!
    for sy_side, sgn in ((-5.32, -1.0), (5.32, 1.0)):
        for wx in (-3.6, -0.4):
            satin.add_bevel_box(origin, yaw, (wx, sy_side, 2.25), (2.20, 0.14, 1.56), color=(0.14, 0.22, 0.24), bevel=0.010)
            wood.add_bevel_box(origin, yaw, (wx, sy_side + 0.06 * sgn, 1.44), (2.36, 0.18, 0.10), color=c_cream, bevel=0.012)
            satin.add_bevel_box(origin, yaw, (wx, sy_side + 0.06 * sgn, 3.06), (2.36, 0.18, 0.10), color=c_teal, bevel=0.012)
            glass.add_bevel_box(origin, yaw, (wx, sy_side + 0.04 * sgn, 2.25), (2.06, 0.04, 1.42), color=(0.80, 0.90, 0.90), bevel=0.004)

    # 12. Cozy Teak Waiting Bench tucked under the South-East veranda shade facing West-South!
    b_o = (21.6, 628.6, TERRACE_Z + 0.24)
    b_yaw = math.pi  # Facing WEST across the veranda!
    for lx in (-0.82, 0.0, 0.82):
        satin.add_bevel_box(b_o, b_yaw, (0.0, lx, 0.24), (0.52, 0.06, 0.46), color=c_teal_d, bevel=0.008)
        # Solid angled backrest upright connecting rear of each leg cleanly up behind both backrest slats!
        satin.add_bevel_box(b_o, b_yaw, (-0.275, lx, 0.66), (0.055, 0.06, 0.46), color=c_teal_d, bevel=0.006, tilt_y=-0.14)
    for k in range(5):
        wood.add_bevel_box(b_o, b_yaw, (-0.18 + k * 0.095, 0.0, 0.48), (0.08, 1.96, 0.036), color=c_teak, bevel=0.006)
    for k in range(2):
        wood.add_bevel_box(b_o, b_yaw, (-0.245 - k * 0.021, 0.0, 0.68 + k * 0.15), (0.032, 1.96, 0.11), color=c_teak, bevel=0.006, tilt_y=-0.14)

    # Pavilion colliders (Scheme 2 facing SOUTH at origin=(17.2, 632.8)):
    # Walkable travertine plinth deck (X=[10.9..23.5], N=[626.2..639.4], top Y=10.24) + smooth South entry step ramp!
    colliders.append({"name": "GrovePavilionPlinth", "x": 17.2, "y": TERRACE_Z, "z": -632.8, "sx": 12.6, "sy": 0.24, "sz": 13.2, "yaw": 0.0})
    step_ang = math.atan2(0.24, 0.85)
    step_len = math.hypot(0.85, 0.24)
    # South steps rise NORTH (-Z in Godot -> yaw=0.0, pitch=+step_ang!) from N=625.35 (Y=10.00) to N=626.20 (Y=10.24)
    colliders.append({
        "name": "GrovePavilionStepRamp",
        "x": 17.2,
        "y": round((TERRACE_Z + 0.12) - 0.08 * math.cos(step_ang) - 0.08, 3),
        "z": round(-(625.775 + 0.08 * math.sin(step_ang)), 3),
        "sx": 10.4, "sy": 0.16, "sz": round(step_len, 3),
        "yaw": 0.0, "pitch": round(step_ang, 4),
    })
    colliders.append({"name": "GrovePavilionCore", "x": 17.2, "y": TERRACE_Z + 0.24, "z": -634.7, "sx": 10.8, "sy": 4.2, "sz": 8.0, "yaw": 0.0})
    for cy in (-4.9, -1.7, 1.7, 4.9):
        colliders.append({"name": "GrovePavilionCol", "x": round(17.2 + cy, 2), "y": TERRACE_Z + 0.24, "z": -626.6, "sx": 0.52, "sy": 4.0, "sz": 0.52, "yaw": 0.0})


def build_mountain_checkin_arch(B, colliders):
    """Open Art-Deco Check-In Archway ("翠岭入口 · 今日全山已约满 · 凭证入林") on East Flank at (31.2, 639.4, 10.00)!"""
    clay, satin, metal, signs = B["clay"], B["satin"], B["metal"], B["signs"]
    origin = (31.2, 639.4, TERRACE_Z)
    yaw = -math.pi * 0.5  # Local +X points SOUTH toward arriving plaza players, local +Y points EAST!
    c_stone  = (0.86, 0.83, 0.77)
    c_teal   = (0.11, 0.42, 0.44)
    c_teal_d = (0.08, 0.28, 0.30)
    c_gold   = (0.84, 0.66, 0.24)
    c_coral  = (0.84, 0.34, 0.28)

    # Twin archway columns at local y = -2.45 and +2.45 (4.5m clear walkable mouth!)
    for py in (-2.45, 2.45):
        clay.add_bevel_box(origin, yaw, (0.0, py, 0.38), (0.62, 0.62, 0.76), color=c_stone, bevel=0.025, segs=2)
        satin.add_lathe(origin, yaw, (0.0, py, 0.76), [
            (0.24, 0.0), (0.20, 0.08), (0.18, 2.74), (0.24, 2.84), (0.20, 2.94), (0.0, 2.98),
        ], segs=24, color=c_teal)
        satin.add_lathe(origin, yaw, (0.0, py, 0.80), [(0.24, 0.0), (0.24, 0.07)], segs=24, color=c_gold)
        satin.add_lathe(origin, yaw, (0.0, py, 3.40), [(0.22, 0.0), (0.22, 0.07)], segs=24, color=c_gold)
        colliders.append({"name": "ArchPost", "x": round(origin[0] + py, 2), "y": TERRACE_Z, "z": round(-origin[1], 2),
                          "sx": 0.66, "sy": 3.6, "sz": 0.66, "yaw": 0.0})

    # Top arch fascia beam + crisp double-sided Arch Banner (TR top half: u=0.505..0.995, v=0.755..0.995!)
    satin.add_bevel_box(origin, yaw, (0.0, 0.0, 3.54), (0.22, 5.20, 1.06), color=c_teal_d, bevel=0.025, segs=2)
    satin.add_bevel_box(origin, yaw, (0.0, 0.0, 4.10), (0.28, 5.38, 0.09), color=c_gold, bevel=0.014)
    # Front (South) & Back (North) banner faces
    signs.add_quad_uv(origin, yaw,
                      [( 0.12, -2.42, 3.06), ( 0.12,  2.42, 3.06), ( 0.12,  2.42, 4.02), ( 0.12, -2.42, 4.02)],
                      [(0.505, 0.755), (0.995, 0.755), (0.995, 0.995), (0.505, 0.995)])
    signs.add_quad_uv(origin, yaw,
                      [(-0.12,  2.42, 3.06), (-0.12, -2.42, 3.06), (-0.12, -2.42, 4.02), (-0.12,  2.42, 4.02)],
                      [(0.505, 0.755), (0.995, 0.755), (0.995, 0.995), (0.505, 0.995)])

    # Stainless tripod check-in gate housing tucked on the EAST post (arm swung open so player walks straight through!)
    metal.add_bevel_box(origin, yaw, (0.0, 1.98, 0.50), (0.86, 0.28, 1.00), color=(0.74, 0.77, 0.79), bevel=0.020, segs=2)
    satin.add_bevel_box(origin, yaw, (0.0, 1.98, 1.01), (0.88, 0.30, 0.045), color=c_teal, bevel=0.008)
    # Green LED "OPEN" badge + swung-aside chrome arm (never blocking walkway!)
    satin.add_cyl(origin, yaw, (0.43, 1.98, 0.88), (0.45, 1.98, 0.88), 0.042, segs=14, color=(0.24, 0.78, 0.42))
    metal.add_cyl(origin, yaw, (0.0, 1.82, 0.82), (0.0, 1.62, 0.32), 0.022, segs=10, color=(0.82, 0.84, 0.86))
    # Two brass-and-coral velvet rope stanchions framing the outer flanks
    for sy in (-3.65, 3.65):
        satin.add_lathe(origin, yaw, (0.0, sy, 0.0), [(0.16, 0.0), (0.15, 0.04), (0.04, 0.06), (0.036, 0.92), (0.065, 0.98), (0.0, 1.02)], segs=16, color=c_gold)
        y_end = -2.45 if sy < 0 else 2.45
        rope_pts = [(0.0, sy + (y_end - sy) * t, 0.86 - 0.16 * 4.0 * t * (1.0 - t)) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
        satin.add_swept_tube(origin, yaw, rope_pts, radius=0.022, segs=8, samples_per_seg=3, color=c_coral)


def build_mountain_steps_and_overlook(B, ground_z, colliders):
    """
    Walkable Mountain-Foot Stepped Stone Path & Mid-Slope Overlook Deck (X=24.5, N=643.8..655.2):
    - 16 wide travertine stone steps deeply grounded into the hillside rising cleanly from Z=10.0 to Z=15.65
    - Smooth continuous walkable ramp collider + mid-slope teak overlook deck (N=651.8..655.2) with coastal railing & bench!
    """
    clay, wood, satin = B["clay"], B["wood"], B["satin"]
    c_stone  = (0.83, 0.80, 0.74)
    c_cheek  = (0.76, 0.73, 0.67)
    c_teak   = (0.54, 0.37, 0.22)
    c_teal   = (0.11, 0.42, 0.44)
    c_gold   = (0.84, 0.66, 0.24)

    cx = 31.2
    n_start, z_start = 640.30, TERRACE_Z + 0.04
    n_end,   z_end   = 649.10, 14.97  # Effortless 29.5° coastal resort stair grade (<30° -> 100% smooth on untouched TownPlayer!)
    n_steps = 16
    dn = (n_end - n_start) / n_steps
    dz = (z_end - z_start) / n_steps
    w_stair = 3.10
    deck_z = z_end + 0.03  # 15.00m (100% clear of mountain slope across the entire walkable teak balcony!)

    # Deeply grounded travertine stone steps (each step extends 2.2m down into slope/plaza -> ZERO floating gaps!)
    for i in range(n_steps):
        sn = n_start + (i + 0.5) * dn
        sz_top = z_start + (i + 1) * dz
        h_skirt = max(0.35, sz_top - TERRACE_Z + 0.40)
        clay.add_bevel_box((cx, sn, sz_top - h_skirt * 0.5), 0.0, (0, 0, 0), (w_stair, dn + 0.06, h_skirt), color=c_stone, bevel=0.015, segs=2, uv_scale=0.8)
    # Low beveled masonry cheek walls flanking the steps (trimmed neatly BELOW the Z=15.0 teak landing so zero triangle pokes through!)
    slope_ang = math.atan2(z_end - z_start, n_end - n_start)
    n_deck_s, n_deck_n = 648.00, 650.35
    deck_n = 0.5 * (n_deck_s + n_deck_n)
    deck_d = n_deck_n - n_deck_s
    x_deck_w, x_deck_e = 28.00, 33.75  # Trim East wing cleanly off the rising NE grass hump while keeping West wing at X=28.00!
    deck_cx = 0.5 * (x_deck_w + x_deck_e)
    deck_w = x_deck_e - x_deck_w

    cheek_n1 = n_deck_s + 0.15
    cheek_z1 = z_start + ((cheek_n1 - n_start) / (n_end - n_start)) * (z_end - z_start)
    cheek_len = math.hypot(cheek_n1 - n_start, cheek_z1 - z_start)

    # Matching coastal-teak boardwalk balustrade palette so Overlook Deck & Timber Boardwalk read as ONE seamless work!
    c_piling = (0.34, 0.23, 0.14)
    c_beam   = (0.40, 0.27, 0.16)
    c_post   = (0.38, 0.26, 0.16)
    c_rail   = (0.58, 0.41, 0.25)
    c_iron   = (0.19, 0.22, 0.24)
    metal = B["metal"]

    def _add_deck_post(px_p, pn_p, pz_p, h_p=0.96):
        metal.add_bevel_box((px_p, pn_p, pz_p + 0.04), 0.0, (0, 0, 0), (0.105, 0.105, 0.09), color=c_iron, bevel=0.005)
        wood.add_bevel_box((px_p, pn_p, pz_p + h_p * 0.5), 0.0, (0, 0, 0), (0.078, 0.078, h_p), color=c_post, bevel=0.010)
        satin.add_bevel_box((px_p, pn_p, pz_p + h_p - 0.14), 0.0, (0, 0, 0), (0.086, 0.086, 0.055), color=c_teal, bevel=0.004)
        satin.add_bevel_box((px_p, pn_p, pz_p + h_p + 0.025), 0.0, (0, 0, 0), (0.094, 0.094, 0.032), color=c_gold, bevel=0.006)

    # Stair side handrails STOP CLEANLY AT THE DECK SOUTH EDGE (n_rail_top = n_deck_s + 0.10 = 648.10) — ZERO rails jutting into landing!
    n_rail_top = n_deck_s + 0.10
    z_rail_top = z_start + ((n_rail_top - n_start) / (n_end - n_start)) * (z_end - z_start)
    for sx in (-w_stair * 0.5 - 0.14, w_stair * 0.5 + 0.14):
        clay.add_bevel_box((cx + sx, 0.5 * (n_start + cheek_n1), 0.5 * (z_start + cheek_z1) - 0.48), 0.0,
                           (0, 0, 0), (0.28, cheek_len, 1.10), color=c_cheek, bevel=0.020, tilt_x=slope_ang)
        for k in range(4):
            t = k / 3.0
            pn = n_start + t * (n_rail_top - n_start)
            pz = z_start + t * (z_rail_top - z_start)
            satin.add_cyl((cx + sx, pn, pz + 0.18), 0.0, (0, 0, 0), (0, 0, 0.92), 0.028, segs=10, color=c_teal)
            satin.add_cyl((cx + sx, pn, pz + 1.09), 0.0, (0, 0, 0), (0, 0, 0.045), 0.036, segs=10, color=c_gold)
        # Sloped handrail climbs cleanly from bottom post straight into the South-edge deck balustrade post!
        wood.add_cyl((cx + sx, n_start, z_start + 1.10), 0.0,
                     (0, 0, 0), (0, n_rail_top - n_start, (deck_z + 0.96) - (z_start + 1.10)), 0.036, segs=12, color=c_rail)
        metal.add_cyl((cx + sx, n_start, z_start + 0.68), 0.0,
                      (0, 0, 0), (0, n_rail_top - n_start, (deck_z + 0.64) - (z_start + 0.68)), 0.015, segs=8, color=c_iron)

    # Stair side handrail colliders ALSO stop cleanly at n_rail_top = 648.10 -> wide-open landing turn both West & East!
    for sgn, rname in ((-1.0, "GroveStairRailW"), (1.0, "GroveStairRailE")):
        r_ang = math.atan2(z_rail_top - TERRACE_Z, n_rail_top - n_start)
        r_len = math.hypot(n_rail_top - n_start, z_rail_top - TERRACE_Z)
        colliders.append({
            "name": rname,
            "x": round(cx + sgn * (w_stair * 0.5 + 0.14), 3),
            "y": round(0.5 * (TERRACE_Z + z_rail_top), 3),
            "z": round(-0.5 * (n_start + n_rail_top), 3),
            "sx": 0.24, "sy": 1.30, "sz": round(r_len, 3),
            "yaw": 0.0, "pitch": round(r_ang, 4),
        })

    # Grounded dark-teak timber pilings & cross-beams supporting the cantilevered W/E Overlook wings (unifying with the timber boardwalk!)
    clay.add_bevel_box((cx, n_end + 0.60, deck_z - 1.45), 0.0, (0, 0, 0), (w_stair - 0.10, 1.20, 2.70), color=c_cheek, bevel=0.03, segs=2, uv_scale=0.5)
    for px_abs in (x_deck_w + 0.45, x_deck_e - 0.45):
        for pn in (n_deck_s + 0.35, n_deck_n - 0.35):
            gz_p = ground_z(px_abs, pn)
            z_bot_p = min(gz_p - 1.50, deck_z - 2.40)
            wood.add_cyl((px_abs, pn, z_bot_p), 0.0, (0, 0, 0), (0, 0, (deck_z - 0.14) - z_bot_p), 0.125, segs=10, color=c_piling)
            metal.add_cyl((px_abs, pn, deck_z - 0.36), 0.0, (0, 0, 0), (0, 0, 0.16), 0.142, segs=10, color=c_iron)
        wood.add_cyl((px_abs, n_deck_s + 0.20, deck_z - 0.20), 0.0, (0, 0, 0), (0, n_deck_n - n_deck_s - 0.40, 0), 0.08, segs=8, color=c_beam)
        dir_in = 1.0 if px_abs < cx else -1.0
        # Stop brace cleanly at the outer masonry stair cheek BELOW the stone treads (ZERO poke-through on steps!)
        brace_dx = (cx + (-w_stair * 0.5 if px_abs < cx else w_stair * 0.5)) - px_abs
        wood.add_cyl((px_abs, n_deck_s + 0.35, deck_z - 1.75), 0.0, (0, 0, 0), (brace_dx * 0.92, 0.0, 1.15), 0.055, segs=6, color=c_piling)

    # Slatted 3D Coastal-Teak Overlook Deck Planks + dark fascia rim (matching the timber boardwalk seamlessly!)
    wood.add_bevel_box((cx, 0.5 * (n_end + n_deck_n), deck_z - 0.11), 0.0, (0, 0, 0), (w_stair + 0.12, n_deck_n - n_end, 0.12), color=c_beam, bevel=0.010)
    wing_w_l = (cx - w_stair * 0.5) - x_deck_w
    wing_w_r = x_deck_e - (cx + w_stair * 0.5)
    wood.add_bevel_box((x_deck_w + wing_w_l * 0.5, deck_n, deck_z - 0.11), 0.0, (0, 0, 0), (wing_w_l, deck_d, 0.12), color=c_beam, bevel=0.010)
    wood.add_bevel_box((x_deck_e - wing_w_r * 0.5, deck_n, deck_z - 0.11), 0.0, (0, 0, 0), (wing_w_r, deck_d, 0.12), color=c_beam, bevel=0.010)
    # 3D slatted planks across the full U-wrap deck (North-South planks matching boardwalk plank orientation at X=28.0!)
    plank_pal = ((0.60, 0.43, 0.27), (0.54, 0.38, 0.23), (0.65, 0.48, 0.31))
    n_dk_planks = int(math.floor(deck_w / 0.245))
    for pi in range(n_dk_planks):
        px_p = x_deck_w + 0.12 + pi * (deck_w - 0.24) / max(1, n_dk_planks - 1)
        in_stair_mouth = (px_p > cx - w_stair * 0.5 - 0.02) and (px_p < cx + w_stair * 0.5 + 0.02)
        pn_0 = n_end - 0.04 if in_stair_mouth else n_deck_s + 0.04
        pn_1 = n_deck_n - 0.04
        wood.add_bevel_box((px_p, 0.5 * (pn_0 + pn_1), deck_z - 0.028), 0.0, (0, 0, 0),
                           (0.215, pn_1 - pn_0, 0.056), color=plank_pal[pi % 3], bevel=0.005, uv_scale=1.35)

    # Safety edge rail colliders around East, North & South-flank of overlook deck (WEST edge X=28.0 OPEN to timber boardwalk!)
    colliders.append({"name": "OverlookRailE",  "x": round(x_deck_e, 3), "y": round(deck_z, 3), "z": round(-deck_n, 3), "sx": 0.22, "sy": 1.6, "sz": round(deck_d, 3), "yaw": 0.0})
    colliders.append({"name": "OverlookRailN",  "x": round(deck_cx, 3), "y": round(deck_z, 3), "z": round(-n_deck_n, 3), "sx": round(deck_w, 3), "sy": 2.2, "sz": 0.24, "yaw": 0.0})
    colliders.append({"name": "OverlookRailSW", "x": round(x_deck_w + wing_w_l * 0.5, 3), "y": round(deck_z, 3), "z": round(-n_deck_s, 3), "sx": round(wing_w_l, 3), "sy": 1.6, "sz": 0.22, "yaw": 0.0})
    colliders.append({"name": "OverlookRailSE", "x": round(x_deck_e - wing_w_r * 0.5, 3), "y": round(deck_z, 3), "z": round(-n_deck_s, 3), "sx": round(wing_w_r, 3), "sy": 1.6, "sz": 0.22, "yaw": 0.0})

    # Unified Coastal-Teak & Iron Safety Railings around Overlook Deck (meeting stair handrails cleanly at n_deck_s + 0.10!)
    rail_segs = [
        ((x_deck_w + 0.08, n_deck_s + 0.10), (cx - w_stair * 0.5 - 0.14, n_deck_s + 0.10)), # SW
        ((cx + w_stair * 0.5 + 0.14, n_deck_s + 0.10), (x_deck_e - 0.10, n_deck_s + 0.10)), # SE
        ((x_deck_e - 0.10, n_deck_s + 0.10), (x_deck_e - 0.10, n_deck_n - 0.10)),           # E
        ((x_deck_w + 0.08, n_deck_n - 0.10), (x_deck_e - 0.10, n_deck_n - 0.10)),           # N
    ]
    for (x0, n0), (x1, n1) in rail_segs:
        wood.add_cyl((x0, n0, deck_z + 0.96), 0.0, (0, 0, 0), (x1 - x0, n1 - n0, 0), 0.036, segs=10, color=c_rail)
        metal.add_cyl((x0, n0, deck_z + 0.64), 0.0, (0, 0, 0), (x1 - x0, n1 - n0, 0), 0.014, segs=8, color=c_iron)
        metal.add_cyl((x0, n0, deck_z + 0.34), 0.0, (0, 0, 0), (x1 - x0, n1 - n0, 0), 0.014, segs=8, color=c_iron)
        n_posts = max(2, int(round(math.hypot(x1 - x0, n1 - n0) / 1.8)) + 1)
        for pi in range(n_posts):
            t = pi / max(1, n_posts - 1)
            _add_deck_post(x0 + t * (x1 - x0), n0 + t * (n1 - n0), deck_z, h_p=0.96)

    # Cozy teak viewing bench tucked along the EAST viewing wing (with solid angled teal backrest uprights — ZERO floating wood!)
    bo = (cx + 1.65, n_deck_n - 0.44, deck_z)
    byaw = -math.pi * 0.5
    for lx in (-0.65, 0.0, 0.65):
        satin.add_bevel_box(bo, byaw, (0.0, lx, 0.24), (0.50, 0.06, 0.46), color=c_teal, bevel=0.008)
        satin.add_bevel_box(bo, byaw, (-0.275, lx, 0.66), (0.055, 0.06, 0.46), color=c_teal, bevel=0.006, tilt_y=-0.14)
    for k in range(5):
        wood.add_bevel_box(bo, byaw, (-0.18 + k * 0.095, 0.0, 0.48), (0.08, 1.56, 0.036), color=c_teak, bevel=0.006)
    for k in range(2):
        wood.add_bevel_box(bo, byaw, (-0.245 - k * 0.021, 0.0, 0.68 + k * 0.15), (0.032, 1.56, 0.11), color=c_teak, bevel=0.006, tilt_y=-0.14)


def build_river_headwall_culvert(B, ground_z, colliders):
    """
    Direction I 「翠岭恒流源头 · 一级循环水闸」 — Three-Arch Coastal Art-Deco River Source Culvert Headwall!
    Seamlessly terminates the rootless river channel (X=[-12.10..+5.04], N=644.0, Z_water=9.03) with:
      1. 3 true semicircular travertine stone arches (center R=2.50m, sides R=1.60m) with curved voussoirs,
         stepped Art-Deco keystones, brushed-brass intrados moldings & 4 heavy cutwater piers anchored underwater.
      2. Deep shadowed dark-slate barrel-vault tunnel chambers (N=642.2..645.2) completely concealing the mountain
         behind the arches, fitted with riveted dark-iron trash-rack grates & dimly glimpsed twin culvert throats.
      3. Animated outflow water & frothy white discharge plumes (Grove_Culvert_Water) feathering seamlessly into river.
      4. Stepped coastal entablature, turquoise tile frieze, brass plaque ("翠岭恒流源头 · 一级循环水闸"),
         and trailing hillside foliage softening the shoulders where masonry meets the mountain.
      5. East Quay Corner Hydrological Flow-Gauge Control Cabinet ("恒定丰水 100%") + twin red/teal handwheel valves
         + bolted galvanized feed pipe running neatly into the mountain foot toward the fake trees!
    """
    clay, metal, satin, foliage = B["clay"], B["metal"], B["satin"], B["foliage"]
    csigns, cwater = B["culvert_signs"], B["culvert_water"]

    # Local frame: origin=(-3.53, 642.20, 0.0), yaw=-pi/2 -> +X=SOUTH, +Y=EAST, +Z=UP!
    origin = (-3.53, 642.20, 0.0)
    yaw = -math.pi * 0.5

    c_stone  = (0.85, 0.82, 0.76)
    c_cream  = (0.93, 0.90, 0.83)
    c_terra  = (0.74, 0.54, 0.42)
    c_teal   = (0.11, 0.42, 0.44)
    c_teal_d = (0.08, 0.27, 0.29)
    c_gold   = (0.85, 0.67, 0.24)
    c_coral  = (0.80, 0.24, 0.18)
    c_dark   = (0.025, 0.045, 0.055)
    c_iron   = (0.14, 0.17, 0.19)
    c_galv   = (0.64, 0.67, 0.69)

    z_spring = 9.35
    z_frieze = 12.60
    x_front  = 0.0
    x_vault  = -3.00

    # --- 1. THREE TRUE SEMICIRCULAR ARCH BAYS (West, Center, East) ---
    # Pier inner faces: West bay [-8.00..-4.05] (center -6.025, span 3.95? Let's make exact symmetric bays!)
    # Piers at ly = -8.65, -3.55, +3.55, +8.65 (width 1.30m -> clear bay widths: Side 3.80m, Center 5.80m!)
    arches = [
        (-6.10, 1.72, -8.00, -4.20),  # West arch
        ( 0.00, 2.58, -2.90,  2.90),  # Center main arch
        ( 6.10, 1.72,  4.20,  8.00),  # East arch
    ]
    arch_segs = 18
    for yc, r_in, y_min, y_max in arches:
        r_out = r_in + 0.34
        # Curved arch spandrel front wall + beveled stone voussoir ring + brass intrados + dark barrel vault!
        for i in range(arch_segs):
            a0 = math.pi * (1.0 - i / arch_segs)        # pi -> 0 (left to right along +ly!)
            a1 = math.pi * (1.0 - (i + 1) / arch_segs)
            y0_in, z0_in = yc + r_in * math.cos(a0), z_spring + r_in * math.sin(a0)
            y1_in, z1_in = yc + r_in * math.cos(a1), z_spring + r_in * math.sin(a1)
            y0_ou, z0_ou = yc + r_out * math.cos(a0), z_spring + r_out * math.sin(a0)
            y1_ou, z1_ou = yc + r_out * math.cos(a1), z_spring + r_out * math.sin(a1)

            # Front spandrel masonry above voussoir ring up to frieze (facing SOUTH +X!)
            clay.add_quad_uv(origin, yaw,
                             [(x_front, y0_ou, z0_ou), (x_front, y1_ou, z1_ou),
                              (x_front, y1_ou, z_frieze), (x_front, y0_ou, z_frieze)],
                             [(0, 0), (0.5, 0), (0.5, 1.0), (0, 1.0)], color=c_stone)
            # Proud stone voussoir arch ring front face (x = +0.10) + outer rim bevel!
            clay.add_quad_uv(origin, yaw,
                             [(0.10, y0_in, z0_in), (0.10, y1_in, z1_in),
                              (0.10, y1_ou, z1_ou), (0.10, y0_ou, z0_ou)],
                             [(0, 0), (0.3, 0), (0.3, 0.3), (0, 0.3)], color=c_cream)
            clay.add_quad_uv(origin, yaw,
                             [(0.10, y0_ou, z0_ou), (0.10, y1_ou, z1_ou),
                              (x_front, y1_ou, z1_ou), (x_front, y0_ou, z0_ou)],
                             [(0, 0), (0.3, 0), (0.3, 0.1), (0, 0.1)], color=c_stone)
            # Slender brushed-brass arch intrados molding lip right at mouth (x = +0.12 .. -0.05)
            satin.add_quad_uv(origin, yaw,
                              [(0.12, y0_in, z0_in), (-0.06, y0_in, z0_in),
                               (-0.06, y1_in, z1_in), (0.12, y1_in, z1_in)],
                              [(0, 0), (1, 0), (1, 1), (0, 1)], color=c_gold)
            # Deep shadowed curved dark-slate barrel vault ceiling inside tunnel (x = -0.06 .. x_vault)!
            satin.add_quad_uv(origin, yaw,
                              [(-0.06, y0_in, z0_in), (x_vault, y0_in, z0_in),
                               (x_vault, y1_in, z1_in), (-0.06, y1_in, z1_in)],
                              [(0, 0), (1, 0), (1, 1), (0, 1)], color=c_dark)

        # Fill tiny lower triangular spandrel corners beside the arch ring out to pier edges [y_min, yc - r_out] & [yc + r_out, y_max]
        for yl, yr in ((y_min, yc - r_out), (yc + r_out, y_max)):
            if yr > yl + 0.02:
                clay.add_quad_uv(origin, yaw,
                                 [(x_front, yl, z_spring), (x_front, yr, z_spring),
                                  (x_front, yr, z_frieze), (x_front, yl, z_frieze)],
                                 [(0, 0), (0.4, 0), (0.4, 1.0), (0, 1.0)], color=c_stone)
        # Sculpted trapezoidal Art-Deco keystone at arch crown!
        clay.add_bevel_box(origin, yaw, (0.12, yc, z_spring + r_in + 0.24), (0.28, 0.42, 0.56), color=c_cream, bevel=0.018, segs=2)
        satin.add_bevel_box(origin, yaw, (0.27, yc, z_spring + r_in + 0.24), (0.04, 0.16, 0.34), color=c_teal, bevel=0.006)

        # Deep dark shadowed tunnel interior sidewalls & solid dark backing wall (concealing mountain behind arches!)
        satin.add_quad_uv(origin, yaw,
                          [(x_vault, yc - r_in - 0.15, 8.2), (x_vault, yc + r_in + 0.15, 8.2),
                           (x_vault, yc + r_in + 0.15, z_spring + r_in + 0.2), (x_vault, yc - r_in - 0.15, z_spring + r_in + 0.2)],
                          [(0, 0), (1, 0), (1, 1), (0, 1)], color=c_dark)
        # Underwater/springing dark side cheeks inside vault
        satin.add_quad_uv(origin, yaw,
                          [(0.0, yc - r_in, 8.2), (x_vault, yc - r_in, 8.2),
                           (x_vault, yc - r_in, z_spring + 0.05), (0.0, yc - r_in, z_spring + 0.05)],
                          [(0, 0), (1, 0), (1, 1), (0, 1)], color=c_dark)
        satin.add_quad_uv(origin, yaw,
                          [(x_vault, yc + r_in, 8.2), (0.0, yc + r_in, 8.2),
                           (0.0, yc + r_in, z_spring + 0.05), (x_vault, yc + r_in, z_spring + 0.05)],
                          [(0, 0), (1, 0), (1, 1), (0, 1)], color=c_dark)

        # Riveted dark-iron half-submerged trash-rack grate recessed at x = -0.68!
        n_bars = 11 if r_in > 2.0 else 7
        for bi in range(n_bars):
            by = yc - (r_in - 0.22) + (2.0 * (r_in - 0.22)) * (bi / max(1, n_bars - 1))
            dy_c = abs(by - yc)
            z_arch_top = z_spring + math.sqrt(max(0.05, r_in * r_in - dy_c * dy_c))
            metal.add_cyl(origin, yaw, (-0.68, by, 8.55), (-0.68, by, z_arch_top), 0.036, segs=8, color=c_iron)
        for hz in (9.55, 10.35):
            if hz < z_spring + r_in - 0.35:
                hw = math.sqrt(max(0.1, r_in * r_in - (hz - z_spring) ** 2))
                metal.add_bevel_box(origin, yaw, (-0.64, yc, hz), (0.08, hw * 2.0, 0.085), color=c_iron, bevel=0.008)

        # Faintly glimpsed submerged dark-iron circular pump-discharge culvert throats deep inside the vault (x = -2.3)!
        pipe_r = 0.72 if r_in > 2.0 else 0.56
        pipe_ys = (yc - 0.95, yc + 0.95) if r_in > 2.0 else (yc,)
        for py in pipe_ys:
            metal.add_lathe(origin, yaw, (-2.85, py, 9.45), [
                (pipe_r + 0.08, 0.0), (pipe_r + 0.08, 0.75), (pipe_r, 0.80), (pipe_r, 0.0),
            ], segs=20, color=(0.11, 0.14, 0.16), axis='X')

    # --- 2. FOUR MONUMENTAL CUTWATER BUTTRESS PIERS (West Wing, Inner-W, Inner-E, East Wing) ---
    pier_specs = [
        (-8.85, 1.85, True),   # West wing tying cleanly into West quay wall X=-12.1..-13.3
        (-3.55, 1.32, False),  # Inner-West cutwater pier
        ( 3.55, 1.32, False),  # Inner-East cutwater pier
        ( 8.85, 1.85, True),   # East wing tying cleanly into East quay wall X=+4.4..+6.2
    ]
    for py, pw, is_wing in pier_specs:
        # Main stone pier shaft from deep underwater (Z=8.0) up to parapet (Z=13.75)
        clay.add_bevel_box(origin, yaw, (-0.95, py, 10.88), (2.20, pw, 5.76), color=c_stone, bevel=0.035, segs=2, uv_scale=0.55)
        # Beveled protruding river cutwater nose (+X south!)
        clay.add_bevel_box(origin, yaw, (0.32, py, 10.75), (0.68, pw * 0.72, 5.50), color=c_cream, bevel=0.08, segs=2, uv_scale=0.6)
        # Warm terracotta waterline plinth band (Z=8.85..9.72)
        clay.add_bevel_box(origin, yaw, (0.34, py, 9.28), (0.76, pw * 0.82, 0.88), color=c_terra, bevel=0.022, segs=2)
        # Turquoise coastal tile accent collar + gold ring near pier capital
        satin.add_bevel_box(origin, yaw, (0.34, py, 12.82), (0.76, pw * 0.84, 0.42), color=c_teal, bevel=0.015)
        satin.add_bevel_box(origin, yaw, (0.34, py, 13.08), (0.80, pw * 0.88, 0.08), color=c_gold, bevel=0.010)
        # Stepped travertine pier cap + lathed coastal brass finial orb!
        clay.add_bevel_box(origin, yaw, (0.18, py, 13.86), (1.12, pw * 0.94, 0.24), color=c_cream, bevel=0.022, segs=2)
        satin.add_lathe(origin, yaw, (0.28, py, 13.98), [
            (0.24, 0.0), (0.20, 0.08), (0.14, 0.14), (0.22, 0.30), (0.19, 0.44), (0.09, 0.52), (0.0, 0.55),
        ], segs=18, color=c_gold if not is_wing else c_teal)

    # --- 3. STEPPED COASTAL ART-DECO ENTABLATURE, HEADGATE PLAQUE & HILLSIDE RETAINING DECK ---
    # Deep-teal tile frieze + travertine cornice + brushed gold molding spanning full 19.6m width!
    satin.add_bevel_box(origin, yaw, (-0.10, 0.0, 12.92), (0.48, 19.4, 0.64), color=c_teal, bevel=0.018)
    clay.add_bevel_box(origin, yaw, (0.06, 0.0, 13.42), (0.88, 19.8, 0.36), color=c_cream, bevel=0.028, segs=2)
    satin.add_bevel_box(origin, yaw, (0.10, 0.0, 13.64), (0.94, 19.9, 0.09), color=c_gold, bevel=0.012)
    # Solid masonry parapet & hillside retaining deck + full-height grounded side wing retaining walls (ZERO hovering slab overhang!)
    clay.add_bevel_box(origin, yaw, (-4.10, 0.0, 13.10), (7.60, 19.2, 1.25), color=c_stone, bevel=0.04, segs=2, uv_scale=0.45)
    for wy in (-9.10, 9.10):
        clay.add_bevel_box(origin, yaw, (-4.10, wy, 11.45), (7.50, 1.05, 3.60), color=c_stone, bevel=0.03, segs=2, uv_scale=0.50)
    clay.add_bevel_box(origin, yaw, (0.0, 0.0, 13.88), (0.42, 19.2, 0.42), color=c_stone, bevel=0.018)
    # Stepped Art-Deco Central Pediment holding the crisp "翠岭恒流源头 · 一级循环水闸" plaque!
    clay.add_bevel_box(origin, yaw, (-0.12, 0.0, 14.32), (0.72, 6.20, 1.48), color=c_cream, bevel=0.032, segs=2)
    satin.add_bevel_box(origin, yaw, (-0.08, 0.0, 15.10), (0.80, 6.40, 0.12), color=c_gold, bevel=0.015)
    satin.add_bevel_box(origin, yaw, (-0.12, 0.0, 15.32), (0.64, 3.60, 0.34), color=c_teal, bevel=0.022, segs=2)
    satin.add_bevel_box(origin, yaw, (0.24, 0.0, 14.28), (0.12, 5.20, 1.24), color=c_teal_d, bevel=0.018)
    # Crisp Headgate Plaque face (culvert_signs_atlas.png top half -> UV v=0.505..0.995!)
    csigns.add_quad_uv(origin, yaw,
                       [(0.315, -2.50, 13.72), (0.315,  2.50, 13.72),
                        (0.315,  2.50, 14.84), (0.315, -2.50, 14.84)],
                       [(0.005, 0.505), (0.995, 0.505), (0.995, 0.995), (0.005, 0.995)])

    # Pass B handles the sculpted rocky gorge shoulders, living roof ledges & cascading ivy drapes!

    # --- 4. ANIMATED OUTFLOW WATER & WHITE DISCHARGE FOAM SHEET (N=637.2..644.8, Z=9.075) ---
    nx_w, ny_w = 24, 14
    x_w0, x_w1 = -12.05, 5.00
    n_w0, n_w1 = 637.20, 644.80
    z_w = 9.075
    w_grid = []
    for j in range(ny_w + 1):
        row = []
        tn = j / ny_w  # 0=South blend edge, 1=North deep inside arch
        wn = n_w0 + tn * (n_w1 - n_w0)
        for i in range(nx_w + 1):
            tx = i / nx_w  # 0=West, 1=East
            wx = x_w0 + tx * (x_w1 - x_w0)
            row.append((cwater.bm.verts.new(Vector((wx, wn, z_w))), tx, 1.0 - tn))  # 1-tn so glTF V-flip yields uv.y=tn!
        w_grid.append(row)
    for j in range(ny_w):
        for i in range(nx_w):
            v00, u00, wv00 = w_grid[j][i]
            v10, u10, wv10 = w_grid[j][i + 1]
            v11, u11, wv11 = w_grid[j + 1][i + 1]
            v01, u01, wv01 = w_grid[j + 1][i]
            f = cwater.bm.faces.new((v00, v10, v11, v01))
            f.smooth = True
            uvs = [(u00, wv00), (u10, wv10), (u11, wv11), (u01, wv01)]
            for li, l in enumerate(f.loops):
                l[cwater.uv].uv = uvs[li]

    # --- 5. EAST QUAY CORNER HYDROLOGICAL FLOW-GAUGE CONTROL CABINET & BOLTED SUPPLY PIPE ---
    # Standing cleanly at (X=6.60, N=640.50, Z=10.00), angled gently South-West toward the east river promenade!
    cab_o = (6.60, 640.50, TERRACE_Z)
    cab_yaw = -math.pi * 0.5 - 0.34
    # Travertine base plinth + deep-teal enameled instrument cabinet + overhanging weather hood
    clay.add_bevel_box(cab_o, cab_yaw, (0.0, 0.0, 0.12), (0.64, 0.98, 0.24), color=c_stone, bevel=0.020, segs=2)
    satin.add_bevel_box(cab_o, cab_yaw, (0.0, 0.0, 0.88), (0.48, 0.84, 1.32), color=c_teal, bevel=0.024, segs=2)
    satin.add_bevel_box(cab_o, cab_yaw, (0.04, 0.0, 1.56), (0.62, 0.94, 0.075), color=c_teal_d, bevel=0.012, tilt_y=0.14)
    satin.add_bevel_box(cab_o, cab_yaw, (0.0, 0.0, 1.50), (0.50, 0.86, 0.045), color=c_gold, bevel=0.008)
    # Recessed brass bezel around the circular "恒定丰水 100%" dial gauge (exact 1:1 square UV crop u=[0.129..0.371], v=[0.008..0.492] -> PERFECT CIRCLE!)
    satin.add_lathe(cab_o, cab_yaw, (0.24, 0.0, 1.18), [(0.245, 0.0), (0.245, 0.045), (0.215, 0.048), (0.215, 0.015)], segs=28, color=c_gold, axis='X')
    csigns.add_quad_uv(cab_o, cab_yaw,
                       [(0.268, -0.22, 0.96), (0.268,  0.22, 0.96),
                        (0.268,  0.22, 1.40), (0.268, -0.22, 1.40)],
                       [(0.129, 0.008), (0.371, 0.008), (0.371, 0.492), (0.129, 0.492)])
    # Lower front face instruction plate ("翠岭河道循环供水站 · 一号表箱" — BR quadrant!)
    satin.add_bevel_box(cab_o, cab_yaw, (0.245, 0.0, 0.62), (0.024, 0.72, 0.36), color=c_gold, bevel=0.005)
    csigns.add_quad_uv(cab_o, cab_yaw,
                       [(0.262, -0.34, 0.46), (0.262,  0.34, 0.46),
                        (0.262,  0.34, 0.78), (0.262, -0.34, 0.78)],
                       [(0.508, 0.008), (0.992, 0.008), (0.992, 0.492), (0.508, 0.492)])

    # Heavy bolted galvanized water-feed pipe emerging from East headwall wing (X=5.95, N=642.4) -> twin valve manifold -> straight INTO hillside wall!
    pipe_pts = [
        (5.90, 642.40, TERRACE_Z + 0.44),
        (6.80, 642.40, TERRACE_Z + 0.44),
        (7.55, 642.65, TERRACE_Z + 0.44),
        (8.35, 643.80, TERRACE_Z + 0.44),
        (8.95, 645.80, TERRACE_Z + 0.44),
    ]
    metal.add_swept_tube((0, 0, 0), 0.0, pipe_pts, radius=0.135, segs=16, samples_per_seg=4, color=c_galv)
    # Bolted steel pipe flanges + concrete pipe saddles + concrete wall collar where pipe enters mountain slope!
    for fx, fn, fz in [(6.25, 642.40, 10.44), (7.15, 642.50, 10.44), (8.05, 643.35, 10.44)]:
        satin.add_lathe((fx, fn, fz), 0.0, (0, 0, 0), [(0.195, 0.0), (0.195, 0.075)], segs=16, color=c_teal_d, axis='X')
        clay.add_bevel_box((fx, fn, TERRACE_Z + 0.16), 0.0, (0, 0, 0), (0.26, 0.42, 0.34), color=c_stone, bevel=0.015)
    # Architectural concrete entry bulkhead sitting flat on the stone terrace & anchored solidly into the hillside!
    clay.add_bevel_box((8.60, 644.30, TERRACE_Z + 0.52), 0.0, (0, 0, 0), (1.10, 1.30, 1.24), color=c_stone, bevel=0.025, segs=2)
    satin.add_bevel_box((8.35, 643.64, TERRACE_Z + 0.44), 0.0, (0, 0, 0), (0.62, 0.08, 0.62), color=c_teal_d, bevel=0.010)
    # Twin vertical valve stems + spoked cast-iron gate handwheels (Festival Red + Coastal Teal!)
    for vx, vn, vcol in ((6.65, 642.40, c_coral), (7.35, 642.58, c_teal)):
        metal.add_cyl((vx, vn, TERRACE_Z + 0.52), 0.0, (0, 0, 0), (0, 0, 0.44), 0.036, segs=10, color=c_iron)
        satin.add_lathe((vx, vn, TERRACE_Z + 0.94), 0.0, (0, 0, 0), [
            (0.22, 0.0), (0.22, 0.045), (0.175, 0.048), (0.175, 0.0),
        ], segs=20, color=vcol)
        for sa in (0.0, math.pi * 0.5):
            satin.add_cyl((vx - 0.19 * math.cos(sa), vn - 0.19 * math.sin(sa), TERRACE_Z + 0.96), 0.0,
                          (0, 0, 0), (0.38 * math.cos(sa), 0.38 * math.sin(sa), 0), 0.016, segs=8, color=vcol)

    # Headwall & Control Cabinet colliders (prevent falling into water at quay ends or clipping through cabinet!)
    colliders.append({"name": "CulvertHeadwall", "x": -3.53, "y": 8.0, "z": -645.2, "sx": 19.6, "sy": 7.4, "sz": 6.2, "yaw": 0.0})
    colliders.append({"name": "FlowGaugeCabinet", "x": 6.60, "y": TERRACE_Z, "z": -640.50, "sx": 0.85, "sy": 1.65, "sz": 1.05, "yaw": cab_yaw})
    colliders.append({"name": "CulvertPipeLine", "x": 7.20, "y": TERRACE_Z, "z": -642.80, "sx": 2.60, "sy": 1.05, "sz": 1.20, "yaw": 0.0})


def finalize_bucket(col, root, bucket, mat):
    if len(bucket.bm.faces) == 0:
        bucket.bm.free()
        return None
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
    def pbr(name, col, metallic=0.0, rough=0.68, vcol=True):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        if vcol:
            vc = nt.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = "Col"
            nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
        else:
            bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = rough
        mats[name] = m
        return m

    pbr("Grove_Metal",   (0.5, 0.5, 0.5), 0.35, 0.48, True)
    pbr("Grove_Wood",    (0.55, 0.4, 0.25), 0.0, 0.72, True)
    pbr("Grove_Clay",    (0.85, 0.82, 0.76), 0.0, 0.80, True)
    pbr("Grove_Satin",   (0.85, 0.85, 0.85), 0.18, 0.24, True)
    pbr("Grove_Glass",   (0.82, 0.92, 0.92), 0.0, 0.10, True)
    pbr("Grove_Foliage", (0.24, 0.48, 0.24), 0.0, 0.74, True)
    pbr("Grove_CoastalRock", (0.42, 0.42, 0.36), 0.0, 0.84, True)
    pbr("Grove_Signs",   (0.92, 0.90, 0.84), 0.0, 0.30, False)
    pbr("Grove_Rings",   (0.76, 0.58, 0.36), 0.0, 0.28, False)
    pbr("Grove_CulvertSigns", (0.92, 0.90, 0.84), 0.0, 0.30, False)
    pbr("Grove_CulvertWater", (0.22, 0.66, 0.74), 0.0, 0.18, False)
    return mats


def main():
    ground_z = build_terrain_probe()

    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = bpy.data.collections.new("PrivateGrove")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("PrivateGroveRoot", None)
    col.objects.link(root)

    mats = make_materials()
    B = {
        "metal":         CraftBucket("Grove_Metal_PBR",       with_vcol=True),
        "wood":          CraftBucket("Grove_Wood_PBR",        with_vcol=True),
        "clay":          CraftBucket("Grove_PlasterClay_PBR", with_vcol=True),
        "satin":         CraftBucket("Grove_Satin_Craft",     with_vcol=True),
        "glass":         CraftBucket("Grove_Glass_Frosted",   with_vcol=True),
        "foliage":       CraftBucket("Grove_Foliage",         with_vcol=True),
        "rock":          CraftBucket("Grove_CoastalRock",     with_vcol=True),
        "hill_metal":    CraftBucket("Grove_Hill_Metal",      with_vcol=True),
        "hill_wood":     CraftBucket("Grove_Hill_Wood",       with_vcol=True),
        "hill_clay":     CraftBucket("Grove_Hill_Clay",       with_vcol=True),
        "hill_satin":    CraftBucket("Grove_Hill_Satin",      with_vcol=True),
        "hill_foliage":  CraftBucket("Grove_Hill_Foliage",    with_vcol=True),
        "signs":         CraftBucket("Grove_Signs_Atlas",     with_vcol=False),
        "rings":         CraftBucket("Grove_Stump_Rings",     with_vcol=False),
        "culvert_signs": CraftBucket("Grove_Culvert_Signs",   with_vcol=False),
        "culvert_water": CraftBucket("Grove_Culvert_Water",   with_vcol=False),
    }
    colliders = []

    # 1. Scheme 2: Open-Air Coastal Resort Reservation Pavilion facing STRAIGHT SOUTH toward 06 · 山涧桥!
    build_resort_pavilion(B, colliders)

    # 2. Direction I: Three-Arch Coastal Art-Deco River Headgate ("翠岭恒流源头 · 一级循环水闸") + Flow Gauge!
    build_river_headwall_culvert(B, ground_z, colliders)

    # 3. East-Flank Mountain-Foot Check-In Archway & Swung-Open Turnstile (X=31.2)
    build_mountain_checkin_arch(B, colliders)

    # 4. Walkable 29.5° Mountain-Foot Stepped Stone Path & U-Wrap Scenic Overlook Deck (X=31.2, Z=15.00)
    build_mountain_steps_and_overlook(B, ground_z, colliders)

    # Serial plate UV boxes in TR bottom row 1 (y=268..382 -> UV v=0.627..0.738):
    uv_G07 = (0.506, 0.627, 0.621, 0.738)
    uv_G12 = (0.629, 0.627, 0.744, 0.738)
    uv_G04 = (0.752, 0.627, 0.867, 0.738)
    uv_G15 = (0.875, 0.627, 0.990, 0.738)

    # 5. HERO SERVICING TREE G-07 (Sundaze-03 benchmark craft!) right between Pavilion East & Mountain Stairs!
    g07_z = ground_z(26.8, 642.8)
    print(f"[GROVE] Hero Tree G-07 at (26.8, 642.8, z={g07_z:.2f})")
    build_artificial_tree(B, (26.8, 642.8, g07_z), yaw=-math.pi * 0.5 + 0.35, ground_z_fn=ground_z, scale=1.06,
                          exposed_bay=True, plaque_uv=uv_G07, seed=707, color_mode="green", colliders=colliders)

    # 6. EMPTY VARNISHED STUMP & BOLTED FLANGE G-12 ("已腾景") right beside east flank of mountain steps!
    g12_z = ground_z(35.3, 643.0)
    print(f"[GROVE] Empty Stump G-12 at (35.3, 643.0, z={g12_z:.2f})")
    z12_top = build_varnished_real_stump(B, (35.3, 643.0, g12_z), yaw=-math.pi * 0.5 - 0.25, ground_z_fn=ground_z, top_r=0.78, height=0.50)
    build_industrial_flange_base(B, (35.3, 643.0, g12_z), yaw=-math.pi * 0.5 - 0.25, z_base=z12_top, empty=True, plaque_uv=uv_G12)
    colliders.append({"name": "EmptyStump_G12", "x": 35.3, "y": round(g12_z, 2), "z": -643.0, "sx": 1.48, "sy": 0.95, "sz": 1.48, "yaw": 0.0})

    # Tidy Maintenance Parts Crate stacked with spare green & peach-pink artificial foliage sprays beside G-12!
    build_maintenance_crate(B, (37.2, 642.5, ground_z(37.2, 642.5)), yaw=0.22, colliders=colliders)

    # Dedicated hillside bucket proxy so G-01..G-15 share the exact mountain proximity-clearing coastal mist!
    B_hill = {
        "metal":         B["hill_metal"],
        "wood":          B["hill_wood"],
        "clay":          B["hill_clay"],
        "satin":         B["hill_satin"],
        "glass":         B["glass"],
        "foliage":       B["hill_foliage"],
        "rock":          B["rock"],
        "signs":         B["signs"],
        "rings":         B["rings"],
        "culvert_signs": B["culvert_signs"],
        "culvert_water": B["culvert_water"],
    }

    # 7. SECOND EMPTY RESERVED STUMP G-15 ("预留桩") nestled right beside the east viewing wing of the Z=15.00 Overlook Deck!
    g15_z = ground_z(36.0, 650.0)
    print(f"[GROVE] Empty Stump G-15 at (36.0, 650.0, z={g15_z:.2f})")
    z15_top = build_varnished_real_stump(B_hill, (36.0, 650.0, g15_z), yaw=math.pi + 0.35, ground_z_fn=ground_z, top_r=0.62, height=0.40, is_hillside=True, seed=715)
    build_industrial_flange_base(B_hill, (36.0, 650.0, g15_z), yaw=math.pi + 0.35, z_base=z15_top, empty=True, plaque_uv=uv_G15)

    # 8. SIXTEEN LUSH GROUNDED HILLSIDE ARTIFICIAL TREES + EMPTY STUMP G-18 flanking the ENTIRE Direction 2 Winding Mountain Promenade!
    #    - 6 East Grove originals (G-01..G-14) + 10 NEW grounded fake trees stretching West across the River Gorge & Hidden West Clearing!
    #    - Every single hillside fake tree uses B_hill (sharing Pass A proximity-clearing coastal mist -> 100% seamless from afar!).
    hillside_trees = [
        # Original East Grove cluster
        ("G-01",  15.2, 649.5, 1.06, -math.pi * 0.5 + 0.15, None,   701, "green",      False),
        ("G-02",  22.8, 648.8, 1.04, -math.pi * 0.5 + 0.18, None,   702, "warm_green", True),
        ("G-04",  38.2, 647.4, 1.08, -math.pi * 0.5 - 0.25, uv_G04, 704, "green",      True),
        ("G-09",  24.8, 656.0, 1.12, -math.pi * 0.5 + 0.12, None,   709, "green",      False),
        ("G-11",  37.8, 655.8, 1.10, -math.pi * 0.5 - 0.28, None,   711, "warm_green", False),
        ("G-14",  31.2, 661.2, 1.18, -math.pi * 0.5 + 0.05, None,   714, "green",      False),
        # NEW Direction 2 Trail & West-Flank Expanded Artificial Grove (10 organically staggered grounded fake trees!)
        ("G-03",  18.6, 656.8, 1.02, -math.pi * 0.5 - 0.18, uv_G04, 703, "green",      False),
        ("G-05",  11.8, 650.2, 0.98, -math.pi * 0.5 + 0.22, None,   705, "warm_green", False),
        ("G-06",  12.8, 662.2, 1.14, -math.pi * 0.5 - 0.12, None,   706, "warm_green", False),
        ("G-08",   5.8, 661.2, 1.04, -math.pi * 0.5 + 0.30, uv_G07, 708, "green",      False),
        ("G-10",   4.2, 665.4, 1.16, -math.pi * 0.5 - 0.08, None,   710, "warm_green", False),
        ("G-13",  -7.4, 663.6, 1.10, -math.pi * 0.5 + 0.24, None,   713, "green",      False),
        ("G-16", -11.8, 650.8, 1.02, -math.pi * 0.5 + 0.10, None,   716, "green",      False),
        ("G-17", -15.8, 663.6, 1.15, -math.pi * 0.5 - 0.20, None,   717, "warm_green", False),
        ("G-19", -25.4, 655.6, 1.08,  0.15,                 None,   719, "green",      False),
        ("G-20", -21.2, 661.4, 1.06, -math.pi * 0.5 + 0.08, uv_G04, 720, "green",      False),
    ]
    for code, tx, tn, sc, tyaw, puv, sd, cm, conn in hillside_trees:
        tz = ground_z(tx, tn)
        print(f"[GROVE] Hillside Tree {code} at ({tx:.1f}, {tn:.1f}, z={tz:.2f})")
        build_artificial_tree(B_hill, (tx, tn, tz), yaw=tyaw, ground_z_fn=ground_z, scale=sc,
                              exposed_bay=False, plaque_uv=puv, seed=sd, color_mode=cm, colliders=None,
                              is_hillside=True, connect_to_foot=conn)

    # Third Empty Reserved Stump G-18 ("已腾景") perched visibly beside the West trail uphill shoulder at (-13.8, 658.4)!
    g18_z = ground_z(-13.8, 658.4)
    print(f"[GROVE] Empty Stump G-18 at (-13.8, 658.4, z={g18_z:.2f})")
    z18_top = build_varnished_real_stump(B_hill, (-13.8, 658.4, g18_z), yaw=math.pi * 0.35, ground_z_fn=ground_z, top_r=0.62, height=0.40, is_hillside=True, seed=718)
    build_industrial_flange_base(B_hill, (-13.8, 658.4, g18_z), yaw=math.pi * 0.35, z_base=z18_top, empty=True, plaque_uv=uv_G12)

    # 9. PASS B: Natural Rocky Mountain-Gorge River Integration + Full Upstream N=644 Mountain-Foot Transition Belt!
    build_river_gorge_integration(B, ground_z, colliders)
    build_upstream_mountain_foot_belt(B, ground_z, colliders)

    # 10. DIRECTION 2 WINDING HALF-HILL PROMENADE, CENTER RIVER-SOURCE OVERLOOK & HIDDEN WEST PRIVATE CLEARING!
    trail_data = build_winding_mountain_trail(B_hill, B, ground_z)
    with open(OUT_TRAIL, "w", encoding="utf-8") as f:
        json.dump(trail_data, f, separators=(",", ":"))

    mat_map = {
        "metal":         mats["Grove_Metal"],
        "wood":          mats["Grove_Wood"],
        "clay":          mats["Grove_Clay"],
        "satin":         mats["Grove_Satin"],
        "glass":         mats["Grove_Glass"],
        "foliage":       mats["Grove_Foliage"],
        "rock":          mats["Grove_CoastalRock"],
        "hill_metal":    mats["Grove_Metal"],
        "hill_wood":     mats["Grove_Wood"],
        "hill_clay":     mats["Grove_Clay"],
        "hill_satin":    mats["Grove_Satin"],
        "hill_foliage":  mats["Grove_Foliage"],
        "signs":         mats["Grove_Signs"],
        "rings":         mats["Grove_Rings"],
        "culvert_signs": mats["Grove_CulvertSigns"],
        "culvert_water": mats["Grove_CulvertWater"],
    }
    for key, bucket in B.items():
        finalize_bucket(col, root, bucket, mat_map[key])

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
    print(f"[GROVE] Exported Private Grove GLB -> {OUT_GLB} ({os.path.getsize(OUT_GLB):,} bytes), colliders={len(colliders)}")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK_DIR, "private_grove.blend"))


if __name__ == "__main__":
    main()
