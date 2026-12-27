"""
Build the standalone true-3D beveled vintage enamel booth signboard GLB for
07 · 双人旱冰场 「护齿 · 冰鞋 租赁」 (mounted automatically onto Fascia 租赁 & Fascia 租赁.001
via godot/scripts/venue_signs.gd).

Measured niche bounds in Fascia 租赁 local coordinates:
  - Recessed crimson booth wall face: x in [-0.57, +0.57] (w=1.14m), z in [-1.07, +0.86] (h=1.93m, cz=-0.105m)
  - Wall depth: cy_out = -0.060m (Blender y = +0.060m)
  - Surrounding cream wall frame: x in [-0.675, +0.675], z in [-1.19, +0.98] at cy_out = -0.053m

Anti-Z-fighting construction:
  - Solid beveled ivory enamel backplate (1.02m x 1.72m) spans cy_out = [-0.062, -0.024] (3.6cm proud of red wall)
  - Hollow 4-rail antique brass outer molding + tubular ruby pinstripe + 3D roller-skate & heart medallion
    all step outward cleanly (>= 1.5cm separation) with ZERO coplanar faces.

Output:
  - godot/assets/signs/sign_rink_rental.glb
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_venue_signs_3d import (
    reset_scene,
    make_box,
    make_cyl,
    make_sphere,
    make_pill_slab,
    make_pill_ring,
    make_starburst_3d,
    make_channel_text,
    export_glb,
)


def make_heart_3d(name, cx, cy_out, cz_up, scale_r, depth, mat):
    """Sculpted 3D beveled heart emblem facing outward (+cy_out)."""
    pts = []
    segs = 32
    for i in range(segs):
        t = (i / segs) * 2.0 * math.pi
        hx = 16.0 * (math.sin(t) ** 3)
        hz = 13.0 * math.cos(t) - 5.0 * math.cos(2.0 * t) - 2.0 * math.cos(3.0 * t) - math.cos(4.0 * t)
        pts.append((hx / 17.0 * scale_r, hz / 17.0 * scale_r))
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    fv = [bm.verts.new((px, -depth * 0.5, pz)) for px, pz in pts]
    bv = [bm.verts.new((px,  depth * 0.5, pz)) for px, pz in pts]
    bm.faces.new(fv)
    bm.faces.new(list(reversed(bv)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((fv[i], bv[i], bv[j], fv[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(0.004, depth * 0.22), segments=2, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = (cx, -cy_out, cz_up)
    obj.data.materials.append(mat)
    return obj


def make_skate_emblem(prefix, cx, cy_out, cz_up, mats):
    """Miniature 3D vintage quad roller skate silhouette inside the crest medallion."""
    # Cream leather boot cuff & vamp
    make_box(f"{prefix}_Cuff", cx - 0.045, cy_out + 0.008, cz_up + 0.050, 0.088, 0.020, 0.105, mats["PMilk"], bevel=0.005)
    make_box(f"{prefix}_Vamp", cx + 0.012, cy_out + 0.008, cz_up + 0.012, 0.168, 0.020, 0.056, mats["PMilk"], bevel=0.006)
    # Coral toe cap & ankle stripe
    make_box(f"{prefix}_Toe", cx + 0.072, cy_out + 0.013, cz_up + 0.012, 0.044, 0.016, 0.048, mats["Coral"], bevel=0.004)
    make_box(f"{prefix}_Stripe", cx - 0.045, cy_out + 0.014, cz_up + 0.074, 0.082, 0.014, 0.014, mats["Coral"], bevel=0.002)
    # Brass sole plate
    make_box(f"{prefix}_Plate", cx + 0.005, cy_out + 0.010, cz_up - 0.024, 0.186, 0.022, 0.016, mats["Brass"], bevel=0.003)
    # 2 side-view vintage wheels (teal rim + brass hub) + rubber toe stop
    for wi, wx in enumerate((-0.058, 0.058)):
        make_cyl(f"{prefix}_Wheel_{wi}", cx + wx, cy_out + 0.012, cz_up - 0.058, 0.028, 0.020, mats["RJade"], axis='Y', segs=18)
        make_cyl(f"{prefix}_Hub_{wi}", cx + wx, cy_out + 0.016, cz_up - 0.058, 0.012, 0.022, mats["RGold"], axis='Y', segs=12)
    make_cyl(f"{prefix}_Stop", cx + 0.100, cy_out + 0.010, cz_up - 0.044, 0.014, 0.018, mats["RPunch"], axis='Y', segs=12)


def make_hollow_frame(prefix, cx, cy_out, cz_up, outer_w, outer_h, border, depth, mat, bevel=0.004):
    """4 non-overlapping beveled bars forming a hollow rectangular molding (zero coplanar faces)."""
    # Top & bottom rails span full outer width
    make_box(f"{prefix}_Top", cx, cy_out, cz_up + (outer_h - border) * 0.5, outer_w, depth, border, mat, bevel=bevel)
    make_box(f"{prefix}_Bot", cx, cy_out, cz_up - (outer_h - border) * 0.5, outer_w, depth, border, mat, bevel=bevel)
    # Left & right stiles fit cleanly BETWEEN top & bottom rails (zero corner overlap!)
    inner_h = outer_h - 2.0 * border
    make_box(f"{prefix}_L", cx - (outer_w - border) * 0.5, cy_out, cz_up, border, depth, inner_h, mat, bevel=bevel)
    make_box(f"{prefix}_R", cx + (outer_w - border) * 0.5, cy_out, cz_up, border, depth, inner_h, mat, bevel=bevel)


def build_rink_rental_sign():
    mats = reset_scene()

    # Exact center of the crimson booth niche in Fascia 租赁 local space
    cz = -0.105
    plate_w = 1.02
    plate_h = 1.72
    # Backplate anchored behind wall face (cy_out ~ -0.015), stepping cleanly proud to +0.026m
    plate_cy = 0.008
    plate_depth = 0.036
    face_y = plate_cy + plate_depth * 0.5  # +0.026

    # 1. Warm vintage ivory enamel main signboard plate
    make_pill_slab("RR_BackPlate", 0.0, plate_cy, cz, plate_w, plate_h, plate_depth, 0.045, mats["PMilk"], segs=8, bevel=0.006)

    # 2. Outer antique brass tubular frame rim + 4 corner brass rosettes
    make_pill_ring("RR_OuterBrassRim", 0.0, face_y + 0.012, cz, plate_w + 0.012, plate_h + 0.012, 0.048, 0.022, mats["Brass"], segs=10)
    for ci, (sx, sz) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        rx = sx * (plate_w * 0.5 - 0.062)
        rz = cz + sz * (plate_h * 0.5 - 0.062)
        make_cyl(f"RR_Rivet_{ci}", rx, face_y + 0.010, rz, 0.020, 0.018, mats["RGold"], axis='Y', segs=14)

    # 3. Delicate hollow ruby pinstripe inner border (proud 1.6cm off ivory face -> zero Z-fighting)
    make_hollow_frame("RR_RubyFrame", 0.0, face_y + 0.008, cz, plate_w - 0.11, plate_h - 0.11, 0.014, 0.014, mats["RPunch"], bevel=0.002)

    # 4. Top circular ocean-teal emblem medallion with 3D roller skate + twin hearts + brass ring
    med_z = cz + 0.525
    make_cyl("RR_MedallionBase", 0.0, face_y + 0.011, med_z, 0.215, 0.022, mats["RBlue"], axis='Y', segs=32)
    make_pill_ring("RR_MedallionRim", 0.0, face_y + 0.020, med_z, 0.432, 0.432, 0.216, 0.013, mats["Brass"], segs=12)
    make_skate_emblem("RR_Skate", -0.015, face_y + 0.024, med_z - 0.010, mats)
    make_heart_3d("RR_HeartTop", 0.105, face_y + 0.032, med_z + 0.095, 0.056, 0.018, mats["Coral"])
    make_starburst_3d("RR_StarL", -0.315, face_y + 0.014, med_z, 0.058, 0.024, 0.018, mats["RGold"], points=4)
    make_starburst_3d("RR_StarR",  0.315, face_y + 0.014, med_z, 0.058, 0.024, 0.018, mats["RGold"], points=4)

    # 5. Ribbon bar: 护齿 · 冰鞋
    rib_z = cz + 0.175
    make_pill_slab("RR_RibbonBar", 0.0, face_y + 0.014, rib_z, 0.78, 0.165, 0.028, 0.030, mats["RPunch"], segs=8, bevel=0.005)
    make_channel_text(
        "RR_SubHeader", "护齿 · 冰鞋", "simhei",
        cx=0.0, cy_back=face_y + 0.028, cz_up=rib_z,
        target_w=0.62, target_h=0.105,
        face_mat=mats["PMilk"], side_mat=mats["Brass"],
        depth=0.022, face_thick=0.008, bevel=0.0025, space_char=1.10, offset=0.001,
    )

    # 6. Hero 3D title: 租 赁 (deep ocean-teal face + brushed brass beveled sides!)
    make_channel_text(
        "RR_MainTitle", "租 赁", "yaheibd",
        cx=0.0, cy_back=face_y + 0.006, cz_up=cz - 0.135,
        target_w=0.72, target_h=0.31,
        face_mat=mats["RBlue"], side_mat=mats["Brass"],
        depth=0.042, face_thick=0.013, bevel=0.0045, space_char=1.32, offset=0.002,
    )

    # 7. Brass horizontal ornament bar with center diamond
    div_z = cz - 0.370
    make_box("RR_DivL", -0.22, face_y + 0.010, div_z, 0.32, 0.014, 0.014, mats["Brass"], bevel=0.002)
    make_box("RR_DivR",  0.22, face_y + 0.010, div_z, 0.32, 0.014, 0.014, mats["Brass"], bevel=0.002)
    make_heart_3d("RR_DivHeart", 0.0, face_y + 0.015, div_z, 0.040, 0.016, mats["Coral"])

    # 8. Playful in-world notice: 免费领用 · 安心相撞
    make_channel_text(
        "RR_Notice", "免费领用 · 安心相撞", "simhei",
        cx=0.0, cy_back=face_y + 0.006, cz_up=cz - 0.505,
        target_w=0.76, target_h=0.088,
        face_mat=mats["Coral"], side_mat=mats["Ink"],
        depth=0.018, face_thick=0.006, bevel=0.002, space_char=1.06, offset=0.001,
    )

    # 9. Bottom teal stamp pill: 离场归还即可
    pill_z = cz - 0.675
    make_pill_slab("RR_FooterPill", 0.0, face_y + 0.012, pill_z, 0.64, 0.135, 0.024, 0.064, mats["RJade"], segs=8, bevel=0.004)
    make_channel_text(
        "RR_FooterText", "离场归还即可", "simhei",
        cx=0.0, cy_back=face_y + 0.024, cz_up=pill_z,
        target_w=0.50, target_h=0.076,
        face_mat=mats["PMilk"], side_mat=mats["RBlue"],
        depth=0.016, face_thick=0.005, bevel=0.0018, space_char=1.08, offset=0.001,
    )

    export_glb("sign_rink_rental.glb")
    print("[RINK_SIGN] Exported -> godot/assets/signs/sign_rink_rental.glb")


if __name__ == "__main__":
    build_rink_rental_sign()
