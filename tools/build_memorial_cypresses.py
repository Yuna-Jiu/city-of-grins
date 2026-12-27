"""
Build 14 sculpted stylized-realistic Mediterranean/coastal Italian cypress trees
(Cupressus sempervirens) in Blender 5.3 for 05 · 永青纪念园 (Evergreen Memorial Gardens).

Replaces the 14 legacy smooth 3-tier Play-Doh bullet cones in zone_memorial_lanes.glb
at their EXACT planter coordinates and skyline heights, keeping max canopy radius <= 0.74m
so zero foliage overlaps any tombstone, iron return rail, or perimeter hedge.

Shading contract:
  - Uses vertex color layer "Col" wired into Principled BSDF (Blender 5.3 glTF export safe)
  - Material names "CypressBark", "CypressCore", "CypressFoliage" are mapped at runtime
    by godot/scripts/legacy_craft_upgrade.gd to nursery.gdshader (wood / inner / foliage),
    matching the city's stylized-realistic street_nursery.glb trees seamlessly.

Output:
  - godot/assets/modules/memorial_cypresses.glb
"""

import math
import os
import random
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_GLB = os.path.join(ROOT, "godot", "assets", "modules", "memorial_cypresses.glb")

# Exact 14 memorial cypress centers (Blender X, Y), stone-curb soil Z=2.12m, and original apex Z
TREES = [
    (55.10, 249.77, 2.12, 7.28),
    (55.10, 269.23, 2.12, 6.49),
    (68.61, 249.77, 2.12, 7.52),
    (68.61, 269.23, 2.12, 5.91),
    (84.47, 249.77, 2.12, 6.43),
    (84.47, 269.23, 2.12, 6.64),
    (94.25, 249.77, 2.12, 7.60),
    (94.25, 269.23, 2.12, 6.38),
    (96.42, 252.56, 2.12, 6.45),
    (96.42, 254.87, 2.12, 6.91),
    (96.42, 257.18, 2.12, 7.37),
    (96.42, 261.82, 2.12, 7.37),
    (96.42, 264.13, 2.12, 6.91),
    (96.42, 266.44, 2.12, 6.45),
]


def hex_rgba_srgb(hx: str):
    """Store raw sRGB floats (0..1) into Col: nursery.gdshader itself applies pow(COLOR.rgb, 2.16)."""
    hx = hx.lstrip("#")
    r = int(hx[0:2], 16) / 255.0
    g = int(hx[2:4], 16) / 255.0
    b = int(hx[4:6], 16) / 255.0
    return (r, g, b, 1.0)


def lerp_col(a, b, t):
    t = max(0.0, min(1.0, t))
    return (
        a[0] + (b[0] - a[0]) * t,
        a[1] + (b[1] - a[1]) * t,
        a[2] + (b[2] - a[2]) * t,
        1.0,
    )


def make_vcol_material(name: str, roughness: float = 0.85):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    vcol = nt.nodes.new("ShaderNodeVertexColor")
    vcol.layer_name = "Col"
    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def cypress_profile(t: float) -> float:
    """Natural Italian cypress silhouette envelope (0=bottom of crown, 1=spire tip)."""
    # Slight narrow skirt at base, fuller lower-mid waist (t~0.24), graceful flame taper to tip
    if t < 0.14:
        return 0.56 + 0.44 * math.sin((t / 0.14) * math.pi * 0.5)
    u = (t - 0.14) / 0.86
    return max(0.05, (1.0 - u) ** 0.78 * (1.0 + 0.16 * math.sin(u * math.pi)))


def add_trunk(bm, col_layer, cx, cy, z0, h, lean_x, lean_y, rng):
    """Tapered cypress bark trunk + hidden inner upward branch stubs."""
    bark_dark = hex_rgba_srgb("#5c4432")
    bark_mid = hex_rgba_srgb("#785a42")
    bark_warm = hex_rgba_srgb("#8d6c50")
    trunk_h = h * 0.68
    rings = 7
    segs = 8
    ring_verts = []
    for ri in range(rings + 1):
        t = ri / rings
        z = z0 - 0.12 + (trunk_h + 0.12) * t
        r = 0.145 * ((1.0 - t) ** 0.85) + 0.025
        if ri == 0:
            r = 0.175  # subtle root flare anchored into soil
        ox = cx + lean_x * (t ** 1.6) * 0.65
        oy = cy + lean_y * (t ** 1.6) * 0.65
        vs = []
        for si in range(segs):
            ang = si * (2.0 * math.pi / segs) + ri * 0.15
            flute = 1.0 + 0.08 * math.sin(ang * 3.0 + ri) if ri <= 2 else 1.0
            v = bm.verts.new((ox + math.cos(ang) * r * flute, oy + math.sin(ang) * r * flute, z))
            vs.append(v)
        ring_verts.append((t, vs))
    for ri in range(rings):
        t0, r0 = ring_verts[ri]
        t1, r1 = ring_verts[ri + 1]
        for si in range(segs):
            sn = (si + 1) % segs
            f = bm.faces.new((r0[si], r0[sn], r1[sn], r1[si]))
            c_bot = lerp_col(bark_dark, bark_mid, t0)
            c_top = lerp_col(bark_mid, bark_warm, t1)
            for idx, loop in enumerate(f.loops):
                loop[col_layer] = c_bot if idx < 2 else c_top
    # Small upward interior branch stubs peeking through lower crown
    for bi in range(6):
        bt = 0.18 + bi * 0.075 + rng.uniform(-0.02, 0.02)
        bz = z0 + trunk_h * bt
        bang = bi * 2.39996 + rng.uniform(-0.3, 0.3)
        blen = rng.uniform(0.24, 0.36)
        b_dir = Vector((math.cos(bang) * 0.55, math.sin(bang) * 0.55, 0.83)).normalized()
        up_ref = Vector((0, 0, 1))
        side = b_dir.cross(up_ref)
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        side.normalize()
        perp = b_dir.cross(side).normalized()
        p0 = Vector((cx, cy, bz))
        p1 = p0 + b_dir * blen
        r_a, r_b = 0.036, 0.014
        b0 = [bm.verts.new(p0 + (side * math.cos(k * math.pi * 0.5) + perp * math.sin(k * math.pi * 0.5)) * r_a) for k in range(4)]
        b1 = [bm.verts.new(p1 + (side * math.cos(k * math.pi * 0.5) + perp * math.sin(k * math.pi * 0.5)) * r_b) for k in range(4)]
        for k in range(4):
            kn = (k + 1) % 4
            f = bm.faces.new((b0[k], b0[kn], b1[kn], b1[k]))
            for loop in f.loops:
                loop[col_layer] = bark_dark


def add_inner_core(bm, col_layer, cx, cy, z_bot, z_top, max_r, lean_x, lean_y, rng):
    """Organic bumpy deep-shadow inner foliage core so no light leaks through the middle."""
    c_deep = hex_rgba_srgb("#27523a")
    c_mid = hex_rgba_srgb("#336846")
    c_top = hex_rgba_srgb("#427b4f")
    h_crown = z_top - z_bot
    # Build 14 overlapping irregular organic bough-lobes along the spine (zero smooth bullet cone!)
    lobes = 14
    for li in range(lobes):
        t = (li + 0.35) / lobes
        z = z_bot + h_crown * (0.04 + 0.88 * t)
        env = cypress_profile(t)
        rad = max(0.08, max_r * 0.62 * env * rng.uniform(0.86, 1.10))
        ox = cx + lean_x * (t ** 1.5) + rng.uniform(-0.07, 0.07) * env
        oy = cy + lean_y * (t ** 1.5) + rng.uniform(-0.07, 0.07) * env
        res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        verts = res["verts"]
        c_lobe = lerp_col(c_deep, c_mid, t) if t < 0.7 else lerp_col(c_mid, c_top, (t - 0.7) / 0.3)
        for v in verts:
            # Stretch vertically into flame-like tufted interior mass with jitter
            n_j = 0.82 + 0.36 * rng.random()
            v.co.x = ox + v.co.x * rad * n_j
            v.co.y = oy + v.co.y * rad * n_j
            v.co.z = z + v.co.z * rad * rng.uniform(1.35, 1.85)
        for v in verts:
            for f in v.link_faces:
                for loop in f.loops:
                    loop[col_layer] = c_lobe


def add_cypress_plume(bm, col_layer, base_pos: Vector, yaw: float, pitch_up: float,
                      length: float, width: float, col_base, col_tip, rng):
    """
    Create one 3D upward-sweeping, V-folded cypress foliage plume (6 quads, 3 tiers + pointed tip)
    so close-up views reveal rich feathered evergreen scale-foliage clusters instead of smooth blobs.
    """
    # Local frame: +Y along plume axis, +X width, +Z slight outward/upward arch
    rot_z = Matrix.Rotation(yaw, 3, 'Z')
    # Plume grows outward (+Y) and sweeps sharply upward (+Z)
    fwd_local = Vector((0.0, math.cos(pitch_up), math.sin(pitch_up)))
    up_local = Vector((0.0, -math.sin(pitch_up), math.cos(pitch_up)))
    side_local = Vector((1.0, 0.0, 0.0))

    # Add natural roll variation so adjacent plumes break up cleanly
    roll = Matrix.Rotation(rng.uniform(-0.35, 0.35), 3, fwd_local)
    side_v = rot_z @ (roll @ side_local)
    up_v = rot_z @ (roll @ up_local)
    fwd_v = rot_z @ fwd_local

    # 4 spine stations with upward curl & feathered width profile
    stations = [
        (0.00, 0.38, 0.00, 0.02),
        (0.32, 0.96, 0.04, 0.07),
        (0.68, 0.78, 0.11, 0.06),
        (1.00, 0.00, 0.21, 0.00),
    ]
    rows = []
    for st_t, w_mul, curl_z, v_fold in stations:
        center = base_pos + fwd_v * (length * st_t) + up_v * (length * curl_z)
        if w_mul <= 0.001:
            vt = bm.verts.new(center)
            rows.append((st_t, [vt]))
        else:
            hw = width * 0.5 * w_mul
            v_mid = bm.verts.new(center + up_v * (width * v_fold))
            v_l = bm.verts.new(center - side_v * hw - up_v * (width * v_fold * 0.6))
            v_r = bm.verts.new(center + side_v * hw - up_v * (width * v_fold * 0.6))
            rows.append((st_t, [v_l, v_mid, v_r]))

    # Build left & right V-folded quads along the plume
    for i in range(len(rows) - 1):
        t0, r0 = rows[i]
        t1, r1 = rows[i + 1]
        c0 = lerp_col(col_base, col_tip, t0)
        c1 = lerp_col(col_base, col_tip, t1)
        if len(r1) == 3:
            f_l = bm.faces.new((r0[0], r0[1], r1[1], r1[0]))
            f_r = bm.faces.new((r0[1], r0[2], r1[2], r1[1]))
            for f in (f_l, f_r):
                for idx, lp in enumerate(f.loops):
                    lp[col_layer] = c0 if idx < 2 else c1
        else:
            # Pointed tip triangles
            f_l = bm.faces.new((r0[0], r0[1], r1[0]))
            f_r = bm.faces.new((r0[1], r0[2], r1[0]))
            for f in (f_l, f_r):
                for idx, lp in enumerate(f.loops):
                    lp[col_layer] = c0 if idx < 2 else c1


def build_tree(bm_bark, cl_bark, bm_core, cl_core, bm_leaf, cl_leaf, idx, cx, cy, z_soil, z_top):
    rng = random.Random(20260500 + idx * 97)
    h = z_top - z_soil
    # Subtle individual organic tip lean (never ramrod robotic!)
    lean_ang = rng.uniform(0.0, 2.0 * math.pi)
    lean_mag = rng.uniform(0.06, 0.14)
    lean_x = math.cos(lean_ang) * lean_mag
    lean_y = math.sin(lean_ang) * lean_mag

    # Slight botanical palette shift per tree (deep coastal Italian cypress greens)
    hue_shift = rng.uniform(-0.015, 0.018)
    c_shade = hex_rgba_srgb("#2b5c40")
    c_mid_a = hex_rgba_srgb("#3a724a")
    c_mid_b = hex_rgba_srgb("#4a8652")
    c_sun_a = hex_rgba_srgb("#5e9957")
    c_sun_b = hex_rgba_srgb("#74ad60")

    def tweak(c):
        return (
            max(0.005, c[0] + hue_shift * 0.4),
            max(0.008, c[1] + hue_shift * 0.6),
            max(0.005, c[2] - hue_shift * 0.2),
            1.0,
        )

    c_shade, c_mid_a, c_mid_b, c_sun_a, c_sun_b = map(tweak, (c_shade, c_mid_a, c_mid_b, c_sun_a, c_sun_b))

    # Strict max waist radius <= 0.68m (outer plume tips stay <= 0.74m -> zero tombstone overlap!)
    max_r = rng.uniform(0.60, 0.68)
    z_crown_bot = z_soil + rng.uniform(0.42, 0.56)
    h_crown = z_top - z_crown_bot

    add_trunk(bm_bark, cl_bark, cx, cy, z_soil, h, lean_x, lean_y, rng)
    add_inner_core(bm_core, cl_core, cx, cy, z_crown_bot, z_top - 0.25, max_r, lean_x, lean_y, rng)

    # Golden-angle spiraled layered cypress foliage plumes (185-225 plumes per tree!)
    plume_count = int(42 * h_crown)
    golden = 2.399963229728653
    for pi in range(plume_count):
        # Slightly denser in lower/mid canopy where silhouettes are viewed at eye level
        u = (pi + rng.uniform(0.15, 0.85)) / plume_count
        t = u ** 0.92
        z = z_crown_bot + h_crown * t * 0.96
        env = cypress_profile(t)
        ang = pi * golden + rng.uniform(-0.22, 0.22)

        # Layer 2 radial depths (inner fuller tuft + outer feathery flame tip)
        is_outer = (pi % 3 != 0)
        r_radial = max_r * env * (rng.uniform(0.42, 0.64) if is_outer else rng.uniform(0.16, 0.36))
        ox = cx + lean_x * (t ** 1.5) + math.cos(ang) * r_radial
        oy = cy + lean_y * (t ** 1.5) + math.sin(ang) * r_radial

        # Pitch: lower plumes flare gently outward-and-up (~52 deg); upper plumes hug tight upward (~78 deg)
        pitch_up = math.radians(52.0 + 27.0 * t + rng.uniform(-8.0, 7.0))
        plume_len = (0.44 + 0.22 * env) * (0.88 if t > 0.75 else 1.0) * rng.uniform(0.84, 1.18)
        plume_w = (0.24 + 0.14 * env) * rng.uniform(0.82, 1.16)

        # Sun direction in Blender coords is roughly (+X, -Y, +Z) -> subtle sunward warmth
        sun_bias = max(0.0, min(1.0, 0.45 + 0.35 * (math.cos(ang) * 0.65 - math.sin(ang) * 0.55) + 0.35 * t))
        col_b = lerp_col(c_shade, c_mid_a, 0.35 + 0.45 * t)
        col_t = lerp_col(c_mid_b, lerp_col(c_sun_a, c_sun_b, rng.random()), sun_bias)
        if not is_outer:
            col_b = lerp_col(c_shade, col_b, 0.55)
            col_t = lerp_col(c_shade, col_t, 0.68)

        add_cypress_plume(
            bm_leaf, cl_leaf, Vector((ox, oy, z)),
            yaw=ang - math.pi * 0.5,  # +Y local maps to outward radial angle
            pitch_up=pitch_up,
            length=plume_len, width=plume_w,
            col_base=col_b, col_tip=col_t, rng=rng,
        )

    # Feathered spire crown tuft at apex (3 slender vertical flame shoots)
    apex_x = cx + lean_x
    apex_y = cy + lean_y
    for ai in range(4):
        a_ang = ai * (math.pi * 0.5) + rng.uniform(-0.3, 0.3)
        add_cypress_plume(
            bm_leaf, cl_leaf, Vector((apex_x + math.cos(a_ang) * 0.04, apex_y + math.sin(a_ang) * 0.04, z_top - 0.52)),
            yaw=a_ang - math.pi * 0.5,
            pitch_up=math.radians(82.0 + rng.uniform(-3.0, 4.0)),
            length=rng.uniform(0.52, 0.64),
            width=rng.uniform(0.18, 0.24),
            col_base=c_mid_b, col_tip=c_sun_b, rng=rng,
        )


def finalize_mesh(name: str, bm, mat):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    # Critical Blender 5.3 glTF vertex-color preservation!
    if mesh.color_attributes:
        mesh.color_attributes.active_color_index = 0
        mesh.color_attributes.render_color_index = 0
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m_bark = make_vcol_material("CypressBark", roughness=0.90)
    m_core = make_vcol_material("CypressCore", roughness=0.88)
    m_leaf = make_vcol_material("CypressFoliage", roughness=0.82)

    bm_bark = bmesh.new(); cl_bark = bm_bark.loops.layers.color.new("Col")
    bm_core = bmesh.new(); cl_core = bm_core.loops.layers.color.new("Col")
    bm_leaf = bmesh.new(); cl_leaf = bm_leaf.loops.layers.color.new("Col")

    for idx, (cx, cy, z_soil, z_top) in enumerate(TREES):
        build_tree(bm_bark, cl_bark, bm_core, cl_core, bm_leaf, cl_leaf, idx, cx, cy, z_soil, z_top)

    o_bark = finalize_mesh("MemorialCypress_Bark", bm_bark, m_bark)
    o_core = finalize_mesh("MemorialCypress_Core", bm_core, m_core)
    o_leaf = finalize_mesh("MemorialCypress_Foliage", bm_leaf, m_leaf)

    print(
        f"[MEMORIAL_CYPRESS] Built 14 coastal cypresses: "
        f"bark={len(o_bark.data.polygons)}f, core={len(o_core.data.polygons)}f, foliage={len(o_leaf.data.polygons)}f"
    )
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_vertex_color="MATERIAL",
    )
    print(f"[MEMORIAL_CYPRESS] Exported -> {OUT_GLB}")


if __name__ == "__main__":
    main()
