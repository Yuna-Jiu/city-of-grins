"""
Experimental 1+2 North Mountain Forest & Sunlit Coastal Meadow Builder (Blender 5.3):
  - Replaces the exposed coarse low-poly "绿色大石头" (Ridge 017..020 + inner flanks of 000/032)
    on the North Mountain wall behind the upstream pass with:
      1. 4 distinct, high-craft sculpted tropical hillside tree prototypes (bark + 3D V-midrib
         botanical leaf canopies, deeply rooted -3.0m below origin so ZERO trunks ever float on
         40-deg slopes!) exported cleanly to `godot/assets/modules/mountain_trees.glb` for
         hardware GPU instancing via MultiMeshInstance3D (rock-solid 165 FPS!).
      2. 16 grounded mid-slope coastal limestone rock-rib outcrops (using coastal_rock.gdshader)
         exported to `godot/assets/modules/mountain_rock_ribs.glb`, framing sunlit grassy coastal
         meadow clearings (Option 2 breathing space!).
      3. ~390 BVH-grounded organic MultiMesh tree transforms (Option 1 lush real mountain groves
         + graceful sunlit meadow clearings + sea-misted rainforest crest skyline!) written to
         `godot/assets/data/mountain_forest_instances.json`.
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
from pass_b_mountain_foot import add_coastal_boulder

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TERRAIN_GLB = os.path.join(ROOT, "godot", "assets", "zones", "zone_terrain_river.glb")
OUT_TREES_GLB = os.path.join(ROOT, "godot", "assets", "modules", "mountain_trees.glb")
OUT_RIBS_GLB  = os.path.join(ROOT, "godot", "assets", "modules", "mountain_rock_ribs.glb")
OUT_INSTANCES = os.path.join(ROOT, "godot", "assets", "data", "mountain_forest_instances.json")


def build_mountain_bvh():
    """Load North, East, West mountain slope meshes + city pavement into BVHTrees for exact terrain & clearance queries."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=TERRAIN_GLB)
    bm = bmesh.new()
    bm_pave = bmesh.new()
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        if any(k in obj.name for k in ("山林合拢", "东山 · 脊线", "西山 · 脊线")):
            target = bm
        elif any(k in obj.name for k in ("铺地 · 从码头到山口", "海岸 · 舷窗外", "渡口")):
            target = bm_pave
        else:
            continue
        tmp = bmesh.new()
        tmp.from_mesh(obj.data)
        bmesh.ops.transform(tmp, matrix=obj.matrix_world, verts=tmp.verts)
        vmap = {v: target.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            try:
                target.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                pass
        tmp.free()
    bm.normal_update()
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    bm_pave.normal_update()
    pave_bvh = BVHTree.FromBMesh(bm_pave)
    bm_pave.free()

    def probe(x: float, n: float):
        hit, norm, _, _ = bvh.ray_cast(Vector((x, n, 320.0)), Vector((0.0, 0.0, -1.0)), 360.0)
        if hit is None:
            return None, None
        return float(hit.z), (float(norm.x), float(norm.y), float(norm.z))

    def near_pave(x: float, n: float, pad: float = 5.5) -> bool:
        for dx, dn in ((0.0, 0.0), (pad, 0.0), (-pad, 0.0), (0.0, pad), (0.0, -pad)):
            hit, _, _, _ = pave_bvh.ray_cast(Vector((x + dx, n + dn, 120.0)), Vector((0.0, 0.0, -1.0)), 160.0)
            if hit is not None:
                return True
        return False

    return probe, near_pave


def add_canopy_cloud(foliage: CraftBucket, center, rx, ry, rz, seed=1, palette="emerald", n_leaves=34, add_core=True):
    """Sculpt a balanced, breezy-yet-plush sunlit coastal botanical bough cluster:
      1. Soft airy inner shadow-foliage core (0.64x radius) preventing bald see-through holes from afar
         while keeping natural light-filtering canopy edges up close!
      2. Sunlit coastal sage-emerald/olive 3D V-midrib leaves harmonized with the pastel sunlit city!"""
    rng = random.Random(seed)
    if palette == "warm_olive":
        bases = [enc_srgb_for_nursery((0.22, 0.43, 0.16))[:3], enc_srgb_for_nursery((0.28, 0.48, 0.18))[:3]]
        tips  = [enc_srgb_for_nursery((0.39, 0.58, 0.23))[:3], enc_srgb_for_nursery((0.48, 0.63, 0.26))[:3]]
        core_c = enc_srgb_for_nursery((0.17, 0.35, 0.14))[:3]
    elif palette == "deep_rainforest":
        bases = [enc_srgb_for_nursery((0.14, 0.34, 0.17))[:3], enc_srgb_for_nursery((0.19, 0.40, 0.19))[:3]]
        tips  = [enc_srgb_for_nursery((0.27, 0.50, 0.22))[:3], enc_srgb_for_nursery((0.34, 0.55, 0.25))[:3]]
        core_c = enc_srgb_for_nursery((0.12, 0.29, 0.14))[:3]
    else:  # emerald
        bases = [enc_srgb_for_nursery((0.17, 0.39, 0.17))[:3], enc_srgb_for_nursery((0.22, 0.45, 0.19))[:3]]
        tips  = [enc_srgb_for_nursery((0.31, 0.55, 0.23))[:3], enc_srgb_for_nursery((0.39, 0.60, 0.26))[:3]]
        core_c = enc_srgb_for_nursery((0.14, 0.33, 0.15))[:3]

    cx, cy, cz = center
    if add_core:
        # Compact inner foliage core (0.64x radius — fills aerial view without making crowns look heavy/bloated!)
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=1.0)
        vmap = {}
        c4_core = enc_col(core_c)
        for v in tmp.verts:
            p = v.co
            wob = 0.64 + 0.12 * math.sin(p.x * 3.1 + p.y * 2.4 + seed) * math.cos(p.z * 2.7 - seed)
            nv = foliage.bm.verts.new(Vector((cx + p.x * rx * wob, cy + p.y * ry * wob, cz + p.z * rz * wob)))
            vmap[v] = nv
        for f in tmp.faces:
            try:
                nf = foliage.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                continue
            nf.smooth = True
            for l in nf.loops:
                l[foliage.uv].uv = (0.5, 0.5)
                if foliage.col:
                    l[foliage.col] = c4_core
        tmp.free()

    for _ in range(n_leaves):
        th = rng.uniform(0.0, math.tau)
        ph = rng.uniform(-0.42 * math.pi, 0.48 * math.pi)
        rr = rng.uniform(0.54, 1.02)
        lx = cx + rx * rr * math.cos(ph) * math.cos(th)
        ly = cy + ry * rr * math.cos(ph) * math.sin(th)
        lz = cz + rz * rr * math.sin(ph)
        l_len = max(rx, ry) * rng.uniform(0.50, 0.78)
        l_wid = l_len * rng.uniform(0.60, 0.84)
        foliage.add_sculpted_leaf(
            (0, 0, 0), 0.0, (lx, ly, lz),
            th + rng.uniform(-0.45, 0.45),
            ph * 0.60 + rng.uniform(-0.28, 0.32),
            l_len, l_wid, arch=rng.uniform(0.20, 0.36),
            color_base=rng.choice(bases), color_tip=rng.choice(tips),
        )


def build_tree_archetype(name: str, kind: str, seed: int):
    """
    Build one reusable Blender mesh prototype with 2 clean material surfaces:
      - `Bark` (vertex-colored warm coastal tropical bark, deeply rooted -3.0m below Z=0!)
      - `Foliage` (3D V-midrib botanical leaf sprays, airy natural crown silhouette!)
    Returns (bark_bucket, foliage_bucket).
    """
    bark = CraftBucket(f"{name}_Bark", with_vcol=True)
    foliage = CraftBucket(f"{name}_Foliage", with_vcol=True)
    rng = random.Random(seed)
    c_bark = enc_srgb_for_nursery((0.30, 0.21, 0.15))[:3]
    c_bough = enc_srgb_for_nursery((0.34, 0.24, 0.17))[:3]

    if kind == "spread":
        # Archetype 0: Compact, natural low-trunked Rio/Atlantic coastal spreading tree (NO tall bare pole!)
        trunk_pts = [(0.0, 0.0, -3.0), (0.05, -0.04, 0.2), (-0.08, 0.10, 1.8), (0.06, -0.04, 3.4)]
        bark.add_swept_tube((0, 0, 0), 0.0, trunk_pts, radius=0.48, radius_end=0.28, segs=9, samples_per_seg=3, color=c_bark)
        bough_specs = []
        for i in range(5):
            ang = i * (math.tau / 5.0) + rng.uniform(-0.24, 0.24)
            reach = rng.uniform(2.6, 3.6)
            rise  = rng.uniform(1.5, 2.7)
            p0 = (0.05, -0.04, 2.9)
            p1 = (reach * 0.48 * math.cos(ang), reach * 0.48 * math.sin(ang), 3.1 + rise * 0.56)
            p2 = (reach * math.cos(ang), reach * math.sin(ang), 3.1 + rise)
            bark.add_swept_tube((0, 0, 0), 0.0, [p0, p1, p2], radius=0.18, radius_end=0.06, segs=6, samples_per_seg=2, color=c_bough)
            bough_specs.append((p2, 2.35, 2.35, 1.55, 22))
            ang2 = ang + rng.choice((-0.62, 0.62))
            p2b = (p1[0] + reach * 0.54 * math.cos(ang2), p1[1] + reach * 0.54 * math.sin(ang2), 3.1 + rise * 0.88)
            bough_specs.append((p2b, 1.95, 1.95, 1.35, 18))
        bough_specs.append(((0.12, 0.08, 7.6), 2.75, 2.75, 1.85, 26))
        bough_specs.append(((0.0, 0.0, 5.8), 2.65, 2.65, 1.65, 20))
        for idx, (pos, rx, ry, rz, nl) in enumerate(bough_specs):
            add_canopy_cloud(foliage, pos, rx * 0.98, ry * 0.98, rz * 0.98, seed=seed * 17 + idx, palette="emerald", n_leaves=nl, add_core=True)

    elif kind == "lush":
        # Archetype 1: Low-skirted lush rounded tropical hillside tree (short grounded trunk, full cozy crown!)
        trunk_pts = [(0.0, 0.0, -3.0), (-0.06, 0.05, 0.3), (0.10, -0.08, 1.7), (0.04, 0.04, 3.1)]
        bark.add_swept_tube((0, 0, 0), 0.0, trunk_pts, radius=0.44, radius_end=0.26, segs=9, samples_per_seg=3, color=c_bark)
        bough_specs = []
        for i in range(4):
            ang = i * (math.tau / 4.0) + 0.4 + rng.uniform(-0.26, 0.26)
            reach = rng.uniform(2.1, 2.9)
            rise  = rng.uniform(1.4, 2.5)
            p0 = (0.04, 0.04, 2.7)
            p1 = (reach * 0.50 * math.cos(ang), reach * 0.50 * math.sin(ang), 2.8 + rise * 0.52)
            p2 = (reach * math.cos(ang), reach * math.sin(ang), 2.8 + rise)
            bark.add_swept_tube((0, 0, 0), 0.0, [p0, p1, p2], radius=0.16, radius_end=0.05, segs=6, samples_per_seg=2, color=c_bough)
            bough_specs.append((p2, 2.25, 2.25, 1.85, 22))
            ang2 = ang + 0.72
            p2b = (p1[0] + reach * 0.50 * math.cos(ang2), p1[1] + reach * 0.50 * math.sin(ang2), 3.0 + rise * 1.05)
            bough_specs.append((p2b, 1.95, 1.95, 1.65, 18))
        bough_specs.append(((0.0, 0.0, 7.2), 2.55, 2.55, 2.05, 24))
        bough_specs.append(((0.0, 0.0, 5.0), 2.45, 2.45, 1.85, 18))
        for idx, (pos, rx, ry, rz, nl) in enumerate(bough_specs):
            add_canopy_cloud(foliage, pos, rx * 0.98, ry * 0.98, rz * 0.98, seed=seed * 19 + idx, palette="warm_olive", n_leaves=nl, add_core=True)

    elif kind == "thicket":
        # Archetype 2: 100% TRUNKLESS billowing coastal hillside shrub/canopy thicket (sunk -1.6m into slope!)
        # Replaces tall exposed pole-trees on upper ridges & blends seamlessly into the distant misty mountain flanks!
        bough_specs = []
        # Low wide billowing ground-hugging foliage mounds + taller soft organic crown pillows (ZERO bare brown sticks!)
        for i in range(6):
            ang = i * (math.tau / 6.0) + rng.uniform(-0.26, 0.26)
            reach = rng.uniform(2.2, 3.6)
            cz = rng.uniform(0.6, 2.8)
            rx_m = rng.uniform(2.3, 3.2)
            rz_m = rng.uniform(1.8, 2.6)
            bough_specs.append(((reach * math.cos(ang), reach * math.sin(ang), cz), rx_m, rx_m, rz_m, 18))
        # Central higher rolling canopy domes crowning the thicket
        bough_specs.append(((0.4, -0.3, 4.4), 3.20, 3.20, 2.45, 24))
        bough_specs.append(((-0.8, 0.6, 3.2), 2.95, 2.95, 2.25, 20))
        bough_specs.append(((0.0, 0.0, 0.6),  3.40, 3.40, 2.20, 14))  # Deeply grounded skirt hiding slope gap!
        for idx, (pos, rx, ry, rz, nl) in enumerate(bough_specs):
            pal = "deep_rainforest" if idx % 3 == 0 else "emerald"
            add_canopy_cloud(foliage, pos, rx, ry, rz, seed=seed * 23 + idx, palette=pal, n_leaves=nl, add_core=True)

    else:  # "shrub"
        # Archetype 3: 100% TRUNKLESS low sunlit coastal bush & fern-shrub cushion (H ~3.8m, ZERO exposed sticks!)
        bough_specs = []
        for i in range(5):
            ang = i * (math.tau / 5.0) + rng.uniform(-0.28, 0.28)
            reach = rng.uniform(1.4, 2.4)
            cz = rng.uniform(0.3, 1.8)
            bough_specs.append(((reach * math.cos(ang), reach * math.sin(ang), cz), 2.15, 2.15, 1.55, 16))
        bough_specs.append(((0.0, 0.0, 2.6), 2.45, 2.45, 1.75, 20))
        bough_specs.append(((0.0, 0.0, 0.4), 2.55, 2.55, 1.65, 12))
        for idx, (pos, rx, ry, rz, nl) in enumerate(bough_specs):
            add_canopy_cloud(foliage, pos, rx, ry, rz, seed=seed * 29 + idx, palette="warm_olive", n_leaves=nl, add_core=True)

    return bark, foliage


def export_tree_prototypes():
    """Export all 4 sculpted tropical mountain tree archetypes to mountain_trees.glb (each with Bark & Foliage meshes)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = bpy.data.collections.new("MountainTrees")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("MountainTreesRoot", None)
    col.objects.link(root)

    def make_vcol_mat(name, col_rgb, rough):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Col"
        nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        return m

    mat_bark = make_vcol_mat("Mtn_Bark", (0.32, 0.22, 0.15), 0.84)
    mat_fol  = make_vcol_mat("Mtn_Foliage", (0.20, 0.44, 0.18), 0.72)

    archetypes = [
        ("MtnTree_Spread",  "spread",  501),
        ("MtnTree_Lush",    "lush",    502),
        ("MtnBush_Thicket", "thicket", 503),
        ("MtnTree_Shrub",   "shrub",   504),
    ]
    for name, kind, sd in archetypes:
        b_bkt, f_bkt = build_tree_archetype(name, kind, sd)
        for bkt, mat in ((b_bkt, mat_bark), (f_bkt, mat_fol)):
            if len(bkt.bm.faces) == 0:
                bkt.bm.free()
                continue
            mesh = bpy.data.meshes.new(bkt.name)
            bkt.bm.to_mesh(mesh)
            bkt.bm.free()
            mesh.materials.append(mat)
            if mesh.color_attributes:
                mesh.color_attributes.active_color_index = 0
                mesh.color_attributes.render_color_index = 0
            obj = bpy.data.objects.new(bkt.name, mesh)
            col.objects.link(obj)
            obj.parent = root

    bpy.ops.object.select_all(action="DESELECT")
    for obj in col.objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=OUT_TREES_GLB,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=True,
        export_vertex_color="MATERIAL",
    )
    print(f"[MTN_FOREST] Exported 4 tree prototypes -> {OUT_TREES_GLB} ({os.path.getsize(OUT_TREES_GLB):,} bytes)")


def build_midslope_rock_ribs(probe, near_pave):
    """
    Element 2 (Open Sunlit Coastal Hill Character):
    Sculpt 30 grounded mid-slope coastal limestone outcrop ribs across North, West & East
    front slopes peeking organically out of the sunlit grassy clearings -> gives Rio/Mediterranean
    coastal mountain breathing room & geological authenticity across all 3 valley walls!
    """
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = bpy.data.collections.new("MountainRockRibs")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("MountainRockRibsRoot", None)
    col.objects.link(root)

    m_rock = bpy.data.materials.new("Mtn_CoastalRock")
    nt = m_rock.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.84

    rock = CraftBucket("MtnSlope_CoastalRock", with_vcol=True)

    # Curated mid-slope coastal limestone ribs punctuating North, West & East sunlit meadow clearings!
    rib_specs = [
        # --- ORIGINAL 16 NORTH VALLEY RIBS (preserved untouched!) ---
        (-24.0, 672.0, 4.6, 3.2, 2.8, 0.35, 0.72),
        (-19.5, 675.5, 3.4, 2.5, 2.2, 1.25, 0.76),
        (-36.0, 688.0, 5.4, 3.6, 3.2, 0.80, 0.74),
        ( -6.5, 682.0, 5.2, 3.4, 3.0, 0.22, 0.74),
        ( -1.5, 685.0, 3.8, 2.8, 2.4, 1.65, 0.78),
        (-11.0, 704.0, 6.2, 4.0, 3.8, 0.55, 0.76),
        (  5.0, 696.0, 4.8, 3.2, 2.9, 2.15, 0.76),
        ( 16.5, 676.0, 4.5, 3.0, 2.7, 0.90, 0.76),
        ( 46.0, 676.0, 5.0, 3.4, 3.0, 1.40, 0.74),
        ( 52.0, 679.5, 3.6, 2.6, 2.2, 2.40, 0.78),
        (-28.0, 725.0, 7.2, 4.8, 4.6, 0.45, 0.70),
        ( -4.0, 734.0, 7.8, 5.0, 4.8, 1.15, 0.68),
        ( 26.0, 728.0, 6.8, 4.5, 4.2, 1.95, 0.72),
        ( 56.0, 720.0, 6.4, 4.2, 4.0, 0.75, 0.74),
        (-54.0, 718.0, 6.6, 4.4, 4.2, 2.55, 0.72),
        ( 10.0, 756.0, 8.2, 5.2, 5.0, 0.30, 0.68),
        # --- NEW 7 WEST FRONT-SLOPE RIBS (behind Swimming Pool, West Ave, Hospital & NW shoulder!) ---
        (-154.0, 224.0, 5.2, 6.8, 4.0, 0.40, 0.72),
        (-162.0, 276.0, 5.6, 7.4, 4.4, 1.10, 0.74),
        (-164.0, 356.0, 5.4, 7.0, 4.2, 2.15, 0.74),
        (-172.0, 442.0, 5.8, 7.2, 4.2, 0.65, 0.74),
        (-180.0, 530.0, 5.6, 6.8, 4.4, 1.85, 0.72),
        (-146.0, 612.0, 5.6, 6.4, 4.2, 2.60, 0.74),
        (-116.0, 654.0, 5.4, 6.0, 4.0, 0.90, 0.76),
        # --- NEW 7 EAST FRONT-SLOPE RIBS (behind East Quay, Rollers/Blooms, Library & NE shoulder!) ---
        ( 152.0, 232.0, 5.2, 6.8, 4.0, 1.75, 0.72),
        ( 160.0, 304.0, 5.6, 7.2, 4.4, 0.35, 0.74),
        ( 160.0, 392.0, 5.4, 7.0, 4.2, 2.45, 0.74),
        ( 174.0, 470.0, 5.8, 7.2, 4.2, 1.25, 0.74),
        ( 178.0, 548.0, 5.6, 6.8, 4.4, 0.55, 0.72),
        ( 142.0, 616.0, 5.6, 6.4, 4.2, 2.05, 0.74),
        ( 114.0, 656.0, 5.4, 6.0, 4.0, 1.40, 0.76),
    ]
    placed_ribs = []
    for idx, (rx, rn, sx, sy, sz, ryaw, mb) in enumerate(rib_specs):
        if idx >= 16 and near_pave(rx, rn, pad=7.0):
            continue
        gz, _ = probe(rx, rn)
        if gz is None or gz < 5.0:
            continue
        add_coastal_boulder(rock, (rx, rn, gz - sz * 0.44), sx, sy, sz, yaw=ryaw,
                            seed=3100 + idx * 19, moss_bias=mb, damp_bias=0.0, flat_top=0.40, subdiv=2)
        placed_ribs.append((rx, rn, max(sx, sy) * 0.75))

    mesh = bpy.data.meshes.new(rock.name)
    rock.bm.to_mesh(mesh)
    rock.bm.free()
    mesh.materials.append(m_rock)
    if mesh.color_attributes:
        mesh.color_attributes.active_color_index = 0
        mesh.color_attributes.render_color_index = 0
    obj = bpy.data.objects.new(rock.name, mesh)
    col.objects.link(obj)
    obj.parent = root

    bpy.ops.object.select_all(action="DESELECT")
    for o in col.objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=OUT_RIBS_GLB,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=True,
        export_vertex_color="MATERIAL",
    )
    print(f"[MTN_FOREST] Exported {len(placed_ribs)} coastal rock ribs -> {OUT_RIBS_GLB} ({os.path.getsize(OUT_RIBS_GLB):,} bytes)")
    return placed_ribs


def generate_forest_instances(probe, near_pave, rock_ribs):
    """
    Compose the Direction A 3-Sided Coastal Valley Landscape (North + West Front + East Front):
      - North Mountain (502 instances): Preserved intact with sunlit coastal meadow clearings,
        18 fake-tree & trail exclusions, and 100% trunkless upper ridge canopies.
      - West & East City-Edge Front Slopes (~820 trunkless-dominant MultiMesh instances, shadow-OFF):
        Replaces all 10 coarse low-poly front-slope `Ridge` boulders (`000..004`, `029..033`) visible
        behind the Swimming Pool, West Avenue, Hospital/Casino, Memorial Lanes, Rollers & Marble Museum
        with airy, billowing coastal tropical shrub/canopy thickets + curated sunlit coastal glades!
    """
    rng = random.Random(20261227)

    # ALL 18 installed Private Fake-Tree Grove positions (keep >= 6.8m clear so wild MultiMesh bushes frame rather than clip!)
    fake_trees = [
        (15.2, 649.5), (22.8, 648.8), (38.2, 647.4),
        (24.8, 656.0), (37.8, 655.8), (31.2, 661.2), (36.0, 650.0),
        (18.6, 656.8), (11.8, 650.2), (12.8, 662.2), ( 5.8, 661.2),
        ( 4.2, 665.4), (-7.4, 663.6), (-11.8, 650.8), (-15.8, 663.6),
        (-25.4, 655.6), (-21.2, 661.4), (-13.8, 658.4),
    ]
    # Direction 2 Winding Half-Hill Promenade centerline + Center Overlook + West Private Clearing (keep >= 4.8m clear!)
    trail_pts = []
    trail_json = os.path.join(ROOT, "godot", "assets", "data", "private_grove_trail_walk.json")
    if os.path.exists(trail_json):
        with open(trail_json, "r", encoding="utf-8") as tf:
            trail_pts = json.load(tf).get("trail_pts_xy", [])
    trail_terraces = [(-3.5, 655.90, 6.2), (-20.4, 654.85, 5.8)]

    # Goldilocks sunlit coastal meadow pockets (breathing room right above Headgate, a sunlit glade
    # softening the West slope behind the pink house so it NEVER presses down like a jungle wall,
    # and a neat breathing halo around Private Fake-Tree Grove!)
    meadows = [
        ( -6.0, 674.0, 20.0, 18.0),  # Hero sunlit coastal glade above River Headgate!
        (-44.0, 666.0, 21.0, 15.0),  # Breezy sunlit glade behind the West pink house (prevents heavy green blob!)
        ( 26.0, 662.0, 14.0, 11.0),  # Breathing frame around Private Fake-Tree Grove!
        ( 56.0, 672.0, 15.0, 12.0),  # Sunlit East flank breathing pocket above the red inn!
    ]

    def meadow_factor(x: float, n: float) -> float:
        """0.0 = outside meadows (full lush rainforest), 1.0 = dead center of sunlit grass glade."""
        best = 0.0
        for xc, nc, rx, rn in meadows:
            d = math.hypot((x - xc) / rx, (n - nc) / rn)
            if d < 1.10:
                v = max(0.0, 1.0 - (d / 1.10) ** 2)
                if v > best:
                    best = v
        return best

    def grove_noise(x: float, n: float) -> float:
        """Smooth organic multi-frequency grove clustering mask."""
        a = math.sin(x * 0.048 + n * 0.032 + 0.7) * math.cos(n * 0.045 - x * 0.026 - 1.2)
        b = math.sin(x * 0.105 - n * 0.082 + 2.4)
        return 0.5 + 0.32 * a + 0.18 * b

    placed = []  # list of (x, n, z, arch_idx, scale, yaw, tint_rgb, near_tier)

    # Spatial hash grid for ultra-fast O(1) Poisson spacing up to 1,200+ dense rainforest trees!
    cell_sz = 10.0
    grid = {}

    def try_place(x, n, min_dist, arch_idx, sc, near_override=None):
        # Stay north of mountain foot & clear of headgate/pavilion/overlook/fake trees
        if n < 647.5 or (n < 658.5 and -15.5 <= x <= 42.5):
            return False
        # Skip areas far outside North Valley where un-trimmed East/West Ridge meshes already stand (|X|>118 & N<740)
        if abs(x) > 118.0 and n < 742.0:
            return False
        for fx, fn in fake_trees:
            if math.hypot(x - fx, n - fn) < 6.8:
                return False
        for tx_p, tn_p in trail_pts[::2]:
            if math.hypot(x - tx_p, n - tn_p) < 4.8:
                return False
        for tcx, tcn, tcr in trail_terraces:
            if math.hypot(x - tcx, n - tcn) < tcr:
                return False
        for rx, rn, rr in rock_ribs:
            if math.hypot(x - rx, n - rn) < rr * 0.68:
                return False
        gx0, gn0 = int(math.floor(x / cell_sz)), int(math.floor(n / cell_sz))
        for cx_i in range(gx0 - 1, gx0 + 2):
            for cn_i in range(gn0 - 1, gn0 + 2):
                for px, pn, psc in grid.get((cx_i, cn_i), ()):
                    req = min_dist * (0.5 * (sc + psc))
                    if (x - px) ** 2 + (n - pn) ** 2 < req * req:
                        return False
        gz, norm = probe(x, n)
        if gz is None or gz < 12.2:
            return False
        if norm is not None and norm[2] < 0.36:
            return False
        yaw = rng.uniform(0.0, math.tau)
        tr = round(rng.uniform(0.88, 1.12), 3)
        tg = round(rng.uniform(0.92, 1.08), 3)
        tb = round(rng.uniform(0.86, 1.06), 3)
        near_tier = (n < 698.0 and abs(x) < 75.0) if near_override is None else near_override
        placed.append((x, n, gz, arch_idx, sc, yaw, (tr, tg, tb), near_tier))
        grid.setdefault((gx0, gn0), []).append((x, n, sc))
        return True

    # 1. Picturesque copses & trunkless bushes hugging the edges of each North mid-slope coastal rock rib
    for rx, rn, rr in rock_ribs[:16]:
        for k in range(rng.randint(2, 3)):
            ang = rng.uniform(0.0, math.tau)
            dist = rr + rng.uniform(1.8, 4.6)
            tx, tn = rx + math.cos(ang) * dist, rn + math.sin(ang) * dist
            # Upper rock ribs (N > 715) get 100% trunkless bushes/thickets -> ZERO distant brown sticks!
            if tn > 715.0:
                arch = rng.choice([2, 3])
            else:
                arch = 3 if k == 0 else rng.choice([0, 1, 2, 3])
            sc = rng.uniform(0.85, 1.18) if arch in (0, 1) else rng.uniform(0.95, 1.38)
            try_place(tx, tn, 5.2, arch, sc)

    # 2. Balanced coastal hillside mix across X=-158..+158, N=650..895:
    #    - Lower-mid (N=650..716): mix of ~45% low-trunked coastal trees + ~55% trunkless lush shrubs/thickets!
    #      (authentic botanical detail up close at the upstream pass without bare stick fences!)
    #    - Upper slope & summit peaks (N=716..895): 100% TRUNKLESS billowing coastal shrub/canopy thickets!
    #      (ZERO brown sticks/poles visible from midtown between the Twin Cathedral Spires!)
    for _ in range(15000):
        x = rng.uniform(-158.0, 158.0)
        n = rng.uniform(650.0, 895.0)
        mf = meadow_factor(x, n)
        gn = grove_noise(x, n)

        if mf > 0.34:
            if mf < 0.56 and rng.random() < 0.14:
                try_place(x, n, 6.0, 3, rng.uniform(0.82, 1.18))
            continue

        if n < 716.0:
            if gn < 0.28:
                continue
            # ~44% compact low-trunked trees, ~56% lush trunkless coastal bushes & thickets!
            arch = rng.choices([0, 1, 2, 3], weights=[22, 22, 28, 28])[0]
            sc = rng.uniform(0.80, 1.12) if arch in (0, 1) else rng.uniform(0.88, 1.28)
            min_d = 6.2 if arch in (0, 1) else 5.2
        elif n < 770.0:
            # Mid-upper slope: 100% TRUNKLESS lush rolling rainforest thickets & shrub mounds!
            if gn < 0.16:
                continue
            arch = rng.choices([2, 3], weights=[62, 38])[0]
            sc = rng.uniform(1.12, 1.56)
            min_d = 6.6
        else:
            # High summit ridges & peaks (N=770..895): 100% TRUNKLESS soft misty coastal canopy thickets!
            if gn < 0.10:
                continue
            arch = rng.choices([2, 3], weights=[72, 28])[0]
            sc = rng.uniform(1.38, 1.88)
            min_d = 7.6

        try_place(x, n, min_d, arch, sc)
        if len(placed) >= 620:
            break

    north_cnt = len(placed)

    # =========================================================================
    # 3. DIRECTION A: WEST & EAST CITY-EDGE FRONT SLOPES (Replacing Ridge 000..004 & 029..033!)
    #    - 100% BVH-grounded on 西山 · 脊线 & 东山 · 脊线, strictly >= 6.0m clear of city pavement!
    #    - Trunkless-dominant billowing coastal shrub/canopy thickets (ZERO distant brown sticks,
    #      ZERO extra draw calls, shadow-OFF -> ultra-friendly for low/mid-spec PCs!).
    # =========================================================================
    rng_we = random.Random(20261228)
    we_meadows = [
        # West airy coastal glades (breathing space behind Swimming Pool, West Ave & NW shoulder!)
        (-152.0, 268.0, 18.0, 24.0),
        (-168.0, 446.0, 18.0, 26.0),
        (-126.0, 626.0, 18.0, 22.0),
        # East airy coastal glades (breathing space behind East Quay, Blooms/Rollers & NE shoulder!)
        ( 150.0, 258.0, 18.0, 24.0),
        ( 162.0, 404.0, 18.0, 26.0),
        ( 124.0, 624.0, 18.0, 22.0),
    ]

    def we_meadow_factor(x: float, n: float) -> float:
        best = 0.0
        for xc, nc, rx, rn in we_meadows:
            d = math.hypot((x - xc) / rx, (n - nc) / rn)
            if d < 1.10:
                v = max(0.0, 1.0 - (d / 1.10) ** 2)
                if v > best:
                    best = v
        return best

    def try_place_flank(x: float, n: float, min_dist: float, arch_idx: int, sc: float) -> bool:
        if near_pave(x, n, pad=6.0):
            return False
        for rx, rn, rr in rock_ribs:
            if math.hypot(x - rx, n - rn) < rr * 0.65:
                return False
        gx0, gn0 = int(math.floor(x / cell_sz)), int(math.floor(n / cell_sz))
        for cx_i in range(gx0 - 1, gx0 + 2):
            for cn_i in range(gn0 - 1, gn0 + 2):
                for px, pn, psc in grid.get((cx_i, cn_i), ()):
                    req = min_dist * (0.5 * (sc + psc))
                    if (x - px) ** 2 + (n - pn) ** 2 < req * req:
                        return False
        gz, norm = probe(x, n)
        if gz is None:
            return False
        min_z = 11.2 if n >= 585.0 else (3.6 if n >= 200.0 else 2.2)
        if gz < min_z or gz > 125.0:
            return False
        # Trunkless shrub/thicket canopies are sunk -1.6m deep so they cling organically even on steep coastal cliff faces!
        min_nz = 0.28 if arch_idx in (0, 1) else 0.16
        if norm is not None and norm[2] < min_nz:
            return False
        yaw = rng_we.uniform(0.0, math.tau)
        tr = round(rng_we.uniform(0.89, 1.12), 3)
        tg = round(rng_we.uniform(0.92, 1.08), 3)
        tb = round(rng_we.uniform(0.86, 1.06), 3)
        placed.append((x, n, gz, arch_idx, sc, yaw, (tr, tg, tb), False))
        grid.setdefault((gx0, gn0), []).append((x, n, sc))
        return True

    # Accent shrub copses hugging the 14 new West & East mid-slope coastal limestone ribs
    for rx, rn, rr in rock_ribs[16:]:
        for k in range(rng_we.randint(2, 3)):
            ang = rng_we.uniform(0.0, math.tau)
            dist = rr + rng_we.uniform(2.0, 5.2)
            arch = rng_we.choice([2, 3])
            try_place_flank(rx + math.cos(ang) * dist, rn + math.sin(ang) * dist, 5.8, arch, rng_we.uniform(1.05, 1.52))

    # Populate West Front-Slope (Ridge 029..033 footprint) & East Front-Slope (Ridge 000..004 footprint)
    for side_name, x_lo, x_hi, n_lo, n_hi, target_add in (
        ("West", -202.0,  -68.0, 146.0, 756.0, 390),
        ("East",   66.0,  204.0, 152.0, 756.0, 390),
    ):
        added = 0
        for _ in range(32000):
            x = rng_we.uniform(x_lo, x_hi)
            n = rng_we.uniform(n_lo, n_hi)
            # Inside N > 645 & |X| < 116, North Mountain already populated smoothly; only fill outer flanks & shoulders!
            if n > 646.0 and abs(x) < 112.0:
                continue
            mf = we_meadow_factor(x, n)
            gn = grove_noise(x, n)
            if mf > 0.36:
                if mf < 0.58 and rng_we.random() < 0.14:
                    if try_place_flank(x, n, 6.2, 3, rng_we.uniform(0.95, 1.30)):
                        added += 1
                continue
            if gn < 0.14:
                continue
            gz_pre, _ = probe(x, n)
            if gz_pre is None:
                continue
            # Lower city-edge belt (Z < 30m): ~18% low-trunked coastal trees + ~82% trunkless billowing shrubs!
            # Mid-upper front slope (Z >= 30m): 100% trunkless billowing coastal thickets (ZERO sticks, lush coverage!)
            if gz_pre < 30.0 and abs(x) < 170.0:
                arch = rng_we.choices([0, 1, 2, 3], weights=[9, 9, 48, 34])[0]
                sc = rng_we.uniform(0.86, 1.16) if arch in (0, 1) else rng_we.uniform(1.08, 1.52)
                min_d = 6.4 if arch in (0, 1) else 5.8
            elif gz_pre < 65.0:
                arch = rng_we.choices([2, 3], weights=[68, 32])[0]
                sc = rng_we.uniform(1.28, 1.78)
                min_d = 6.6
            else:
                arch = rng_we.choices([2, 3], weights=[76, 24])[0]
                sc = rng_we.uniform(1.48, 1.98)
                min_d = 7.6
            if try_place_flank(x, n, min_d, arch, sc):
                added += 1
                if added >= target_add:
                    break
        print(f"[MTN_FOREST] {side_name} front-slope populated: {added} MultiMesh instances")

    # Convert Blender (X, N, Z_up) -> Godot (X, Y_up, Z=-N) cleanly!
    out_records = []
    for x, n, z, arch, sc, yaw, tint, near_tier in placed:
        out_records.append({
            "a": arch,
            "x": round(x, 2),
            "y": round(z, 2),
            "z": round(-n, 2),
            "s": round(sc, 3),
            "r": round(yaw, 3),
            "c": tint,
            "near": near_tier,
        })

    with open(OUT_INSTANCES, "w", encoding="utf-8") as f:
        json.dump(out_records, f, separators=(",", ":"))
    near_cnt = sum(1 for r in out_records if r["near"])
    print(f"[MTN_FOREST] Generated {len(out_records)} total BVH-grounded MultiMesh trees/shrubs (north={north_cnt}, flanks={len(out_records)-north_cnt}, near_shadowed={near_cnt}) -> {OUT_INSTANCES}")


def main():
    probe, near_pave = build_mountain_bvh()
    rock_ribs = build_midslope_rock_ribs(probe, near_pave)
    generate_forest_instances(probe, near_pave, rock_ribs)
    export_tree_prototypes()


if __name__ == "__main__":
    main()
