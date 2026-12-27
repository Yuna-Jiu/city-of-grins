"""Build true-3D beveled architectural signage GLBs in Blender 5.3 for City of Grins.

All meshes use material names recognized by godot/scripts/city_look.gd so Godot
automatically shades them with city_paint.gdshader (identical sunlight, sea haze,
grain, brass sheen, and real cast shadows — zero sticker look, zero .glb conflict
with main city blocks).

Coordinate convention in Blender -> glTF Y-up (Godot):
  Blender (X, Y, Z) -> Godot (X, Z, -Y)
  So +X is right, +Z is up, and -Y is outward (+Z in Godot Fascia local frame).
"""
import math, os, sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "godot" / "assets" / "signs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONTS = {
    "hyzh":    r"C:\Windows\Fonts\simhei.ttf",
    "simhei":  r"C:\Windows\Fonts\simhei.ttf",
    "liyu":    os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts\LiyuShoushu.ttf"),
    "yaheibd": r"C:\Windows\Fonts\msyhbd.ttc",
    "simsun":  r"C:\Windows\Fonts\simsun.ttc",
    "georgia": r"C:\Windows\Fonts\georgiab.ttf",
}

# Material palette using exact names from city_look.gd GROUPS so every surface gets
# the proper city_paint.gdshader kind (8=metal/brass, 14=glazed enamel, 7=opal glow, 0=satin).
MAT_PALETTE = {
    "Brass":   ("#c98b2e", 0.72, 0.30, 0.0),   # kind 8 metallic brass
    "PBrass":  ("#8f561a", 0.68, 0.36, 0.0),   # kind 8 dark antique brass
    "RGold":   ("#ffe070", 0.78, 0.22, 0.0),   # kind 8 bright brushed gold leaf
    "Chrome":  ("#e8eef2", 0.80, 0.20, 0.0),   # kind 8 bright chrome
    "PMilk":   ("#fff7e2", 0.02, 0.35, 0.0),   # kind 14 warm cream-white enamel
    "PEnamel": ("#fff1cc", 0.02, 0.36, 0.0),   # kind 14 warm ivory enamel
    "RPunch":  ("#b82c36", 0.04, 0.34, 0.0),   # kind 14 ruby candy enamel
    "Coral":   ("#eb5244", 0.04, 0.36, 0.0),   # kind 0/satin coral red
    "RSun":    ("#ffd64f", 0.06, 0.30, 0.0),   # kind 14 sunny promotional gold
    "RJade":   ("#3db3a7", 0.04, 0.34, 0.0),   # kind 14 mint-teal enamel
    "RBlue":   ("#145864", 0.05, 0.36, 0.0),   # kind 14 deep ocean teal casing
    "RPorc":   ("#124885", 0.05, 0.34, 0.0),   # kind 14 deep cobalt arcade blue
    "RCandy":  ("#ee756d", 0.04, 0.38, 0.0),   # kind 14 strawberry scoop pink
    "Glazed":  ("#2ccce6", 0.06, 0.28, 0.0),   # kind 14 electric cyan enamel
    "PReed":   ("#d9984a", 0.02, 0.48, 0.0),   # kind 14 waffle cone tan
    "Opal":    ("#fff4cc", 0.00, 0.18, 1.0),   # kind 7 warm glowing marquee bulb
    "PGlow":   ("#8ef4ff", 0.00, 0.18, 1.0),   # kind 7 glowing cyan neon tube
    "RGlow":   ("#e8fbff", 0.00, 0.20, 1.0),   # kind 7 bright ice-white arcade face
    "Ink":     ("#183040", 0.05, 0.45, 0.0),   # kind 0 dark steel/navy standoff
}


def hex_to_linear(h: str):
    h = h.lstrip("#")
    r, g, b = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    def s2l(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (s2l(r), s2l(g), s2l(b), 1.0)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Build material library cleanly per export
    mats = {}
    for name, (hx, met, rough, emi) in MAT_PALETTE.items():
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        col = hex_to_linear(hx)
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Metallic"].default_value = met
        bsdf.inputs["Roughness"].default_value = rough
        if emi > 0:
            bsdf.inputs["Emission Color"].default_value = col
            bsdf.inputs["Emission Strength"].default_value = emi
        mats[name] = m
    return mats


def link_obj(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def set_mat(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def make_box(name, cx, cy_out, cz_up, sx, sy_depth, sz_h, mat, bevel=0.0):
    """Create a box centered at Godot (cx, cz_up, cy_out) -> Blender (cx, -cy_out, cz_up)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy_depth, sz_h), verts=bm.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    obj = link_obj(bpy.data.objects.new(name, mesh))
    obj.location = (cx, -cy_out, cz_up)
    return set_mat(obj, mat)


def make_cyl(name, cx, cy_out, cz_up, radius, length, mat, axis='Z', segs=24):
    """Cylinder centered at Godot (cx, cz_up, cy_out); axis in Blender ('X','Y','Z')."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=radius, radius2=radius, depth=length)
    if axis == 'X':
        bmesh.ops.rotate(bm, cent=(0,0,0), matrix=Matrix.Rotation(math.pi/2, 3, 'Y'), verts=bm.verts)
    elif axis == 'Y':
        bmesh.ops.rotate(bm, cent=(0,0,0), matrix=Matrix.Rotation(math.pi/2, 3, 'X'), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = link_obj(bpy.data.objects.new(name, mesh))
    obj.location = (cx, -cy_out, cz_up)
    return set_mat(obj, mat)


def make_sphere(name, cx, cy_out, cz_up, r, mat, segs=14, rings=8):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    bm.to_mesh(mesh)
    bm.free()
    obj = link_obj(bpy.data.objects.new(name, mesh))
    obj.location = (cx, -cy_out, cz_up)
    return set_mat(obj, mat)


def make_pill_slab(name, cx, cy_out, cz_up, width, height, depth, radius, mat, segs=14, bevel=0.0):
    """Rounded rectangle plate in XZ plane, extruded along Y (depth), centered at Godot (cx, cz_up, cy_out)."""
    r = min(radius, width * 0.49, height * 0.49)
    hw, hh = width * 0.5 - r, height * 0.5 - r
    pts = []
    corners = [(hw, hh, 0), (-hw, hh, math.pi/2), (-hw, -hh, math.pi), (hw, -hh, 3*math.pi/2)]
    for ox, oz, a0 in corners:
        for i in range(segs + 1):
            a = a0 + (math.pi / 2) * (i / segs)
            pts.append((ox + math.cos(a) * r, oz + math.sin(a) * r))
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    front_v = [bm.verts.new((px, -depth * 0.5, pz)) for px, pz in pts]
    back_v  = [bm.verts.new((px,  depth * 0.5, pz)) for px, pz in pts]
    bm.faces.new(front_v)
    bm.faces.new(list(reversed(back_v)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([front_v[i], back_v[i], back_v[j], front_v[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    obj = link_obj(bpy.data.objects.new(name, mesh))
    obj.location = (cx, -cy_out, cz_up)
    return set_mat(obj, mat)


def make_pill_ring(name, cx, cy_out, cz_up, width, height, radius, tube_r, mat, segs=12):
    """3D rounded-rectangle tubular rim in XZ plane (for neon tubes / brass pill rims)."""
    r = min(radius, width * 0.49, height * 0.49)
    hw, hh = width * 0.5 - r, height * 0.5 - r
    pts = []
    corners = [(hw, hh, 0), (-hw, hh, math.pi/2), (-hw, -hh, math.pi), (hw, -hh, 3*math.pi/2)]
    for ox, oz, a0 in corners:
        for i in range(segs):
            a = a0 + (math.pi / 2) * (i / segs)
            pts.append((ox + math.cos(a) * r, 0.0, oz + math.sin(a) * r))
    curve = bpy.data.curves.new(name + "_crv", type='CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = tube_r
    curve.bevel_resolution = 3
    sp = curve.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, (px, py, pz) in enumerate(pts):
        sp.points[i].co = (px, py, pz, 1.0)
    sp.use_cyclic_u = True
    obj = link_obj(bpy.data.objects.new(name, curve))
    obj.location = (cx, -cy_out, cz_up)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    obj = bpy.context.view_layer.objects.active
    obj.select_set(False)
    return set_mat(obj, mat)


def make_text_3d(
    name, text, font_key, cx, cy_out, cz_up,
    target_w, target_h, extrude, bevel, mat,
    space_char=1.12, offset=0.0, resolution=4
):
    """Create crisp 3D beveled extruded text centered at Godot (cx, cz_up, cy_out).
    cy_out is the BACK-TO-FRONT midpoint in Godot +Z outward coordinates.
    """
    curve = bpy.data.curves.new(name=name + "_txt", type='FONT')
    curve.body = text
    curve.font = bpy.data.fonts.load(FONTS[font_key], check_existing=True)
    curve.align_x = 'CENTER'
    curve.align_y = 'CENTER'
    curve.space_character = space_char
    curve.size = 1.0
    curve.resolution_u = resolution
    curve.extrude = extrude
    curve.bevel_depth = bevel
    curve.bevel_resolution = 2
    if offset != 0.0:
        curve.offset = offset

    obj = link_obj(bpy.data.objects.new(name, curve))
    obj.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target='MESH')
    obj = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Measure true bounding box and scale uniformly in X/Z while preserving exact extrude thickness along Y
    verts = [v.co for v in obj.data.vertices]
    xs = [v.x for v in verts]
    ys = [v.y for v in verts]
    zs = [v.z for v in verts]
    cur_w = max(1e-4, max(xs) - min(xs))
    cur_h = max(1e-4, max(zs) - min(zs))
    s = min(target_w / cur_w, target_h / cur_h)

    mid_x = 0.5 * (max(xs) + min(xs))
    mid_y = 0.5 * (max(ys) + min(ys))
    mid_z = 0.5 * (max(zs) + min(zs))

    # Re-center geometry & scale X/Z cleanly without squashing Y extrusion!
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for v in bm.verts:
        v.co.x = (v.co.x - mid_x) * s
        v.co.y = (v.co.y - mid_y)
        v.co.z = (v.co.z - mid_z) * s
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()

    obj.location = (cx, -cy_out, cz_up)
    obj.select_set(False)
    return set_mat(obj, mat)


def make_channel_text(
    name, text, font_key, cx, cy_back, cz_up,
    target_w, target_h, face_mat, side_mat,
    depth=0.075, face_thick=0.018, bevel=0.008, space_char=1.12, offset=0.0
):
    """Real 1950s architectural 3D channel letters: deep metal return casing + proud beveled front face."""
    # Rear return casing sits from cy_back to cy_back + depth
    back_obj = make_text_3d(
        name + "_casing", text, font_key, cx, cy_back + depth * 0.5, cz_up,
        target_w, target_h, extrude=depth * 0.5, bevel=bevel * 0.65,
        mat=side_mat, space_char=space_char, offset=offset + 0.004
    )
    # Front luminous/enamel face sits proudly at cy_back + depth (overlapping casing by 8mm, zero Z-fight)
    front_obj = make_text_3d(
        name + "_face", text, font_key, cx, cy_back + depth + face_thick * 0.25, cz_up,
        target_w, target_h, extrude=face_thick * 0.5, bevel=bevel,
        mat=face_mat, space_char=space_char, offset=offset
    )
    return back_obj, front_obj


def make_starburst_3d(name, cx, cy_out, cz_up, r_out, r_in, depth, mat, points=4):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    pts = []
    for i in range(points * 2):
        a = i * math.pi / points
        r = r_out if i % 2 == 0 else r_in
        pts.append((math.cos(a) * r, math.sin(a) * r))
    fv = [bm.verts.new((px, -depth * 0.5, pz)) for px, pz in pts]
    bv = [bm.verts.new((px,  depth * 0.5, pz)) for px, pz in pts]
    bm.faces.new(fv)
    bm.faces.new(list(reversed(bv)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([fv[i], bv[i], bv[j], fv[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = link_obj(bpy.data.objects.new(name, mesh))
    obj.location = (cx, -cy_out, cz_up)
    return set_mat(obj, mat)


def make_candy_swirl_3d(prefix, cx, cy_back, cz_up, r, mats):
    """Real 3D sculpted peppermint candy with teal wrapper wings + raised 3D spiral."""
    # Cream base disc
    make_cyl(prefix + "_disc", cx, cy_back + 0.030, cz_up, r, 0.060, mats["PMilk"], axis='Y', segs=28)
    # Brass rim torus-like ring
    make_pill_ring(prefix + "_rim", cx, cy_back + 0.056, cz_up, r * 2.04, r * 2.04, r * 1.02, r * 0.085, mats["RGold"], segs=8)
    # 3D raised spiral curve on front
    curve = bpy.data.curves.new(prefix + "_sp_crv", type='CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = r * 0.11
    curve.bevel_resolution = 2
    sp = curve.splines.new('POLY')
    steps = 36
    sp.points.add(steps - 1)
    for i in range(steps):
        t = i / (steps - 1)
        ang = t * 2.75 * math.pi
        rr = r * 0.72 * t
        sp.points[i].co = (math.cos(ang) * rr, 0.0, math.sin(ang) * rr, 1.0)
    sp_obj = link_obj(bpy.data.objects.new(prefix + "_spiral", curve))
    sp_obj.location = (cx, -(cy_back + 0.064), cz_up)
    bpy.ops.object.select_all(action='DESELECT')
    sp_obj.select_set(True)
    bpy.context.view_layer.objects.active = sp_obj
    bpy.ops.object.convert(target='MESH')
    sp_obj = bpy.context.view_layer.objects.active
    sp_obj.select_set(False)
    set_mat(sp_obj, mats["RPunch"])
    # Left & Right 3D wrapper triangle wings
    for side in (-1, 1):
        mesh = bpy.data.meshes.new(f"{prefix}_wing_{side}")
        bm = bmesh.new()
        d = 0.044
        poly = [(side * (r * 0.78), 0.0), (side * (r * 1.48), r * 0.62), (side * (r * 1.48), -r * 0.62)]
        fv = [bm.verts.new((px, -d * 0.5, pz)) for px, pz in poly]
        bv = [bm.verts.new((px,  d * 0.5, pz)) for px, pz in poly]
        bm.faces.new(fv if side > 0 else list(reversed(fv)))
        bm.faces.new(list(reversed(bv)) if side > 0 else bv)
        for i in range(3):
            j = (i + 1) % 3
            bm.faces.new([fv[i], bv[i], bv[j], fv[j]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        wobj = link_obj(bpy.data.objects.new(f"{prefix}_wing_{side}", mesh))
        wobj.location = (cx, -(cy_back + 0.025), cz_up)
        set_mat(wobj, mats["RJade"])


def export_glb(filename: str):
    out_path = OUT_DIR / filename
    bpy.ops.object.select_all(action='SELECT')
    tris = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format='GLB',
        export_yup=True,
        export_apply=True,
        export_materials='EXPORT',
    )
    print(f"[3D-SIGN] {filename}: {out_path.stat().st_size // 1024} KiB ({tris} polys)")


# ==============================================================================
# 1. 州立第二医院 (Hospital) — Pure 3D bolted civic letters on existing jade board
# ==============================================================================
def build_hospital():
    mats = reset_scene()
    # Anchor sits +0.030m proud of JADE_DARK board -> board surface is at cy = -0.030!
    wall_z = -0.030
    # Main 3D civic cream-white letters matching the existing 3D white medical cross!
    make_channel_text(
        "Hosp_Title", "州立第二医院", "hyzh",
        cx=0.0, cy_back=wall_z, cz_up=0.20,
        target_w=5.35, target_h=0.66,
        face_mat=mats["PMilk"], side_mat=mats["PEnamel"],
        depth=0.088, face_thick=0.024, bevel=0.008, space_char=1.18, offset=0.004
    )
    # Solid 3D brushed-brass horizontal civic divider bar + end studs
    make_box("Hosp_Bar", 0.0, wall_z + 0.035, -0.22, 5.55, 0.070, 0.042, mats["Brass"], bevel=0.006)
    for sx in (-1, 1):
        make_box(f"Hosp_Stud_{sx}", sx * 2.84, wall_z + 0.042, -0.22, 0.09, 0.084, 0.09, mats["RGold"], bevel=0.008)
    # 3D extruded brass official English designation
    make_text_3d(
        "Hosp_Sub", "STATE HOSPITAL NO. 2", "georgia",
        cx=0.0, cy_out=wall_z + 0.032, cz_up=-0.42,
        target_w=4.35, target_h=0.16, extrude=0.032, bevel=0.004,
        mat=mats["RGold"], space_char=1.22
    )
    # Crisp architectural 3D corner brackets framing the existing jade board (zero sticker plate!)
    hw, hh = 2.98, 0.64
    for sx in (-1, 1):
        for sz in (-1, 1):
            make_box(f"Hosp_BrH_{sx}_{sz}", sx * (hw - 0.16), wall_z + 0.026, sz * hh, 0.36, 0.052, 0.040, mats["Brass"], bevel=0.005)
            make_box(f"Hosp_BrV_{sx}_{sz}", sx * hw, wall_z + 0.026, sz * (hh - 0.14), 0.040, 0.052, 0.32, mats["Brass"], bevel=0.005)
            make_box(f"Hosp_BrC_{sx}_{sz}", sx * hw, wall_z + 0.034, sz * hh, 0.075, 0.068, 0.075, mats["PMilk"], bevel=0.006)
    export_glb("sign_hospital.glb")


# ==============================================================================
# 2. 万事开盘赌场 (Casino) — True 3D Art Deco brass frame, gold serif letters & 32 bulbs
# ==============================================================================
def build_casino():
    mats = reset_scene()
    # Anchor sits +0.030m proud of CLARET canopy (7.06m x 1.24m) -> canopy face is at cy = -0.030
    wall_z = -0.030
    fw, fh = 6.66, 1.08
    # Outer 3D stepped Art Deco brass frame rails (open center so real claret canopy shows!)
    for sz in (-1, 1):
        make_box(f"Cas_OutH_{sz}", 0.0, wall_z + 0.045, sz * fh * 0.5, fw + 0.09, 0.090, 0.065, mats["Brass"], bevel=0.008)
        make_box(f"Cas_InH_{sz}",  0.0, wall_z + 0.032, sz * (fh * 0.5 - 0.085), fw - 0.12, 0.064, 0.026, mats["RGold"], bevel=0.004)
    for sx in (-1, 1):
        make_box(f"Cas_OutV_{sx}", sx * fw * 0.5, wall_z + 0.045, 0.0, 0.065, 0.090, fh + 0.02, mats["Brass"], bevel=0.008)
        make_box(f"Cas_InV_{sx}",  sx * (fw * 0.5 - 0.085), wall_z + 0.032, 0.0, 0.026, 0.064, fh - 0.16, mats["RGold"], bevel=0.004)

    # 3D Art Deco stepped diamond finials flanking the title
    for sx in (-1, 1):
        dx = sx * 2.74
        make_starburst_3d(f"Cas_DiaOut_{sx}", dx, wall_z + 0.035, -0.03, 0.21, 0.11, 0.070, mats["Brass"], points=4)
        make_starburst_3d(f"Cas_DiaIn_{sx}",  dx, wall_z + 0.060, -0.03, 0.12, 0.06, 0.050, mats["RGold"], points=4)
        for k in (-1, 0, 1):
            make_box(f"Cas_Wing_{sx}_{k}", dx - sx * 0.24, wall_z + 0.030, -0.03 + k * 0.065,
                     0.18 if k == 0 else 0.12, 0.060, 0.022, mats["RGold"], bevel=0.003)
        # Corner stepped Art Deco L-ornaments
        for sz in (-1, 1):
            make_box(f"Cas_CorA_{sx}_{sz}", sx * (fw * 0.5 - 0.22), wall_z + 0.042, sz * (fh * 0.5 - 0.18),
                     0.26, 0.084, 0.032, mats["RGold"], bevel=0.004)
            make_box(f"Cas_CorB_{sx}_{sz}", sx * (fw * 0.5 - 0.18), wall_z + 0.042, sz * (fh * 0.5 - 0.22),
                     0.032, 0.084, 0.20, mats["RGold"], bevel=0.004)

    # Bold gilded 3D serif channel letters: 万事开盘赌场 (dark antique brass returns + bright gold leaf face!)
    make_channel_text(
        "Cas_Title", "万事开盘赌场", "simsun",
        cx=0.0, cy_back=wall_z, cz_up=-0.05,
        target_w=4.45, target_h=0.58,
        face_mat=mats["RGold"], side_mat=mats["PBrass"],
        depth=0.086, face_thick=0.026, bevel=0.008, space_char=1.18, offset=0.008
    )
    # 3D golden micro-header: GRAND CASINO
    make_text_3d(
        "Cas_Head", "GRAND CASINO", "georgia",
        cx=0.0, cy_out=wall_z + 0.032, cz_up=0.33,
        target_w=2.40, target_h=0.105, extrude=0.024, bevel=0.003,
        mat=mats["RGold"], space_char=1.42
    )
    # 32 Real 3D glowing warm marquee bulbs seated in brass lamp sockets!
    bulb_n = 16
    for sz in (-1, 1):
        bz = sz * fh * 0.5
        for i in range(bulb_n):
            bx = -fw * 0.465 + (fw * 0.93) * (i / (bulb_n - 1))
            make_cyl(f"Cas_Sock_{sz}_{i}", bx, wall_z + 0.095, bz, 0.032, 0.028, mats["PBrass"], axis='Y', segs=10)
            make_sphere(f"Cas_Bulb_{sz}_{i}", bx, wall_z + 0.122, bz, 0.033, mats["Opal"], segs=10, rings=6)
    export_glb("sign_casino.glb")


# ==============================================================================
# 3. 永不化冷饮屋 (Ice Cream) — True 3D hand-painted channel letters + 3D triple-scoop badges
# ==============================================================================
def build_icecream():
    mats = reset_scene()
    # Anchor sits +0.025m proud of red fascia band (height 0.82m), recessed -0.045m inside white rims
    wall_z = -0.025
    # Playful 3D LiyuShoushu channel letters (deep teal metal casing + glossy vanilla-cream face!)
    make_channel_text(
        "Ice_Title", "永不化冷饮屋", "liyu",
        cx=0.0, cy_back=wall_z, cz_up=0.01,
        target_w=4.30, target_h=0.60,
        face_mat=mats["PMilk"], side_mat=mats["RBlue"],
        depth=0.088, face_thick=0.024, bevel=0.009, space_char=1.14, offset=0.004
    )
    # Flanking 3D mid-century Googie starbursts & chrome/mint speed bars
    for sx in (-1, 1):
        make_starburst_3d(f"Ice_Star_{sx}", sx * 2.42, wall_z + 0.048, 0.02, 0.15, 0.045, 0.056, mats["RSun"], points=4)
        make_box(f"Ice_BarA_{sx}", sx * 2.74, wall_z + 0.036,  0.075, 0.34, 0.052, 0.038, mats["RJade"], bevel=0.007)
        make_box(f"Ice_BarB_{sx}", sx * 2.71, wall_z + 0.036, -0.055, 0.24, 0.052, 0.032, mats["RSun"], bevel=0.006)
        # Real 3D triple-scoop enamel medallion matching the rooftop sculpture!
        mx = sx * 3.26
        make_cyl(f"Ice_MedBack_{sx}", mx, wall_z + 0.032, 0.0, 0.33, 0.064, mats["RBlue"], axis='Y', segs=28)
        make_pill_ring(f"Ice_MedRim_{sx}", mx, wall_z + 0.058, 0.0, 0.68, 0.68, 0.34, 0.032, mats["PMilk"], segs=10)
        # 3D Cone (inverted pyramid/cone)
        cone_m = bpy.data.meshes.new(f"Ice_Cone_{sx}")
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.005, radius2=0.115, depth=0.23)
        bm.to_mesh(cone_m)
        bm.free()
        cobj = link_obj(bpy.data.objects.new(f"Ice_Cone_{sx}", cone_m))
        cobj.location = (mx, -(wall_z + 0.088), -0.11)
        set_mat(cobj, mats["PReed"])
        # 3 actual 3D scoops + cherry!
        make_sphere(f"Ice_ScL_{sx}", mx - 0.085, wall_z + 0.094, 0.025, 0.082, mats["RCandy"], segs=12, rings=8)
        make_sphere(f"Ice_ScR_{sx}", mx + 0.085, wall_z + 0.094, 0.025, 0.082, mats["RJade"],  segs=12, rings=8)
        make_sphere(f"Ice_ScT_{sx}", mx,         wall_z + 0.105, 0.105, 0.095, mats["PMilk"],  segs=14, rings=8)
        make_sphere(f"Ice_Chr_{sx}", mx + 0.01,  wall_z + 0.116, 0.212, 0.034, mats["RPunch"], segs=10, rings=6)
    export_glb("sign_icecream.glb")


# ==============================================================================
# 4A. 纯糖补给站 (Candy Store Lower Awning) — 3D channel letters + candy-cane pillars + 3D swirls
# ==============================================================================
def build_candy():
    mats = reset_scene()
    wall_z = -0.025
    # Bold chunky 3D channel letters on existing ruby awning
    make_channel_text(
        "Candy_Title", "纯糖补给站", "yaheibd",
        cx=0.0, cy_back=wall_z, cz_up=0.0,
        target_w=3.85, target_h=0.68,
        face_mat=mats["PMilk"], side_mat=mats["Brass"],
        depth=0.092, face_thick=0.026, bevel=0.010, space_char=1.15, offset=0.004
    )
    # Top & bottom thin 3D brass mounting rails with decorative studs
    for sz in (-1, 1):
        make_box(f"Candy_Rail_{sz}", 0.0, wall_z + 0.024, sz * 0.48, 5.50, 0.048, 0.036, mats["RGold"], bevel=0.005)
    # Flanking 3D sculpted peppermint candy swirls!
    for sx in (-1, 1):
        make_candy_swirl_3d(f"Candy_Swirl_{sx}", sx * 2.34, wall_z, 0.0, 0.19, mats)
        # Real 3D vertical candy-cane barber-pole end columns!
        px = sx * 2.94
        make_cyl(f"Candy_Pole_{sx}", px, wall_z + 0.065, 0.0, 0.105, 1.06, mats["PMilk"], axis='Z', segs=20)
        # Stacked slanted candy stripe rings wrapping the pillar
        for j in range(5):
            rz = -0.36 + j * 0.18
            ring = make_cyl(f"Candy_Stripe_{sx}_{j}", px, wall_z + 0.065, rz, 0.114, 0.068, mats["RPunch"], axis='Z', segs=20)
            ring.rotation_euler = (0.0, sx * 0.34, 0.0)
        for sz in (-1, 1):
            make_cyl(f"Candy_Cap_{sx}_{sz}", px, wall_z + 0.065, sz * 0.54, 0.132, 0.065, mats["RGold"], axis='Z', segs=20)
    export_glb("sign_candy.glb")


# ==============================================================================
# 4B. 纯糖补给站 · 上墙立体徽章牌 (Rescues the big empty yellow wall above the awning!)
# ==============================================================================
def build_candy_crest():
    mats = reset_scene()
    # Mounted directly on the yellow upper wall face (cy = 0.0 is wall front!)
    # 4 Brass standoff wall brackets giving real depth shadow onto the yellow wall
    for sx in (-1, 1):
        for sz in (-1, 1):
            make_cyl(f"Crest_Pin_{sx}_{sz}", sx * 1.65, 0.05, sz * 0.52, 0.065, 0.12, mats["Brass"], axis='Y', segs=12)
    # Sculpted 3D stadium/pill ruby enamel shield (thick beveled slab, zero flat quad!)
    make_pill_slab("Crest_Body", 0.0, 0.12, 0.0, 4.42, 1.82, 0.11, 0.34, mats["RPunch"], segs=12, bevel=0.018)
    make_pill_ring("Crest_RimOut", 0.0, 0.165, 0.0, 4.46, 1.86, 0.36, 0.052, mats["PMilk"], segs=10)
    make_pill_ring("Crest_RimIn",  0.0, 0.185, 0.0, 4.18, 1.58, 0.28, 0.026, mats["RGold"], segs=10)
    # 3D Gold top stamp: NO. 50
    make_text_3d(
        "Crest_No", "PURE SUGAR  ·  NO. 50", "georgia",
        cx=0.0, cy_out=0.20, cz_up=0.56,
        target_w=2.45, target_h=0.145, extrude=0.026, bevel=0.004,
        mat=mats["RGold"], space_char=1.24
    )
    make_box("Crest_Div", 0.0, 0.195, 0.41, 2.30, 0.036, 0.024, mats["RGold"], bevel=0.003)
    # Giant 3D beveled cream letters: 只管甜
    make_channel_text(
        "Crest_Main", "只管甜", "yaheibd",
        cx=0.0, cy_back=0.17, cz_up=0.08,
        target_w=1.88, target_h=0.46,
        face_mat=mats["PMilk"], side_mat=mats["PBrass"],
        depth=0.068, face_thick=0.022, bevel=0.009, space_char=1.32, offset=0.004
    )
    # Twin 3D sculpted candy swirls on left & right of shield!
    for sx in (-1, 1):
        make_candy_swirl_3d(f"Crest_Swirl_{sx}", sx * 1.48, 0.17, 0.04, 0.25, mats)
    # Raised 3D mint-teal pill ribbon with crisp 3D cream motto: 每日定量 · 不管以后
    make_pill_slab("Crest_Rib", 0.0, 0.205, -0.44, 2.55, 0.34, 0.065, 0.17, mats["RJade"], segs=10, bevel=0.010)
    make_pill_ring("Crest_RibRim", 0.0, 0.235, -0.44, 2.58, 0.37, 0.18, 0.018, mats["PMilk"], segs=8)
    make_text_3d(
        "Crest_Motto", "每日定量 · 不管以后", "yaheibd",
        cx=0.0, cy_out=0.255, cz_up=-0.44,
        target_w=2.12, target_h=0.175, extrude=0.024, bevel=0.004,
        mat=mats["PMilk"], space_char=1.12, offset=0.003
    )
    export_glb("sign_candy_crest.glb")


# ==============================================================================
# 5. 儿童八折游戏厅 (Arcade) — True 3D neon cyan tube frame + coral 3D pill + glowing 3D letters
# ==============================================================================
def build_arcade():
    mats = reset_scene()
    # Anchor sits +0.025m proud of deep blue inset panel (6.83m clear between 6 dots, 2.03m tall)
    wall_z = -0.025
    # Real 3D glowing cyan neon racetrack tube frame + dark standoffs
    make_pill_ring("Arc_TubeOut", 0.0, wall_z + 0.062, 0.0, 6.50, 1.66, 0.24, 0.036, mats["PGlow"], segs=10)
    make_pill_ring("Arc_TubeIn",  0.0, wall_z + 0.044, 0.0, 6.26, 1.44, 0.18, 0.016, mats["RSun"],  segs=10)
    for sx in (-1, 1):
        for sz in (-1, 1):
            make_cyl(f"Arc_Pin_{sx}_{sz}", sx * 2.60, wall_z + 0.030, sz * 0.83, 0.028, 0.064, mats["Ink"], axis='Y', segs=8)
    # Left 3D sculpted coral-red promotional lightbox pill: 儿童八折
    px, pz = -1.36, 0.14
    make_pill_slab("Arc_PromoBox", px, wall_z + 0.055, pz, 3.04, 0.86, 0.11, 0.16, mats["Coral"], segs=10, bevel=0.016)
    make_pill_ring("Arc_PromoRim", px, wall_z + 0.105, pz, 3.08, 0.90, 0.18, 0.032, mats["RSun"], segs=8)
    make_channel_text(
        "Arc_PromoTxt", "儿童八折", "yaheibd",
        cx=px, cy_back=wall_z + 0.105, cz_up=pz,
        target_w=2.66, target_h=0.58,
        face_mat=mats["RSun"], side_mat=mats["PBrass"],
        depth=0.062, face_thick=0.022, bevel=0.009, space_char=1.10, offset=0.004
    )
    # Right chunky 3D glowing arcade channel letters: 游戏厅
    make_channel_text(
        "Arc_MainTxt", "游戏厅", "yaheibd",
        cx=1.60, cy_back=wall_z, cz_up=0.14,
        target_w=2.45, target_h=0.78,
        face_mat=mats["RGlow"], side_mat=mats["Glazed"],
        depth=0.115, face_thick=0.028, bevel=0.012, space_char=1.12, offset=0.005
    )
    # Bottom 3D pill bar: 快乐不限时 · ARCADE
    make_pill_slab("Arc_SubBox", 0.0, wall_z + 0.042, -0.50, 3.30, 0.25, 0.068, 0.125, mats["RPorc"], segs=10, bevel=0.008)
    make_pill_ring("Arc_SubRim", 0.0, wall_z + 0.072, -0.50, 3.32, 0.27, 0.135, 0.016, mats["PGlow"], segs=8)
    make_text_3d(
        "Arc_SubTxt", "快乐不限时 · ARCADE", "yaheibd",
        cx=0.0, cy_out=wall_z + 0.090, cz_up=-0.50,
        target_w=2.75, target_h=0.135, extrude=0.022, bevel=0.003,
        mat=mats["PGlow"], space_char=1.16, offset=0.002
    )
    export_glb("sign_arcade.glb")


# ==============================================================================
# 6. 只售喜事花店 (Florist) — Hand-painted cream letters + 3D blooming rosettes
# ==============================================================================
def build_florist():
    mats = reset_scene()
    wall_z = -0.025
    make_channel_text(
        "Flor_Title", "只售喜事花店", "liyu",
        cx=0.0, cy_back=wall_z, cz_up=0.0,
        target_w=3.55, target_h=0.48,
        face_mat=mats["PMilk"], side_mat=mats["RBlue"],
        depth=0.078, face_thick=0.022, bevel=0.008, space_char=1.12, offset=0.004
    )
    for sz in (-1, 1):
        make_box(f"Flor_Rail_{sz}", 0.0, wall_z + 0.022, sz * 0.285, 5.10, 0.044, 0.026, mats["RGold"], bevel=0.004)
    # Twin 3D blooming rosette medallions (5 sculpted petals + gold center + mint leaves!)
    for sx in (-1, 1):
        fx = sx * 2.24
        make_cyl(f"Flor_Disc_{sx}", fx, wall_z + 0.026, 0.0, 0.24, 0.052, mats["RJade"], axis='Y', segs=24)
        make_pill_ring(f"Flor_Rim_{sx}", fx, wall_z + 0.048, 0.0, 0.50, 0.50, 0.25, 0.022, mats["PMilk"], segs=8)
        for p in range(5):
            ang = p * (2.0 * math.pi / 5.0) + math.pi / 2.0
            make_sphere(f"Flor_Pet_{sx}_{p}", fx + math.cos(ang) * 0.095, wall_z + 0.072, math.sin(ang) * 0.095,
                        0.068, mats["PMilk"] if p % 2 == 0 else mats["RCandy"], segs=10, rings=6)
        make_sphere(f"Flor_Cen_{sx}", fx, wall_z + 0.092, 0.0, 0.058, mats["RSun"], segs=10, rings=6)
    export_glb("sign_florist.glb")


# ==============================================================================
# 7. 不眠咖啡座 (Cafe) — Warm cream/brass script + twin 3D steaming coffee cups
# ==============================================================================
def build_cafe():
    mats = reset_scene()
    wall_z = -0.025
    make_channel_text(
        "Cafe_Title", "不眠咖啡座", "liyu",
        cx=0.0, cy_back=wall_z, cz_up=0.0,
        target_w=3.95, target_h=0.58,
        face_mat=mats["PMilk"], side_mat=mats["Brass"],
        depth=0.084, face_thick=0.024, bevel=0.009, space_char=1.18, offset=0.004
    )
    for sx in (-1, 1):
        make_starburst_3d(f"Cafe_Star_{sx}", sx * 2.34, wall_z + 0.042, 0.0, 0.13, 0.042, 0.050, mats["RSun"], points=4)
        make_box(f"Cafe_BarA_{sx}", sx * 2.66, wall_z + 0.032,  0.07, 0.32, 0.046, 0.030, mats["RGold"], bevel=0.005)
        make_box(f"Cafe_BarB_{sx}", sx * 2.63, wall_z + 0.032, -0.06, 0.22, 0.046, 0.026, mats["Coral"], bevel=0.005)
        # 3D Steaming Coffee Cup Medallion
        mx = sx * 3.24
        make_cyl(f"Cafe_Med_{sx}", mx, wall_z + 0.030, 0.0, 0.32, 0.060, mats["RPunch"], axis='Y', segs=26)
        make_pill_ring(f"Cafe_Rim_{sx}", mx, wall_z + 0.056, 0.0, 0.66, 0.66, 0.33, 0.028, mats["RGold"], segs=8)
        # Saucer + Cup + Handle + 3 Steam puffs
        make_box(f"Cafe_Sauc_{sx}", mx, wall_z + 0.088, -0.155, 0.30, 0.055, 0.032, mats["PMilk"], bevel=0.008)
        make_box(f"Cafe_Cup_{sx}",  mx - 0.015, wall_z + 0.088, -0.055, 0.20, 0.075, 0.165, mats["PMilk"], bevel=0.020)
        make_pill_ring(f"Cafe_Hnd_{sx}", mx + 0.10, wall_z + 0.088, -0.045, 0.10, 0.11, 0.045, 0.018, mats["PMilk"], segs=6)
        for j, dx in enumerate((-0.055, 0.0, 0.055)):
            make_box(f"Cafe_Stm_{sx}_{j}", mx - 0.015 + dx, wall_z + 0.084, 0.115 + (0.025 if j == 1 else 0.0),
                     0.022, 0.032, 0.115, mats["RSun"], bevel=0.006)
    export_glb("sign_cafe.glb")


# ==============================================================================
# 8. 全天候欢映馆 (Seaside Cinema) — Grand 1950s cinema marquee with 40 bulbs & 3D film reels
# ==============================================================================
def build_cinema():
    mats = reset_scene()
    wall_z = -0.025
    fw, fh = 13.60, 1.36
    for sz in (-1, 1):
        make_box(f"Cin_OutH_{sz}", 0.0, wall_z + 0.048, sz * fh * 0.5, fw + 0.12, 0.096, 0.075, mats["Brass"], bevel=0.008)
        make_box(f"Cin_InH_{sz}",  0.0, wall_z + 0.032, sz * (fh * 0.5 - 0.10), fw - 0.16, 0.064, 0.028, mats["RGold"], bevel=0.004)
    for sx in (-1, 1):
        make_box(f"Cin_OutV_{sx}", sx * fw * 0.5, wall_z + 0.048, 0.0, 0.075, 0.096, fh + 0.04, mats["Brass"], bevel=0.008)
    # Giant bold cinema channel letters
    make_channel_text(
        "Cin_Title", "全天候欢映馆", "yaheibd",
        cx=0.0, cy_back=wall_z, cz_up=0.14,
        target_w=8.40, target_h=0.80,
        face_mat=mats["PMilk"], side_mat=mats["RGold"],
        depth=0.105, face_thick=0.028, bevel=0.012, space_char=1.18, offset=0.004
    )
    # Subtle golden 3D sub-bar: 只播圆满结局
    make_pill_slab("Cin_SubBox", 0.0, wall_z + 0.038, -0.40, 3.60, 0.25, 0.064, 0.12, mats["RBlue"], segs=8, bevel=0.008)
    make_pill_ring("Cin_SubRim", 0.0, wall_z + 0.066, -0.40, 3.64, 0.28, 0.13, 0.016, mats["RGold"], segs=8)
    make_text_3d(
        "Cin_SubTxt", "只 播 圆 满 结 局", "yaheibd",
        cx=0.0, cy_out=wall_z + 0.082, cz_up=-0.40,
        target_w=2.95, target_h=0.145, extrude=0.022, bevel=0.003,
        mat=mats["PMilk"], space_char=1.14, offset=0.002
    )
    # Twin 3D sculpted vintage film reels on left & right!
    for sx in (-1, 1):
        rx = sx * 5.65
        make_cyl(f"Cin_Reel_{sx}", rx, wall_z + 0.045, 0.0, 0.44, 0.072, mats["Chrome"], axis='Y', segs=28)
        make_pill_ring(f"Cin_ReelRim_{sx}", rx, wall_z + 0.076, 0.0, 0.90, 0.90, 0.45, 0.038, mats["RGold"], segs=10)
        make_cyl(f"Cin_ReelHub_{sx}", rx, wall_z + 0.088, 0.0, 0.13, 0.056, mats["Brass"], axis='Y', segs=18)
        for p in range(5):
            a = p * (2.0 * math.pi / 5.0)
            make_cyl(f"Cin_ReelHole_{sx}_{p}", rx + math.cos(a) * 0.25, wall_z + 0.084, math.sin(a) * 0.25,
                     0.085, 0.032, mats["Ink"], axis='Y', segs=14)
    # 40 warm glowing cinema marquee bulbs!
    bulb_n = 20
    for sz in (-1, 1):
        bz = sz * fh * 0.5
        for i in range(bulb_n):
            bx = -fw * 0.475 + (fw * 0.95) * (i / (bulb_n - 1))
            make_cyl(f"Cin_Sock_{sz}_{i}", bx, wall_z + 0.098, bz, 0.036, 0.028, mats["PBrass"], axis='Y', segs=8)
            make_sphere(f"Cin_Bulb_{sz}_{i}", bx, wall_z + 0.128, bz, 0.038, mats["Opal"], segs=10, rings=6)
    export_glb("sign_cinema.glb")


# ==============================================================================
# 9. 只放高潮放映间 (Screening Room) — Punchy cinema booth with 20 bulbs & filmstrip accents
# ==============================================================================
def build_screen():
    mats = reset_scene()
    wall_z = -0.025
    fw, fh = 6.50, 0.98
    for sz in (-1, 1):
        make_box(f"Scr_Rail_{sz}", 0.0, wall_z + 0.042, sz * fh * 0.5, fw, 0.082, 0.058, mats["Brass"], bevel=0.007)
    make_channel_text(
        "Scr_Title", "只放高潮放映间", "yaheibd",
        cx=0.0, cy_back=wall_z, cz_up=0.0,
        target_w=5.15, target_h=0.62,
        face_mat=mats["PMilk"], side_mat=mats["PBrass"],
        depth=0.088, face_thick=0.024, bevel=0.009, space_char=1.10, offset=0.004
    )
    # Flanking vertical 3D filmstrip sprocket columns!
    for sx in (-1, 1):
        fx = sx * 2.94
        make_box(f"Scr_Film_{sx}", fx, wall_z + 0.034, 0.0, 0.34, 0.064, 0.84, mats["Ink"], bevel=0.006)
        make_box(f"Scr_FrmA_{sx}", fx, wall_z + 0.068,  0.19, 0.19, 0.026, 0.28, mats["RSun"], bevel=0.003)
        make_box(f"Scr_FrmB_{sx}", fx, wall_z + 0.068, -0.19, 0.19, 0.026, 0.28, mats["RJade"], bevel=0.003)
        for j in range(5):
            pz = -0.32 + j * 0.16
            for kx in (-0.125, 0.125):
                make_box(f"Scr_Perf_{sx}_{j}_{kx:.2f}", fx + kx, wall_z + 0.068, pz, 0.04, 0.024, 0.06, mats["PMilk"])
    bulb_n = 12
    for sz in (-1, 1):
        bz = sz * fh * 0.5
        for i in range(bulb_n):
            bx = -fw * 0.46 + (fw * 0.92) * (i / (bulb_n - 1))
            make_sphere(f"Scr_Bulb_{sz}_{i}", bx, wall_z + 0.098, bz, 0.030, mats["Opal"], segs=8, rings=5)
    export_glb("sign_screen.glb")


# ==============================================================================
# 10. 只留副歌唱片行 (Record Shop) — Bold retro lettering + twin 3D vinyl LPs
# ==============================================================================
def build_records():
    mats = reset_scene()
    wall_z = -0.025
    make_channel_text(
        "Rec_Title", "只留副歌唱片行", "yaheibd",
        cx=0.0, cy_back=wall_z, cz_up=0.0,
        target_w=3.85, target_h=0.52,
        face_mat=mats["PMilk"], side_mat=mats["Coral"],
        depth=0.082, face_thick=0.022, bevel=0.008, space_char=1.10, offset=0.004
    )
    for sz in (-1, 1):
        make_box(f"Rec_Rail_{sz}", 0.0, wall_z + 0.024, sz * 0.34, 4.40, 0.044, 0.026, mats["Glazed"], bevel=0.004)
    # Twin 3D vinyl record LPs!
    for sx in (-1, 1):
        rx = sx * 2.36
        make_cyl(f"Rec_LP_{sx}", rx, wall_z + 0.032, 0.0, 0.31, 0.056, mats["Ink"], axis='Y', segs=28)
        make_pill_ring(f"Rec_Grv1_{sx}", rx, wall_z + 0.062, 0.0, 0.56, 0.56, 0.28, 0.012, mats["Chrome"], segs=10)
        make_pill_ring(f"Rec_Grv2_{sx}", rx, wall_z + 0.062, 0.0, 0.42, 0.42, 0.21, 0.010, mats["Chrome"], segs=10)
        make_cyl(f"Rec_Lbl_{sx}", rx, wall_z + 0.064, 0.0, 0.115, 0.026, mats["Coral"], axis='Y', segs=20)
        make_cyl(f"Rec_Pin_{sx}", rx, wall_z + 0.080, 0.0, 0.024, 0.022, mats["RGold"], axis='Y', segs=12)
    export_glb("sign_records.glb")


# ==============================================================================
# 11. 免刹轮滑行 (Roller Skate Shop) — Wide 23m marquee with 3D chrome speed wings & skate wheels
# ==============================================================================
def build_skateshop():
    mats = reset_scene()
    wall_z = -0.025
    make_channel_text(
        "Skt_Title", "免刹轮滑行", "yaheibd",
        cx=0.0, cy_back=wall_z, cz_up=0.0,
        target_w=5.80, target_h=0.68,
        face_mat=mats["PMilk"], side_mat=mats["Coral"],
        depth=0.095, face_thick=0.026, bevel=0.010, space_char=1.22, offset=0.004
    )
    # Sweeping 3D Googie horizontal chrome & gold speed wings + 3D skate wheel medallions!
    for sx in (-1, 1):
        make_starburst_3d(f"Skt_Star_{sx}", sx * 3.45, wall_z + 0.048, 0.0, 0.17, 0.052, 0.056, mats["RSun"], points=4)
        for j, (dz, length, mat_k) in enumerate(((0.17, 2.85, "Chrome"), (0.0, 3.40, "RSun"), (-0.17, 2.35, "Coral"))):
            make_box(f"Skt_Wing_{sx}_{j}", sx * (3.90 + length * 0.5), wall_z + 0.036, dz,
                     length, 0.056, 0.055 if j == 1 else 0.042, mats[mat_k], bevel=0.008)
        # Twin 3D skate wheel sculptures framing the wide wings
        wx = sx * 7.85
        make_cyl(f"Skt_Tire_{sx}", wx, wall_z + 0.048, 0.0, 0.34, 0.084, mats["Coral"], axis='Y', segs=26)
        make_pill_ring(f"Skt_WRim_{sx}", wx, wall_z + 0.088, 0.0, 0.68, 0.68, 0.34, 0.030, mats["PMilk"], segs=10)
        make_cyl(f"Skt_Hub_{sx}", wx, wall_z + 0.090, 0.0, 0.16, 0.042, mats["RSun"], axis='Y', segs=20)
        make_cyl(f"Skt_Nut_{sx}", wx, wall_z + 0.114, 0.0, 0.06, 0.036, mats["Chrome"], axis='Y', segs=6)
    export_glb("sign_skateshop.glb")


# ==============================================================================
# 12. 喜讯专播电台 (Radio Station) — Civic broadcast lettering + 3D concentric radio waves & mics
# ==============================================================================
def build_radio():
    mats = reset_scene()
    wall_z = -0.025
    make_channel_text(
        "Rad_Title", "喜讯专播电台", "simhei",
        cx=0.0, cy_back=wall_z, cz_up=0.08,
        target_w=6.50, target_h=0.62,
        face_mat=mats["PMilk"], side_mat=mats["Brass"],
        depth=0.092, face_thick=0.024, bevel=0.009, space_char=1.18, offset=0.004
    )
    make_box("Rad_Bar", 0.0, wall_z + 0.032, -0.34, 6.80, 0.054, 0.032, mats["RGold"], bevel=0.005)
    # Flanking 3D vintage studio microphones + radiating concentric radio wave arcs cleanly inside fascia!
    for sx in (-1, 1):
        mx = sx * 3.92
        make_pill_slab(f"Rad_Mic_{sx}", mx, wall_z + 0.055, 0.06, 0.24, 0.40, 0.088, 0.11, mats["Chrome"], segs=8, bevel=0.014)
        for j in range(4):
            make_box(f"Rad_Gril_{sx}_{j}", mx, wall_z + 0.102, 0.165 - j * 0.070, 0.19, 0.018, 0.024, mats["Ink"])
        make_cyl(f"Rad_Std_{sx}", mx, wall_z + 0.050, -0.21, 0.035, 0.18, mats["Brass"], axis='Z', segs=12)
        make_box(f"Rad_Base_{sx}", mx, wall_z + 0.050, -0.31, 0.24, 0.068, 0.040, mats["Brass"], bevel=0.006)
        # 3 concentric 3D radio broadcast wave arcs radiating outward, tucked cleanly inside teal band
        for w_i, (r_arc, col_k) in enumerate(((0.22, "RSun"), (0.36, "Coral"), (0.50, "RSun"))):
            curve = bpy.data.curves.new(f"Rad_Arc_{sx}_{w_i}", type='CURVE')
            curve.dimensions = '3D'
            curve.bevel_depth = 0.022
            curve.bevel_resolution = 2
            sp = curve.splines.new('POLY')
            pts_n = 12
            sp.points.add(pts_n - 1)
            for k in range(pts_n):
                a = (-0.27 + 0.54 * (k / (pts_n - 1))) * math.pi
                px = sx * (0.20 + math.cos(a) * r_arc)
                pz = math.sin(a) * r_arc
                sp.points[k].co = (px, 0.0, pz, 1.0)
            aobj = link_obj(bpy.data.objects.new(f"Rad_ArcObj_{sx}_{w_i}", curve))
            aobj.location = (mx, -(wall_z + 0.058), 0.0)
            bpy.ops.object.select_all(action='DESELECT')
            aobj.select_set(True)
            bpy.context.view_layer.objects.active = aobj
            bpy.ops.object.convert(target='MESH')
            aobj = bpy.context.view_layer.objects.active
            aobj.select_set(False)
            set_mat(aobj, mats[col_k])
    export_glb("sign_radio.glb")


# ==============================================================================
# 13. 不退房旅店 (Mountain Lodge x2) — Dignified serif letters + 3D antique brass hotel keys
# ==============================================================================
def build_lodge():
    mats = reset_scene()
    wall_z = -0.025
    # Sized cleanly at 5.60m wide so it fits BOTH 6.45m and 9.45m mirrored lodge marquees!
    make_channel_text(
        "Ldg_Title", "不退房旅店", "simsun",
        cx=0.0, cy_back=wall_z, cz_up=0.0,
        target_w=3.70, target_h=0.52,
        face_mat=mats["PMilk"], side_mat=mats["Brass"],
        depth=0.080, face_thick=0.024, bevel=0.008, space_char=1.18, offset=0.007
    )
    for sz in (-1, 1):
        make_box(f"Ldg_Rail_{sz}", 0.0, wall_z + 0.024, sz * 0.31, 5.50, 0.046, 0.028, mats["RGold"], bevel=0.004)
    # Flanking 3D antique brass hotel keys!
    for sx in (-1, 1):
        kx = sx * 2.38
        make_pill_ring(f"Ldg_KeyBow_{sx}", kx + sx * 0.14, wall_z + 0.048, 0.0, 0.24, 0.24, 0.12, 0.026, mats["RGold"], segs=8)
        make_box(f"Ldg_KeyStem_{sx}", kx - sx * 0.06, wall_z + 0.048, 0.0, 0.32, 0.036, 0.036, mats["RGold"], bevel=0.004)
        make_box(f"Ldg_KeyBit1_{sx}", kx - sx * 0.14, wall_z + 0.048, -0.065, 0.042, 0.034, 0.10, mats["RGold"], bevel=0.003)
        make_box(f"Ldg_KeyBit2_{sx}", kx - sx * 0.20, wall_z + 0.048, -0.055, 0.042, 0.034, 0.08, mats["RGold"], bevel=0.003)
    export_glb("sign_lodge.glb")


# ==============================================================================
# 14. 谢绝退潮俱乐部 (Lido Beach Club) — Standing 1960s coastal canopy rooftop channel letters!
# ==============================================================================
def build_lido():
    mats = reset_scene()
    # Anchor sits at y=4.09, z=10.17 on the 0.60m LAGOON canopy (white lip is y=4.22..4.41, z_front=10.175).
    # Stand the letters cleanly ON TOP of the white canopy ledge (cy_out = -0.09 keeps feet behind front face!).
    base_z = 0.32  # sits cleanly right on top of the white lip (4.09 + 0.32 = 4.41)!
    # Horizontal brass mounting spine + low flanged footing seated directly on top of the white lip
    make_box("Lido_Spine", 0.0, -0.09, base_z + 0.05, 8.60, 0.10, 0.075, mats["Brass"], bevel=0.008)
    for px in (-3.8, -1.9, 0.0, 1.9, 3.8):
        make_cyl(f"Lido_Post_{px}", px, -0.09, base_z + 0.015, 0.042, 0.06, mats["Brass"], axis='Z', segs=10)
    # Proud 3D standing channel letters: 谢绝退潮俱乐部 (firmly seated onto brass spine)
    make_channel_text(
        "Lido_Title", "谢绝退潮俱乐部", "yaheibd",
        cx=0.0, cy_back=-0.13, cz_up=base_z + 0.41,
        target_w=6.80, target_h=0.68,
        face_mat=mats["PMilk"], side_mat=mats["Coral"],
        depth=0.105, face_thick=0.026, bevel=0.011, space_char=1.14, offset=0.004
    )
    # Flanking 3D sculpted coastal sun-and-wave crests mounted onto brass spine!
    for sx in (-1, 1):
        cx_s = sx * 4.02
        make_cyl(f"Lido_SunStem_{sx}", cx_s, -0.09, base_z + 0.15, 0.032, 0.22, mats["Brass"], axis='Z', segs=10)
        make_cyl(f"Lido_Sun_{sx}", cx_s, -0.09, base_z + 0.41, 0.28, 0.082, mats["RSun"], axis='Y', segs=24)
        make_pill_ring(f"Lido_Ring_{sx}", cx_s, -0.048, base_z + 0.41, 0.58, 0.58, 0.29, 0.028, mats["PMilk"], segs=8)
        make_box(f"Lido_Wave_{sx}", cx_s, -0.040, base_z + 0.29, 0.42, 0.042, 0.12, mats["RJade"], bevel=0.010)
    export_glb("sign_lido.glb")


# ==============================================================================
# 15. 赛书图书馆 (Library) — Rich walnut/brass literary 3D letters on existing CREAM tablet
# ==============================================================================
def build_library():
    mats = reset_scene()
    # Anchor sits +0.029m proud of CREAM inner tablet (16.64 x 1.82) -> wall_z = -0.029
    wall_z = -0.029
    # Double warm brass literary border rails
    fw, fh = 14.40, 1.54
    for sz in (-1, 1):
        make_box(f"Lib_Rail_{sz}", 0.0, wall_z + 0.036, sz * fh * 0.5, fw, 0.072, 0.052, mats["Brass"], bevel=0.006)
    for sx in (-1, 1):
        make_box(f"Lib_Side_{sx}", sx * fw * 0.5, wall_z + 0.036, 0.0, 0.052, 0.072, fh, mats["Brass"], bevel=0.006)
        for sz in (-1, 1):
            make_box(f"Lib_Cor_{sx}_{sz}", sx * fw * 0.5, wall_z + 0.048, sz * fh * 0.5, 0.12, 0.096, 0.12, mats["RGold"], bevel=0.008)
    # High-contrast dark antique walnut/bronze 3D serif letters on CREAM background!
    make_channel_text(
        "Lib_Title", "赛书图书馆", "simsun",
        cx=0.0, cy_back=wall_z, cz_up=0.0,
        target_w=9.20, target_h=1.08,
        face_mat=mats["PBrass"], side_mat=mats["Brass"],
        depth=0.098, face_thick=0.028, bevel=0.011, space_char=1.26, offset=0.008
    )
    # Twin 3D sculpted open-book medallions with racing-track red & blue bookmark ribbons!
    for sx in (-1, 1):
        bx = sx * 5.90
        make_cyl(f"Lib_Med_{sx}", bx, wall_z + 0.035, 0.0, 0.52, 0.068, mats["Brass"], axis='Y', segs=28)
        make_pill_ring(f"Lib_Rim_{sx}", bx, wall_z + 0.068, 0.0, 1.06, 1.06, 0.53, 0.034, mats["PBrass"], segs=10)
        # Left & right open angled pages
        for side_p in (-1, 1):
            pg = make_box(f"Lib_Pg_{sx}_{side_p}", bx + side_p * 0.19, wall_z + 0.095, 0.02, 0.34, 0.045, 0.42, mats["PMilk"], bevel=0.006)
            pg.rotation_euler = (0.0, 0.0, -side_p * 0.24)
        make_box(f"Lib_Spn_{sx}", bx, wall_z + 0.082, 0.02, 0.065, 0.052, 0.45, mats["PBrass"], bevel=0.005)
        make_box(f"Lib_RibA_{sx}", bx - 0.07, wall_z + 0.118, -0.14, 0.055, 0.024, 0.34, mats["RPunch"])
        make_box(f"Lib_RibB_{sx}", bx + 0.07, wall_z + 0.118, -0.14, 0.055, 0.024, 0.34, mats["RBlue"])
    export_glb("sign_library.glb")


# ==============================================================================
# 16. 弹珠博物馆 (Marble Museum) — Beaux-Arts gilded serif + twin 3D silver marbles + 21.00°C seal
# ==============================================================================
def build_museum():
    mats = reset_scene()
    # Anchor sits +0.045m proud of RED signboard (15.8 x 1.82), flanked by existing 3D gold disks at +-6.86!
    # Keep total frame strictly <= 12.2m wide so generous 38cm margin stays clear of +-6.48 inner disk edges!
    wall_z = -0.045
    fw, fh = 12.10, 1.48
    for sz in (-1, 1):
        make_box(f"Mus_Rail_{sz}", 0.0, wall_z + 0.048, sz * fh * 0.5, fw, 0.088, 0.056, mats["Brass"], bevel=0.007)
        make_box(f"Mus_In_{sz}",   0.0, wall_z + 0.036, sz * (fh * 0.5 - 0.09), fw - 0.20, 0.062, 0.024, mats["RGold"], bevel=0.004)
    for sx in (-1, 1):
        make_box(f"Mus_Side_{sx}", sx * fw * 0.5, wall_z + 0.048, 0.0, 0.056, 0.088, fh, mats["Brass"], bevel=0.007)
    # Grand Beaux-Arts gilded cream/brass serif letters
    make_channel_text(
        "Mus_Title", "弹珠博物馆", "simsun",
        cx=0.0, cy_back=wall_z, cz_up=0.08,
        target_w=8.10, target_h=0.92,
        face_mat=mats["PMilk"], side_mat=mats["RGold"],
        depth=0.110, face_thick=0.030, bevel=0.011, space_char=1.26, offset=0.008
    )
    # Twin 3D sculpted silver-pearl marbles cradled in golden brass ring brackets!
    for sx in (-1, 1):
        mx = sx * 5.05
        make_pill_ring(f"Mus_Ring_{sx}", mx, wall_z + 0.072, 0.02, 0.78, 0.78, 0.39, 0.038, mats["RGold"], segs=10)
        make_sphere(f"Mus_Orb_{sx}", mx, wall_z + 0.088, 0.02, 0.26, mats["Chrome"], segs=18, rings=12)
        make_sphere(f"Mus_Hi_{sx}", mx - 0.08, wall_z + 0.31, 0.11, 0.055, mats["Opal"], segs=10, rings=6)
    # Subtle brass museum climate seal at bottom center: 恒温 21.00℃
    make_pill_slab("Mus_Tag", 0.0, wall_z + 0.058, -0.54, 2.40, 0.24, 0.064, 0.11, mats["PBrass"], segs=8, bevel=0.006)
    make_pill_ring("Mus_TagRim", 0.0, wall_z + 0.086, -0.54, 2.44, 0.27, 0.12, 0.014, mats["RGold"], segs=8)
    make_text_3d(
        "Mus_Temp", "恒温 21.00°C", "yaheibd",
        cx=0.0, cy_out=wall_z + 0.102, cz_up=-0.54,
        target_w=1.95, target_h=0.135, extrude=0.020, bevel=0.003,
        mat=mats["RGold"], space_char=1.14, offset=0.002
    )
    export_glb("sign_museum.glb")


# ==============================================================================
# 17. 双人旱冰场 (Matchmaking Rink) — Retro script + twin interlocking golden/teal rings
# ==============================================================================
def build_matchmaking():
    mats = reset_scene()
    wall_z = -0.025
    make_channel_text(
        "Mmk_Title", "双人旱冰场", "liyu",
        cx=0.0, cy_back=wall_z, cz_up=0.0,
        target_w=5.40, target_h=0.80,
        face_mat=mats["PMilk"], side_mat=mats["RBlue"],
        depth=0.098, face_thick=0.026, bevel=0.010, space_char=1.18, offset=0.004
    )
    for sz in (-1, 1):
        make_box(f"Mmk_Rail_{sz}", 0.0, wall_z + 0.032, sz * 0.50, 8.20, 0.056, 0.036, mats["RSun"], bevel=0.006)
    # Twin interlocking golden & mint rings hinting at "成双离场"!
    for sx in (-1, 1):
        rx = sx * 3.48
        make_pill_ring(f"Mmk_RingA_{sx}", rx - 0.13, wall_z + 0.062,  0.04, 0.44, 0.44, 0.22, 0.034, mats["RSun"], segs=10)
        make_pill_ring(f"Mmk_RingB_{sx}", rx + 0.13, wall_z + 0.088, -0.04, 0.44, 0.44, 0.22, 0.034, mats["RJade"], segs=10)
        make_starburst_3d(f"Mmk_Star_{sx}", rx, wall_z + 0.105, 0.28, 0.11, 0.035, 0.036, mats["Opal"], points=4)
    export_glb("sign_matchmaking.glb")


# ==============================================================================
# 18. 文明礼让示范总站 (Courtesy Bus Terminal) — Dignified civic model station sign
# ==============================================================================
def build_terminal():
    mats = reset_scene()
    wall_z = -0.025
    make_channel_text(
        "Trm_Title", "文明礼让示范总站", "simhei",
        cx=0.0, cy_back=wall_z, cz_up=0.0,
        target_w=9.80, target_h=0.72,
        face_mat=mats["PMilk"], side_mat=mats["Brass"],
        depth=0.095, face_thick=0.024, bevel=0.009, space_char=1.18, offset=0.004
    )
    for sz in (-1, 1):
        make_box(f"Trm_Rail_{sz}", 0.0, wall_z + 0.030, sz * 0.46, 11.90, 0.056, 0.038, mats["RGold"], bevel=0.005)
    # Flanking 3D five-point civic honor stars!
    for sx in (-1, 1):
        make_starburst_3d(f"Trm_Star_{sx}", sx * 5.42, wall_z + 0.058, 0.0, 0.28, 0.12, 0.068, mats["RGold"], points=5)
        make_starburst_3d(f"Trm_StarIn_{sx}", sx * 5.42, wall_z + 0.086, 0.0, 0.14, 0.06, 0.038, mats["PMilk"], points=5)
    export_glb("sign_terminal.glb")


# ==============================================================================
# 19 & 20. Pre-built ready assets for 哦内盖排练房 (Band Room) & 停步罚款舞厅 (Ballroom)
# ==============================================================================
def build_band():
    mats = reset_scene()
    wall_z = -0.025
    # Tasteful 1960s seaside pine-green band room aesthetic (stealth Easter egg!)
    make_channel_text(
        "Bnd_Title", "哦内盖排练房", "simhei",
        cx=0.0, cy_back=wall_z, cz_up=0.0,
        target_w=4.35, target_h=0.58,
        face_mat=mats["PMilk"], side_mat=mats["Brass"],
        depth=0.084, face_thick=0.022, bevel=0.008, space_char=1.14, offset=0.004
    )
    for sz in (-1, 1):
        make_box(f"Bnd_Rail_{sz}", 0.0, wall_z + 0.024, sz * 0.37, 5.80, 0.048, 0.028, mats["RGold"], bevel=0.004)
    # Twin 3D sculpted brass eighth-note emblems
    for sx in (-1, 1):
        nx = sx * 2.55
        make_cyl(f"Bnd_NoteH_{sx}", nx - 0.05, wall_z + 0.052, -0.10, 0.095, 0.056, mats["RGold"], axis='Y', segs=16)
        make_box(f"Bnd_NoteS_{sx}", nx + 0.03, wall_z + 0.052,  0.07, 0.042, 0.052, 0.34, mats["RGold"], bevel=0.004)
        make_box(f"Bnd_NoteF_{sx}", nx + 0.11, wall_z + 0.052,  0.19, 0.16,  0.052, 0.065, mats["RGold"], bevel=0.004)
    export_glb("sign_band.glb")


def build_ballroom():
    mats = reset_scene()
    wall_z = -0.025
    fw, fh = 11.40, 1.24
    for sz in (-1, 1):
        make_box(f"Bal_Rail_{sz}", 0.0, wall_z + 0.046, sz * fh * 0.5, fw, 0.088, 0.068, mats["Brass"], bevel=0.008)
    make_channel_text(
        "Bal_Title", "停步罚款舞厅", "simsun",
        cx=0.0, cy_back=wall_z, cz_up=0.0,
        target_w=7.60, target_h=0.80,
        face_mat=mats["RGold"], side_mat=mats["PBrass"],
        depth=0.102, face_thick=0.028, bevel=0.010, space_char=1.22, offset=0.008
    )
    for sx in (-1, 1):
        make_starburst_3d(f"Bal_Dia_{sx}", sx * 4.75, wall_z + 0.055, 0.0, 0.30, 0.15, 0.072, mats["RGold"], points=4)
    for sz in (-1, 1):
        for i in range(18):
            bx = -fw * 0.47 + (fw * 0.94) * (i / 17.0)
            make_sphere(f"Bal_Bulb_{sz}_{i}", bx, wall_z + 0.110, sz * fh * 0.5, 0.034, mats["Opal"], segs=8, rings=5)
    export_glb("sign_ballroom.glb")


# ==============================================================================
# 21. 自助洗衣 (Quay Laundromat) — 1960s coastal script + 3D floating soap bubbles
# ==============================================================================
def build_laundry():
    mats = reset_scene()
    # Mounted directly on the teal rounded awning face (z=-178.919, centered at x=-49.629, y=5.632)
    # strictly between the two existing 3D daisies at +-3.34m!
    wall_z = -0.012
    make_channel_text(
        "Lnd_Title", "自助洗衣", "liyu",
        cx=0.0, cy_back=wall_z, cz_up=0.0,
        target_w=4.30, target_h=0.74,
        face_mat=mats["PMilk"], side_mat=mats["Coral"],
        depth=0.092, face_thick=0.028, bevel=0.011, space_char=1.22, offset=0.005
    )
    # Sleek golden top & bottom pinstripe rails tucked cleanly inside the teal panel
    for sz in (-1, 1):
        make_box(f"Lnd_Rail_{sz}", 0.0, wall_z + 0.024, sz * 0.435, 4.70, 0.044, 0.026, mats["RGold"], bevel=0.004)
    # Flanking 3D floating soap-bubble clusters bridging letters to the two daisies!
    for sx in (-1, 1):
        bx = sx * 2.54
        make_sphere(f"Lnd_BubA_{sx}", bx,             wall_z + 0.068,  0.10, 0.088, mats["PGlow"], segs=16, rings=10)
        make_sphere(f"Lnd_BubA_Hi_{sx}", bx - 0.026,  wall_z + 0.132,  0.13, 0.024, mats["Opal"],  segs=8,  rings=6)
        make_sphere(f"Lnd_BubB_{sx}", bx + sx * 0.14, wall_z + 0.056, -0.09, 0.060, mats["Opal"],  segs=14, rings=8)
        make_sphere(f"Lnd_BubC_{sx}", bx - sx * 0.11, wall_z + 0.046, -0.17, 0.040, mats["Glazed"],segs=12, rings=8)
        make_sphere(f"Lnd_BubD_{sx}", bx + sx * 0.06, wall_z + 0.044,  0.26, 0.036, mats["Opal"],  segs=10, rings=6)
    export_glb("sign_laundry.glb")


def duplicate_to_back(objs):
    """Clone front-face (+Z Godot / -Y Blender) meshes rotated 180 deg around Z to face -Z cleanly."""
    rot = Matrix.Rotation(math.pi, 4, 'Z')
    bpy.context.view_layer.update()
    for src in list(objs):
        dup = src.copy()
        dup.data = src.data.copy()
        dup.name = src.name + "_Back"
        dup.matrix_world = rot @ src.matrix_world
        link_obj(dup)


# ==============================================================================
# 22. 翠岭私享 · 山林包场处 (Private Grove Pavilion Rooftop Crown — Double-Sided 3D)
# ==============================================================================
def build_grove_pavilion():
    mats = reset_scene()
    # Backing teal box is 5.96 x 1.88 x 0.24 (old PNG quads sit at +-0.13, size 5.72 x 1.68).
    # Recessed deep-teal enamel bezel covers +-0.13 cleanly (cy_out 0.126..0.154).
    face_z = 0.154
    make_box("GrvP_Plate", 0.0, 0.140, 0.0, 5.78, 0.028, 1.72, mats["RBlue"], bevel=0.006)
    # Stepped beveled Art-Deco outer brass & inner brushed-gold frames
    fw, fh = 5.62, 1.56
    for sz in (-1, 1):
        make_box(f"GrvP_OutH_{sz}", 0.0, face_z + 0.018, sz * fh * 0.5, fw, 0.040, 0.042, mats["Brass"], bevel=0.005)
        make_box(f"GrvP_InH_{sz}",  0.0, face_z + 0.012, sz * (fh * 0.5 - 0.072), fw - 0.16, 0.028, 0.018, mats["RGold"], bevel=0.003)
    for sx in (-1, 1):
        make_box(f"GrvP_OutV_{sx}", sx * fw * 0.5, face_z + 0.018, 0.0, 0.042, 0.040, fh, mats["Brass"], bevel=0.005)
        make_box(f"GrvP_InV_{sx}",  sx * (fw * 0.5 - 0.072), face_z + 0.012, 0.0, 0.018, 0.028, fh - 0.144, mats["RGold"], bevel=0.003)
        for sz in (-1, 1):
            make_starburst_3d(f"GrvP_Cor_{sx}_{sz}", sx * (fw * 0.5 - 0.14), face_z + 0.022, sz * (fh * 0.5 - 0.14),
                              0.068, 0.036, 0.030, mats["RGold"], points=4)
    # Top Art-Deco coastal sun-ring medallion & flanking brass wings (cz = +0.58)
    make_cyl("GrvP_CrestOut", 0.0, face_z + 0.016, 0.57, 0.125, 0.032, mats["RGold"], axis='Y', segs=24)
    make_cyl("GrvP_CrestMid", 0.0, face_z + 0.026, 0.57, 0.082, 0.024, mats["RJade"], axis='Y', segs=20)
    make_sphere("GrvP_CrestDot", 0.0, face_z + 0.040, 0.57, 0.038, mats["Opal"], segs=12, rings=8)
    for sx in (-1, 1):
        make_box(f"GrvP_WingA_{sx}", sx * 0.72, face_z + 0.016, 0.57, 1.05, 0.030, 0.024, mats["RGold"], bevel=0.003)
        make_box(f"GrvP_WingB_{sx}", sx * 0.58, face_z + 0.014, 0.515, 0.76, 0.024, 0.016, mats["Brass"], bevel=0.002)
        make_starburst_3d(f"GrvP_Pip_{sx}", sx * 1.32, face_z + 0.018, 0.57, 0.048, 0.024, 0.024, mats["RGold"], points=4)
    # Main title: 翠岭私享 · 山林包场处 (Gilded 3D beveled serif channel letters!)
    make_channel_text(
        "GrvP_Title", "翠岭私享 · 山林包场处", "simsun",
        cx=0.0, cy_back=face_z, cz_up=0.17,
        target_w=4.85, target_h=0.45,
        face_mat=mats["PMilk"], side_mat=mats["RGold"],
        depth=0.076, face_thick=0.022, bevel=0.007, space_char=1.10, offset=0.007
    )
    # Center sculpted brass divider bar + diamond pip
    make_box("GrvP_Div", 0.0, face_z + 0.016, -0.145, 3.85, 0.028, 0.022, mats["RGold"], bevel=0.003)
    make_starburst_3d("GrvP_DivPip", 0.0, face_z + 0.026, -0.145, 0.055, 0.028, 0.026, mats["RGold"], points=4)
    # Warm golden 3D slogan: 把一整面盛夏，只留给您 (crisp zero-bloat bold strokes)
    make_text_3d(
        "GrvP_Slogan", "把一整面盛夏，只留给您", "yaheibd",
        cx=0.0, cy_out=face_z + 0.022, cz_up=-0.345,
        target_w=3.20, target_h=0.20, extrude=0.020, bevel=0.002,
        mat=mats["RGold"], space_char=1.14, offset=0.0
    )
    # Fine architectural English line: PRIVATE HILLSIDE GROVE · RESERVATION PAVILION
    make_text_3d(
        "GrvP_Eng", "PRIVATE HILLSIDE GROVE  ·  RESERVATION PAVILION", "georgia",
        cx=0.0, cy_out=face_z + 0.016, cz_up=-0.565,
        target_w=4.05, target_h=0.105, extrude=0.018, bevel=0.002,
        mat=mats["PMilk"], space_char=1.14, offset=0.002
    )
    # Clone entire front relief cleanly to the back (-Z) so hillside overlook sees upright 3D sign!
    duplicate_to_back(list(bpy.context.scene.objects))
    export_glb("sign_grove_pavilion.glb")


# ==============================================================================
# 23. 翠岭入口 · 山林包场专线 (Mountain Check-In Archway Banner — Double-Sided 3D)
# ==============================================================================
def build_grove_arch():
    mats = reset_scene()
    # Backing teal beam is 5.20 x 1.06 x 0.22 (old PNG quads at +-0.12, size 4.84 x 0.96).
    face_z = 0.144
    make_box("GrvA_Plate", 0.0, 0.130, 0.0, 4.92, 0.028, 0.98, mats["PMilk"], bevel=0.006)
    # Stepped coastal-teal outer bezel + inner brass hairline trim
    fw, fh = 4.78, 0.86
    for sz in (-1, 1):
        make_box(f"GrvA_TealH_{sz}", 0.0, face_z + 0.016, sz * fh * 0.5, fw, 0.034, 0.044, mats["RBlue"], bevel=0.005)
        make_box(f"GrvA_GoldH_{sz}", 0.0, face_z + 0.012, sz * (fh * 0.5 - 0.052), fw - 0.12, 0.024, 0.016, mats["Brass"], bevel=0.002)
    for sx in (-1, 1):
        make_box(f"GrvA_TealV_{sx}", sx * fw * 0.5, face_z + 0.016, 0.0, 0.044, 0.034, fh, mats["RBlue"], bevel=0.005)
        make_box(f"GrvA_GoldV_{sx}", sx * (fw * 0.5 - 0.052), face_z + 0.012, 0.0, 0.016, 0.024, fh - 0.104, mats["Brass"], bevel=0.002)
        for sz in (-1, 1):
            make_cyl(f"GrvA_Bolt_{sx}_{sz}", sx * (fw * 0.5 - 0.10), face_z + 0.018, sz * (fh * 0.5 - 0.10), 0.028, 0.024, mats["Brass"], axis='Y', segs=12)
    # High-contrast deep coastal-teal & brass 3D serif letters on warm ivory tablet
    make_channel_text(
        "GrvA_Title", "翠岭入口 · 山林包场专线", "simsun",
        cx=0.0, cy_back=face_z, cz_up=0.165,
        target_w=4.05, target_h=0.31,
        face_mat=mats["RBlue"], side_mat=mats["Brass"],
        depth=0.058, face_thick=0.018, bevel=0.005, space_char=1.10, offset=0.007
    )
    # Raised 3D coral-red pill badge + brushed gold rim: 今日全山已约满 · 凭证入林
    make_pill_slab("GrvA_Pill", 0.0, face_z + 0.026, -0.20, 2.72, 0.255, 0.048, 0.12, mats["RPunch"], segs=10, bevel=0.006)
    make_pill_ring("GrvA_PillRim", 0.0, face_z + 0.048, -0.20, 2.75, 0.28, 0.13, 0.014, mats["RGold"], segs=10)
    make_text_3d(
        "GrvA_Sub", "今日全山已约满 · 凭证入林", "yaheibd",
        cx=0.0, cy_out=face_z + 0.062, cz_up=-0.20,
        target_w=2.34, target_h=0.145, extrude=0.020, bevel=0.003,
        mat=mats["PMilk"], space_char=1.08, offset=0.002
    )
    for sx in (-1, 1):
        make_box(f"GrvA_Bar_{sx}", sx * 1.78, face_z + 0.014, -0.20, 0.52, 0.022, 0.020, mats["Brass"], bevel=0.003)
        make_starburst_3d(f"GrvA_Dia_{sx}", sx * 1.48, face_z + 0.018, -0.20, 0.048, 0.024, 0.024, mats["RGold"], points=4)
    # Clone front relief cleanly to back (-Z)
    duplicate_to_back(list(bpy.context.scene.objects))
    export_glb("sign_grove_arch.glb")


# ==============================================================================
# 24. 翠岭恒流源头 · 一级循环水闸 (River Source Culvert Headwall Civic Brass Plaque)
# ==============================================================================
def build_grove_culvert():
    mats = reset_scene()
    # Mounted at local cy_out=0.0 (exact old PNG quad plane x=0.315, size 5.00 x 1.12 on 5.20 x 1.24 slab).
    face_z = 0.028
    make_box("GrvC_Plate", 0.0, 0.012, 0.0, 5.06, 0.032, 1.16, mats["RBlue"], bevel=0.006)
    # Heavy cast-brass civic engineering outer frame + inner ivory pinstripe + 4 hex rivets
    fw, fh = 4.90, 1.02
    for sz in (-1, 1):
        make_box(f"GrvC_OutH_{sz}", 0.0, face_z + 0.022, sz * fh * 0.5, fw, 0.046, 0.050, mats["Brass"], bevel=0.006)
        make_box(f"GrvC_InH_{sz}",  0.0, face_z + 0.014, sz * (fh * 0.5 - 0.068), fw - 0.16, 0.028, 0.018, mats["PMilk"], bevel=0.003)
    for sx in (-1, 1):
        make_box(f"GrvC_OutV_{sx}", sx * fw * 0.5, face_z + 0.022, 0.0, 0.050, 0.046, fh, mats["Brass"], bevel=0.006)
        make_box(f"GrvC_InV_{sx}",  sx * (fw * 0.5 - 0.068), face_z + 0.014, 0.0, 0.018, 0.028, fh - 0.136, mats["PMilk"], bevel=0.003)
        for sz in (-1, 1):
            make_cyl(f"GrvC_Riv_{sx}_{sz}", sx * (fw * 0.5 - 0.13), face_z + 0.026, sz * (fh * 0.5 - 0.13), 0.044, 0.036, mats["RGold"], axis='Y', segs=6)
    # Civic hydraulic 3D beveled channel letters: 翠岭恒流源头 · 一级循环水闸
    make_channel_text(
        "GrvC_Title", "翠岭恒流源头 · 一级循环水闸", "simhei",
        cx=0.0, cy_back=face_z, cz_up=0.175,
        target_w=4.30, target_h=0.34,
        face_mat=mats["PMilk"], side_mat=mats["Brass"],
        depth=0.070, face_thick=0.022, bevel=0.006, space_char=1.08, offset=0.004
    )
    # Sculpted triple-wave hydraulic emblem & brass rule at cz = -0.10
    for sx in (-1, 1):
        make_box(f"GrvC_Rule_{sx}", sx * 1.24, face_z + 0.016, -0.095, 1.62, 0.028, 0.022, mats["RGold"], bevel=0.003)
    make_box("GrvC_WaveTop", 0.0, face_z + 0.020, -0.055, 0.58, 0.030, 0.024, mats["Glazed"], bevel=0.004)
    make_box("GrvC_WaveMid", 0.0, face_z + 0.024, -0.095, 0.72, 0.034, 0.026, mats["RGold"],  bevel=0.004)
    make_box("GrvC_WaveBot", 0.0, face_z + 0.020, -0.135, 0.58, 0.030, 0.024, mats["Glazed"], bevel=0.004)
    # Stamped brushed-gold engineering subtitle
    make_text_3d(
        "GrvC_Eng", "CONSTANT-FLOW HEADGATE  ·  SECTOR 01  ·  24H RECIRCULATED", "georgia",
        cx=0.0, cy_out=face_z + 0.018, cz_up=-0.305,
        target_w=4.15, target_h=0.12, extrude=0.020, bevel=0.002,
        mat=mats["RGold"], space_char=1.10, offset=0.002
    )
    export_glb("sign_grove_culvert.glb")


if __name__ == "__main__":
    build_hospital()
    build_casino()
    build_icecream()
    build_candy()
    build_candy_crest()
    build_arcade()
    build_florist()
    build_cafe()
    build_cinema()
    build_screen()
    build_records()
    build_skateshop()
    build_radio()
    build_lodge()
    build_lido()
    build_library()
    build_museum()
    build_matchmaking()
    build_terminal()
    build_band()
    build_ballroom()
    build_laundry()
    build_grove_pavilion()
    build_grove_arch()
    build_grove_culvert()
    print("[DONE] All 25 true-3D sculptural signs exported cleanly!")
