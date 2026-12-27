"""
Build the standalone true-3D beveled architectural fascia marquee GLB for
「轻装寄存处 · 烦恼托管与彩纸工坊」 (Plot 44, East Outer District).

Uses exact material names from godot/scripts/city_look.gd so Godot applies
city_paint.gdshader automatically (identical sunlit enamel, brass, glow bulbs,
and real cast shadows).

Output:
  - godot/assets/signs/sign_worry_depot.glb
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_venue_signs_3d import (
    reset_scene,
    make_box,
    make_cyl,
    make_pill_slab,
    make_pill_ring,
    make_starburst_3d,
    make_channel_text,
    export_glb,
)
import bpy
import bmesh
from mathutils import Matrix


def make_confetti_popper(prefix, sx, cx, cy_out, cz_up, mats):
    """Sculpted 3D vintage brass & coral confetti party-popper bursting 3D colored paper flakes."""
    tilt = -sx * math.radians(32.0)  # tilted outward and upward!
    # Tapered popper barrel
    mesh = bpy.data.meshes.new(f"{prefix}_Cone")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=20,
        radius1=0.075, radius2=0.195, depth=0.52
    )
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(tilt, 3, 'Y'), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(f"{prefix}_Cone", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = (cx, -cy_out, cz_up)
    obj.data.materials.append(mats["Coral"])

    # Brass rim collar & striped gold band
    for idx, (dz_loc, rad, h_band, mat_k) in enumerate((
        (0.24, 0.205, 0.055, "Brass"),
        (0.02, 0.145, 0.060, "RSun"),
        (-0.24, 0.088, 0.065, "RGold"),
    )):
        m2 = bpy.data.meshes.new(f"{prefix}_Band_{idx}")
        bm2 = bmesh.new()
        bmesh.ops.create_cone(bm2, cap_ends=True, cap_tris=False, segments=20,
                              radius1=rad, radius2=rad, depth=h_band)
        bmesh.ops.translate(bm2, vec=(0.0, 0.0, dz_loc), verts=bm2.verts)
        bmesh.ops.rotate(bm2, cent=(0, 0, 0), matrix=Matrix.Rotation(tilt, 3, 'Y'), verts=bm2.verts)
        bm2.to_mesh(m2)
        bm2.free()
        o2 = bpy.data.objects.new(f"{prefix}_Band_{idx}", m2)
        bpy.context.scene.collection.objects.link(o2)
        o2.location = (cx, -cy_out, cz_up)
        o2.data.materials.append(mats[mat_k])

    # Bursting 3D confetti diamonds & chips fanning from the mouth
    burst = [
        (0.22, 0.34, 0.04, 0.11, 0.07, 22, "RSun"),
        (0.36, 0.22, 0.06, 0.10, 0.08, -35, "RJade"),
        (0.14, 0.44, 0.05, 0.09, 0.07, 48, "PMilk"),
        (0.45, 0.36, 0.03, 0.10, 0.07, -18, "RCandy"),
        (0.30, 0.48, 0.05, 0.08, 0.08, 12, "Glazed"),
        (0.50, 0.14, 0.04, 0.09, 0.06, 54, "RGold"),
    ]
    for j, (dx, dz, dy, fw, fh, rot_d, mk) in enumerate(burst):
        mf = bpy.data.meshes.new(f"{prefix}_Flake_{j}")
        bmf = bmesh.new()
        bmesh.ops.create_cube(bmf, size=1.0)
        bmesh.ops.scale(bmf, vec=(fw, 0.026, fh), verts=bmf.verts)
        bmesh.ops.bevel(bmf, geom=list(bmf.edges), offset=0.004, segments=1, affect='EDGES', clamp_overlap=True)
        bmesh.ops.rotate(bmf, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(rot_d * sx), 3, 'Y'), verts=bmf.verts)
        bmf.to_mesh(mf)
        bmf.free()
        of = bpy.data.objects.new(f"{prefix}_Flake_{j}", mf)
        bpy.context.scene.collection.objects.link(of)
        of.location = (cx + sx * dx, -(cy_out + dy), cz_up + dz)
        of.data.materials.append(mats[mk])


def build_worry_depot_sign():
    mats = reset_scene()
    wall_z = -0.025

    # Curved pill-shaped deep teal enamel backboard with double brass trim & warm bulbs
    make_pill_slab("WD_BackPlate", 0.0, wall_z + 0.030, 0.0, 9.60, 1.82, 0.12, 0.38, mats["RBlue"], segs=12, bevel=0.025)
    make_pill_ring("WD_BrassRim",  0.0, wall_z + 0.092, 0.0, 9.48, 1.70, 0.34, 0.052, mats["Brass"], segs=12)
    make_pill_ring("WD_CreamTrim", 0.0, wall_z + 0.086, 0.0, 9.20, 1.44, 0.28, 0.024, mats["PMilk"], segs=12)

    # Main 3D channel letters: 轻装寄存处
    make_channel_text(
        "WD_Title", "轻装寄存处", "yaheibd",
        cx=0.0, cy_back=wall_z + 0.085, cz_up=0.22,
        target_w=5.90, target_h=0.72,
        face_mat=mats["PMilk"], side_mat=mats["Coral"],
        depth=0.115, face_thick=0.028, bevel=0.011, space_char=1.18, offset=0.004
    )

    # Brass divider bar + 3D subtitle bar: 烦恼托管 · 彩纸工坊
    make_box("WD_SubBar", 0.0, wall_z + 0.105, -0.38, 4.90, 0.055, 0.34, mats["Coral"], bevel=0.016)
    make_channel_text(
        "WD_Subtitle", "烦恼托管 · 彩纸工坊", "simhei",
        cx=0.0, cy_back=wall_z + 0.130, cz_up=-0.38,
        target_w=4.35, target_h=0.22,
        face_mat=mats["RGold"], side_mat=mats["Ink"],
        depth=0.042, face_thick=0.014, bevel=0.004, space_char=1.08, offset=0.002
    )

    # Flanking 3D vintage brass & coral confetti poppers + 4-point starbursts!
    for sx in (-1, 1):
        make_confetti_popper(f"WD_Popper_{sx}", sx, sx * 3.72, wall_z + 0.15, -0.08, mats)
        make_starburst_3d(f"WD_Star_{sx}", sx * 3.12, wall_z + 0.13, 0.36, 0.14, 0.045, 0.048, mats["RSun"], points=4)

    # Top & bottom warm marquee opal bulbs
    for ix in range(-8, 9):
        bx = ix * 0.50
        for sz in (-0.82, 0.82):
            make_cyl(f"WD_Bulb_{ix}_{sz}", bx, wall_z + 0.118, sz, 0.036, 0.045, mats["Opal"], axis='Y', segs=10)

    export_glb("sign_worry_depot.glb")


if __name__ == "__main__":
    build_worry_depot_sign()
    print("[SIGN] Built sign_worry_depot.glb successfully!")
