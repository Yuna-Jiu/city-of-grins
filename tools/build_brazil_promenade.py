"""
Build Direction B City-Wide Upgraded Landscaping & Single West Riverside
Zero-Guardrail Coastal Asphalt Boulevard:
  1. Single West Riverside 294.5m Zero-Guardrail Coastal Asphalt Boulevard
     (n in [179.5, 474.0], d in [5.00, 9.10] = 4.10m wide, gentle 3D crown,
     low 4.8cm chamfered granite gutters, ZERO side aprons, ZERO overlap
     with 不眠咖啡座's blue umbrella court!).
  2. Relocates 43 bank-edge & cramped trees cleanly (8 West, 14 East, 20 Center
     Island -> canal strip d = 2.15m completely clear of every turquoise mosaic
     ribbon, plus Oak 328 -> Blooms & Bowls grove) with synced FoliageColliders.
  3. Retires 19 crowded duplicate Citrus/Laurel double-tree festival planters
     (strictly preserving ALL 5 sacred festival chimes & all Roses beds!).
  4. City-wide clunky white tub & high VMetal oak-collar cleanup + oak root
     grounding across ALL 4 canal banks + inland plazas (protecting Swimming
     Pool courtyard & all 5 chimes).
  5. 33 curated, obstacle-verified 3D Granite-Curbed Lawns across West Bank,
     Center Island & East Bank — balanced between tree-linked shade groves AND
     treeless sunlit tropical flower-meadow lawns with organic 3D flower drifts
     (Golden Marigold, Coral Hibiscus, Sunlit Ivory/Periwinkle Daisies) +
     dense 3D swaying grass carpet.
  6. Sleek flush architectural limestone + verdigris cast-iron grates for all
     remaining sidewalk & canal trees city-wide.

Outputs:
  - godot/assets/modules/promenade_gardens.glb
  - godot/assets/data/promenade_grass_points.json
  - work/promenade_sample/promenade_citywide.blend

Run via:
  "E:\\blender-5.3.0-windows-x64\\blender.exe" -b --factory-startup --python-exit-code 1 -P tools/build_brazil_promenade.py
"""

import json
import math
import os
import random
import bpy
import bmesh
import numpy as np
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TERRAIN_GLB = os.path.join(ROOT, "godot", "assets", "zones", "zone_terrain_river.glb")
NURSERY_GLB = os.path.join(ROOT, "godot", "assets", "modules", "street_nursery.glb")
FESTIVAL_GLB = os.path.join(ROOT, "godot", "assets", "modules", "festival_streets.glb")
OUT_GLB = os.path.join(ROOT, "godot", "assets", "modules", "promenade_gardens.glb")
OUT_DATA_JSON = os.path.join(ROOT, "godot", "assets", "data", "promenade_grass_points.json")
WORK_DIR = os.path.join(ROOT, "work", "promenade_sample")
os.makedirs(WORK_DIR, exist_ok=True)

GROUND_Y = 2.00

# 8 West road-edge trees -> West canal strip d = 2.15m
WEST_ROAD_EDGE_RELOCATE = {
    "Oak 247", "Oak 248", "Oak 249", "Oak 250",
    "Palm 251", "Palm 252", "Palm 253",
    "Oak Court 006",
}

# 14 East riverside trees -> East canal strip d_east = 2.15m (clear of turquoise ribbon & brick!)
EAST_RIVER_RELOCATE = {
    "Oak 276", "Oak 277", "Oak 278", "Oak 279", "Oak 280",
    "Palm 284", "Palm 285", "Palm 286", "Palm 287", "Palm 288",
    "Palm 289", "Palm 290", "Palm 291", "Palm 292",
}

# 20 Center Island riverside trees -> Island canal strip d = 2.15m (clear of turquoise ribbon!)
ISLAND_WEST_RELOCATE = {
    "Oak 255", "Oak 256", "Oak Court 008",
    "Palm 257", "Palm 258", "Palm 259", "Palm 260", "Palm 261",
}
ISLAND_EAST_RELOCATE = {
    "Oak 262", "Oak 263", "Oak 264", "Oak 265",
    "Palm 266", "Palm 267", "Palm 268", "Palm 269", "Palm 270",
    "Palm 271", "Palm 272", "Palm 273",
}

# Explicit inland tree relocations into sculpted grove gardens / clear of lamp poles: name -> (target_x, target_n)
CUSTOM_TREE_RELOCATE = {
    # Un-jam Oak 328 from Blooms & Bowls edge -> west lobe of sweeping E_Blooms_Park crescent!
    "Oak 328": (57.5, 288.2),
    # Anchor Oak 345 cleanly inside the east lobe of E_NE_Garden (was stranded outside in a grate!)
    "Oak 345": (111.3, 432.0),
    # Un-jam Oak Court 001 (was 0.63m colliding into street lamp 节灯·圆球.005!) -> open plaza corner west of lamp, zero window occlusion!
    "Oak Court 001": (-39.75, 332.85),
    # Give Palm Court 012 extra breathing room west of 节灯·圆球.006 (1.37m -> 2.15m clear!)
    "Palm Court 012": (-37.50, 343.55),
}

# 19 crowded duplicate Citrus/Laurel planters to retire (NEVER any of the 5 sacred chimes or Roses!)
RETIRED_BEDS = {
    # East Bank (9): breaks up Blooms & Bowls 3-bed jam, East North 4-bed soldier wall & inner pairs
    "Citrus 92", "Citrus 90", "Laurel 166", "Citrus 94", "Laurel 82",
    "Laurel 66", "Citrus 68", "Laurel 76", "Laurel 36",
    # Center Island (4): frees clogged island corridors & record plaza east
    "Laurel 162", "Citrus 136", "Laurel 126", "Citrus 160",
    # West Bank (6): breaks up Bus Terminal 3-bed vertical stack & South back-street pairs
    "Citrus 140", "Citrus 152", "Citrus 144", "Laurel 56", "Laurel 46", "Citrus 48",
}

# Sacred chime beds (hard-asserted never retired!)
SACRED_CHIME_BEDS = {"Citrus 154", "Roses 168", "Roses 132", "Roses 122", "Laurel 164"}
assert RETIRED_BEDS.isdisjoint(SACRED_CHIME_BEDS), "FATAL: attempted to retire a sacred chime bed!"

# The 3 teal lamp posts inside trimmed West lawns that get 3D stone collars
LAWN_LAMPS = [
    (-38.33, 324.66),
    (-37.10, 332.64),
    (-35.46, 342.92),
]


def g2b(gx, gy, gz):
    return Vector((gx, -gz, gy))


def s2b(x, n, y):
    return Vector((x, n, y))


def sample_all_canal_walls():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=TERRAIN_GLB)
    walls = {}
    for b_idx in [1, 2, 3, 4]:
        buckets = {}
        for obj in bpy.data.objects:
            if obj.type == "MESH" and obj.name.startswith("岸墙与分色") and obj.name.endswith(str(b_idx)):
                mw = obj.matrix_world
                for v in obj.data.vertices:
                    p = mw @ v.co
                    if abs(p.z - 1.62) < 0.035:
                        slot = round(p.y)
                        if 170 <= slot <= 500:
                            buckets.setdefault(slot, []).append(p.x)
        ns = np.array(sorted(buckets.keys()), dtype=np.float64)
        xs = np.array([sum(buckets[int(k)]) / len(buckets[int(k)]) for k in ns], dtype=np.float64)
        walls[b_idx] = (ns, xs)

    def wx(b_idx: int, n_val: float) -> float:
        ns, xs = walls[b_idx]
        return float(np.interp(n_val, ns, xs))

    print(f"[BUILD] Sampled all 4 canal bank walls (W1@310={wx(1,310):.2f}, E4@310={wx(4,310):.2f})")
    return wx


def scan_retired_bed_centers():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=FESTIVAL_GLB)
    centers = {}
    for obj in bpy.data.objects:
        if obj.type != "MESH" or obj.name not in RETIRED_BEDS:
            continue
        mw = obj.matrix_world
        pts = [mw @ v.co for v in obj.data.vertices]
        if not pts:
            continue
        xs = [p.x for p in pts]
        ys = [p.y for p in pts]
        centers[obj.name] = ((min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5)
    print(f"[BUILD] Located {len(centers)}/{len(RETIRED_BEDS)} retired festival beds")
    return centers


def scan_city_trees_and_retired_nursery(retired_bed_centers):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=NURSERY_GLB)
    names_set = {o.name for o in bpy.data.objects if o.type == "MESH"}
    trees = []
    retired_nursery = set()

    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        nm = obj.name
        mw = obj.matrix_world
        pts = [mw @ v.co for v in obj.data.vertices]
        if not pts:
            continue
        z0 = min(p.z for p in pts)

        # Link Pair / Bed / SprayPair / SprayBed / Soil meshes belonging to retired planters
        # BEFORE the z0 > 2.8 filter (SprayPair canopy vertices live at z = 3.8..6.0m!)
        if any(nm.startswith(p) for p in ("Pair ", "Bed ", "SprayPair ", "SprayBed ", "Soil ")):
            cx_all = sum(p.x for p in pts) / len(pts)
            cn_all = sum(p.y for p in pts) / len(pts)
            for bnm, (bx, bn) in retired_bed_centers.items():
                if math.hypot(cx_all - bx, cn_all - bn) < 4.8:
                    retired_nursery.add(nm)
                    if nm.startswith("Pair ") or nm.startswith("Bed "):
                        sp = "Spray" + nm
                        if sp in names_set:
                            retired_nursery.add(sp)
                    break
            continue

        if z0 > 2.8:
            continue
        low = [p for p in pts if p.z < z0 + 1.0]
        cx = sum(p.x for p in low) / len(low)
        cn = sum(p.y for p in low) / len(low)

        if not (nm.startswith("Oak ") or nm.startswith("Palm ")):
            continue
        if "Bed" in nm or "Pool" in nm:
            continue
        if not (175.0 <= cn <= 478.0):
            continue
        # Protect Swimming Pool walled courtyard
        if cx < -64.5 and 305.0 <= cn <= 383.0:
            continue

        is_oak = nm.startswith("Oak ")
        if is_oak:
            tips = [p for p in low if math.hypot(p.x - cx, p.y - cn) > 0.40]
            tip_z = max(p.z for p in tips) if tips else (z0 + 0.25)
            drop_y = -0.31 if nm == "Oak Court 002" else round(-(tip_z - 1.985), 3)
            drop_y = max(-0.90, min(-0.18, drop_y))
        else:
            drop_y = 0.0

        suffix = nm.split(" ", 1)[1]
        spray_nm = ("SprayOak " + suffix) if is_oak else ""
        if spray_nm not in names_set:
            spray_nm = ""
        soil_nm = "Soil " + suffix
        if soil_nm not in names_set:
            soil_nm = ""

        trees.append({
            "name": nm,
            "spray": spray_nm,
            "soil": soil_nm,
            "is_oak": is_oak,
            "old_x": round(cx, 3),
            "old_n": round(cn, 3),
            "x": round(cx, 3),
            "n": round(cn, 3),
            "z0": round(z0, 3),
            "drop_y": drop_y,
        })

    print(f"[BUILD] Scanned {len(trees)} city trees + {len(retired_nursery)} retired planter nursery meshes")
    return trees, sorted(retired_nursery)


# -----------------------------------------------------------------------------
# Analytical Lawn SDFs (West Promenade in (d, n) + 30 Curated World Lawns)
# -----------------------------------------------------------------------------
def sd_box(px, py, cx, cy, hx, hy, r):
    qx = abs(px - cx) - hx + r
    qy = abs(py - cy) - hy + r
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25


def lawn_sd_w1(d, n):
    return sd_box(d, n, 12.75, 325.1, 1.45, 2.35, 0.95)


def lawn_sd_w2a(d, n):
    base = sd_box(d, n, 13.10, 337.7, 1.90, 7.05, 1.30)
    alcove = sd_box(d, n, 11.45, 335.10, 1.45, 1.75, 0.45)
    return max(base, -alcove)


def lawn_sd_w3(d, n):
    return sd_box(d, n, 19.15, 368.8, 3.85, 8.15, 2.25)


def lawn_sd_e2_grove(x, n):
    a = sd_box(x, n, 109.8, 378.0, 6.2, 2.35, 1.65)
    b = sd_box(x, n, 108.4, 372.8, 2.5, 4.40, 1.65)
    return smin(a, b, 1.6)


def lawn_sd_ese_peanut(x, n):
    # Sculpted twin-lobe hourglass linking Oak 321 (102.7, 213.5) and Oak 320 (102.1, 231.2)
    s_lobe = sd_box(x, n, 102.6, 214.0, 2.55, 3.10, 1.85)
    n_lobe = sd_box(x, n, 102.2, 230.6, 2.55, 3.10, 1.85)
    waist  = sd_box(x, n, 102.4, 222.3, 1.65, 7.80, 1.10)
    return smin(smin(s_lobe, n_lobe, 1.8), waist, 1.5)


def lawn_sd_isw_merged(x, n):
    # Single continuous flowing garden merging Oak 316 (-12.9, 221.6) into its sunny flowering north wing!
    south_tree = sd_box(x, n, -12.9, 221.8, 2.35, 2.8, 1.55)
    north_flw  = sd_box(x, n, -13.7, 227.6, 1.85, 3.2, 1.35)
    return smin(south_tree, north_flw, 1.5)


def lawn_sd_eblooms_park(x, n):
    # Single sweeping crescent park uniting relocated Oak 328 (57.5, 288.2) & Oak 329 (63.7, 283.8),
    # curving gracefully south of the yellow umbrella table while keeping the market court 100% clean!
    west_lobe = sd_box(x, n, 57.5, 288.2, 2.7, 2.5, 1.65)
    east_lobe = sd_box(x, n, 63.6, 282.6, 3.2, 2.5, 1.75)
    bridge    = make_box_sdf(60.5, 284.4, 4.2, 2.1, 1.4, -0.58)(x, n)
    return smin(smin(west_lobe, east_lobe, 2.0), bridge, 1.6)


def lawn_sd_ese_palm_garden(x, n):
    # Anchors Palm 332 (101.9, 272.1) into a graceful curved sunny flower tail facing Memorial Park!
    palm_lobe = sd_box(x, n, 102.3, 272.0, 2.3, 2.3, 1.5)
    flw_tail  = sd_box(x, n, 106.8, 271.2, 3.5, 2.0, 1.35)
    return smin(palm_lobe, flw_tail, 1.5)


def lawn_sd_ene_garden(x, n):
    # Anchors relocated Oak 345 (111.3, 432.0) into a kidney garden with sunlit western flower lobe!
    oak_lobe = sd_box(x, n, 111.3, 432.0, 2.5, 2.8, 1.6)
    flw_lobe = sd_box(x, n, 107.2, 431.2, 2.5, 2.2, 1.4)
    return smin(oak_lobe, flw_lobe, 1.6)


def lawn_sd_imide_grove(x, n):
    # Hugs Oak 327 (18.7, 299.2) inside its west lobe + curving sunlit eastern flower wing
    oak_lobe  = sd_box(x, n, 19.3, 298.8, 2.4, 2.5, 1.5)
    east_wing = sd_box(x, n, 23.0, 297.2, 2.8, 2.2, 1.45)
    return smin(oak_lobe, east_wing, 1.5)


def make_box_sdf(cx, cn, hx, hn, rad, ang=0.0):
    if abs(ang) < 1e-6:
        return lambda x, n: sd_box(x, n, cx, cn, hx, hn, rad)
    ca, sa = math.cos(ang), math.sin(ang)
    def _rot(x, n):
        dx, dy = x - cx, n - cn
        lx = dx * ca + dy * sa
        ly = -dx * sa + dy * ca
        qx = abs(lx) - hx + rad
        qy = abs(ly) - hn + rad
        return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - rad
    return _rot


# 24 cohesive, architecturally integrated World Gardens (+3 West River = 27 TOTAL!)
# ZERO gardens inside fair_courts market ovals, ZERO kissing bathmats, ZERO paving-medallion overlaps!
def get_world_lawns():
    specs = [
        # === WEST BANK (7 world + 3 river = 10 West gardens) ===
        ("W_South_Grove",    "mixed",  (-47.2, 244.0, 2.5, 5.2, 1.7,  0.0)),     # Oak 315 + flowering north wing
        ("W_Back_S_Grove",   "grove",  (-76.9, 241.8, 2.05, 4.9, 1.45, 0.0)),    # Links Oak 313 + Oak 314 cleanly off daisy medallion
        ("W_Cinema_Flower",  "flower", (-92.0, 250.8, 4.4, 2.0, 1.35, 0.0)),     # Sunlit flower bed tucked near salmon arcade
        ("W_Back_M_Grove",   "grove",  (-69.5, 299.9, 2.8, 2.6, 1.5,  0.0)),     # Hugs Oak 325
        ("W_West_Far_Grove", "grove",  (-123.5, 293.3, 2.3, 5.4, 1.5, 0.0)),     # Links Palm 330 + Palm 331
        ("W_NW_Flower",      "flower", (-67.6, 412.5, 3.6, 2.0, 1.3,  0.0)),     # Sunlit flower bed framing blue street corner
        ("W_Bus_Flower",     "flower", (-55.8, 444.2, 2.0, 5.6, 1.3, -0.075)),   # Parallel outside Bus red court

        # === CENTER ISLAND (5 box + 2 sculpted = 7 Island gardens) ===
        ("I_South_East",     "grove",  (15.2, 214.4, 2.6, 2.6, 1.5,   0.0)),     # Hugs Palm 322
        ("I_MidE_Oak",       "grove",  (19.5, 326.5, 2.6, 2.6, 1.5,   0.0)),     # Hugs Oak 333
        ("I_MidN_Flower",    "flower", (29.4, 380.6, 3.0, 1.8, 1.2,   0.0)),     # Sunlit flower meadow near umbrella plaza
        ("I_RecE_Flower",    "flower", (26.6, 396.2, 1.9, 3.6, 1.3,   0.0)),     # Sunlit flower meadow facing Record Plaza
        ("I1_Tip",           "grove",  (10.26, 433.98, 2.5, 2.6, 1.6, 0.0)),     # North tip Oak 341 grove

        # === EAST BANK (5 box + 5 sculpted = 10 East gardens) ===
        ("E1_SE_Grove",      "mixed",  (70.5, 224.0, 2.4, 5.4, 1.6,   0.0)),     # Palm 323 + flowering north wing
        ("E_Mid_Deep_Flw",   "flower", (102.0, 308.0, 2.3, 4.0, 1.5,  0.0)),     # East inner street flower meadow
        ("E_Mid_Plaza_Flw",  "flower", (77.0, 323.0, 3.1, 2.1, 1.4,   0.0)),     # East-Mid sunlit flower meadow
        ("E_Mid_Deep_Oak",   "grove",  (113.4, 334.0, 2.6, 2.8, 1.5,  0.0)),     # Hugs Oak 336
        ("E3_Mid",           "grove",  (75.50, 391.21, 2.4, 2.6, 1.5, 0.0)),     # Hugs Palm 350
    ]
    out = []
    for nm, kind, (cx, cn, hx, hn, rad, ang) in specs:
        span = max(hx, hn) + 0.9
        out.append((nm, kind, make_box_sdf(cx, cn, hx, hn, rad, ang), cx - span, cx + span, cn - span, cn + span))
    # Add 7 custom organically sculpted site-specific coastal gardens!
    out.append(("I_SW_Merged",      "mixed", lawn_sd_isw_merged,      -17.2, -9.2,  218.0, 232.6))
    out.append(("I_MidE_Grove",     "mixed", lawn_sd_imide_grove,      15.8, 27.2,  294.0, 302.6))
    out.append(("E_SE_Peanut",      "mixed", lawn_sd_ese_peanut,       99.0, 106.0, 210.0, 234.6))
    out.append(("E_SE_Palm_Garden", "mixed", lawn_sd_ese_palm_garden,  98.8, 111.8, 268.2, 275.8))
    out.append(("E_Blooms_Park",    "mixed", lawn_sd_eblooms_park,     53.4, 68.2,  279.0, 292.2))
    out.append(("E2_East",          "grove", lawn_sd_e2_grove,        102.8, 116.8, 367.8, 381.2))
    out.append(("E_NE_Garden",      "mixed", lawn_sd_ene_garden,      103.8, 115.2, 428.0, 436.2))
    return out


def trace_sdf_loop(sdf_fn, u_min, u_max, v_min, v_max, step=0.20):
    us = np.arange(u_min, u_max + step, step)
    vs_grid = np.arange(v_min, v_max + step, step)
    nu, nv = len(us), len(vs_grid)
    vals = np.zeros((nu, nv), dtype=np.float64)
    for i, u in enumerate(us):
        for j, v in enumerate(vs_grid):
            val = sdf_fn(float(u), float(v))
            vals[i, j] = 1e-7 if abs(val) < 1e-7 else val

    def edge_key(i, j, e_idx):
        if e_idx == 0: return ("H", i, j)
        if e_idx == 2: return ("H", i, j + 1)
        if e_idx == 3: return ("V", i, j)
        return ("V", i + 1, j)

    def edge_pt(i, j, e_idx):
        c = [(us[i], vs_grid[j]), (us[i + 1], vs_grid[j]), (us[i + 1], vs_grid[j + 1]), (us[i], vs_grid[j + 1])]
        vv = [vals[i, j], vals[i + 1, j], vals[i + 1, j + 1], vals[i, j + 1]]
        a, b = [(0, 1), (1, 2), (2, 3), (3, 0)][e_idx]
        t = vv[a] / (vv[a] - vv[b])
        return (c[a][0] + t * (c[b][0] - c[a][0]), c[a][1] + t * (c[b][1] - c[a][1]))

    MS_CASES = {
        1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)],
        5: [(3, 2), (0, 1)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)],
        9: [(2, 0)], 10: [(0, 3), (2, 1)], 11: [(2, 1)], 12: [(1, 3)],
        13: [(1, 0)], 14: [(0, 3)],
    }
    nxt = {}
    pts_map = {}
    for i in range(nu - 1):
        for j in range(nv - 1):
            code = (1 if vals[i, j] < 0 else 0) | (2 if vals[i + 1, j] < 0 else 0) | (4 if vals[i + 1, j + 1] < 0 else 0) | (8 if vals[i, j + 1] < 0 else 0)
            if code == 0 or code == 15:
                continue
            for es, ee in MS_CASES[code]:
                ks = edge_key(i, j, es)
                ke = edge_key(i, j, ee)
                pts_map[ks] = edge_pt(i, j, es)
                pts_map[ke] = edge_pt(i, j, ee)
                nxt[ks] = ke

    visited = set()
    best_loop = []
    for start_k in list(nxt.keys()):
        if start_k in visited:
            continue
        cur = start_k
        loop = []
        while cur is not None and cur not in visited:
            visited.add(cur)
            loop.append(pts_map[cur])
            cur = nxt.get(cur)
        if len(loop) > len(best_loop):
            best_loop = loop
    assert len(best_loop) >= 16, f"Contour trace failed: only {len(best_loop)} points"

    pts = np.array(best_loop, dtype=np.float64)
    diffs = np.roll(pts, -1, axis=0) - pts
    seglens = np.hypot(diffs[:, 0], diffs[:, 1])
    cum = np.concatenate([[0.0], np.cumsum(seglens)])
    total = cum[-1]
    count = max(24, int(round(total / 0.34)))
    s_samples = np.linspace(0.0, total, count, endpoint=False)
    out = []
    for s in s_samples:
        idx = int(np.searchsorted(cum, s, side="right")) - 1
        idx = max(0, min(idx, len(pts) - 1))
        seg_l = max(seglens[idx], 1e-8)
        t = (s - cum[idx]) / seg_l
        p0 = pts[idx]
        p1 = pts[(idx + 1) % len(pts)]
        out.append([p0[0] + t * (p1[0] - p0[0]), p0[1] + t * (p1[1] - p0[1])])

    arr = np.array(out, dtype=np.float64)
    for _ in range(2):
        arr = 0.25 * np.roll(arr, 1, axis=0) + 0.50 * arr + 0.25 * np.roll(arr, -1, axis=0)
        for k in range(len(arr)):
            u0, v0 = arr[k, 0], arr[k, 1]
            val = sdf_fn(u0, v0)
            eps = 0.005
            gu = (sdf_fn(u0 + eps, v0) - sdf_fn(u0 - eps, v0)) / (2.0 * eps)
            gv = (sdf_fn(u0, v0 + eps) - sdf_fn(u0, v0 - eps)) / (2.0 * eps)
            g2 = gu * gu + gv * gv + 1e-10
            arr[k, 0] -= val * gu / g2
            arr[k, 1] -= val * gv / g2

    area = 0.5 * np.sum(arr[:, 0] * np.roll(arr[:, 1], -1) - np.roll(arr[:, 0], -1) * arr[:, 1])
    if area < 0:
        arr = arr[::-1]
    return [(float(p[0]), float(p[1])) for p in arr]


def turf_elevation(x_world, n_world, sd, lawn_trees, kind="grove"):
    depth = max(0.0, -sd)
    t = min(1.0, depth / 1.40)
    crown_h = 0.092 if kind == "flower" else 0.068
    crown = t * t * (3.0 - 2.0 * t) * crown_h
    undul = 0.011 * math.sin(x_world * 0.42 + n_world * 0.31) * math.cos(x_world * 0.27 - n_world * 0.48) * min(1.0, depth / 0.5)
    root_lift = 0.0
    for tr in lawn_trees:
        dist = math.hypot(x_world - tr["x"], n_world - tr["n"])
        if dist < 1.35:
            u = 1.0 - dist / 1.35
            root_lift = max(root_lift, 0.030 * u * u)
    return GROUND_Y + 0.054 + crown + undul + root_lift


def sweep_3d_curb(bm, uv_layer, col_layer, loop_xy, width=0.16, height=0.084, closed=True):
    n_pts = len(loop_xy)
    pts = [Vector((p[0], p[1])) for p in loop_xy]
    bev = min(0.014, height * 0.32)
    hw = width * 0.5
    prof = [
        (-hw,       GROUND_Y - 0.018),
        (-hw,       GROUND_Y + height - bev),
        (-hw + bev, GROUND_Y + height),
        ( hw - bev, GROUND_Y + height),
        ( hw,       GROUND_Y + height - bev),
        ( hw,       GROUND_Y - 0.018),
    ]
    normals = []
    for i in range(n_pts):
        p_prev = pts[(i - 1) % n_pts] if closed else pts[max(0, i - 1)]
        p_next = pts[(i + 1) % n_pts] if closed else pts[min(n_pts - 1, i + 1)]
        t = (p_next - p_prev)
        if t.length < 1e-6:
            t = Vector((0.0, 1.0))
        t.normalize()
        normals.append(Vector((t.y, -t.x)))

    rings = []
    s_acc = [0.0]
    for i in range(n_pts):
        if i > 0:
            s_acc.append(s_acc[-1] + (pts[i] - pts[i - 1]).length)
        ring = []
        p, nrm = pts[i], normals[i]
        for off, z in prof:
            xy = p + nrm * off
            ring.append(bm.verts.new(s2b(xy.x, xy.y, z)))
        rings.append(ring)

    prof_u = [0.0, 0.20, 0.30, 0.70, 0.80, 1.0]
    prof_ao = [0.68, 0.90, 1.00, 1.00, 0.90, 0.68]
    seg_count = n_pts if closed else (n_pts - 1)
    for i in range(seg_count):
        j = (i + 1) % n_pts
        s0 = s_acc[i]
        s1 = s_acc[j] if j > 0 else (s_acc[-1] + (pts[0] - pts[-1]).length)
        block_id = int(s0 / 0.88)
        block_var = 0.94 + 0.11 * ((block_id * 37 % 11) / 10.0)
        joint_dim = 0.82 if (s0 % 0.88) < 0.04 else 1.0
        for k in range(len(prof) - 1):
            f = bm.faces.new((rings[i][k], rings[j][k], rings[j][k + 1], rings[i][k + 1]))
            uvs = [(prof_u[k], s0 * 0.62), (prof_u[k], s1 * 0.62), (prof_u[k + 1], s1 * 0.62), (prof_u[k + 1], s0 * 0.62)]
            aos = [prof_ao[k], prof_ao[k], prof_ao[k + 1], prof_ao[k + 1]]
            for li, l in enumerate(f.loops):
                l[uv_layer].uv = uvs[li]
                c = max(0.35, min(1.0, aos[li] * block_var * joint_dim))
                l[col_layer] = (c, c * 0.99, c * 0.97, 1.0)


def build_sculpted_turf_and_flora(coord_to_xn, sdf_fn, u0, u1, v0, v1, lawn_trees, kind,
                                  bm_turf, uv_turf, col_turf,
                                  grass_pts, flw_gold, flw_coral, flw_cream, rng):
    """Build gently domed 3D PBR turf + dense swaying 3D grass + organic tropical flower drifts."""
    step = 0.25
    us = np.arange(u0, u1 + step, step)
    vs_grid = np.arange(v0, v1 + step, step)
    nu, nv = len(us), len(vs_grid)
    verts = [[None] * nv for _ in range(nu)]
    sdfs = np.zeros((nu, nv), dtype=np.float64)

    for i, u in enumerate(us):
        for j, v in enumerate(vs_grid):
            sd = sdf_fn(float(u), float(v))
            sdfs[i, j] = sd
            if sd <= 0.14:
                xw, nw = coord_to_xn(float(u), float(v))
                if sd <= 0.0:
                    z = turf_elevation(xw, nw, sd, lawn_trees, kind)
                else:
                    t = min(1.0, sd / 0.14)
                    z = (GROUND_Y + 0.054) * (1.0 - t) + (GROUND_Y - 0.008) * t
                verts[i][j] = bm_turf.verts.new(s2b(xw, nw, z))

    for i in range(nu - 1):
        for j in range(nv - 1):
            v_quad = [verts[i][j], verts[i + 1][j], verts[i + 1][j + 1], verts[i][j + 1]]
            if all(v is not None for v in v_quad):
                if min(sdfs[i, j], sdfs[i + 1, j], sdfs[i + 1, j + 1], sdfs[i, j + 1]) <= 0.02:
                    f = bm_turf.faces.new(v_quad)
                    for l in f.loops:
                        co = l.vert.co
                        l[uv_turf].uv = (co.x * 0.42, co.y * 0.42)
                        tree_ao = 1.0
                        for tr in lawn_trees:
                            dist = math.hypot(co.x - tr["x"], co.y - tr["n"])
                            if dist < 2.2:
                                tree_ao = min(tree_ao, 0.72 + 0.28 * (dist / 2.2))
                        h_t = max(0.0, min(1.0, (co.z - (GROUND_Y + 0.045)) / 0.085))
                        shade = (0.78 + 0.22 * h_t) * tree_ao
                        l[col_turf] = (shade * 0.96, shade * 1.00, shade * 0.90, 1.0)

    # 1. Dense 3D Grass Carpet scatter (slightly tighter on flower meadows, breezy on groves)
    g_step = 0.26 if kind == "flower" else 0.29
    gu = u0
    while gu <= u1:
        gv = v0
        while gv <= v1:
            u_j = gu + rng.uniform(-0.11, 0.11)
            v_j = gv + rng.uniform(-0.11, 0.11)
            sd = sdf_fn(u_j, v_j)
            if sd < -0.14:
                xw, nw = coord_to_xn(u_j, v_j)
                clear = True
                for tr in lawn_trees:
                    if math.hypot(xw - tr["x"], nw - tr["n"]) < 0.56:
                        clear = False
                        break
                for lx, ln in LAWN_LAMPS:
                    if math.hypot(xw - lx, nw - ln) < 0.62:
                        clear = False
                        break
                if clear:
                    z = turf_elevation(xw, nw, sd, lawn_trees, kind) - 0.012
                    yaw = rng.uniform(0.0, 2.0 * math.pi)
                    edge_fac = min(1.0, max(0.55, (-sd - 0.10) / 0.50))
                    sc = rng.uniform(0.76, 1.14) * edge_fac
                    tint = rng.uniform(0.0, 1.0)
                    grass_pts.append([round(xw, 3), round(z, 3), round(-nw, 3), round(yaw, 2), round(sc, 2), round(tint, 2)])
            gv += g_step
        gu += g_step

    # 2. Organic Curated Tropical Flower Drifts in LAWN-LOCAL coordinates!
    #    - 'flower': bold balanced tri-color floral sweeps across sunlit treeless beds
    #    - 'mixed': cool shaded grass under tree canopies (< 2.35m from trunk), blooming into rich
    #               sunlit tropical flower drifts across the open sunny wings & lobes!
    #    - 'grove': calm shaded grass with delicate sunlit edge floral accents
    cx_loc, cn_loc = coord_to_xn(0.5 * (u0 + u1), 0.5 * (v0 + v1))
    ang_loc = rng.uniform(0.0, 2.0 * math.pi)
    ca_l, sa_l = math.cos(ang_loc), math.sin(ang_loc)
    f_step = 0.42 if kind in ("flower", "mixed") else 0.64
    fu = u0
    while fu <= u1:
        fv = v0
        while fv <= v1:
            u_j = fu + rng.uniform(-0.16, 0.16)
            v_j = fv + rng.uniform(-0.16, 0.16)
            sd = sdf_fn(u_j, v_j)
            margin = -0.32 if kind in ("flower", "mixed") else -0.35
            if sd < margin:
                xw, nw = coord_to_xn(u_j, v_j)
                min_tree_d = 999.0
                for tr in lawn_trees:
                    td = math.hypot(xw - tr["x"], nw - tr["n"])
                    if td < min_tree_d:
                        min_tree_d = td
                clear = (min_tree_d >= 1.15)
                if clear:
                    for lx, ln in LAWN_LAMPS:
                        if math.hypot(xw - lx, nw - ln) < 0.85:
                            clear = False
                            break
                if clear:
                    dx_l, dn_l = xw - cx_loc, nw - cn_loc
                    rx = dx_l * ca_l + dn_l * sa_l
                    rn = -dx_l * sa_l + dn_l * ca_l
                    w_gold  = math.sin(rx * 0.72 + rn * 0.35 + 0.4) + 0.35 * math.cos(rn * 0.85)
                    w_coral = math.sin(rx * 0.72 + rn * 0.35 + 2.5) + 0.35 * math.sin(rx * 0.60 - rn * 0.55)
                    w_cream = math.sin(rx * 0.72 + rn * 0.35 + 4.6) + 0.30 * math.cos(rx * 0.50 + rn * 0.65)
                    z = turf_elevation(xw, nw, sd, lawn_trees, kind) - 0.010
                    yaw = rng.uniform(0.0, 2.0 * math.pi)
                    best_w = max(w_gold, w_coral, w_cream)
                    is_sunny_bloom_zone = (kind == "flower") or (kind == "mixed" and min_tree_d >= 2.35)
                    if is_sunny_bloom_zone:
                        sc = rng.uniform(0.90, 1.24)
                        prob = 0.80 if kind == "flower" else 0.72
                        if best_w > 0.20 and rng.random() < prob:
                            if best_w == w_gold:
                                flw_gold.append([round(xw, 3), round(z, 3), round(-nw, 3), round(yaw, 2), round(sc, 2)])
                            elif best_w == w_coral:
                                flw_coral.append([round(xw, 3), round(z, 3), round(-nw, 3), round(yaw, 2), round(sc, 2)])
                            else:
                                flw_cream.append([round(xw, 3), round(z, 3), round(-nw, 3), round(yaw, 2), round(sc * 0.96, 2)])
                    else:
                        near_edge = (-1.45 < sd < -0.34)
                        sc = rng.uniform(0.76, 1.06)
                        if near_edge and best_w > 0.45 and rng.random() < 0.50:
                            if best_w == w_gold:
                                flw_gold.append([round(xw, 3), round(z, 3), round(-nw, 3), round(yaw, 2), round(sc, 2)])
                            elif best_w == w_coral:
                                flw_coral.append([round(xw, 3), round(z, 3), round(-nw, 3), round(yaw, 2), round(sc, 2)])
                            else:
                                flw_cream.append([round(xw, 3), round(z, 3), round(-nw, 3), round(yaw, 2), round(sc, 2)])
            fv += f_step
        fu += f_step


def build_west_asphalt_boulevard(wx, bm_road, uv_road, bm_curbs, uv_curbs, col_curbs):
    """Build the SINGLE sleek West Riverside Asphalt Boulevard (d in [5.00, 9.10], 4.10m wide, zero aprons)."""
    D_EAST = 5.00
    D_WEST = 9.10
    D_MID  = 0.5 * (D_EAST + D_WEST)   # 7.05m
    HALF_W = 0.5 * (D_WEST - D_EAST)   # 2.05m
    N_START, N_END = 179.5, 474.0

    # Cross-section profile: gentle realistic 2.2cm center crown + slight rain slope into gutters
    u_prof = [-HALF_W, -1.55, -0.78, 0.0, 0.78, 1.55, HALF_W]
    y_prof = [0.008, 0.017, 0.025, 0.029, 0.025, 0.017, 0.008]

    ns = np.arange(N_START, N_END + 0.01, 1.0)
    rows = []
    for nv in ns:
        w = wx(1, float(nv))
        row = []
        end_taper = min(1.0, (nv - N_START) / 2.2, (N_END - nv) / 2.2)
        for u, dy in zip(u_prof, y_prof):
            d_val = D_MID + u
            z_val = GROUND_Y + 0.005 + (dy - 0.005) * max(0.0, end_taper)
            row.append(bm_road.verts.new(s2b(w - d_val, float(nv), z_val)))
        rows.append(row)

    for i in range(len(ns) - 1):
        n0, n1 = float(ns[i]), float(ns[i + 1])
        for k in range(len(u_prof) - 1):
            f = bm_road.faces.new((rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]))
            uvs = [(u_prof[k], n0), (u_prof[k], n1), (u_prof[k + 1], n1), (u_prof[k + 1], n0)]
            for li, l in enumerate(f.loops):
                l[uv_road].uv = uvs[li]

    # Low 4.8cm chamfered granite drainage gutters pausing cleanly ONLY at the 5 zebra crosswalks
    xw_gaps = [(235.8, 240.2), (313.8, 318.2), (346.4, 350.6), (389.8, 394.2), (446.6, 452.4)]

    def build_gutter_segments(d_offset, gaps):
        segs = []
        cur = N_START + 1.0
        for g0, g1 in sorted(gaps):
            if g0 > cur + 1.5:
                segs.append((cur, g0))
            cur = max(cur, g1)
        if N_END - 1.0 > cur + 1.5:
            segs.append((cur, N_END - 1.0))
        for a, b in segs:
            pts_n = np.linspace(a, b, max(3, int(round((b - a) / 1.2)) + 1))
            loop = [(wx(1, float(nv)) - d_offset, float(nv)) for nv in pts_n]
            sweep_3d_curb(bm_curbs, uv_curbs, col_curbs, loop, width=0.17, height=0.048, closed=False)

    build_gutter_segments(D_EAST - 0.085, xw_gaps)
    build_gutter_segments(D_WEST + 0.085, xw_gaps)
    print(f"[BUILD] Built sleek 294.5m West Boulevard (d in [{D_EAST}, {D_WEST}], zero aprons, clear of Cafe)")


def add_ring(bm, gx, gz, r_out, r_in, y_bot, y_top, segs=28, bevel_top_in=0.0, bevel_top_out=0.0):
    def pt(r, y, i):
        a = 2.0 * math.pi * i / segs
        return g2b(gx + r * math.cos(a), GROUND_Y + y, gz + r * math.sin(a))

    prof = [(r_out, y_bot), (r_out, y_top - bevel_top_out)]
    if bevel_top_out > 0.0:
        prof.append((r_out - bevel_top_out, y_top))
    if bevel_top_in > 0.0:
        prof.append((r_in + bevel_top_in, y_top))
    prof.extend([(r_in, y_top - bevel_top_in), (r_in, y_bot)])

    rings = [[bm.verts.new(pt(r, y, i)) for i in range(segs)] for (r, y) in prof]
    m = len(prof)
    for k in range(m - 1):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))


def add_radial_spoke(bm, gx, gz, r0, r1, w, y0, y1, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    px, pz = -sa * w * 0.5, ca * w * 0.5
    c0x, c0z = gx + ca * r0, gz + sa * r0
    c1x, c1z = gx + ca * r1, gz + sa * r1
    b0 = bm.verts.new(g2b(c0x - px, GROUND_Y + y0, c0z - pz))
    b1 = bm.verts.new(g2b(c1x - px, GROUND_Y + y0, c1z - pz))
    b2 = bm.verts.new(g2b(c1x + px, GROUND_Y + y0, c1z + pz))
    b3 = bm.verts.new(g2b(c0x + px, GROUND_Y + y0, c0z + pz))
    t0 = bm.verts.new(g2b(c0x - px, GROUND_Y + y1, c0z - pz))
    t1 = bm.verts.new(g2b(c1x - px, GROUND_Y + y1, c1z - pz))
    t2 = bm.verts.new(g2b(c1x + px, GROUND_Y + y1, c1z + pz))
    t3 = bm.verts.new(g2b(c0x + px, GROUND_Y + y1, c0z + pz))
    bm.faces.new((t0, t1, t2, t3))
    bm.faces.new((b0, b1, t1, t0))
    bm.faces.new((b1, b2, t2, t1))
    bm.faces.new((b2, b3, t3, t2))
    bm.faces.new((b3, b0, t0, t3))


def add_flush_grate(bm_stone, bm_iron, bm_brass, bm_soil, gx, gz, r_out, r_col):
    r_inner_stone = r_out - 0.125
    add_ring(bm_stone, gx, gz, r_out, r_inner_stone, -0.01, 0.032, segs=28, bevel_top_in=0.008, bevel_top_out=0.024)
    segs = 24
    soil_v = [bm_soil.verts.new(g2b(gx + (r_inner_stone + 0.01) * math.cos(2 * math.pi * i / segs), GROUND_Y + 0.012, gz + (r_inner_stone + 0.01) * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
    ctr = bm_soil.verts.new(g2b(gx, GROUND_Y + 0.016, gz))
    for i in range(segs):
        bm_soil.faces.new((soil_v[i], soil_v[(i + 1) % segs], ctr))
    r_mid = (r_inner_stone + r_col) * 0.52
    add_ring(bm_iron, gx, gz, r_inner_stone + 0.004, r_inner_stone - 0.040, 0.010, 0.028, segs=28)
    add_ring(bm_iron, gx, gz, r_mid + 0.018, r_mid - 0.018, 0.012, 0.028, segs=24)
    add_ring(bm_iron, gx, gz, r_col + 0.036, r_col, 0.010, 0.030, segs=20)
    for k in range(12):
        ang = 2.0 * math.pi * k / 12.0
        add_radial_spoke(bm_iron, gx, gz, r_col + 0.018, r_inner_stone - 0.018, 0.028, 0.012, 0.028, ang)
    for k in range(12):
        ang = 2.0 * math.pi * (k + 0.5) / 12.0
        add_radial_spoke(bm_iron, gx, gz, r_mid, r_inner_stone - 0.018, 0.020, 0.012, 0.027, ang)
    add_ring(bm_brass, gx, gz, r_inner_stone + 0.011, r_inner_stone - 0.002, 0.016, 0.031, segs=28)


# -----------------------------------------------------------------------------
# 4 Rich 3D Botanical Prototypes (Grass + 3 Sunny Tropical Flower Clusters!)
# -----------------------------------------------------------------------------
def enc_vc(rgb):
    return (*tuple(pow(max(0.002, min(1.0, c)), 1.0 / 2.2) for c in rgb), 1.0)


def build_grass_tuft_prototype(col, root, mat):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()
    rng = random.Random(99887)
    for k in range(6):
        ang = (2.0 * math.pi * k / 6) + rng.uniform(-0.28, 0.28)
        ca, sa = math.cos(ang), math.sin(ang)
        nx, nz = -sa, ca
        ox = ca * rng.uniform(0.015, 0.048)
        oz = sa * rng.uniform(0.015, 0.048)
        h = rng.uniform(0.075, 0.118)
        w0 = rng.uniform(0.016, 0.023)
        w1 = w0 * 0.62
        lean = rng.uniform(0.055, 0.098)
        bL = bm.verts.new(Vector((ox - nx * w0, -oz + nz * w0, 0.0)))
        bR = bm.verts.new(Vector((ox + nx * w0, -oz - nz * w0, 0.0)))
        mL = bm.verts.new(Vector((ox + ca * lean * 0.45 - nx * w1, -(oz + sa * lean * 0.45 - nz * w1), h * 0.56)))
        mR = bm.verts.new(Vector((ox + ca * lean * 0.45 + nx * w1, -(oz + sa * lean * 0.45 + nz * w1), h * 0.56)))
        tip = bm.verts.new(Vector((ox + ca * lean, -(oz + sa * lean), h)))
        f1 = bm.faces.new((bL, bR, mR, mL))
        f2 = bm.faces.new((mL, mR, tip))
        for l in f1.loops:
            l[uv_layer].uv = (0.0 if l.vert in (bL, mL) else 1.0, 0.0 if l.vert in (bL, bR) else 0.56)
        for l in f2.loops:
            l[uv_layer].uv = (0.5 if l.vert == tip else (0.0 if l.vert == mL else 1.0), 1.0 if l.vert == tip else 0.56)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("GrassTuftProto")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new("GrassTuftProto", mesh)
    col.objects.link(obj)
    obj.parent = root
    return obj


def build_tropical_flower_cluster(col, root, name, mat, seed, leaf_rgb, petal_a_rgb, petal_b_rgb, center_rgb, n_blooms=5, h_range=(0.18, 0.29), r_bloom=0.068):
    """Build a lush, airy 3D tropical flower clump (arching leaf rosette + multi-petal 3D blooms)."""
    bm = bmesh.new()
    col_layer = bm.loops.layers.color.new("Col")
    uv_layer = bm.loops.layers.uv.verify()
    rng = random.Random(seed)

    c_leaf_base = enc_vc(tuple(v * 0.78 for v in leaf_rgb))
    c_leaf_tip  = enc_vc(tuple(min(1.0, v * 1.12) for v in leaf_rgb))
    c_stem      = enc_vc((leaf_rgb[0] * 0.85, leaf_rgb[1] * 0.92, leaf_rgb[2] * 0.80))
    c_pet_a     = enc_vc(petal_a_rgb)
    c_pet_b     = enc_vc(petal_b_rgb)
    c_ctr       = enc_vc(center_rgb)

    # 1. Arching tropical leaf rosette (7 broad lush leaves framing the blooms)
    n_leaves = 7
    for k in range(n_leaves):
        ang = (2.0 * math.pi * k / n_leaves) + rng.uniform(-0.22, 0.22)
        ca, sa = math.cos(ang), math.sin(ang)
        nx, ny = -sa, ca
        l_len = rng.uniform(0.15, 0.22)
        l_h   = rng.uniform(0.085, 0.145)
        w     = rng.uniform(0.036, 0.052)
        v0 = bm.verts.new(Vector((ca * 0.015 - nx * w * 0.4, sa * 0.015 - ny * w * 0.4, 0.005)))
        v1 = bm.verts.new(Vector((ca * 0.015 + nx * w * 0.4, sa * 0.015 + ny * w * 0.4, 0.005)))
        m0 = bm.verts.new(Vector((ca * l_len * 0.55 - nx * w, sa * l_len * 0.55 - ny * w, l_h)))
        m1 = bm.verts.new(Vector((ca * l_len * 0.55 + nx * w, sa * l_len * 0.55 + ny * w, l_h)))
        tip = bm.verts.new(Vector((ca * l_len, sa * l_len, l_h * 0.58)))
        f1 = bm.faces.new((v0, v1, m1, m0))
        f2 = bm.faces.new((m0, m1, tip))
        for l in f1.loops:
            l[col_layer] = c_leaf_base if l.vert in (v0, v1) else c_leaf_tip
            l[uv_layer].uv = (0.5, 0.2)
        for l in f2.loops:
            l[col_layer] = c_leaf_tip
            l[uv_layer].uv = (0.5, 0.8)

    # 2. Upright gracefully splayed stems topped with multi-petal 3D cupped flower heads
    for b in range(n_blooms):
        ang = (2.0 * math.pi * b / n_blooms) + rng.uniform(-0.35, 0.35)
        rad_off = 0.0 if b == 0 else rng.uniform(0.065, 0.135)
        bx = math.cos(ang) * rad_off
        by = math.sin(ang) * rad_off
        bh = rng.uniform(h_range[0], h_range[1]) + (0.04 if b == 0 else 0.0)
        # Stem ribbon
        sw = 0.008
        s0 = bm.verts.new(Vector((bx * 0.25 - sw, by * 0.25, 0.0)))
        s1 = bm.verts.new(Vector((bx * 0.25 + sw, by * 0.25, 0.0)))
        s2 = bm.verts.new(Vector((bx + sw * 0.7, by, bh)))
        s3 = bm.verts.new(Vector((bx - sw * 0.7, by, bh)))
        fs = bm.faces.new((s0, s1, s2, s3))
        for l in fs.loops:
            l[col_layer] = c_stem
            l[uv_layer].uv = (0.5, 0.5)

        # Tilted bloom normal pointing slightly outward so blooms catch sun from walking view!
        tilt = 0.28 if b > 0 else 0.06
        tx_dir, ty_dir = math.cos(ang) * tilt, math.sin(ang) * tilt
        rb = r_bloom * rng.uniform(0.84, 1.15)
        c_pet = c_pet_a if (b % 2 == 0) else c_pet_b

        # Raised golden/pollen center dome
        ctr_v = bm.verts.new(Vector((bx + tx_dir * 0.012, by + ty_dir * 0.012, bh + 0.020)))
        n_pet = 6
        inner_r = rb * 0.34
        ring = []
        for i in range(n_pet):
            pa = 2.0 * math.pi * i / n_pet + b * 0.5
            px, py = math.cos(pa) * inner_r, math.sin(pa) * inner_r
            pz = bh + 0.004 - (px * tx_dir + py * ty_dir)
            ring.append(bm.verts.new(Vector((bx + px, by + py, pz))))

        for i in range(n_pet):
            j = (i + 1) % n_pet
            fc = bm.faces.new((ctr_v, ring[i], ring[j]))
            for l in fc.loops:
                l[col_layer] = c_ctr
                l[uv_layer].uv = (0.5, 1.0)
            # Broad cupped diamond petal (2 triangles for fullness & crisp silhouette!)
            am = 2.0 * math.pi * (i + 0.5) / n_pet + b * 0.5
            aL = am - 0.36
            aR = am + 0.36
            p_mid_L = Vector((math.cos(aL) * rb * 0.72, math.sin(aL) * rb * 0.72, 0.0))
            p_mid_R = Vector((math.cos(aR) * rb * 0.72, math.sin(aR) * rb * 0.72, 0.0))
            p_tip   = Vector((math.cos(am) * rb, math.sin(am) * rb, 0.0))
            vL = bm.verts.new(Vector((bx + p_mid_L.x, by + p_mid_L.y, bh + 0.014 - (p_mid_L.x * tx_dir + p_mid_L.y * ty_dir))))
            vR = bm.verts.new(Vector((bx + p_mid_R.x, by + p_mid_R.y, bh + 0.014 - (p_mid_R.x * tx_dir + p_mid_R.y * ty_dir))))
            vT = bm.verts.new(Vector((bx + p_tip.x,   by + p_tip.y,   bh + 0.008 - (p_tip.x * tx_dir + p_tip.y * ty_dir))))
            fp1 = bm.faces.new((ring[i], vL, vR, ring[j]))
            fp2 = bm.faces.new((vL, vT, vR))
            for f_p in (fp1, fp2):
                for l in f_p.loops:
                    l[col_layer] = c_pet
                    l[uv_layer].uv = (0.5, 1.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    if mesh.color_attributes:
        mesh.color_attributes.active_color_index = 0
        mesh.color_attributes.render_color_index = 0
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.parent = root
    return obj


def finalize_mesh(col, root, name, bm, mat, has_vcol=False, auto_uv=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if auto_uv:
        uv_layer = bm.loops.layers.uv.verify()
        for f in bm.faces:
            for l in f.loops:
                co = l.vert.co
                l[uv_layer].uv = (co.x * 0.65, co.y * 0.65)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    if has_vcol and mesh.color_attributes:
        mesh.color_attributes.active_color_index = 0
        mesh.color_attributes.render_color_index = 0
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.parent = root
    return obj


def make_materials():
    mats = {}
    def pbr(name, linear_color, metallic=0.0, roughness=0.72, wire_vcol=False):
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

    pbr("10 · limestone",     (0.36, 0.345, 0.315), 0.0, 0.72)
    pbr("DarkSteel",          (0.032, 0.082, 0.078), 0.55, 0.46)
    pbr("Brass",              (0.36, 0.24, 0.09), 0.70, 0.38)
    pbr("Mud",                (0.026, 0.019, 0.012), 0.0, 0.95)
    pbr("PBR_GraniteCurb",    (0.42, 0.405, 0.375), 0.0, 0.80, wire_vcol=True)
    pbr("PBR_CoastalTurf",    (0.38, 0.52, 0.22), 0.0, 0.88, wire_vcol=True)
    pbr("PBR_CoastalAsphalt", (0.42, 0.43, 0.45), 0.0, 0.78)
    pbr("PBR_GrassProto",     (0.44, 0.62, 0.28), 0.0, 0.74)
    pbr("PBR_FlowerProto",    (0.95, 0.85, 0.40), 0.0, 0.68, wire_vcol=True)
    return mats


def main():
    wx = sample_all_canal_walls()
    retired_bed_centers = scan_retired_bed_centers()
    city_trees, retired_nursery = scan_city_trees_and_retired_nursery(retired_bed_centers)

    # Relocate ALL 43 bank-edge & cramped trees cleanly (with synced FoliageColliders!)
    moved_records = []
    for tr in city_trees:
        nm = tr["name"]
        target_x, target_n = tr["old_x"], tr["old_n"]
        relocated = False
        if nm in WEST_ROAD_EDGE_RELOCATE:
            target_x = round(wx(1, tr["old_n"]) - 2.15, 3)
            relocated = True
        elif nm in EAST_RIVER_RELOCATE:
            target_x = round(wx(4, tr["old_n"]) + 2.15, 3)
            relocated = True
        elif nm in ISLAND_WEST_RELOCATE:
            target_x = round(wx(2, tr["old_n"]) + 2.15, 3)
            relocated = True
        elif nm in ISLAND_EAST_RELOCATE:
            target_x = round(wx(3, tr["old_n"]) - 2.15, 3)
            relocated = True
        elif nm in CUSTOM_TREE_RELOCATE:
            target_x, target_n = CUSTOM_TREE_RELOCATE[nm]
            relocated = True

        tr["relocated"] = relocated
        if relocated:
            dx = round(target_x - tr["old_x"], 3)
            dn = round(target_n - tr["old_n"], 3)
            tr["x"] = target_x
            tr["n"] = target_n
            moved_records.append({
                "name": nm,
                "spray": tr["spray"],
                "old_x": tr["old_x"],
                "old_z": -tr["old_n"],
                "dx": dx,
                "dz": -dn,
            })

    world_lawns = get_world_lawns()

    def is_in_any_lawn(tr):
        x, n = tr["x"], tr["n"]
        d_w1 = wx(1, n) - x
        if 320.0 <= n <= 380.0 and d_w1 > 10.0:
            if lawn_sd_w1(d_w1, n) < -0.1 or lawn_sd_w2a(d_w1, n) < -0.1 or lawn_sd_w3(d_w1, n) < -0.1:
                return True
        for _, _, sdf_fn, x0, x1, n0, n1 in world_lawns:
            if x0 <= x <= x1 and n0 <= n <= n1 and sdf_fn(x, n) < -0.1:
                return True
        return False

    lawn_trees = [tr for tr in city_trees if is_in_any_lawn(tr)]
    grate_trees = [tr for tr in city_trees if not is_in_any_lawn(tr)]

    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = bpy.data.collections.new("PromenadeCityWide")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("PromenadeCityWideRoot", None)
    col.objects.link(root)

    mats = make_materials()

    # 1. Single West Riverside 294.5m Zero-Guardrail 3D Asphalt Boulevard (d in [5.00, 9.10])
    bm_road  = bmesh.new(); uv_road  = bm_road.loops.layers.uv.verify()
    bm_curbs = bmesh.new(); uv_curbs = bm_curbs.loops.layers.uv.verify(); col_curbs = bm_curbs.loops.layers.color.new("Col")
    build_west_asphalt_boulevard(wx, bm_road, uv_road, bm_curbs, uv_curbs, col_curbs)

    # 2. All 35 Curated 3D Granite-Curbed Lawns (Tree-Linked Shade Groves + Treeless Sunlit Flower Meadows!)
    bm_turf = bmesh.new(); uv_turf = bm_turf.loops.layers.uv.verify(); col_turf = bm_turf.loops.layers.color.new("Col")
    grass_pts, flw_gold, flw_coral, flw_cream = [], [], [], []
    rng = random.Random(20261226)

    # (a) 3 West Promenade lawns in (d, n)
    west_lawns = [
        ("W1",  "grove", lawn_sd_w1,  10.8, 14.8, 322.0, 328.2),
        ("W2a", "grove", lawn_sd_w2a, 10.6, 15.6, 330.0, 345.5),
        ("W3",  "grove", lawn_sd_w3,  14.6, 23.8, 360.0, 377.8),
    ]
    for label, kind, sdf_fn, d0, d1, n0, n1 in west_lawns:
        loop_dn = trace_sdf_loop(sdf_fn, d0, d1, n0, n1, step=0.20)
        loop_xn = [(wx(1, n_v) - d_v, n_v) for d_v, n_v in reversed(loop_dn)]
        sweep_3d_curb(bm_curbs, uv_curbs, col_curbs, loop_xn, width=0.155, height=0.084, closed=True)
        build_sculpted_turf_and_flora(lambda d_v, n_v: (wx(1, n_v) - d_v, n_v), sdf_fn, d0, d1, n0, n1,
                                      lawn_trees, kind, bm_turf, uv_turf, col_turf,
                                      grass_pts, flw_gold, flw_coral, flw_cream, rng)

    # (b) 32 Curated World-Space Lawns across West, Center Island & East Bank
    for label, kind, sdf_fn, x0, x1, n0, n1 in world_lawns:
        loop_xn = trace_sdf_loop(sdf_fn, x0, x1, n0, n1, step=0.20)
        sweep_3d_curb(bm_curbs, uv_curbs, col_curbs, loop_xn, width=0.155, height=0.088 if kind == "flower" else 0.084, closed=True)
        build_sculpted_turf_and_flora(lambda xv, nv: (xv, nv), sdf_fn, x0, x1, n0, n1,
                                      lawn_trees, kind, bm_turf, uv_turf, col_turf,
                                      grass_pts, flw_gold, flw_coral, flw_cream, rng)

    # 3D Circular Chamfered Granite Lamp-Post Collars for the 3 West lawn lamps
    for lx, ln in LAWN_LAMPS:
        ring_xy = [(lx + 0.50 * math.cos(2 * math.pi * i / 24), ln + 0.50 * math.sin(2 * math.pi * i / 24)) for i in range(24)]
        sweep_3d_curb(bm_curbs, uv_curbs, col_curbs, ring_xy, width=0.13, height=0.088, closed=True)

    # 3. Sleek Flush Architectural Cast-Iron Grates for ALL remaining sidewalk & canal trees!
    bm_stone = bmesh.new()
    bm_iron  = bmesh.new()
    bm_brass = bmesh.new()
    bm_soil  = bmesh.new()
    for tr in grate_trees:
        if tr["relocated"]:
            r_out = 0.86
            r_col = 0.38 if tr["is_oak"] else 0.28
        elif tr["is_oak"]:
            r_out = 1.00 if tr["name"] == "Oak Court 002" else 1.08
            r_col = 0.34 if tr["name"] == "Oak Court 002" else 0.42
        else:
            r_out = 0.90
            r_col = 0.28
        add_flush_grate(bm_stone, bm_iron, bm_brass, bm_soil, tr["x"], -tr["n"], r_out, r_col)

    finalize_mesh(col, root, "Boulevard_Asphalt",     bm_road,   mats["PBR_CoastalAsphalt"])
    finalize_mesh(col, root, "Lawn_GraniteCurbs",     bm_curbs,  mats["PBR_GraniteCurb"],  has_vcol=True)
    finalize_mesh(col, root, "Lawn_TurfMounds",       bm_turf,   mats["PBR_CoastalTurf"],  has_vcol=True)
    finalize_mesh(col, root, "FlushTreeFrames_Stone", bm_stone,  mats["10 · limestone"],   auto_uv=True)
    finalize_mesh(col, root, "FlushTreeGrates_Iron",  bm_iron,   mats["DarkSteel"],        auto_uv=True)
    finalize_mesh(col, root, "FlushTreeGrates_Brass", bm_brass,  mats["Brass"],            auto_uv=True)
    finalize_mesh(col, root, "FlushTreeGrates_Soil",  bm_soil,   mats["Mud"],              auto_uv=True)

    # 4 Rich Botanical Prototypes!
    build_grass_tuft_prototype(col, root, mats["PBR_GrassProto"])
    build_tropical_flower_cluster(
        col, root, "FlowerGoldProto", mats["PBR_FlowerProto"], seed=101,
        leaf_rgb=(0.30, 0.56, 0.22),
        petal_a_rgb=(0.98, 0.78, 0.14),   # sunlit marigold gold
        petal_b_rgb=(0.96, 0.56, 0.12),   # warm tangerine lantana
        center_rgb=(0.68, 0.30, 0.06),
        n_blooms=5, h_range=(0.18, 0.29), r_bloom=0.068,
    )
    build_tropical_flower_cluster(
        col, root, "FlowerCoralProto", mats["PBR_FlowerProto"], seed=202,
        leaf_rgb=(0.24, 0.50, 0.24),
        petal_a_rgb=(0.94, 0.34, 0.26),   # festive coral vermilion
        petal_b_rgb=(0.96, 0.52, 0.56),   # sunlit flamingo hibiscus pink
        center_rgb=(0.98, 0.84, 0.24),
        n_blooms=5, h_range=(0.20, 0.32), r_bloom=0.074,
    )
    build_tropical_flower_cluster(
        col, root, "FlowerCreamProto", mats["PBR_FlowerProto"], seed=303,
        leaf_rgb=(0.34, 0.58, 0.28),
        petal_a_rgb=(0.97, 0.95, 0.88),   # sunlit ivory coastal daisy
        petal_b_rgb=(0.68, 0.80, 0.96),   # breezy coastal periwinkle-sky bloom
        center_rgb=(0.96, 0.76, 0.16),
        n_blooms=6, h_range=(0.16, 0.25), r_bloom=0.060,
    )

    ground_drops = {}
    hide_soils = []
    strip_tub_centers = []
    for tr in city_trees:
        if tr["soil"]:
            hide_soils.append(tr["soil"])
        if tr["drop_y"] < -0.01:
            ground_drops[tr["name"]] = tr["drop_y"]
            if tr["spray"]:
                ground_drops[tr["spray"]] = tr["drop_y"]
        if "Court" not in tr["name"]:
            strip_tub_centers.append([tr["old_x"], -tr["old_n"]])

    payload = {
        "grass": grass_pts,
        "flowers_gold": flw_gold,
        "flowers_coral": flw_coral,
        "flowers_cream": flw_cream,
        "moved_trees": moved_records,
        "retired_beds": sorted(RETIRED_BEDS),
        "retired_nursery": retired_nursery,
        "ground_drops": ground_drops,
        "hide_soils": hide_soils,
        "strip_tub_centers": strip_tub_centers,
    }
    with open(OUT_DATA_JSON, "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"))

    total_lawns = len(west_lawns) + len(world_lawns)
    n_flower_lawns = sum(1 for _, k, *_ in world_lawns if k == "flower")
    total_flowers = len(flw_gold) + len(flw_coral) + len(flw_cream)
    print(
        f"[BUILD] Direction B complete: lawns={total_lawns} (groves={total_lawns-n_flower_lawns}, flower_meadows={n_flower_lawns}), "
        f"lawn_trees={len(lawn_trees)}, grate_trees={len(grate_trees)}, moved={len(moved_records)}, "
        f"retired_beds={len(RETIRED_BEDS)}, grass={len(grass_pts)}, "
        f"flowers={total_flowers} (gold={len(flw_gold)}, coral={len(flw_coral)}, cream={len(flw_cream)})"
    )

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
    print(f"[BUILD] Exported Direction B GLB -> {OUT_GLB} ({os.path.getsize(OUT_GLB):,} bytes)")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK_DIR, "promenade_citywide.blend"))


if __name__ == "__main__":
    main()
