"""
Build all 3D assets and procedural detail textures for the Twin Tower Tape story:
  1. godot/assets/audio_props/west_tower_chamber.glb
     - Hollow octagonal stone resonance shaft (y = -3.15..+24.15m relative to 33.0m)
     - Stone approach bridge from the 33m lift portal to the central octagonal deck
     - Solid miniature-lancet stone parapets matching church_hall_v3
     - Sub-floor well with supporting stone piers & arches + central octagonal plinth
     - Upper octagonal rib vaulting with dim zenith oculus (no sky/void leaks)
  2. godot/assets/audio_props/tower_tape_player.glb
     - Waist-height vintage broadcast/PA cassette deck (damaged but operable)
     - Angled bare cassette bay with dual brass spindles & cracked tilted cover
     - Dual analog VU meters, brass knobs, piano transport keys
     - Upward-angled brass-louvered acoustic horn aimed into the hollow stone shaft
  3. godot/assets/audio_props/tower_cassette.glb
     - Refined vintage cassette (18.6 x 11.8 x 2.2 cm), face toward Godot -Z
     - Vintage blank lined paper label, transparent window, tape packs, screws
     - Separate ReelL / ReelR nodes so Godot can spin them during playback
  4. godot/assets/audio_props/east_cassette_pedestal.glb
     - Carved warm-limestone octagonal pedestal (0.94m tall) for East Tower 66.9m deck
     - Brass angled cradle + cracked open clear plastic case remnant

Run via:
  "E:\\blender-5.3.0-windows-x64\\blender.exe" -b --factory-startup --python-exit-code 1 -P tools/build_tower_story_assets.py
"""

import math
import os
import struct
import zlib
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(ROOT, "godot", "assets", "audio_props")
WORK_DIR = os.path.join(ROOT, "work", "tower_detail_preview")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(WORK_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Coordinate helper: Godot local (gx, gy, gz) -> Blender (bx, by, bz)
# Standard glTF export (export_yup=True) maps Blender (X, Y, Z) -> Godot (X, Z, -Y).
# ---------------------------------------------------------------------------
def g2b(gx, gy, gz):
    return Vector((gx, -gz, gy))


# ---------------------------------------------------------------------------
# Pure-Python + NumPy PNG writer (no Pillow dependency needed)
# ---------------------------------------------------------------------------
def save_png_rgba(path, rgba: np.ndarray):
    """rgba: uint8 array of shape (H, W, 4)."""
    h, w, c = rgba.shape
    assert c == 4 and rgba.dtype == np.uint8

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + rgba[y].tobytes() for y in range(h))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def make_cassette_label_png(path):
    """512x256 aged cream paper cassette label with subtle rules, 'A' mark, and worn corners."""
    w, h = 512, 256
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / w
    v = yy / h

    # Warm aged paper base with subtle fiber grain & vignette
    rng = np.random.default_rng(4217)
    grain = rng.normal(0.0, 0.018, (h, w))
    edge_dist = np.minimum(np.minimum(u, 1.0 - u), np.minimum(v, 1.0 - v))
    vignette = np.clip(edge_dist / 0.14, 0.0, 1.0)
    age = (1.0 - vignette) * 0.11

    r = np.clip(0.90 - age * 0.9 + grain, 0, 1)
    g = np.clip(0.84 - age * 1.15 + grain, 0, 1)
    b = np.clip(0.70 - age * 1.5 + grain, 0, 1)

    # Top heritage accent band (muted vermilion + verdigris teal stripe matching City of Grins)
    band1 = (v >= 0.08) & (v <= 0.16) & (u >= 0.04) & (u <= 0.96)
    r[band1], g[band1], b[band1] = 0.62, 0.22, 0.16
    band2 = (v >= 0.175) & (v <= 0.205) & (u >= 0.04) & (u <= 0.96)
    r[band2], g[band2], b[band2] = 0.14, 0.36, 0.34

    # Faint blank ruled handwriting lines (kept deliberately unlabelled)
    for lv in (0.31, 0.42, 0.53):
        line = (np.abs(v - lv) < 0.0045) & (u >= 0.14) & (u <= 0.92)
        r[line] *= 0.72
        g[line] *= 0.70
        b[line] *= 0.68

    # Side 'A' badge box at left (u in [0.055, 0.12], v in [0.27, 0.55])
    box_border = (
        (((np.abs(u - 0.055) < 0.004) | (np.abs(u - 0.118) < 0.004)) & (v >= 0.28) & (v <= 0.52))
        | (((np.abs(v - 0.28) < 0.008) | (np.abs(v - 0.52) < 0.008)) & (u >= 0.055) & (u <= 0.118))
    )
    r[box_border], g[box_border], b[box_border] = 0.24, 0.19, 0.16

    # Draw crisp geometric 'A' inside badge
    au = (u - 0.0865) / 0.022
    av = (v - 0.31) / 0.17
    in_a = (av >= 0.0) & (av <= 1.0)
    left_leg = in_a & (np.abs(au + av * 0.72) < 0.17)
    right_leg = in_a & (np.abs(au - av * 0.72) < 0.17)
    crossbar = (np.abs(av - 0.66) < 0.09) & (np.abs(au) <= 0.48)
    glyph_a = left_leg | right_leg | crossbar
    r[glyph_a], g[glyph_a], b[glyph_a] = 0.22, 0.17, 0.14

    # Bottom subtle framing stripe around cassette window cutout
    bot_line = (np.abs(v - 0.91) < 0.006) & (u >= 0.04) & (u <= 0.96)
    r[bot_line], g[bot_line], b[bot_line] = 0.28, 0.24, 0.20

    # Slight coffee/age smudge on upper right corner
    smudge = np.exp(-(((u - 0.87) / 0.08) ** 2 + ((v - 0.16) / 0.11) ** 2)) * 0.18
    r = np.clip(r - smudge * 0.45, 0, 1)
    g = np.clip(g - smudge * 0.65, 0, 1)
    b = np.clip(b - smudge * 0.95, 0, 1)

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[..., 0] = (r * 255).astype(np.uint8)
    rgba[..., 1] = (g * 255).astype(np.uint8)
    rgba[..., 2] = (b * 255).astype(np.uint8)
    rgba[..., 3] = 255
    save_png_rgba(path, rgba)


def make_vu_meter_png(path):
    """512x256 warm backlit vintage VU meter dial face."""
    w, h = 512, 256
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / w
    v = yy / h

    # Warm cream-amber dial background with gentle vignette
    dist_c = np.hypot((u - 0.5) * 1.4, (v - 0.55) * 1.2)
    glow = np.clip(1.0 - dist_c * 0.55, 0.45, 1.0)
    r = np.clip(0.95 * glow, 0, 1)
    g = np.clip(0.82 * glow, 0, 1)
    b = np.clip(0.56 * glow, 0, 1)

    # Arc centered below bottom edge: pivot at (0.5, 1.18)
    dx = (u - 0.5) * 2.0  # aspect-adjusted since w=2*h
    dy = 1.18 - v
    rad = np.hypot(dx, dy)
    ang = np.arctan2(dx, dy)  # 0 is straight up, -0.68..+0.68 rad

    # Main scale arc (black left, red right overload zone)
    arc = (np.abs(rad - 0.86) < 0.012) & (ang >= -0.62) & (ang <= 0.62)
    red_zone = arc & (ang >= 0.22)
    blk_zone = arc & (ang < 0.22)
    r[blk_zone], g[blk_zone], b[blk_zone] = 0.15, 0.12, 0.10
    r[red_zone], g[red_zone], b[red_zone] = 0.72, 0.14, 0.10

    # Thicker red overload bar
    red_bar = (rad >= 0.855) & (rad <= 0.90) & (ang >= 0.22) & (ang <= 0.62)
    r[red_bar], g[red_bar], b[red_bar] = 0.74, 0.15, 0.11

    # Tick marks
    for i in range(13):
        ta = -0.62 + i * (1.24 / 12.0)
        major = (i % 2 == 0)
        r_lo = 0.77 if major else 0.80
        r_hi = 0.86
        tick = (np.abs(ang - ta) < (0.0085 if major else 0.0055)) & (rad >= r_lo) & (rad <= r_hi)
        if ta >= 0.22:
            r[tick], g[tick], b[tick] = 0.72, 0.14, 0.10
        else:
            r[tick], g[tick], b[tick] = 0.15, 0.12, 0.10

    # Resting needle tilted far left (damaged/unpowered feel)
    needle_ang = -0.51
    needle = (np.abs(ang - needle_ang) < 0.009) & (rad >= 0.15) & (rad <= 0.93)
    r[needle], g[needle], b[needle] = 0.12, 0.10, 0.09

    # Subtle dark bezel border
    border = (u < 0.03) | (u > 0.97) | (v < 0.05) | (v > 0.95)
    r[border] *= 0.35
    g[border] *= 0.35
    b[border] *= 0.35

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[..., 0] = (r * 255).astype(np.uint8)
    rgba[..., 1] = (g * 255).astype(np.uint8)
    rgba[..., 2] = (b * 255).astype(np.uint8)
    rgba[..., 3] = 255
    save_png_rgba(path, rgba)


# ---------------------------------------------------------------------------
# Blender material library (meaningful names mapped cleanly in Godot too)
# ---------------------------------------------------------------------------
def make_materials(label_png, vu_png):
    mats = {}

    def pbr(name, color, metallic=0.0, roughness=0.65, emission=None, em_strength=0.0, alpha=1.0, img_path=None):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if alpha < 0.999:
            bsdf.inputs["Alpha"].default_value = alpha
            mat.blend_method = "BLEND"
        if emission is not None and em_strength > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = em_strength
        if img_path and os.path.exists(img_path):
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(img_path, check_existing=True)
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        mats[name] = mat
        return mat

    # Architectural materials (Godot overrides with church_hall_v3 PBR texture sets)
    pbr("MAT_Limestone", (0.80, 0.78, 0.72), 0.0, 0.86)
    pbr("MAT_HonedStone", (0.84, 0.82, 0.77), 0.0, 0.52)
    pbr("MAT_DarkStone", (0.46, 0.45, 0.42), 0.0, 0.88)
    pbr("MAT_Verde", (0.09, 0.28, 0.25), 0.06, 0.44)
    pbr("MAT_Oak", (0.30, 0.16, 0.09), 0.02, 0.58)
    pbr("MAT_Brass", (0.76, 0.56, 0.26), 0.82, 0.30)
    pbr("MAT_Bronze", (0.28, 0.22, 0.15), 0.72, 0.42)
    pbr("MAT_Iron", (0.22, 0.23, 0.24), 0.78, 0.42)
    pbr("MAT_Gunmetal", (0.14, 0.15, 0.16), 0.65, 0.36)
    pbr("MAT_Rubber", (0.06, 0.06, 0.065), 0.05, 0.72)
    pbr("MAT_DarkCore", (0.04, 0.04, 0.045), 0.15, 0.65)
    pbr("MAT_FabricGrille", (0.10, 0.09, 0.08), 0.0, 0.92)
    pbr("MAT_AmberLED", (0.95, 0.56, 0.18), 0.0, 0.25, (1.0, 0.58, 0.20), 1.6)
    pbr("MAT_SkyShaftGlow", (0.58, 0.68, 0.78), 0.0, 0.80, (0.52, 0.64, 0.78), 0.45)

    # Prop-specific materials
    pbr("MAT_CassetteShell", (0.085, 0.088, 0.095), 0.08, 0.38)
    pbr("MAT_CassetteLabel", (0.90, 0.84, 0.70), 0.0, 0.72, img_path=label_png)
    pbr("MAT_CassettePaper", (0.87, 0.81, 0.67), 0.0, 0.76)
    pbr("MAT_CassetteWindow", (0.65, 0.70, 0.72), 0.05, 0.14, alpha=0.28)
    pbr("MAT_CassetteTape", (0.14, 0.075, 0.045), 0.18, 0.36)
    pbr("MAT_CassetteHub", (0.88, 0.84, 0.74), 0.05, 0.42)
    pbr("MAT_CrackedGlass", (0.76, 0.80, 0.82), 0.04, 0.16, alpha=0.34)
    pbr("MAT_MeterFace", (0.95, 0.84, 0.60), 0.0, 0.38, (0.95, 0.76, 0.42), 0.45, img_path=vu_png)

    return mats


# ---------------------------------------------------------------------------
# Mesh construction helpers (bmesh with clean normals & box UVs)
# ---------------------------------------------------------------------------
class Builder:
    def __init__(self, collection, mats):
        self.col = collection
        self.mats = mats

    def _new_obj(self, name, bm, mat_name, parent=None, bevel_w=0.0, bevel_seg=1, smooth=False, box_uv=True, uv_scale=0.5):
        if bevel_w > 0.0:
            bmesh.ops.bevel(
                bm,
                geom=list(bm.edges),
                offset=bevel_w,
                segments=bevel_seg,
                affect="EDGES",
                clamp_overlap=True,
            )
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if box_uv:
            uv_layer = bm.loops.layers.uv.verify()
            for f in bm.faces:
                n = f.normal
                ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
                for l in f.loops:
                    co = l.vert.co
                    if az >= ax and az >= ay:
                        l[uv_layer].uv = (co.x * uv_scale, co.y * uv_scale)
                    elif ax >= ay:
                        l[uv_layer].uv = (co.y * uv_scale, co.z * uv_scale)
                    else:
                        l[uv_layer].uv = (co.x * uv_scale, co.z * uv_scale)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        if smooth:
            mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        if mat_name:
            mesh.materials.append(self.mats[mat_name])
        obj = bpy.data.objects.new(name, mesh)
        self.col.objects.link(obj)
        if parent:
            obj.parent = parent
        return obj

    def box(self, name, gpos, gsize, mat_name, parent=None, rot_euler=(0, 0, 0), bevel_w=0.0, uv_scale=0.5):
        """gpos=(gx,gy,gz) center in Godot coords, gsize=(sx,sy,sz) in Godot axes."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        sx, sy, sz = gsize
        # In Blender: X=sx, Y=sz, Z=sy
        bmesh.ops.scale(bm, vec=(sx, sz, sy), verts=bm.verts)
        if rot_euler != (0, 0, 0):
            # rot_euler given as (rx, ry, rz) in Blender radians
            bmesh.ops.rotate(bm, matrix=Euler(rot_euler, "XYZ").to_matrix(), verts=bm.verts)
        bmesh.ops.translate(bm, vec=g2b(*gpos), verts=bm.verts)
        return self._new_obj(name, bm, mat_name, parent=parent, bevel_w=bevel_w, uv_scale=uv_scale)

    def prism_oct(self, name, gpos, apothem, height, mat_name, parent=None, sides=8, phase=math.pi / 8.0, bevel_w=0.0, smooth=False, uv_scale=0.5):
        """Regular polygon prism centered at gpos (gx, gy_center, gz). apothem = flat-to-center distance."""
        bm = bmesh.new()
        r = apothem / math.cos(math.pi / sides)
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=sides,
            radius1=r,
            radius2=r,
            depth=height,
        )
        if phase != 0.0:
            bmesh.ops.rotate(bm, matrix=Matrix.Rotation(phase, 3, "Z"), verts=bm.verts)
        bmesh.ops.translate(bm, vec=g2b(*gpos), verts=bm.verts)
        return self._new_obj(name, bm, mat_name, parent=parent, bevel_w=bevel_w, smooth=smooth, uv_scale=uv_scale)

    def cylinder(self, name, gpos, r1, r2, height, mat_name, parent=None, segs=24, axis="Y", rot_euler=(0, 0, 0), bevel_w=0.0, smooth=True, uv_scale=0.5):
        """axis in Godot coordinates: 'Y' (vertical), 'X', or 'Z'."""
        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=segs,
            radius1=r1,
            radius2=r2,
            depth=height,
        )
        if axis == "X":
            bmesh.ops.rotate(bm, matrix=Matrix.Rotation(math.pi / 2.0, 3, "Y"), verts=bm.verts)
        elif axis == "Z":
            bmesh.ops.rotate(bm, matrix=Matrix.Rotation(math.pi / 2.0, 3, "X"), verts=bm.verts)
        if rot_euler != (0, 0, 0):
            bmesh.ops.rotate(bm, matrix=Euler(rot_euler, "XYZ").to_matrix(), verts=bm.verts)
        bmesh.ops.translate(bm, vec=g2b(*gpos), verts=bm.verts)
        return self._new_obj(name, bm, mat_name, parent=parent, bevel_w=bevel_w, smooth=smooth, uv_scale=uv_scale)

    def ring_oct(self, name, gpos_center, r_in, r_out, height, mat_name, parent=None, sides=8, phase=math.pi / 8.0, uv_scale=0.5, north_notch_half_x=0.0):
        """Hollow octagonal ring with optional rectangular cutout on the north (+Y Blender / -Z Godot) face
        so the lift shaft remains 100% unobstructed."""
        bm = bmesh.new()
        ri = r_in / math.cos(math.pi / sides)
        ro = r_out / math.cos(math.pi / sides)
        hz = height * 0.5
        inner_bot, inner_top, outer_bot, outer_top = [], [], [], []
        for i in range(sides):
            a = phase + i * 2.0 * math.pi / sides
            ca, sa = math.cos(a), math.sin(a)
            inner_bot.append(bm.verts.new((ri * ca, ri * sa, -hz)))
            inner_top.append(bm.verts.new((ri * ca, ri * sa, +hz)))
            outer_bot.append(bm.verts.new((ro * ca, ro * sa, -hz)))
            outer_top.append(bm.verts.new((ro * ca, ro * sa, +hz)))

        def add_quad_segment(p0_in, p1_in, p0_out, p1_out):
            ib0 = bm.verts.new((p0_in[0], p0_in[1], -hz))
            it0 = bm.verts.new((p0_in[0], p0_in[1], +hz))
            ib1 = bm.verts.new((p1_in[0], p1_in[1], -hz))
            it1 = bm.verts.new((p1_in[0], p1_in[1], +hz))
            ob0 = bm.verts.new((p0_out[0], p0_out[1], -hz))
            ot0 = bm.verts.new((p0_out[0], p0_out[1], +hz))
            ob1 = bm.verts.new((p1_out[0], p1_out[1], -hz))
            ot1 = bm.verts.new((p1_out[0], p1_out[1], +hz))
            bm.faces.new((ib0, it0, it1, ib1))
            bm.faces.new((ob0, ob1, ot1, ot0))
            bm.faces.new((it0, ot0, ot1, it1))
            bm.faces.new((ib0, ib1, ob1, ob0))
            bm.faces.new((ib0, ob0, ot0, it0))
            bm.faces.new((ib1, it1, ot1, ob1))

        for i in range(sides):
            j = (i + 1) % sides
            # With sides=8, phase=pi/8: edge i=1 connects angle 3*pi/8 (+x,+y) to 5*pi/8 (-x,+y), i.e. the north wall!
            if north_notch_half_x > 0.0 and sides == 8 and i == 1:
                x_in = r_in * math.tan(math.pi / 8.0)
                x_out = r_out * math.tan(math.pi / 8.0)
                # Right wing (+X: notch..x_in) & Left wing (-X: -x_in..-notch)
                if x_in > north_notch_half_x + 0.01:
                    add_quad_segment((x_in, r_in), (north_notch_half_x, r_in), (x_out, r_out), (north_notch_half_x, r_out))
                    add_quad_segment((-north_notch_half_x, r_in), (-x_in, r_in), (-north_notch_half_x, r_out), (-x_out, r_out))
                continue
            bm.faces.new((inner_bot[i], inner_top[i], inner_top[j], inner_bot[j]))
            bm.faces.new((outer_bot[i], outer_bot[j], outer_top[j], outer_top[i]))
            bm.faces.new((inner_top[i], outer_top[i], outer_top[j], inner_top[j]))
            bm.faces.new((inner_bot[i], inner_bot[j], outer_bot[j], outer_bot[i]))

        # Remove unused vertices if edge 1 was skipped
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bmesh.ops.translate(bm, vec=g2b(*gpos_center), verts=bm.verts)
        return self._new_obj(name, bm, mat_name, parent=parent, uv_scale=uv_scale)

    def notched_oct_slab(self, name, gpos_center, apothem, height, mat_name, parent=None, notch_half_x=2.62, notch_south_z=2.39, inner_hole_apothem=0.0, uv_scale=0.35):
        """Horizontal octagonal floor or ceiling slab that cleanly cuts out the lift shaft footprint
        (|gx| < notch_half_x and gz < notch_south_z). Optional central octagonal hole."""
        cx, cy, cz = gpos_center
        bm = bmesh.new()
        r = apothem / math.cos(math.pi / 8.0)
        hz = height * 0.5
        # Build polygon in Blender XY relative to (0, -cz); north lift notch sits at y > (cz - notch_south_z)
        notch_by = cz - notch_south_z  # e.g. 8.375 - 2.39 = 5.985 in local XY
        # Outer 8 corners ordered CCW starting at angle pi/8:
        # 0:(+r*cos22.5, +r*sin22.5), 1:(+r*sin22.5, +r*cos22.5)=NE, 2:(-r*sin22.5, +r*cos22.5)=NW, ...
        pts = []
        for i in range(8):
            a = math.pi / 8.0 + i * math.pi / 4.0
            pts.append((r * math.cos(a), r * math.sin(a)))
        # Insert U-shaped notch along the north edge between pts[1] (NE) and pts[2] (NW)
        nx = notch_half_x
        outer_2d = [
            pts[0],
            pts[1],
            (nx, pts[1][1]),
            (nx, notch_by),
            (-nx, notch_by),
            (-nx, pts[2][1]),
            pts[2],
            pts[3],
            pts[4],
            pts[5],
            pts[6],
            pts[7],
        ]

        if inner_hole_apothem <= 0.0:
            # Solid notched slab via fan/earcut using Blender's contextual create + extrude
            bot_verts = [bm.verts.new((px, py, -hz)) for px, py in outer_2d]
            f_bot = bm.faces.new(bot_verts)
            bmesh.ops.triangulate(bm, faces=[f_bot])
            ret = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
            top_verts = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
            bmesh.ops.translate(bm, vec=(0, 0, height), verts=top_verts)
        else:
            # Notched outer octagon with an octagonal oculus hole in the center:
            # build as 8 radial sectors, clipping the north sector (i=1) at notch_by!
            ri = inner_hole_apothem / math.cos(math.pi / 8.0)
            in_pts = [(ri * math.cos(math.pi / 8.0 + i * math.pi / 4.0), ri * math.sin(math.pi / 8.0 + i * math.pi / 4.0)) for i in range(8)]

            def add_prism_poly(poly_2d):
                vs = [bm.verts.new((px, py, -hz)) for px, py in poly_2d]
                f = bm.faces.new(vs)
                tris = bmesh.ops.triangulate(bm, faces=[f])["faces"]
                ret = bmesh.ops.extrude_face_region(bm, geom=tris)
                tvs = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
                bmesh.ops.translate(bm, vec=(0, 0, height), verts=tvs)

            for i in range(8):
                j = (i + 1) % 8
                if i == 1:
                    # North sector split around the lift shaft footprint:
                    # 1) South strip between oculus north edge and lift front wall (y = notch_by)
                    add_prism_poly([in_pts[1], (nx, notch_by), (-nx, notch_by), in_pts[2]])
                    # 2) East wing beside lift shaft (+nx .. pts[1].x)
                    if pts[1][0] > nx + 0.01:
                        add_prism_poly([in_pts[1], pts[1], (nx, pts[1][1]), (nx, notch_by)])
                    # 3) West wing beside lift shaft (-pts[1].x .. -nx)
                    if -pts[2][0] > nx + 0.01:
                        add_prism_poly([(-nx, notch_by), (-nx, pts[2][1]), pts[2], in_pts[2]])
                else:
                    add_prism_poly([in_pts[i], pts[i], pts[j], in_pts[j]])

        bmesh.ops.translate(bm, vec=g2b(cx, cy, cz), verts=bm.verts)
        return self._new_obj(name, bm, mat_name, parent=parent, uv_scale=uv_scale)

    def textured_quad(self, name, gpos, width, height, mat_name, parent=None, rot_euler=(0, 0, 0), face_minus_z=True):
        """Single crisp UV-mapped quad [0..1] facing Godot -Z (Blender +Y) by default."""
        bm = bmesh.new()
        hw, hh = width * 0.5, height * 0.5
        if face_minus_z:
            # Facing Blender +Y -> Godot -Z. Viewer standing at Godot -Z looking +Z
            # sees +X on their LEFT and -X on their RIGHT, so v1(+hw) maps to u=0.
            v0 = bm.verts.new((-hw, 0, -hh))
            v1 = bm.verts.new((+hw, 0, -hh))
            v2 = bm.verts.new((+hw, 0, +hh))
            v3 = bm.verts.new((-hw, 0, +hh))
            f = bm.faces.new((v1, v0, v3, v2))
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        else:
            v0 = bm.verts.new((-hw, 0, -hh))
            v1 = bm.verts.new((+hw, 0, -hh))
            v2 = bm.verts.new((+hw, 0, +hh))
            v3 = bm.verts.new((-hw, 0, +hh))
            f = bm.faces.new((v0, v1, v2, v3))
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        uv_layer = bm.loops.layers.uv.verify()
        for loop, uv in zip(f.loops, uvs):
            loop[uv_layer].uv = uv
        if rot_euler != (0, 0, 0):
            bmesh.ops.rotate(bm, matrix=Euler(rot_euler, "XYZ").to_matrix(), verts=bm.verts)
        bmesh.ops.translate(bm, vec=g2b(*gpos), verts=bm.verts)
        return self._new_obj(name, bm, mat_name, parent=parent, box_uv=False)


# ---------------------------------------------------------------------------
# 1. WEST TOWER 33m HOLLOW OCTAGONAL STONE RESONANCE CHAMBER (Option 1A)
# ---------------------------------------------------------------------------
def build_west_chamber(mats):
    col = bpy.data.collections.new("WestTowerChamber")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("WestChamberRoot", None)
    col.objects.link(root)
    b = Builder(col, mats)

    # Geometry constants in Godot local space relative to WestTower (0, 33.0, 0)
    AXIS_Z = 8.375         # True center of WestStone octagonal tower (58.175 - 49.80)
    SHAFT_APOTHEM = 8.40   # Well inside WestStone inner radius (11.65m)
    SHAFT_OUTER = 8.90     # Outer shell thickness 0.50m -> vertex R=9.63m << 11.65m
    WELL_BOT = -3.12       # 33.0 - 3.12 = 29.88m > WestAbutment top (29.62m)
    WELL_TOP = 24.10       # 33.0 + 24.10 = 57.10m < Lookout bottom (57.49m)
    SHAFT_H = WELL_TOP - WELL_BOT
    SHAFT_MID_Y = (WELL_BOT + WELL_TOP) * 0.5

    # A. Main hollow octagonal stone tower wall (full height 27.22m), cleanly notched at |gx| < 2.60 for the lift shaft!
    LIFT_CLEAR_X = 2.60
    LIFT_CLEAR_Z = 2.38
    b.ring_oct("ShaftWallMain", (0, SHAFT_MID_Y, AXIS_Z), SHAFT_APOTHEM, SHAFT_OUTER, SHAFT_H, "MAT_Limestone", root, uv_scale=0.35, north_notch_half_x=LIFT_CLEAR_X)

    # Solid well bottom floor (notched cleanly around the lift shaft footprint so the lift rises unobstructed!)
    b.notched_oct_slab("WellFloorBase", (0, WELL_BOT - 0.14, AXIS_Z), SHAFT_OUTER, 0.28, "MAT_DarkStone", root, notch_half_x=LIFT_CLEAR_X, notch_south_z=LIFT_CLEAR_Z, uv_scale=0.32)
    b.prism_oct("WellCenterStep1", (0, WELL_BOT + 0.14, AXIS_Z), 4.60, 0.28, "MAT_Limestone", root, uv_scale=0.40)
    b.prism_oct("WellCenterStep2", (0, WELL_BOT + 0.36, AXIS_Z), 3.65, 0.22, "MAT_HonedStone", root, uv_scale=0.45)

    # B. 8 full-height clustered corner stone shafts + collar bands
    corner_r = SHAFT_APOTHEM / math.cos(math.pi / 8.0) - 0.18
    for i in range(8):
        ang = math.pi / 8.0 + i * math.pi / 4.0
        # Blender angle around center (0, -AXIS_Z) -> Godot (x = r*cos, z = AXIS_Z - r*sin)
        gx = corner_r * math.cos(ang)
        gz = AXIS_Z - corner_r * math.sin(ang)
        b.cylinder(f"CornerPier_{i}", (gx, SHAFT_MID_Y, gz), 0.34, 0.34, SHAFT_H - 0.1, "MAT_Limestone", root, segs=12, smooth=True, uv_scale=0.4)
        # Flanking slender colonnettes
        for side_ang in (-0.042, 0.042):
            sx = (corner_r + 0.08) * math.cos(ang + side_ang)
            sz = AXIS_Z - (corner_r + 0.08) * math.sin(ang + side_ang)
            b.cylinder(f"CornerColonnette_{i}_{1 if side_ang > 0 else 0}", (sx, SHAFT_MID_Y, sz), 0.14, 0.14, SHAFT_H - 0.2, "MAT_HonedStone", root, segs=10, smooth=True, uv_scale=0.5)
        # Molded rings at tier cornices
        for tier_y in (-0.12, 6.80, 14.20, 21.00):
            b.cylinder(f"PierCollar_{i}_{int(tier_y)}", (gx, tier_y, gz), 0.45, 0.45, 0.34, "MAT_HonedStone", root, segs=12, smooth=False, uv_scale=0.5)

    # C. Horizontal molded stone cornices + verdigris bands + brass inlays at 4 heights (notched cleanly at lift shaft!)
    for idx, tier_y in enumerate((-0.24, 6.80, 14.20, 21.00)):
        b.ring_oct(f"CorniceStoneLo_{idx}", (0, tier_y - 0.16, AXIS_Z), SHAFT_APOTHEM - 0.28, SHAFT_APOTHEM + 0.06, 0.22, "MAT_HonedStone", root, uv_scale=0.45, north_notch_half_x=LIFT_CLEAR_X)
        b.ring_oct(f"CorniceVerde_{idx}", (0, tier_y + 0.02, AXIS_Z), SHAFT_APOTHEM - 0.20, SHAFT_APOTHEM + 0.06, 0.16, "MAT_Verde", root, uv_scale=0.55, north_notch_half_x=LIFT_CLEAR_X)
        b.ring_oct(f"CorniceStoneHi_{idx}", (0, tier_y + 0.20, AXIS_Z), SHAFT_APOTHEM - 0.32, SHAFT_APOTHEM + 0.06, 0.22, "MAT_Limestone", root, uv_scale=0.45, north_notch_half_x=LIFT_CLEAR_X)
        b.ring_oct(f"CorniceBrass_{idx}", (0, tier_y + 0.02, AXIS_Z), SHAFT_APOTHEM - 0.23, SHAFT_APOTHEM - 0.19, 0.045, "MAT_Brass", root, uv_scale=1.0, north_notch_half_x=LIFT_CLEAR_X)

    # D. Vertical blind lancet ribs on the 7 unobstructed octagonal walls (skip i=2 which is north/-Z lift buttress)
    # Face normals of prism_oct (phase=pi/8) point along i * pi/4 in Blender XY:
    #   i=0: +X, i=1: +X/+Y (-Z), i=2: +Y (Godot -Z, lift shaft!), i=3: -X/+Y, i=4: -X, i=5: -X/-Y (+Z), i=6: -Y (+Z south), i=7: +X/-Y
    for face_i in (0, 1, 3, 4, 5, 6, 7):
        ang = face_i * math.pi / 4.0
        nx, ny = math.cos(ang), math.sin(ang)  # outward normal in Blender XY
        tx, ty = -ny, nx                       # tangent along wall
        for tier_i, (y0, y1) in enumerate(((0.15, 6.45), (7.25, 13.85), (14.65, 20.65))):
            h_panel = y1 - y0
            ym = (y0 + y1) * 0.5
            # 3 slender vertical pilaster ribs dividing each wall into paired tall lancets
            for off in (-2.05, 0.0, 2.05):
                bx = (SHAFT_APOTHEM - 0.14) * nx + off * tx
                by = -AXIS_Z + (SHAFT_APOTHEM - 0.14) * ny + off * ty
                gx, gz = bx, -by
                b.box(
                    f"WallRib_{face_i}_{tier_i}_{off:.1f}",
                    (gx, ym, gz),
                    (0.28, h_panel, 0.24),
                    "MAT_Limestone",
                    root,
                    rot_euler=(0.0, 0.0, ang + math.pi / 2.0),
                    bevel_w=0.02,
                    uv_scale=0.45,
                )
            # Twin pointed-arch tympanum lintels (upward Gothic chevron stone ribs ^ at top of each lancet)
            for lancet_c in (-1.025, 1.025):
                for side_s in (-1.0, 1.0):
                    bx = (SHAFT_APOTHEM - 0.14) * nx + (lancet_c + side_s * 0.48) * tx
                    by = -AXIS_Z + (SHAFT_APOTHEM - 0.14) * ny + (lancet_c + side_s * 0.48) * ty
                    bm = bmesh.new()
                    bmesh.ops.create_cube(bm, size=1.0)
                    bmesh.ops.scale(bm, vec=(1.14, 0.22, 0.18), verts=bm.verts)
                    bmesh.ops.rotate(bm, matrix=Matrix.Rotation(+side_s * 0.54, 3, "Y"), verts=bm.verts)
                    bmesh.ops.rotate(bm, matrix=Matrix.Rotation(ang + math.pi / 2.0, 3, "Z"), verts=bm.verts)
                    bmesh.ops.translate(bm, vec=Vector((bx, by, y1 - 0.44)), verts=bm.verts)
                    b._new_obj(f"LancetArch_{face_i}_{tier_i}_{lancet_c:.1f}_{int(side_s)}", bm, "MAT_HonedStone", root, bevel_w=0.015, uv_scale=0.5)
            # Subtle recessed verdigris blind panel accent inside each lancet head on upper tiers
            if tier_i >= 1:
                for lancet_c in (-1.025, 1.025):
                    bx = (SHAFT_APOTHEM - 0.03) * nx + lancet_c * tx
                    by = -AXIS_Z + (SHAFT_APOTHEM - 0.03) * ny + lancet_c * ty
                    b.box(
                        f"LancetInset_{face_i}_{tier_i}_{lancet_c:.1f}",
                        (bx, y1 - 1.15, -by),
                        (1.42, 1.10, 0.08),
                        "MAT_Verde",
                        root,
                        rot_euler=(0.0, 0.0, ang + math.pi / 2.0),
                        uv_scale=0.6,
                    )

    # E. Upper octagonal ribbed vault convergence & zenith acoustic oculus (gy = 21.15 .. 24.10)
    # 8 heavy stone ribs converging from corner piers (r=8.9m, y=21.15) to oculus ring (r=2.1m, y=23.65)
    for i in range(8):
        ang = math.pi / 8.0 + i * math.pi / 4.0
        p0 = Vector((corner_r * math.cos(ang), -AXIS_Z + corner_r * math.sin(ang), 21.15))
        p1 = Vector((2.15 * math.cos(ang), -AXIS_Z + 2.15 * math.sin(ang), 23.65))
        mid = (p0 + p1) * 0.5
        d = p1 - p0
        length = d.length
        horiz = math.hypot(d.x, d.y)
        pitch = math.atan2(d.z, horiz)
        yaw = math.atan2(d.y, d.x)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(length + 0.25, 0.42, 0.48), verts=bm.verts)
        bmesh.ops.rotate(bm, matrix=Matrix.Rotation(-pitch, 3, "Y"), verts=bm.verts)
        bmesh.ops.rotate(bm, matrix=Matrix.Rotation(yaw, 3, "Z"), verts=bm.verts)
        bmesh.ops.translate(bm, vec=mid, verts=bm.verts)
        b._new_obj(f"VaultRib_{i}", bm, "MAT_Limestone", root, bevel_w=0.03, uv_scale=0.4)

    # Vault ceiling shell (solid closed cap above 23.75 with a central recessed glowing oculus ring, notched around lift shaft!)
    b.notched_oct_slab("VaultCeilingRing", (0, 23.82, AXIS_Z), SHAFT_OUTER, 0.42, "MAT_Limestone", root, notch_half_x=LIFT_CLEAR_X, notch_south_z=LIFT_CLEAR_Z, inner_hole_apothem=2.05, uv_scale=0.35)
    b.ring_oct("OculusTrimStone", (0, 23.58, AXIS_Z), 1.92, 2.35, 0.34, "MAT_HonedStone", root, uv_scale=0.5)
    b.ring_oct("OculusTrimBrass", (0, 23.42, AXIS_Z), 1.98, 2.12, 0.08, "MAT_Brass", root, uv_scale=0.8)
    # Dark closed cap above oculus so absolutely zero exterior void can ever bleed through
    b.prism_oct("OculusTopCap", (0, 24.06, AXIS_Z), 2.40, 0.14, "MAT_DarkStone", root, uv_scale=0.5)
    # Dim cool zenith skylight slit ring tucked inside the oculus recess
    b.ring_oct("OculusSkyGlowRing", (0, 23.86, AXIS_Z), 1.98, 2.12, 0.24, "MAT_SkyShaftGlow", root, uv_scale=0.5)

    # Vertical framing piers strictly outside |gx| >= 2.60 where the lift shaft emerges from the north octagonal wall
    for hand in (-1.0, 1.0):
        b.box(f"LiftButtressCorner_{1 if hand > 0 else 0}", (hand * 2.78, SHAFT_MID_Y, 2.26), (0.36, SHAFT_H - 0.1, 0.56), "MAT_Limestone", root, bevel_w=0.025, uv_scale=0.4)
        b.box(f"LiftButtressFlank_{1 if hand > 0 else 0}", (hand * 2.78, SHAFT_MID_Y, 1.15), (0.36, SHAFT_H - 0.1, 2.38), "MAT_Limestone", root, uv_scale=0.4)

    # F. Walkable approach bridge + central octagonal deck (exact floor surface at gy = 0.000)
    # Central octagonal deck: apothem = 4.30m -> north edge exactly at gz = AXIS_Z - 4.30 = 4.075,
    # and its two north parapet corners align cleanly at gx = +-1.731 with the lift Landing (+-1.738)!
    DECK_APOTHEM = 4.30
    BRIDGE_Z0 = 3.20
    BRIDGE_Z1 = AXIS_Z - DECK_APOTHEM  # 4.075m, zero coplanar overlap with CentralDeckTop
    BRIDGE_HALF_W = 1.85

    # Side shoulders beside Landing (gz 2.40..3.20, |gx| 1.745..1.85) so no gap next to portal
    for hand in (-1.0, 1.0):
        b.box(f"BridgeLandingShoulder_{1 if hand > 0 else 0}", (hand * 1.80, -0.13, 2.80), (0.12, 0.26, 0.80), "MAT_HonedStone", root, bevel_w=0.008, uv_scale=0.5)

    # Main bridge deck slab (top exactly y = 0.000, bottom y = -0.34, zero overlap with Landing or Deck)
    b.box("BridgeDeckSlab", (0, -0.17, (BRIDGE_Z0 + BRIDGE_Z1) * 0.5), (BRIDGE_HALF_W * 2.0, 0.34, BRIDGE_Z1 - BRIDGE_Z0), "MAT_HonedStone", root, bevel_w=0.010, uv_scale=0.45)
    # Recessed structural under-beam strictly outside the lift shaft front wall (gz >= 2.40)
    b.box("BridgeUnderBeam", (0, -0.46, 3.42), (3.55, 0.56, 2.00), "MAT_Limestone", root, bevel_w=0.02, uv_scale=0.4)

    # Supporting twin stone piers under bridge
    for hand in (-1.0, 1.0):
        b.box(f"BridgeSupportPier_{1 if hand > 0 else 0}", (hand * 1.38, (WELL_BOT - 0.35) * 0.5, 3.30), (0.54, abs(WELL_BOT) - 0.32, 0.58), "MAT_Limestone", root, bevel_w=0.02, uv_scale=0.45)

    # Central octagonal deck (apothem = 4.30m, diameter 8.60m, top surface gy = 0.000)
    b.prism_oct("CentralDeckTop", (0, -0.17, AXIS_Z), DECK_APOTHEM, 0.34, "MAT_HonedStone", root, bevel_w=0.014, uv_scale=0.45)
    b.prism_oct("CentralDeckSoffit", (0, -0.46, AXIS_Z), DECK_APOTHEM - 0.18, 0.26, "MAT_Limestone", root, bevel_w=0.02, uv_scale=0.4)

    # 4 heavy octagonal support piers descending from central deck to well floor
    for i in range(4):
        ang = math.pi / 4.0 + i * math.pi / 2.0
        px = 2.85 * math.cos(ang)
        pz = AXIS_Z - 2.85 * math.sin(ang)
        b.prism_oct(f"DeckPier_{i}", (px, (WELL_BOT - 0.45) * 0.5, pz), 0.40, abs(WELL_BOT) - 0.38, "MAT_Limestone", root, bevel_w=0.018, uv_scale=0.45)
        b.prism_oct(f"DeckPierCap_{i}", (px, -0.58, pz), 0.52, 0.24, "MAT_HonedStone", root, bevel_w=0.015, uv_scale=0.5)

    # Subtle inlaid floor bands (raised 4mm with bevel so zero z-fighting, walkable flat)
    for hand in (-1.0, 1.0):
        b.box(f"BridgeInlayVerde_{1 if hand > 0 else 0}", (hand * 1.32, 0.003, (BRIDGE_Z0 + BRIDGE_Z1) * 0.5), (0.14, 0.006, BRIDGE_Z1 - BRIDGE_Z0 - 0.02), "MAT_Verde", root, uv_scale=0.7)
    b.ring_oct("DeckInlayVerde", (0, 0.003, AXIS_Z), 3.28, 3.48, 0.006, "MAT_Verde", root, uv_scale=0.6)
    b.ring_oct("DeckInlayBrass", (0, 0.004, AXIS_Z), 2.10, 2.18, 0.008, "MAT_Brass", root, uv_scale=1.0)

    # G. Solid church-style miniature-lancet stone parapets (height = 1.12m)
    # 1) Bridge side parapets aligned seamlessly to north corners of the octagon (gx = +-1.731, gz 2.38..4.195)
    parapet_apothem = DECK_APOTHEM - 0.12  # 4.18m
    north_corner_x = parapet_apothem * math.tan(math.pi / 8.0)  # 1.7314m
    north_corner_z = AXIS_Z - parapet_apothem                   # 4.195m
    for hand in (-1.0, 1.0):
        s_tag = "R" if hand > 0 else "L"
        px = hand * north_corner_x
        z_mid = (2.40 + north_corner_z) * 0.5
        z_len = north_corner_z - 2.40
        b.box(f"BridgeParapetBase_{s_tag}", (px, 0.11, z_mid), (0.28, 0.22, z_len), "MAT_Limestone", root, bevel_w=0.012, uv_scale=0.5)
        b.box(f"BridgeParapetWall_{s_tag}", (px, 0.58, z_mid), (0.22, 0.74, z_len), "MAT_Limestone", root, bevel_w=0.01, uv_scale=0.5)
        b.box(f"BridgeParapetVerde_{s_tag}", (px, 0.98, z_mid), (0.24, 0.08, z_len), "MAT_Verde", root, uv_scale=0.6)
        b.box(f"BridgeParapetCap_{s_tag}", (px, 1.07, z_mid), (0.32, 0.11, z_len), "MAT_HonedStone", root, bevel_w=0.015, uv_scale=0.5)
        for mz in (2.85, 3.45, 3.92):
            b.box(f"BridgeMullion_{s_tag}_{mz:.2f}", (px - hand * 0.115, 0.58, mz), (0.04, 0.70, 0.09), "MAT_HonedStone", root, bevel_w=0.006, uv_scale=0.6)
        # Return end newel post beside portal jamb (closes diagonal gap cleanly, strictly gz >= 2.39)
        b.box(f"BridgeMouthPost_{s_tag}", (hand * (north_corner_x + 0.06), 0.62, 2.53), (0.34, 1.24, 0.28), "MAT_HonedStone", root, bevel_w=0.015, uv_scale=0.5)

    # 2) Central octagonal platform parapets on 7 sides (skip i=2 north face where bridge enters!)
    side_len = 2.0 * parapet_apothem * math.tan(math.pi / 8.0)  # ~3.463m
    for face_i in (0, 1, 3, 4, 5, 6, 7):
        ang = face_i * math.pi / 4.0
        nx, ny = math.cos(ang), math.sin(ang)
        bx = parapet_apothem * nx
        by = -AXIS_Z + parapet_apothem * ny
        gx, gz = bx, -by
        yaw = ang + math.pi / 2.0
        b.box(f"DeckParapetBase_{face_i}", (gx, 0.11, gz), (side_len + 0.08, 0.22, 0.28), "MAT_Limestone", root, rot_euler=(0, 0, yaw), bevel_w=0.012, uv_scale=0.5)
        b.box(f"DeckParapetWall_{face_i}", (gx, 0.58, gz), (side_len + 0.04, 0.74, 0.22), "MAT_Limestone", root, rot_euler=(0, 0, yaw), bevel_w=0.01, uv_scale=0.5)
        b.box(f"DeckParapetVerde_{face_i}", (gx, 0.98, gz), (side_len + 0.05, 0.08, 0.24), "MAT_Verde", root, rot_euler=(0, 0, yaw), bevel_w=0.006, uv_scale=0.6)
        b.box(f"DeckParapetCap_{face_i}", (gx, 1.07, gz), (side_len + 0.14, 0.11, 0.32), "MAT_HonedStone", root, rot_euler=(0, 0, yaw), bevel_w=0.015, uv_scale=0.5)
        # Inward relief mullions (4 crisp bays per octagonal edge)
        tx, ty = -ny, nx
        for off in (-1.02, -0.34, 0.34, 1.02):
            mx = (parapet_apothem - 0.115) * nx + off * tx
            my = -AXIS_Z + (parapet_apothem - 0.115) * ny + off * ty
            b.box(f"DeckMullion_{face_i}_{off:+.2f}", (mx, 0.58, -my), (0.09, 0.70, 0.04), "MAT_HonedStone", root, rot_euler=(0, 0, yaw), bevel_w=0.006, uv_scale=0.6)

    # 8 octagonal corner newel posts around deck parapet with subtle brass finial caps
    post_r = parapet_apothem / math.cos(math.pi / 8.0)
    for i in range(8):
        ang = math.pi / 8.0 + i * math.pi / 4.0
        gx = post_r * math.cos(ang)
        gz = AXIS_Z - post_r * math.sin(ang)
        b.prism_oct(f"DeckNewel_{i}", (gx, 0.61, gz), 0.17, 1.22, "MAT_HonedStone", root, bevel_w=0.012, uv_scale=0.55)
        b.cylinder(f"DeckNewelFinial_{i}", (gx, 1.27, gz), 0.075, 0.05, 0.10, "MAT_Brass", root, segs=16, smooth=True)

    # H. Central carved octagonal stone plinth for the tape player (top surface exactly gy = 0.560)
    b.prism_oct("PlayerPlinthBase", (0, 0.06, AXIS_Z), 0.68, 0.12, "MAT_Limestone", root, bevel_w=0.012, uv_scale=0.6)
    b.prism_oct("PlayerPlinthShaft", (0, 0.28, AXIS_Z), 0.52, 0.34, "MAT_Limestone", root, bevel_w=0.012, uv_scale=0.6)
    b.ring_oct("PlayerPlinthVerde", (0, 0.41, AXIS_Z), 0.49, 0.55, 0.065, "MAT_Verde", root, uv_scale=0.8)
    b.prism_oct("PlayerPlinthCap", (0, 0.505, AXIS_Z), 0.62, 0.11, "MAT_HonedStone", root, bevel_w=0.012, uv_scale=0.6)

    return col, root


# ---------------------------------------------------------------------------
# 2. VINTAGE DAMAGED CASSETTE PLAYER (sits on gy = 0.56 plinth, faces Godot -Z)
# ---------------------------------------------------------------------------
# Exact cassette-in-slot transform in player local Godot space (shared with Godot script!)
# Slot front face tilts back by 18 degrees around X so player standing at -Z looks cleanly down into bay.
PLAYER_SLOT_TILT_DEG = 18.0
PLAYER_SLOT_GODOT_POS = (-0.125, 0.285, -0.178)


def build_tower_tape_player(mats):
    col = bpy.data.collections.new("TowerTapePlayer")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("TapePlayerRoot", None)
    col.objects.link(root)
    b = Builder(col, mats)

    # 1. Heavy rubber feet + riveted cast-iron anchor plate bolted to the stone plinth
    b.box("AnchorPlate", (0, 0.018, 0.0), (0.74, 0.036, 0.48), "MAT_Iron", root, bevel_w=0.005)
    for sx in (-0.31, 0.31):
        for sz in (-0.19, 0.19):
            b.cylinder(f"AnchorBolt_{sx:.2f}_{sz:.2f}", (sx, 0.044, sz), 0.018, 0.018, 0.020, "MAT_Brass", root, segs=6, smooth=False)
            b.cylinder(f"RubberFoot_{sx:.2f}_{sz:.2f}", (sx * 0.88, 0.048, sz * 0.82), 0.032, 0.036, 0.028, "MAT_Rubber", root, segs=16)

    # 2. Heavy dark oak vintage console cabinet seated cleanly behind the tilted faceplate
    b.box("OakCabinetMain", (0, 0.235, 0.068), (0.68, 0.35, 0.31), "MAT_Oak", root, bevel_w=0.012, uv_scale=1.2)
    # Recessed wooden side cheeks extending forward cleanly to frame the tilted metal console face
    for hand in (-1.0, 1.0):
        s = "R" if hand > 0 else "L"
        b.box(f"OakSideCheek_{s}", (hand * 0.345, 0.235, -0.005), (0.036, 0.365, 0.445), "MAT_Oak", root, bevel_w=0.008, uv_scale=1.2)
        # Steel carrying handle bars on sides
        b.box(f"SideHandleTop_{s}", (hand * 0.375, 0.295, 0.02), (0.032, 0.022, 0.22), "MAT_Iron", root, bevel_w=0.004)
        for hz in (-0.08, 0.12):
            b.box(f"SideHandlePost_{s}_{hz:.2f}", (hand * 0.365, 0.295, hz), (0.032, 0.028, 0.028), "MAT_Brass", root)

    # Damaged/bent bronze corner bumper on front-right (subtle visible damage)
    b.box("DamagedCornerTrim", (0.348, 0.395, -0.215), (0.048, 0.055, 0.048), "MAT_Bronze", root, rot_euler=(0.08, -0.11, 0.14), bevel_w=0.004)

    # 3. Tilted gunmetal control face (tilted 18 deg upward toward viewer at -Z)
    tilt_rad = math.radians(PLAYER_SLOT_TILT_DEG)
    face_rot = (tilt_rad, 0.0, 0.0)
    b.box("GunmetalFaceplate", (0, 0.245, -0.155), (0.65, 0.32, 0.038), "MAT_Gunmetal", root, rot_euler=face_rot, bevel_w=0.005)
    # Brushed brass perimeter trim bars around faceplate
    b.box("FaceTrimTop", (0, 0.397, -0.106), (0.655, 0.018, 0.044), "MAT_Brass", root, rot_euler=face_rot, bevel_w=0.003)
    b.box("FaceTrimBot", (0, 0.094, -0.205), (0.655, 0.018, 0.044), "MAT_Brass", root, rot_euler=face_rot, bevel_w=0.003)
    # Lower angled apron closing any gap beneath the tilted faceplate
    b.box("LowerCabinetApron", (0, 0.115, -0.110), (0.655, 0.11, 0.14), "MAT_Oak", root, bevel_w=0.006, uv_scale=1.2)

    # 4. Exposed cassette bay on left half (centered at PLAYER_SLOT_GODOT_POS = (-0.125, 0.285, -0.178))
    sx, sy, sz = PLAYER_SLOT_GODOT_POS
    # Helper to place sub-parts in the tilted bay frame (u=right, v=up-along-face, w=out-toward-viewer(-Z))
    def bay_pos(du, dv, dw):
        # w points toward Godot -Z (Blender +Y), tilted up by tilt_rad
        # v points up along faceplate, tilted back (+Z in Godot) by tilt_rad
        gx = sx + du
        gy = sy + dv * math.cos(tilt_rad) + dw * math.sin(tilt_rad)
        gz = sz + dv * math.sin(tilt_rad) - dw * math.cos(tilt_rad)
        return (gx, gy, gz)

    # Recessed dark mechanism pocket (slightly larger than 18.6 x 11.8 cm cassette)
    b.box("BayRecessBack", bay_pos(0.0, 0.0, -0.012), (0.214, 0.142, 0.018), "MAT_DarkCore", root, rot_euler=face_rot)
    # Bay chrome frame surround (4 crisp bars forming deep pocket)
    b.box("BayFrameL", bay_pos(-0.112, 0.0, 0.004), (0.014, 0.158, 0.034), "MAT_Iron", root, rot_euler=face_rot, bevel_w=0.002)
    b.box("BayFrameR", bay_pos(+0.112, 0.0, 0.004), (0.014, 0.158, 0.034), "MAT_Iron", root, rot_euler=face_rot, bevel_w=0.002)
    b.box("BayFrameT", bay_pos(0.0, +0.075, 0.004), (0.238, 0.014, 0.034), "MAT_Iron", root, rot_euler=face_rot, bevel_w=0.002)
    b.box("BayFrameB", bay_pos(0.0, -0.075, 0.004), (0.238, 0.014, 0.034), "MAT_Iron", root, rot_euler=face_rot, bevel_w=0.002)

    # Dual brass tape-drive spindles inside the bay (spaced +-4.25 cm, matching cassette reels!)
    for sp_x in (-0.0425, 0.0425):
        b.cylinder(f"BaySpindleBase_{sp_x:+.3f}", bay_pos(sp_x, 0.004, 0.002), 0.018, 0.018, 0.012, "MAT_Brass", root, segs=18, axis="Z", rot_euler=face_rot)
        b.cylinder(f"BaySpindlePin_{sp_x:+.3f}", bay_pos(sp_x, 0.004, 0.010), 0.008, 0.006, 0.018, "MAT_Iron", root, segs=12, axis="Z", rot_euler=face_rot)
    # Magnetic read head & pinch roller at bottom of bay
    b.box("BayMagHead", bay_pos(0.0, -0.052, 0.002), (0.034, 0.018, 0.016), "MAT_Iron", root, rot_euler=face_rot, bevel_w=0.002)
    b.cylinder("BayPinchRoller", bay_pos(0.056, -0.050, 0.003), 0.011, 0.011, 0.014, "MAT_Rubber", root, segs=14, axis="Z", rot_euler=face_rot)
    b.cylinder("BayCapstan", bay_pos(-0.056, -0.050, 0.003), 0.006, 0.006, 0.016, "MAT_Brass", root, segs=12, axis="Z", rot_euler=face_rot)

    # Cracked / crooked broken clear dust door hanging askew below bay (never occluding inserted cassette)
    broken_rot = (tilt_rad - 0.68, 0.09, -0.07)
    b.box("BrokenBayDoorGlass", bay_pos(-0.012, -0.102, 0.052), (0.175, 0.062, 0.005), "MAT_CrackedGlass", root, rot_euler=broken_rot)
    b.box("BrokenBayDoorFrame", bay_pos(-0.012, -0.128, 0.070), (0.188, 0.012, 0.012), "MAT_Brass", root, rot_euler=broken_rot)

    # 5. Right half (viewer's left): Dual analog VU meters + brass rotary knobs + indicator lamp
    for mi, mx in enumerate((0.100, 0.222)):
        # Recessed bezel frame (front face at dw = 0.005 + 0.006 = 0.011)
        b.box(f"VUBezel_{mi}", bay_pos(mx - sx, 0.036, 0.005), (0.108, 0.068, 0.012), "MAT_Bronze", root, rot_euler=face_rot, bevel_w=0.0025)
        # Dial face textured quad sitting cleanly proud at dw = 0.016 (5mm clear of bezel!)
        b.textured_quad(f"VUDial_{mi}", bay_pos(mx - sx, 0.036, 0.016), 0.094, 0.052, "MAT_MeterFace", root, rot_euler=face_rot, face_minus_z=True)
        # Clear cover glass proud at dw = 0.022 (right-most/mi==1 slightly cracked tilt)
        g_rot = (tilt_rad + (0.025 if mi == 1 else 0.0), 0.0, (0.035 if mi == 1 else 0.0))
        b.box(f"VUGlass_{mi}", bay_pos(mx - sx, 0.036, 0.022), (0.096, 0.054, 0.0025), "MAT_CrackedGlass", root, rot_euler=g_rot)

    # 3 knurled brass rotary knobs below VU meters
    for ki, kx in enumerate((0.082, 0.160, 0.238)):
        b.cylinder(f"KnobBase_{ki}", bay_pos(kx - sx, -0.044, 0.008), 0.025, 0.022, 0.014, "MAT_Bronze", root, segs=20, axis="Z", rot_euler=face_rot)
        b.cylinder(f"KnobCap_{ki}", bay_pos(kx - sx, -0.044, 0.022), 0.020, 0.017, 0.022, "MAT_Brass", root, segs=20, axis="Z", rot_euler=face_rot)
    # Warm amber power jewel indicator placed cleanly beside knobs (no overlap with meter bezel)
    b.cylinder("PowerIndicator", bay_pos(0.292 - sx, -0.044, 0.012), 0.011, 0.011, 0.014, "MAT_AmberLED", root, segs=14, axis="Z", rot_euler=face_rot)

    # 6. Lower row of 5 piano-style mechanical transport keys (PLAY / STOP / REW / FF / EJECT)
    for ti in range(5):
        tx = -0.22 + ti * 0.052
        crooked = 0.09 if ti == 3 else 0.0  # One jammed key!
        k_rot = (tilt_rad + 0.18 + crooked, 0.0, 0.03 if ti == 3 else 0.0)
        k_mat = "MAT_Brass" if ti == 0 else "MAT_Iron"
        b.box(f"TransportKey_{ti}", bay_pos(tx - sx, -0.135, 0.022), (0.040, 0.028, 0.048), k_mat, root, rot_euler=k_rot, bevel_w=0.003)

    # 7. UPWARD-ANGLED ACOUSTIC HORN / LOUVERED SPEAKER HEAD (aimed into the 24m hollow tower!)
    # Heavy bronze yoke brackets rising from top-rear of cabinet
    for hand in (-1.0, 1.0):
        b.box(f"HornYokeArm_{1 if hand > 0 else 0}", (hand * 0.27, 0.50, 0.08), (0.036, 0.24, 0.072), "MAT_Bronze", root, bevel_w=0.005)
        b.cylinder(f"HornPivotBolt_{1 if hand > 0 else 0}", (hand * 0.295, 0.58, 0.08), 0.028, 0.028, 0.036, "MAT_Brass", root, segs=16, axis="X")

    # Horn box tilted upward ~50 deg so its open brass-louvered acoustic throat aims UP & slightly forward into the shaft
    horn_pitch = math.radians(48.0)  # Blender +X rotation aims +Y face 48 deg upward (+Z)
    h_rot = (horn_pitch, 0.0, 0.0)
    hx, hy, hz = (0.0, 0.60, 0.08)

    def horn_pos(du, dv, dw):
        return (
            hx + du,
            hy + dv * math.cos(horn_pitch) + dw * math.sin(horn_pitch),
            hz + dv * math.sin(horn_pitch) - dw * math.cos(horn_pitch),
        )

    # Rear acoustic housing + flaring horn mouth collar
    b.box("HornCabinet", horn_pos(0, 0, -0.05), (0.48, 0.28, 0.22), "MAT_Bronze", root, rot_euler=h_rot, bevel_w=0.012)
    b.box("HornBackingCloth", horn_pos(0, 0, 0.062), (0.43, 0.23, 0.014), "MAT_FabricGrille", root, rot_euler=h_rot)
    # Flared brass outer mouth frame
    b.box("HornFrameT", horn_pos(0, 0.135, 0.085), (0.52, 0.028, 0.075), "MAT_Brass", root, rot_euler=h_rot, bevel_w=0.004)
    b.box("HornFrameB", horn_pos(0, -0.135, 0.085), (0.52, 0.028, 0.075), "MAT_Brass", root, rot_euler=h_rot, bevel_w=0.004)
    b.box("HornFrameL", horn_pos(-0.246, 0.0, 0.085), (0.028, 0.298, 0.075), "MAT_Brass", root, rot_euler=h_rot, bevel_w=0.004)
    b.box("HornFrameR", horn_pos(+0.246, 0.0, 0.085), (0.028, 0.298, 0.075), "MAT_Brass", root, rot_euler=h_rot, bevel_w=0.004)
    # 7 crisp horizontal brass acoustic louver slats across horn mouth
    for li in range(-3, 4):
        b.box(f"HornLouver_{li+3}", horn_pos(0, li * 0.032, 0.082), (0.455, 0.009, 0.044), "MAT_Brass", root, rot_euler=(horn_pitch + 0.22, 0, 0), bevel_w=0.0015)
    # Center acoustic diffuser spine
    b.box("HornCenterBar", horn_pos(0, 0.0, 0.095), (0.024, 0.255, 0.030), "MAT_Bronze", root, rot_euler=h_rot, bevel_w=0.003)

    # 8. Rear braided conduit cable looping from cabinet into horn + loose patched junction box
    b.box("RearJunctionBox", (-0.21, 0.22, 0.235), (0.14, 0.14, 0.055), "MAT_Iron", root, bevel_w=0.005)
    # Segmented curved power cable hanging slightly loose along left back side
    cable_pts = [
        (-0.21, 0.26, 0.26),
        (-0.26, 0.36, 0.29),
        (-0.24, 0.48, 0.24),
        (-0.18, 0.56, 0.18),
    ]
    for ci in range(len(cable_pts) - 1):
        p0 = g2b(*cable_pts[ci])
        p1 = g2b(*cable_pts[ci + 1])
        mid = (p0 + p1) * 0.5
        d = p1 - p0
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.011, radius2=0.011, depth=d.length + 0.012)
        bmesh.ops.rotate(bm, matrix=q.to_matrix(), verts=bm.verts)
        bmesh.ops.translate(bm, vec=mid, verts=bm.verts)
        b._new_obj(f"HornCableSeg_{ci}", bm, "MAT_Rubber", root, smooth=True)

    return col, root


# ---------------------------------------------------------------------------
# 3. REFINED VINTAGE CASSETTE (18.6 x 11.8 x 2.2 cm, front facing Godot -Z)
# ---------------------------------------------------------------------------
def build_tower_cassette(mats):
    col = bpy.data.collections.new("TowerCassette")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("CassetteRoot", None)
    col.objects.link(root)
    b = Builder(col, mats)

    # Dimensions in metres (1.85x visual hero scale for crisp first-person readability)
    W, H, T = 0.186, 0.118, 0.022

    # Main dark matte plastic shell
    b.box("CassetteShell", (0, 0, 0), (W, H, T), "MAT_CassetteShell", root, bevel_w=0.0022)
    # Classic bottom trapezoid head-access bulge (proud on front & back)
    b.box("CassetteHeadRidge", (0, -H * 0.37, 0), (W * 0.66, H * 0.25, T + 0.0045), "MAT_CassetteShell", root, bevel_w=0.0018)
    # Recessed dark head openings along bottom edge
    for hx in (-0.036, 0.0, 0.036):
        b.box(f"HeadAperture_{hx:+.3f}", (hx, -H * 0.49, 0), (0.022, 0.008, 0.013), "MAT_DarkCore", root)
    # Tiny copper pressure pad visible at bottom center aperture
    b.box("PressurePadCopper", (0, -H * 0.485, -0.002), (0.016, 0.005, 0.006), "MAT_Brass", root)

    # Paper label on BOTH front (-Z) and back (+Z), proud by 1.2mm to guarantee zero z-fighting
    # Split label around central window so window stays deeply recessed and clear!
    # Top label strip (y from +0.024 to +0.052)
    b.textured_quad("CassetteLabelTop", (0, 0.037, -T * 0.5 - 0.0012), W * 0.88, 0.031, "MAT_CassetteLabel", root, face_minus_z=True)
    # Left & right label cheeks beside window (y from -0.020 to +0.022)
    for hand in (-1.0, 1.0):
        b.box(f"CassetteLabelSide_{1 if hand > 0 else 0}", (hand * 0.072, 0.002, -T * 0.5 - 0.0008), (0.021, 0.044, 0.0012), "MAT_CassettePaper", root)
    # Back simple aged paper strip (so even oblique rear angles look authentic)
    b.box("CassetteLabelBack", (0, 0.016, +T * 0.5 + 0.0008), (W * 0.86, 0.068, 0.0012), "MAT_CassettePaper", root)

    # Recessed dark window cavity & translucent smoked window pane
    b.box("WindowCavity", (0, 0.004, -T * 0.5 + 0.0025), (0.116, 0.040, 0.007), "MAT_DarkCore", root)
    b.box("WindowPaneFront", (0, 0.004, -T * 0.5 - 0.0015), (0.112, 0.036, 0.0018), "MAT_CassetteWindow", root)

    # Magnetic tape packs visible inside the window (asymmetric left/right = partially wound!)
    b.cylinder("TapePackL", (-0.0425, 0.004, -0.003), 0.029, 0.029, 0.011, "MAT_CassetteTape", root, segs=24, axis="Z")
    b.cylinder("TapePackR", (+0.0425, 0.004, -0.003), 0.022, 0.022, 0.011, "MAT_CassetteTape", root, segs=24, axis="Z")

    # Separate rotatable ReelL & ReelR sub-roots at (+-0.0425, 0.004, -0.007)
    for tag, rx in (("ReelL", -0.0425), ("ReelR", +0.0425)):
        reel_root = bpy.data.objects.new(tag, None)
        col.objects.link(reel_root)
        reel_root.parent = root
        reel_root.location = g2b(rx, 0.004, -0.0075)
        # Ivory/brass toothed hub ring (built around reel_root local origin 0,0,0)
        b.cylinder(f"{tag}_Ring", (0, 0, 0), 0.0165, 0.0165, 0.008, "MAT_CassetteHub", reel_root, segs=20, axis="Z")
        b.cylinder(f"{tag}_Core", (0, 0, -0.001), 0.0085, 0.0085, 0.009, "MAT_DarkCore", reel_root, segs=16, axis="Z")
        # 6 crisp inner drive teeth
        for ti in range(6):
            ta = ti * math.pi / 3.0
            tx = 0.0112 * math.cos(ta)
            ty = 0.0112 * math.sin(ta)
            b.box(f"{tag}_Tooth_{ti}", (tx, ty, -0.0015), (0.0042, 0.0028, 0.0085), "MAT_Brass", reel_root, rot_euler=(0, ta, 0))

    # 5 tiny metallic assembly screws on front face
    for si, (scx, scy) in enumerate(((-0.084, 0.050), (0.084, 0.050), (-0.084, -0.050), (0.084, -0.050), (0.0, -0.036))):
        b.cylinder(f"CassetteScrew_{si}", (scx, scy, -T * 0.5 - 0.0008), 0.0036, 0.0036, 0.0022, "MAT_Iron", root, segs=10, axis="Z")

    return col, root


# ---------------------------------------------------------------------------
# 4. EAST TOWER 66.9m CARVED WARM-LIMESTONE OCTAGONAL PEDESTAL (Option 2B)
# ---------------------------------------------------------------------------
# Cassette rests tilted 18 deg upward on the brass cradle at this exact local Godot position:
PEDESTAL_CASSETTE_POS = (0.0, 1.032, -0.005)
PEDESTAL_CASSETTE_TILT_DEG = 18.0


def build_east_pedestal(mats):
    col = bpy.data.collections.new("EastCassettePedestal")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("PedestalRoot", None)
    col.objects.link(root)
    b = Builder(col, mats)

    # 1. Stepped octagonal base (y = 0.00 .. 0.18)
    b.prism_oct("PedBase1", (0, 0.045, 0), 0.34, 0.09, "MAT_Limestone", root, bevel_w=0.008, uv_scale=0.8)
    b.prism_oct("PedBase2", (0, 0.125, 0), 0.28, 0.075, "MAT_HonedStone", root, bevel_w=0.008, uv_scale=0.8)
    b.ring_oct("PedBaseVerde", (0, 0.172, 0), 0.225, 0.255, 0.028, "MAT_Verde", root, uv_scale=1.0)

    # 2. Carved octagonal shaft with 8 slender corner ribs (y = 0.18 .. 0.78)
    b.prism_oct("PedShaftCore", (0, 0.48, 0), 0.195, 0.60, "MAT_Limestone", root, bevel_w=0.006, uv_scale=0.85)
    shaft_r = 0.195 / math.cos(math.pi / 8.0)
    for i in range(8):
        ang = math.pi / 8.0 + i * math.pi / 4.0
        gx = shaft_r * math.cos(ang)
        gz = -shaft_r * math.sin(ang)
        b.cylinder(f"PedShaftRib_{i}", (gx, 0.48, gz), 0.022, 0.022, 0.58, "MAT_HonedStone", root, segs=10, smooth=True, uv_scale=1.0)
    # Mid & neck brass rings
    b.ring_oct("PedNeckBrass", (0, 0.775, 0), 0.195, 0.222, 0.022, "MAT_Brass", root, uv_scale=1.2)

    # 3. Flared capital & honed display table top (y = 0.78 .. 0.94)
    b.prism_oct("PedCapLower", (0, 0.825, 0), 0.26, 0.075, "MAT_Limestone", root, bevel_w=0.008, uv_scale=0.85)
    b.ring_oct("PedCapVerde", (0, 0.875, 0), 0.265, 0.295, 0.036, "MAT_Verde", root, uv_scale=1.0)
    b.prism_oct("PedCapTop", (0, 0.915, 0), 0.305, 0.052, "MAT_HonedStone", root, bevel_w=0.008, uv_scale=0.85)
    # Recessed fine brass rim around top slab
    b.ring_oct("PedTopBrassRim", (0, 0.943, 0), 0.248, 0.262, 0.006, "MAT_Brass", root, uv_scale=1.2)

    # 4. Angled oak pad & delicate brass twin-claw display cradle (holds cassette at y ~ 1.032)
    b.box("CradleOakBase", (0, 0.955, 0.0), (0.24, 0.024, 0.145), "MAT_Oak", root, bevel_w=0.004)
    tilt = math.radians(PEDESTAL_CASSETTE_TILT_DEG)
    # Back support spine & two slim brass claws holding cassette bottom edge
    b.box("CradleBackProp", (0, 1.005, 0.036), (0.14, 0.095, 0.012), "MAT_Brass", root, rot_euler=(tilt, 0, 0), bevel_w=0.002)
    for hand in (-1.0, 1.0):
        b.box(f"CradleClawBase_{1 if hand > 0 else 0}", (hand * 0.062, 0.972, -0.028), (0.016, 0.014, 0.075), "MAT_Brass", root, bevel_w=0.002)
        b.box(f"CradleClawLip_{1 if hand > 0 else 0}", (hand * 0.062, 0.985, -0.052), (0.016, 0.032, 0.010), "MAT_Brass", root, rot_euler=(tilt, 0, 0), bevel_w=0.0015)

    # 5. Subtle broken/opened clear plastic exhibition case remnant lying askew to the right-back
    # (Quietly echoes the damaged empty centerpiece frame in the Marble Museum!)
    b.box("CaseRemnantLid", (0.155, 0.950, 0.095), (0.115, 0.006, 0.078), "MAT_CrackedGlass", root, rot_euler=(0.0, 0.0, 0.42))
    b.box("CaseRemnantSpine", (0.195, 0.957, 0.072), (0.010, 0.018, 0.078), "MAT_CassetteShell", root, rot_euler=(0.0, 0.0, 0.42))

    return col, root


# ---------------------------------------------------------------------------
# Export helper (selects one collection's objects and exports clean Y-up GLB)
# ---------------------------------------------------------------------------
def export_collection_glb(col, filepath):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in col.objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=True,
        export_image_format="AUTO",
    )
    print(f"[BUILD] Exported {filepath} ({os.path.getsize(filepath):,} bytes)")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    label_png = os.path.join(OUT_DIR, "cassette_label.png")
    vu_png = os.path.join(OUT_DIR, "vu_meter.png")
    make_cassette_label_png(label_png)
    make_vu_meter_png(vu_png)
    print(f"[BUILD] Generated procedural detail textures: {label_png}, {vu_png}")

    mats = make_materials(label_png, vu_png)

    col_chamber, _ = build_west_chamber(mats)

    # Hard geometric invariant: NO vertex in WestTowerChamber may intrude into the
    # lift shaft clearance zone (|gx| < 2.56 and gz < 2.36 in Godot local space)!
    intrusions = []
    for obj in col_chamber.objects:
        if obj.type != "MESH":
            continue
        m = obj.matrix_world
        for v in obj.data.vertices:
            p = m @ v.co
            gx, gy, gz = p.x, p.z, -p.y
            if abs(gx) < 2.56 and gz < 2.36:
                intrusions.append((obj.name, gx, gy, gz))
                break
    if intrusions:
        raise RuntimeError(f"Lift shaft intrusion detected in WestTowerChamber: {intrusions}")
    print("[BUILD] Lift shaft clearance verified: 0 vertices intrude into |gx|<2.56, gz<2.36")

    col_player, _ = build_tower_tape_player(mats)
    col_cassette, _ = build_tower_cassette(mats)
    col_pedestal, _ = build_east_pedestal(mats)

    export_collection_glb(col_chamber, os.path.join(OUT_DIR, "west_tower_chamber.glb"))
    export_collection_glb(col_player, os.path.join(OUT_DIR, "tower_tape_player.glb"))
    export_collection_glb(col_cassette, os.path.join(OUT_DIR, "tower_cassette.glb"))
    export_collection_glb(col_pedestal, os.path.join(OUT_DIR, "east_cassette_pedestal.glb"))

    blend_path = os.path.join(WORK_DIR, "tower_story_assets.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[BUILD] Saved source blend: {blend_path}")


if __name__ == "__main__":
    main()
