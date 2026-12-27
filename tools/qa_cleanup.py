"""
Non-destructive QA cleanup & spatial-exclusion pass for City of Grins (嗤笑之城).

Runs inside Blender memory during `tools/export_zones.py` — NEVER overwrites
`Gardens-11.blend` and NEVER touches Astra's `zone_city_blocks.glb` (including
the rebuilt `20 · 公交总站` and `29 · 双人旱冰场`).

Fixes covered:
  M-01: Ground floating gantry legs & inclined struts (02/03/04/05 · 进山检修门)
        with matching footing collars, while skipping mountain-buried legs and
        11A/11B pre-supported towers.
  M-02: Remove quay palm & dangling pennant piercing the bowling ball return rail.
  M-03: Exclude deprecated `17 · 巡游线` sheds and nudge `树池 · 阔叶.010` off rail.
  M-04: Clear trees piercing `17 · 街屋` and `13 · 街屋` (`阔叶遮荫树 · 螺栓基脚 09`).
  M-05: Clear legacy trees invading `11A · 永青纪念园` lawn & flower kiosk walkway.
  M-06: Shift `屋脊吊臂 · 夹轮与钢索.003` base plinth & front foot clear of `07` roof sign.
  M-07: Remove hillside resin trees clipping `01 · 海滨俱乐部` & `15 · 街屋`.
  P-01: Remove bench sitting in the roadway directly in front of `29 · 双人旱冰场`.
  P-02: Clear doorway-blocking benches, flowerbed-sunk benches, duplicate flowerbed,
        and wall/balcony-piercing trees in `15 · 树下 · 坐凳与雏菊`; shift palm `.007`.
  P-03: Remove cramped/wall-scraping umbrella sets in `外摆 · 伞下的三把椅子`
        (and open the quay back alley by clearing its eastern wall-scraping pair).
  P-04: Automatically filter legacy `零散的行道树` against live `zone_city_blocks.glb`.
  P-05: Remove riverbank trees scraping facades (`04 花店`, `33 街屋`, `36 唱片行`).
  C-03: Emit `godot/assets/data/foliage_colliders.json` for lightweight cylinder/box
        physics colliders matching every surviving trunk, planter, lamp, and bench.
"""

import json
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(r"I:\AIhelp\Codex\嗤笑之城")
ZONES_DIR = ROOT / "godot" / "assets" / "zones"
DATA_DIR = ROOT / "godot" / "assets" / "data"


def _b2g(x: float, y: float, z: float) -> list[float]:
    return [round(float(x), 3), round(float(z), 3), round(float(-y), 3)]


def _build_bvh_from_objects(objs, min_face_zmax: float = -1e9, max_face_zmin: float = 1e9):
    verts = []
    tris = []
    for o in objs:
        if o.type != "MESH" or not o.data or len(o.data.polygons) == 0:
            continue
        mw = o.matrix_world
        base = len(verts)
        wvs = [mw @ v.co for v in o.data.vertices]
        verts.extend(wvs)
        for p in o.data.polygons:
            pvs = list(p.vertices)
            for k in range(1, len(pvs) - 1):
                a, b, c = pvs[0], pvs[k], pvs[k + 1]
                zmax = max(wvs[a].z, wvs[b].z, wvs[c].z)
                zmin = min(wvs[a].z, wvs[b].z, wvs[c].z)
                if zmax >= min_face_zmax and zmin <= max_face_zmin:
                    tris.append((base + a, base + b, base + c))
    if not tris:
        return None
    return BVHTree.FromPolygons(verts, tris)


def _import_live_city_blocks():
    """Temporarily import `zone_city_blocks.glb` so spatial checks use Astra's latest buildings."""
    glb_path = ZONES_DIR / "zone_city_blocks.glb"
    if not glb_path.exists():
        print("[QA] WARN: zone_city_blocks.glb not found; falling back to 26a-26e.", flush=True)
        return []
    before = set(bpy.data.objects.keys())
    before_meshes = set(bpy.data.meshes.keys())
    before_mats = set(bpy.data.materials.keys())
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    bpy.context.view_layer.update()
    imported_objs = [bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in before]
    return imported_objs, before_meshes, before_mats


def _cleanup_imported(imported_bundle):
    if not imported_bundle:
        return
    imported_objs, before_meshes, before_mats = imported_bundle
    for o in imported_objs:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)
    for k in list(bpy.data.meshes.keys()):
        if k not in before_meshes and bpy.data.meshes[k].users == 0:
            bpy.data.meshes.remove(bpy.data.meshes[k])
    for k in list(bpy.data.materials.keys()):
        if k not in before_mats and bpy.data.materials[k].users == 0:
            bpy.data.materials.remove(bpy.data.materials[k])


def _build_scene_bvhs(cb_objs):
    """Build exact BVHs for live city blocks, all solid buildings, terrain ground, and river railings."""
    cb_meshes = [
        o for o in cb_objs
        if o.type == "MESH" and "主体" in o.name and "footprint" not in o.name
    ]
    cb_bvh = _build_bvh_from_objects(cb_meshes, min_face_zmax=2.35, max_face_zmin=16.0)

    # All solid buildings & landmarks (city_blocks + apartments + pool + quay + memorial + blast_lot)
    bldg_objs = list(cb_meshes)
    skip_sub = (
        "阔叶遮荫树", "棕榈", "彩旗", "灯泡", "花床", "矮灌", "花砖",
        "路面", "车位", "地面", "草坪", "跑道", "涂鸦", "光束", "余光",
        "碎光", "水面", "河面", "泳道", "浴巾",
    )
    for cname in (
        "12  河边人家 · 内廊与临街窗",
        "12c 沿街和对岸 · 柱廊与雨篷",
        "19  两幢公寓 · 各户的百叶窗",
        "◆  浪花游泳馆 · 街坊精模",
        "10    渡 口 生 活 街   /   OFF THE PIER",
        "11A    永 青 纪 念 园   /   EVERGREEN LANES",
        "11B    爆 炸 停 车 场   /   BLAST PARK",
    ):
        col = bpy.data.collections.get(cname)
        if not col:
            continue
        for o in col.all_objects:
            if o.type != "MESH":
                continue
            if any(k in o.name for k in skip_sub):
                continue
            ws_bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            if max(p.z for p in ws_bb) < 2.35:
                continue
            bldg_objs.append(o)

    all_wall_bvh = _build_bvh_from_objects(bldg_objs, min_face_zmax=2.35, max_face_zmin=16.0)

    # Ground + mountains BVH (for M-01 gantry grounding)
    ground_objs = []
    for cname in (
        "14  临水步道 · 磨石、铜扶手与水阶",
        "23  河口与上游 · 低码头、双塔和水口",
        "24  两条河 · 岸墙与磨石",
        "27b  露台与广场 · 彩色磨石",
        "28  环山 · 树冠与山脊",
    ):
        col = bpy.data.collections.get(cname)
        if not col:
            continue
        for o in col.all_objects:
            if o.type == "MESH" and "外摆" not in o.name and "树冠" not in o.name:
                ground_objs.append(o)
    ground_bvh = _build_bvh_from_objects(ground_objs)

    # Riverbank railings BVH
    rail_objs = [
        bpy.data.objects[n]
        for n in ("栏杆 · 第 1 岸", "栏杆 · 第 2 岸", "栏杆 · 第 3 岸", "栏杆 · 第 4 岸")
        if n in bpy.data.objects
    ]
    rail_bvh = _build_bvh_from_objects(rail_objs)

    return cb_bvh, all_wall_bvh, ground_bvh, rail_bvh


def _decompose_mesh_units(obj, mode="bases", base_merge_r=0.45, canopy_max_r=5.5):
    """Split a merged prop mesh into atomic ground units (tree, lamp, bench, palm, umbrella set)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    bm.faces.ensure_lookup_table()
    mw = obj.matrix_world
    w_verts = [mw @ v.co for v in bm.verts]

    seen = set()
    comps = []
    v2c = {}
    for v in bm.verts:
        if v.index in seen:
            continue
        st = [v]
        vids = []
        seen.add(v.index)
        cid = len(comps)
        while st:
            u = st.pop()
            vids.append(u.index)
            v2c[u.index] = cid
            for e in u.link_edges:
                nb = e.other_vert(u)
                if nb.index not in seen:
                    seen.add(nb.index)
                    st.append(nb)
        pts = [w_verts[i] for i in vids]
        xs = [p.x for p in pts]
        ys = [p.y for p in pts]
        zs = [p.z for p in pts]
        comps.append({
            "vids": vids,
            "tris": [],
            "pts": pts,
            "x0": min(xs), "x1": max(xs),
            "y0": min(ys), "y1": max(ys),
            "z0": min(zs), "z1": max(zs),
            "cx": (min(xs) + max(xs)) * 0.5,
            "cy": (min(ys) + max(ys)) * 0.5,
        })

    for f in bm.faces:
        cid = v2c[f.verts[0].index]
        pvs = [v.index for v in f.verts]
        for k in range(1, len(pvs) - 1):
            comps[cid]["tris"].append((pvs[0], pvs[k], pvs[k + 1]))
    bm.free()

    if mode == "cafe":
        # Group each individual umbrella + its table + its 3 chairs (gap < 0.45m)
        used = [False] * len(comps)
        units = []
        for i in range(len(comps)):
            if used[i]:
                continue
            q = [i]
            used[i] = True
            grp = []
            while q:
                cur = q.pop()
                grp.append(cur)
                c1 = comps[cur]
                for j in range(len(comps)):
                    if used[j]:
                        continue
                    c2 = comps[j]
                    gx = max(c1["x0"] - c2["x1"], c2["x0"] - c1["x1"], 0.0)
                    gy = max(c1["y0"] - c2["y1"], c2["y0"] - c1["y1"], 0.0)
                    if math.hypot(gx, gy) < 0.45:
                        used[j] = True
                        q.append(j)
            units.append({"cs": grp})
    else:
        is_up = [False] * len(comps)
        for i, ci in enumerate(comps):
            for j, cj in enumerate(comps):
                if i == j:
                    continue
                if cj["z0"] < ci["z0"] - 0.5:
                    gx = max(ci["x0"] - cj["x1"], cj["x0"] - ci["x1"], 0.0)
                    gy = max(ci["y0"] - cj["y1"], cj["y0"] - ci["y1"], 0.0)
                    if math.hypot(ci["cx"] - cj["cx"], ci["cy"] - cj["cy"]) < 2.2 or math.hypot(gx, gy) < 0.35:
                        is_up[i] = True
                        break
        bases = [i for i in range(len(comps)) if not is_up[i]]
        ups = [i for i in range(len(comps)) if is_up[i]]
        used = set()
        units = []
        for bi in bases:
            if bi in used:
                continue
            q = [bi]
            used.add(bi)
            grp = []
            while q:
                cur = q.pop()
                grp.append(cur)
                c1 = comps[cur]
                for bj in bases:
                    if bj in used:
                        continue
                    c2 = comps[bj]
                    gx = max(c1["x0"] - c2["x1"], c2["x0"] - c1["x1"], 0.0)
                    gy = max(c1["y0"] - c2["y1"], c2["y0"] - c1["y1"], 0.0)
                    if math.hypot(gx, gy) <= base_merge_r and abs(c1["z0"] - c2["z0"]) < 2.0:
                        used.add(bj)
                        q.append(bj)
            bp = [p for idx in grp for p in comps[idx]["pts"]]
            units.append({
                "cs": grp,
                "bx": sum(p.x for p in bp) / len(bp),
                "by": sum(p.y for p in bp) / len(bp),
                "bz0": min(comps[idx]["z0"] for idx in grp),
            })
        for ui in ups:
            cu = comps[ui]
            best_u = None
            best_d = 999.0
            for k, u in enumerate(units):
                d = math.hypot(cu["cx"] - u["bx"], cu["cy"] - u["by"])
                if d < best_d and cu["z0"] >= u["bz0"] - 0.5:
                    best_d = d
                    best_u = k
            if best_u is not None and best_d <= canopy_max_r:
                units[best_u]["cs"].append(ui)
            else:
                units.append({"cs": [ui], "bx": cu["cx"], "by": cu["cy"], "bz0": cu["z0"]})

    for u in units:
        cs = [comps[i] for i in u["cs"]]
        u["x0"] = min(c["x0"] for c in cs)
        u["x1"] = max(c["x1"] for c in cs)
        u["y0"] = min(c["y0"] for c in cs)
        u["y1"] = max(c["y1"] for c in cs)
        u["z0"] = min(c["z0"] for c in cs)
        u["z1"] = max(c["z1"] for c in cs)
        u["w"] = max(u["x1"] - u["x0"], u["y1"] - u["y0"])
        if "bx" not in u:
            u["bx"] = (u["x0"] + u["x1"]) * 0.5
            u["by"] = (u["y0"] + u["y1"]) * 0.5
            u["bz0"] = u["z0"]
        u["vids"] = [vi for c in cs for vi in c["vids"]]
        u["pts"] = [p for c in cs for p in c["pts"]]

        # Build compact unit BVH for exact triangle overlap checks (above ground cap)
        u_tris = []
        v_map = {}
        u_verts = []
        for c in cs:
            for a, b, d in c["tris"]:
                pa, pb, pd = w_verts[a], w_verts[b], w_verts[d]
                if max(pa.z, pb.z, pd.z) <= 2.15:
                    continue
                tri = []
                for idx in (a, b, d):
                    if idx not in v_map:
                        v_map[idx] = len(u_verts)
                        u_verts.append(w_verts[idx])
                    tri.append(v_map[idx])
                u_tris.append(tuple(tri))
        u["bvh"] = BVHTree.FromPolygons(u_verts, u_tris) if u_tris else None
    return units


def _delete_vert_indices(obj, vids_to_delete: set[int]):
    if not vids_to_delete:
        return
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    del_verts = [bm.verts[i] for i in vids_to_delete if i < len(bm.verts)]
    bmesh.ops.delete(bm, geom=del_verts, context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def _is_under_roof(bvh, x: float, y: float, r: float = 0.7) -> bool:
    if not bvh:
        return False
    for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)):
        hit = bvh.ray_cast(Vector((x + dx, y + dy, 25.0)), Vector((0, 0, -1)), 23.0)
        if hit[0] is not None and hit[0].z > 2.45:
            return True
    return False


def _min_dist_to_bvh(bvh, pts, min_z: float = 2.25) -> float:
    if not bvh:
        return 999.0
    best = 999.0
    step = max(1, len(pts) // 80)
    for p in pts[::step]:
        if p.z >= min_z:
            d = bvh.find_nearest(p)[3]
            if d is not None and d < best:
                best = d
                if best < 0.02:
                    return best
    return best


def _add_collar_cylinder(bm, mw_inv, center_xy, z_bot, z_top, radius, mat_idx, segments=16):
    """Add a clean vertical cylindrical footing collar directly into a bmesh."""
    cx, cy = center_xy
    bot_ring = []
    top_ring = []
    for k in range(segments):
        a = 2.0 * math.pi * k / segments
        px = cx + radius * math.cos(a)
        py = cy + radius * math.sin(a)
        bot_ring.append(bm.verts.new(mw_inv @ Vector((px, py, z_bot))))
        top_ring.append(bm.verts.new(mw_inv @ Vector((px, py, z_top))))
    for k in range(segments):
        nk = (k + 1) % segments
        f = bm.faces.new((bot_ring[k], bot_ring[nk], top_ring[nk], top_ring[k]))
        f.material_index = mat_idx
    f_top = bm.faces.new(top_ring)
    f_top.material_index = mat_idx
    f_bot = bm.faces.new(list(reversed(bot_ring)))
    f_bot.material_index = mat_idx


def fix_m01_gantry_towers(ground_bvh):
    """M-01: Ground all floating legs & inclined struts on 02..05 进山检修门 with footing collars."""
    # Pre-supported towers (already seated on 11A/11B concrete supports — do not extend!)
    presupported_xy = [
        (-70.64, 256.54),  # 04 east tower (11B Blast Park)
        (87.72, 244.54),   # 05 north tower (11A Memorial Lanes)
    ]

    extended_legs = 0
    extended_struts = 0
    for gname in ("02 · 进山检修门", "03 · 进山检修门", "04 · 进山检修门", "05 · 进山检修门"):
        o = bpy.data.objects.get(gname)
        if not o or o.type != "MESH":
            continue
        mw = o.matrix_world
        mw_inv = mw.inverted()
        mat_names = [m.name if m else "" for m in o.data.materials]
        idx_cream = mat_names.index("09 W") if "09 W" in mat_names else 0
        idx_dark = mat_names.index("09 I") if "09 I" in mat_names else 0

        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        bm.verts.index_update()

        seen = set()
        comps = []
        for v in bm.verts:
            if v.index in seen:
                continue
            st = [v]
            comp = []
            seen.add(v.index)
            while st:
                u = st.pop()
                comp.append(u)
                for e in u.link_edges:
                    nb = e.other_vert(u)
                    if nb.index not in seen:
                        seen.add(nb.index)
                        st.append(nb)
            comps.append(comp)

        collars_to_add = []
        for comp in comps:
            if len(comp) not in (16, 24):
                continue
            wvs = [mw @ u.co for u in comp]
            zmin = min(p.z for p in wvs)
            zmax = max(p.z for p in wvs)
            if zmin >= 7.5 or (zmax - zmin) < 20.0:
                continue

            bot_verts = [u for u, p in zip(comp, wvs) if p.z < zmin + 0.65]
            top_verts = [u for u, p in zip(comp, wvs) if p.z > zmax - 1.2]
            if not bot_verts or not top_verts:
                continue

            bc = sum((mw @ u.co for u in bot_verts), Vector()) / len(bot_verts)
            tc = sum((mw @ u.co for u in top_verts), Vector()) / len(top_verts)

            # Skip towers already seated on 11A / 11B concrete supports (within 13m of tower center)
            if any(math.hypot(bc.x - px, bc.y - py) < 13.5 for px, py in presupported_xy):
                continue

            # Raycast ground Z underneath the projected foot
            axis = bc - tc  # points downward (axis.z < 0)
            if axis.z >= -1e-4:
                continue
            hit = ground_bvh.ray_cast(Vector((bc.x, bc.y, 40.0)), Vector((0, 0, -1)), 60.0)
            gz = hit[0].z if hit[0] else 2.0
            if zmin <= gz + 0.08:
                continue  # Already grounded in mountain slope

            # Extend bottom ring cleanly along exact cylinder axis down to gz - 0.40
            target_z = gz - 0.40
            t_ext = (target_z - bc.z) / axis.z
            delta = axis * t_ext

            for u in bot_verts:
                wp = mw @ u.co
                u.co = mw_inv @ (wp + delta)

            foot_xy = (bc.x + delta.x, bc.y + delta.y)
            # Re-check ground at exact landing foot_xy; if flat city ground, add architectural footing collar
            hit_f = ground_bvh.ray_cast(Vector((foot_xy[0], foot_xy[1], 40.0)), Vector((0, 0, -1)), 60.0)
            gz_f = hit_f[0].z if hit_f[0] else 2.0
            if len(comp) == 24:
                extended_legs += 1
                if gz_f <= 2.35:
                    # Main leg radius is ~2.34m -> add cream + dark base plinth ring
                    collars_to_add.append((foot_xy, gz_f - 0.10, gz_f + 0.55, 2.58, idx_dark))
                    collars_to_add.append((foot_xy, gz_f + 0.55, gz_f + 0.92, 2.48, idx_cream))
            else:
                extended_struts += 1
                if gz_f <= 2.35:
                    # Inclined strut radius is ~0.75m -> add neat base footing pad
                    # Compute foot center right at ground Z = gz_f
                    t_g = (gz_f - bc.z) / axis.z
                    gxy = (bc.x + axis.x * t_g, bc.y + axis.y * t_g)
                    collars_to_add.append((gxy, gz_f - 0.10, gz_f + 0.42, 1.08, idx_dark))
                    collars_to_add.append((gxy, gz_f + 0.42, gz_f + 0.65, 0.96, idx_cream))

        for fxy, zb, zt, rad, midx in collars_to_add:
            _add_collar_cylinder(bm, mw_inv, fxy, zb, zt, rad, midx)

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()

    print(f"[QA] M-01 Gantries grounded: main_legs={extended_legs}, inclined_struts={extended_struts}", flush=True)


def fix_m06_cinema_crane():
    """M-06: Shift `屋脊吊臂 · 夹轮与钢索.003` base plinth & front foot +Y clear of `07 · 海边电影馆的屋顶`."""
    cr = bpy.data.objects.get("屋脊吊臂 · 夹轮与钢索.003")
    if not cr or cr.type != "MESH":
        return
    mw = cr.matrix_world
    mw_inv = mw.inverted()
    bm = bmesh.new()
    bm.from_mesh(cr.data)
    bm.verts.ensure_lookup_table()

    seen = set()
    moved = 0
    for v in bm.verts:
        if v.index in seen:
            continue
        st = [v]
        comp = []
        seen.add(v.index)
        while st:
            u = st.pop()
            comp.append(u)
            for e in u.link_edges:
                nb = e.other_vert(u)
                if nb.index not in seen:
                    seen.add(nb.index)
                    st.append(nb)
        wvs = [mw @ u.co for u in comp]
        zmin = min(p.z for p in wvs)
        zmax = max(p.z for p in wvs)
        ymin = min(p.y for p in wvs)

        # 1. Base plinth boxes (Z < 14.5, Y_min < 191.0): slide cleanly +3.1m in +Y onto auditorium roof
        if zmax < 14.5 and ymin < 191.0:
            for u in comp:
                wp = mw @ u.co
                wp.y += 3.10
                u.co = mw_inv @ wp
            moved += 1
        # 2. Front inclined legs (Z=[11.4..70.4], Y_min < 190.5): slide bottom ring +2.9m in +Y
        elif zmin < 13.0 and zmax > 60.0 and ymin < 190.5:
            for u in comp:
                wp = mw @ u.co
                if wp.z < 20.0:
                    wp.y += 2.90
                    u.co = mw_inv @ wp
            moved += 1
        # 3. Lowest cross-collar (nv>=30) vs small front-leg cuff rings (nv<30) at Z < 17.5
        elif zmax < 17.5 and ymin < 191.5:
            dy = 1.15 if len(comp) >= 30 else 2.55
            for u in comp:
                wp = mw @ u.co
                wp.y += dy
                u.co = mw_inv @ wp
            moved += 1

    bm.to_mesh(cr.data)
    bm.free()
    cr.data.update()
    print(f"[QA] M-06 Crane .003 base shifted clear of 07 Cinema roof sign (comps={moved})", flush=True)


def fix_p03_cafe_umbrellas(cb_bvh, all_wall_bvh):
    """P-03: Remove cramped/wall-scraping/alley-choking sets from `外摆 · 伞下的三把椅子`."""
    obj = bpy.data.objects.get("外摆 · 伞下的三把椅子")
    if not obj or obj.type != "MESH":
        return []
    units = _decompose_mesh_units(obj, mode="cafe")
    del_vids = set()
    kept_colliders = []
    removed = 0

    for u in units:
        bx, by = u["bx"], u["by"]
        d_cb = _min_dist_to_bvh(cb_bvh, u["pts"], min_z=2.25)
        d_all = _min_dist_to_bvh(all_wall_bvh, u["pts"], min_z=2.25)
        ov = len(all_wall_bvh.overlap(u["bvh"])) if (all_wall_bvh and u["bvh"]) else 0

        # Explicit known cramped/alley-blocking patio groups verified via Godot screenshots:
        # - cafe#01 (33 街屋 corner, d=0.68m): X∈[25,31], Y∈[325,331]
        # - cafe#04 (46/47 narrow alley + road overhang): X∈[50,60], Y∈[411,422]
        # - cafe#05 (19 广播站 rear/side wall): X∈[-89,-79], Y∈[440,451]
        # - cafe#08 east half (Quay back street mint apartment wall): X∈[-74.5,-69], Y∈[209,220]
        in_cramped_zone = (
            (25.0 <= bx <= 31.0 and 325.0 <= by <= 331.0)
            or (50.0 <= bx <= 60.0 and 411.0 <= by <= 422.0)
            or (-89.0 <= bx <= -79.0 and 440.0 <= by <= 451.0)
            or (-74.5 <= bx <= -69.0 and 209.0 <= by <= 220.0)
            # Entire former patio now sits inside the east-bank reading room.
            or (82.0 <= bx <= 103.0 and 497.0 <= by <= 522.0)
        )
        if ov > 0 or d_all < 1.35 or d_cb < 1.35 or in_cramped_zone:
            del_vids.update(u["vids"])
            removed += 1
        else:
            kept_colliders.append({
                "kind": "umbrella_table",
                "pos": _b2g(bx, by, u["z0"]),
                "radius": 0.95,
                "height": 2.4,
            })

    _delete_vert_indices(obj, del_vids)
    print(f"[QA] P-03 Cafe umbrellas: removed={removed}/{len(units)}, kept={len(units)-removed}", flush=True)
    return kept_colliders


def fix_foliage_and_props(cb_bvh, all_wall_bvh, rail_bvh):
    """Fix M-02, M-03, M-04, M-05, M-07, P-01, P-02, P-04, P-05 and gather C-03 colliders."""
    colliders = []

    # --- 1. M-02: 海滨 · 棕榈与三角旗 0..2 ---
    palm_rem = 0
    for oname in ("海滨 · 棕榈与三角旗 0", "海滨 · 棕榈与三角旗 1", "海滨 · 棕榈与三角旗 2"):
        obj = bpy.data.objects.get(oname)
        if not obj or obj.type != "MESH":
            continue
        units = _decompose_mesh_units(obj)
        del_vids = set()
        for u in units:
            ov = len(all_wall_bvh.overlap(u["bvh"])) if (all_wall_bvh and u["bvh"]) else 0
            ur = _is_under_roof(all_wall_bvh, u["bx"], u["by"], r=0.8)
            if ov > 0 or ur:
                del_vids.update(u["vids"])
                palm_rem += 1
            elif u["z0"] < 3.0 and u["z1"] > 5.0:
                colliders.append({
                    "kind": "palm",
                    "pos": _b2g(u["bx"], u["by"], u["z0"]),
                    "radius": 0.65,
                    "height": 2.8,
                })
        _delete_vert_indices(obj, del_vids)
    print(f"[QA] M-02 Waterfront palms/pennants removed: {palm_rem}", flush=True)

    # --- 2. M-05 & P-04: 零散的行道树 · * ---
    tree_rem = 0
    tree_tot = 0
    for obj in sorted(bpy.data.objects, key=lambda x: x.name):
        if not obj.name.startswith("零散的行道树") or obj.type != "MESH":
            continue
        units = _decompose_mesh_units(obj)
        tree_tot += len(units)
        del_vids = set()
        for u in units:
            bx, by = u["bx"], u["by"]
            ov = len(all_wall_bvh.overlap(u["bvh"])) if (all_wall_bvh and u["bvh"]) else 0
            ur = _is_under_roof(all_wall_bvh, bx, by, r=0.8)
            d_cb = _min_dist_to_bvh(cb_bvh, u["pts"], min_z=2.30)
            in_memorial = (50.0 <= bx <= 100.0 and 242.0 <= by <= 283.0)
            if ov > 0 or ur or in_memorial or d_cb < 0.75:
                del_vids.update(u["vids"])
                tree_rem += 1
            elif u["z0"] < 12.0:
                colliders.append({
                    "kind": "street_tree",
                    "pos": _b2g(bx, by, u["z0"]),
                    "radius": 1.10,
                    "height": 2.8,
                })
        _delete_vert_indices(obj, del_vids)
    print(f"[QA] M-05/P-04 Legacy street trees removed: {tree_rem}/{tree_tot}", flush=True)

    # --- 3. P-01 & P-05: 河岸 · 灯和坐处 1..4 ---
    rb_rem = 0
    rb_tot = 0
    for oname in ("河岸 · 灯和坐处 1", "河岸 · 灯和坐处 2", "河岸 · 灯和坐处 3", "河岸 · 灯和坐处 4"):
        obj = bpy.data.objects.get(oname)
        if not obj or obj.type != "MESH":
            continue
        units = _decompose_mesh_units(obj)
        rb_tot += len(units)
        # The upstream flagpole was removed with the old dam. Retire its
        # suspended span too, keeping the tree and the pole at the ford.
        del_vids = set()
        if oname.endswith(" 4"):
            for face in obj.data.polygons:
                dye = obj.data.materials[face.material_index].name
                if dye.startswith("VTree"):
                    continue
                c = obj.matrix_world @ face.center
                if 21.9 < c.x < 25.8 and 503.34 < c.y < 516.95 and c.z > 5.65:
                    del_vids.update(face.vertices)
        for u in units:
            bx, by = u["bx"], u["by"]
            is_bench = (u["z1"] < 3.4 and u["z0"] < 2.5)
            is_lamp = (not is_bench and u["w"] < 1.3 and u["z0"] < 2.5)
            is_tree = (not is_bench and not is_lamp and u["z0"] < 3.0 and u["z1"] > 5.0)
            is_bunting = (u["z0"] >= 4.0)  # hanging bunting ropes — keep intact!

            ov = len(all_wall_bvh.overlap(u["bvh"])) if (all_wall_bvh and u["bvh"]) else 0
            d_cb = _min_dist_to_bvh(cb_bvh, u["pts"], min_z=2.30)

            # P-01: Roadway bench directly in front of 29 · 双人旱冰场
            rink_road_bench = (is_bench and -19.0 <= bx <= -14.0 and 250.0 <= by <= 275.0)

            should_del = False
            if rink_road_bench or (abs(bx) < 78 and 514 < by < 594):
                should_del = True
            elif not is_bunting and (ov > 0 or (is_tree and d_cb < 0.45) or (is_lamp and d_cb < 0.35)):
                should_del = True

            if should_del:
                del_vids.update(u["vids"])
                rb_rem += 1
            else:
                if is_bench:
                    colliders.append({
                        "kind": "river_bench",
                        "pos": _b2g(bx, by, u["z0"]),
                        "radius": 0.95,
                        "height": 1.1,
                    })
                elif is_lamp:
                    colliders.append({
                        "kind": "river_lamp",
                        "pos": _b2g(bx, by, u["z0"]),
                        "radius": 0.28,
                        "height": 2.8,
                    })
                elif is_tree:
                    colliders.append({
                        "kind": "river_tree",
                        "pos": _b2g(bx, by, u["z0"]),
                        "radius": 1.05,
                        "height": 2.8,
                    })
        _delete_vert_indices(obj, del_vids)
    print(f"[QA] P-01/P-05 Riverbank props removed: {rb_rem}/{rb_tot}", flush=True)

    # --- 4. M-07: 山脚 · 一排树脂和钢管 ---
    hill_obj = bpy.data.objects.get("山脚 · 一排树脂和钢管")
    if hill_obj and hill_obj.type == "MESH":
        units_h = _decompose_mesh_units(hill_obj)
        del_vids = set()
        h_rem = 0
        for u in units_h:
            ov = len(all_wall_bvh.overlap(u["bvh"])) if (all_wall_bvh and u["bvh"]) else 0
            ur = _is_under_roof(all_wall_bvh, u["bx"], u["by"], r=0.8)
            if ov > 0 or ur:
                del_vids.update(u["vids"])
                h_rem += 1
        _delete_vert_indices(hill_obj, del_vids)
        print(f"[QA] M-07 Hillside resin trees removed: {h_rem}/{len(units_h)}", flush=True)

    # --- 5. M-03, M-04, P-02: `15  树下 · 坐凳与雏菊` (individual objects) ---
    col15 = bpy.data.collections.get("15  树下 · 坐凳与雏菊")
    excluded_15 = set()
    if col15:
        # Remove confirmed door-blocking / flowerbed-sunk / wall-piercing / duplicate items:
        remove_names = {
            "岸边的长凳",          # (-60.7, 339.3) overlaps 树池·阔叶 & scrapes apt wall
            "岸边的长凳.007",      # (-7.0, 346.6) blocks island 1F door & sunk in 花床.006
            "岸边的长凳.008",      # (-36.7, 320.7) half-buried inside 花床.015
            "花床 · 灯下.017",     # (-31.7, 373.1) duplicate stacked inside 花床.003 & 棕榈.003
            "树池 · 阔叶.002",     # (-46.9, 332.8) blocks yellow apt 1F door & ov_wall=2969
            "树池 · 阔叶.003",     # (-40.4, 323.3) ov_wall=615 & overlaps 棕榈·圆台
            "树池 · 阔叶.009",     # (-36.0, 381.3) M-04 pierces 17·街屋
            "树池 · 阔叶.016",     # (-43.9, 380.5) M-04 pierces 17·街屋 (ov=4310)
            "树池 · 阔叶.011",     # (-5.6, 351.3) blocks island 1F door & ov_wall=2061
            "树池 · 阔叶.012",     # (-2.1, 370.5) pierces 2F balcony railing (ov=5347) & 花床.019
        }
        excluded_15.update(remove_names)

        # Precise nudges (in Blender XY) to clear railings / facades while preserving greenery:
        shifts_15 = {
            "树池 · 阔叶.010": Vector((-2.2, 0.0, 0.0)),   # M-03 off river copper railing
            "树池 · 阔叶":     Vector((0.8, -0.5, 0.0)),   # clear grazing ov=4
            "树池 · 阔叶.001": Vector((0.8, 0.5, 0.0)),    # clear grazing ov=5
            "棕榈 · 圆台.007": Vector((-1.6, 0.0, 0.0)),   # P-02 off 水阶北 facade
            "花床 · 灯下.007": Vector((-1.6, 0.0, 0.0)),   # keep flowerbed under palm .007
        }
        for name, delta in shifts_15.items():
            o = bpy.data.objects.get(name)
            if o:
                o.matrix_world.translation += delta

        # Shift the 20 leaf objects belonging to 棕榈 · 圆台.007 (indices 140..159) together with its trunk!
        palm007 = bpy.data.objects.get("棕榈 · 圆台.007")
        if palm007:
            for k in range(140, 160):
                leaf = bpy.data.objects.get(f"棕榈 · 叶片.{k:03d}")
                if leaf:
                    leaf.matrix_world.translation += Vector((-1.6, 0.0, 0.0))

        bpy.context.view_layer.update()

        # Emit lightweight colliders for all surviving non-leaf objects in 15 树下
        for o in col15.all_objects:
            if o.type != "MESH" or o.name in excluded_15 or o.name.startswith("棕榈 · 叶片"):
                continue
            ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
            cx = (min(p.x for p in ws) + max(p.x for p in ws)) * 0.5
            cy = (min(p.y for p in ws) + max(p.y for p in ws)) * 0.5
            z0 = min(p.z for p in ws)
            if o.name.startswith("树池 · 阔叶"):
                colliders.append({"kind": "planter_tree", "pos": _b2g(cx, cy, z0), "radius": 1.35, "height": 2.8})
            elif o.name.startswith("棕榈 · 圆台"):
                colliders.append({"kind": "palm_base", "pos": _b2g(cx, cy, z0), "radius": 0.90, "height": 2.8})
            elif o.name.startswith("岸边的长凳"):
                colliders.append({"kind": "bench", "pos": _b2g(cx, cy, z0), "radius": 0.95, "height": 1.1})
            elif o.name.startswith("花床 · 灯下"):
                sx = max(p.x for p in ws) - min(p.x for p in ws)
                sy = max(p.y for p in ws) - min(p.y for p in ws)
                colliders.append({
                    "kind": "flowerbed",
                    "pos": _b2g(cx, cy, z0),
                    "size": [round(sx * 0.92, 2), 0.75, round(sy * 0.92, 2)],
                })
        print(f"[QA] M-03/M-04/P-02 Col-15 removed={len(excluded_15)}, nudged={len(shifts_15)}+20 leaves", flush=True)

    # --- 6. M-04 (Sunwave Pool): 阔叶遮荫树 · 螺栓基脚 09 & 08 ---
    # Note: Sunwave Pool parent Empty is rotated 180 deg, so always shift in world space!
    pool_shifts = {
        "阔叶遮荫树 · 螺栓基脚 09": Vector((3.4, 1.5, 0.0)),   # world +X/+Y clear of 13 · 街屋
        "阔叶遮荫树 · 螺栓基脚 08": Vector((0.6, 0.6, 0.0)),   # clear grazing ov=4
    }
    for name, delta in pool_shifts.items():
        o = bpy.data.objects.get(name)
        if o:
            o.matrix_world.translation += delta
    bpy.context.view_layer.update()
    print(f"[QA] M-04 Pool courtyard trees shifted: {list(pool_shifts.keys())}", flush=True)

    return excluded_15, colliders


def fix_zfight_apartments():
    """Eliminate 0.000m coplanar Z-fighting on 岸上 · 7 号住宅 and 岸上 · 8 号住宅.

    Root cause:
      1. Interior HCream south partition walls sit flush (0.000m) on the exterior HBlush/HTea south wall.
      2. Interior HCream floor slabs sit flush on south/north walls and protrude +2.4cm past the east facade.
      3. South/north exterior flank walls overlap the rear block (-8cm) and east window bay (+25cm, 1mm off X).
    """
    fixed_comps = 0
    for obj_name, ext_mat in (("岸上 · 7 号住宅", "HBlush"), ("岸上 · 8 号住宅", "HTea")):
        o = bpy.data.objects.get(obj_name)
        if not o or o.type != "MESH":
            continue
        mw = o.matrix_world
        mw_inv = mw.inverted()
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        bm.verts.index_update()

        seen = set()
        comps = []
        for v in bm.verts:
            if v.index in seen:
                continue
            st = [v]
            comp = []
            seen.add(v.index)
            while st:
                u = st.pop()
                comp.append(u)
                for e in u.link_edges:
                    nb = e.other_vert(u)
                    if nb.index not in seen:
                        seen.add(nb.index)
                        st.append(nb)
            wvs = [mw @ u.co for u in comp]
            mats = {
                o.data.materials[f.material_index].name
                for u in comp for f in u.link_faces
                if f.material_index < len(o.data.materials) and o.data.materials[f.material_index]
            }
            xs = [p.x for p in wvs]
            ys = [p.y for p in wvs]
            zs = [p.z for p in wvs]
            comps.append({
                "verts": comp, "mats": mats,
                "x0": min(xs), "x1": max(xs),
                "y0": min(ys), "y1": max(ys),
                "z0": min(zs), "z1": max(zs),
            })

        # Locate exact exterior shell bounds from rear block & east window bays
        rear = next((c for c in comps if len(c["verts"]) == 8 and c["mats"] == {ext_mat} and (c["x1"] - c["x0"]) > 8.0), None)
        east_bays = [c for c in comps if len(c["verts"]) == 8 and c["mats"] == {ext_mat} and (c["x1"] - c["x0"]) < 0.35 and c["x1"] > (rear["x1"] + 2.0 if rear else -999)]
        if not rear or not east_bays:
            bm.free()
            continue

        y_south = rear["y0"]
        y_north = rear["y1"]
        x_rear_max = rear["x1"]
        x_east_inner = min(c["x0"] for c in east_bays)
        x_east_outer = max(c["x1"] for c in east_bays)

        for c in comps:
            if len(c["verts"]) != 8:
                continue
            dx = c["x1"] - c["x0"]
            dy = c["y1"] - c["y0"]
            dz = c["z1"] - c["z0"]

            # 1. Interior HCream south partition walls flush on y_south -> tuck inside room side of wall
            if c["mats"] == {"HCream"} and abs(c["y0"] - y_south) < 0.015 and dy < 0.25 and dz > 2.0:
                for u in c["verts"]:
                    wp = mw @ u.co
                    wp.y = (y_south + 0.16) if abs(wp.y - c["y0"]) < 0.01 else (y_south + 0.28)
                    u.co = mw_inv @ wp
                fixed_comps += 1

            # 2. Interior HCream floor slabs flush with exterior walls / protruding past east facade
            elif c["mats"] == {"HCream"} and dz < 0.30 and dy > 8.0:
                for u in c["verts"]:
                    wp = mw @ u.co
                    if abs(wp.y - y_south) < 0.05:
                        wp.y = y_south + 0.10
                    elif abs(wp.y - y_north) < 0.05:
                        wp.y = y_north - 0.10
                    if wp.x > x_east_outer - 0.10:
                        wp.x = x_east_outer - 0.10
                    u.co = mw_inv @ wp
                fixed_comps += 1

            # 3. South & north flank exterior walls overlapping rear block & east facade piers
            elif c["mats"] == {ext_mat} and dx > 3.0 and dy < 0.50 and dz > 4.0:
                for u in c["verts"]:
                    wp = mw @ u.co
                    if abs(wp.x - c["x0"]) < 0.02 and wp.x < x_rear_max:
                        wp.x = x_rear_max
                    elif abs(wp.x - c["x1"]) < 0.02 and wp.x > x_east_inner:
                        wp.x = x_east_inner
                    u.co = mw_inv @ wp
                fixed_comps += 1

        bm.to_mesh(o.data)
        bm.free()
        o.data.update()

    print(f"[QA] Z-Fight apartments fixed: {fixed_comps} overlapping wall/slab boxes cleaned", flush=True)


def split_bank_slope():
    """Keep the river outline. Split narrow triangles near the dam and incline.

    Each 2 m strip was a pair of faces up to 140 m across. Shortening the
    spans removes intermittent losses of floor contact when walking downhill.
    """
    obj = bpy.data.objects["铺地 · 从码头到山口"]
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    slopes = [f for f in mesh.faces if len(f.verts) == 4 and
              480 <= (obj.matrix_world @ f.calc_center_median()).y <= 608]
    for face in slopes:
        a,b,c,d = face.verts
        if (a.co-b.co).length < (b.co-c.co).length:
            a,b,c,d = b,c,d,a
        v0,v1 = a,d
        for i in range(1,17):
            n0 = mesh.verts.new(a.co.lerp(b.co,i/16)) if i<16 else b
            n1 = mesh.verts.new(d.co.lerp(c.co,i/16)) if i<16 else c
            mesh.faces.new([v0,n0,n1,v1],face)
            v0,v1 = n0,n1
        mesh.faces.remove(face)
    for edge in [e for e in mesh.edges if not e.link_faces]:
        mesh.edges.remove(edge)
    mesh.normal_update()
    mesh.to_mesh(obj.data)
    mesh.free()
    obj.data.update()


def apply_all_qa_fixes():
    """Run all non-destructive QA fixes in Blender memory and return excluded object names."""
    print("[QA] Importing live zone_city_blocks.glb for exact spatial exclusion...", flush=True)
    imported_bundle = _import_live_city_blocks()
    cb_objs = imported_bundle[0] if imported_bundle else []

    cb_bvh, all_wall_bvh, ground_bvh, rail_bvh = _build_scene_bvhs(cb_objs)

    fix_m01_gantry_towers(ground_bvh)
    fix_m06_cinema_crane()
    fix_zfight_apartments()
    split_bank_slope()
    cafe_colliders = fix_p03_cafe_umbrellas(cb_bvh, all_wall_bvh)
    excluded_15, foliage_colliders = fix_foliage_and_props(cb_bvh, all_wall_bvh, rail_bvh)

    # Clean up temporary imported city_blocks objects so they are NEVER accidentally exported
    _cleanup_imported(imported_bundle)

    # Write lightweight foliage & cafe primitive colliders for Godot (C-03)
    all_colliders = foliage_colliders + cafe_colliders
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out_json = DATA_DIR / "foliage_colliders.json"
    out_json.write_text(json.dumps(all_colliders, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[QA] Wrote {len(all_colliders)} lightweight colliders -> {out_json}", flush=True)

    # Deprecated 17 巡游线 sheds + removed 15 树下 objects are excluded from foliage export
    excluded_objs = set(excluded_15)
    col17 = bpy.data.collections.get("17  巡游线 · 南北车棚")
    if col17:
        for o in col17.all_objects:
            excluded_objs.add(o.name)
    return excluded_objs
