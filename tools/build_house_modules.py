"""
Generate 6 reusable, style-matched rooftop & facade dressing modules (.glb)
using the exact City of Grins pastel retro-amusement palette for Godot MultiMesh instancing.
Run via: blender -b --factory-startup -P tools/build_house_modules.py
"""
import bpy
import bmesh
import math
from pathlib import Path
from mathutils import Euler, Matrix, Vector

OUT_DIR = Path(r"I:\AIhelp\Codex\嗤笑之城\godot\assets\modules")
OUT_DIR.mkdir(parents=True, exist_ok=True)

PALETTE = {
    "cream": ("FFE9BB", 0.55, 0.0, 0.0),
    "salt": ("FFF9E9", 0.52, 0.0, 0.0),
    "coral": ("FF6045", 0.40, 0.0, 0.0),
    "blush": ("F37866", 0.46, 0.0, 0.0),
    "mint": ("62B5AD", 0.45, 0.0, 0.0),
    "sea": ("11757B", 0.38, 0.05, 0.0),
    "surf": ("84CFBE", 0.45, 0.0, 0.0),
    "gold": ("FFAC1F", 0.34, 0.10, 0.0),
    "lemon": ("FFDB52", 0.36, 0.0, 0.0),
    "sky": ("5DC7D1", 0.40, 0.0, 0.0),
    "wine": ("9E2534", 0.42, 0.0, 0.0),
    "iron": ("1C4B52", 0.36, 0.35, 0.0),
    "nickel": ("A6C3C6", 0.24, 0.70, 0.0),
    "bronze": ("E8AD51", 0.26, 0.55, 0.0),
    "leaf": ("488955", 0.60, 0.0, 0.0),
    "bulb": ("FFE6AC", 0.25, 0.0, 1.4),
    "glass": ("79ABB2", 0.18, 0.15, 0.0),
}


def hex_to_linear(h):
    def s2l(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (s2l(int(h[0:2], 16) / 255.0), s2l(int(h[2:4], 16) / 255.0), s2l(int(h[4:6], 16) / 255.0), 1.0)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = {}
    for name, (hx, rough, metal, emit) in PALETTE.items():
        m = bpy.data.materials.new("Mod_" + name)
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        col = hex_to_linear(hx)
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if emit > 0:
            bsdf.inputs["Emission Color"].default_value = col
            bsdf.inputs["Emission Strength"].default_value = emit
        mats[name] = m
    return mats


class Builder:
    def __init__(self, name, mats):
        self.name = name
        self.mats = mats
        self.mat_list = []
        self.mat_idx = {}
        self.bm = bmesh.new()

    def slot(self, key):
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats[key])
        return self.mat_idx[key]

    def _paint(self, faces, key):
        idx = self.slot(key)
        for f in faces:
            f.material_index = idx

    def box(self, pos, size, mat, rot=(0, 0, 0)):
        m = Matrix.Translation(Vector(pos)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
        ret = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        verts = set(ret["verts"])
        faces = [f for f in self.bm.faces if all(v in verts for v in f.verts)]
        self._paint(faces, mat)

    def cyl(self, pos, radius, height, mat, segs=16, rot=(0, 0, 0)):
        m = Matrix.Translation(Vector(pos)) @ Euler(rot).to_matrix().to_4x4()
        ret = bmesh.ops.create_cone(
            self.bm, cap_ends=True, cap_tris=False, segments=segs,
            radius1=radius, radius2=radius, depth=height, matrix=m
        )
        verts = set(ret["verts"])
        faces = [f for f in self.bm.faces if all(v in verts for v in f.verts)]
        self._paint(faces, mat)

    def cone(self, pos, r1, r2, height, mat, segs=16, rot=(0, 0, 0)):
        m = Matrix.Translation(Vector(pos)) @ Euler(rot).to_matrix().to_4x4()
        ret = bmesh.ops.create_cone(
            self.bm, cap_ends=True, cap_tris=False, segments=segs,
            radius1=r1, radius2=r2, depth=height, matrix=m
        )
        verts = set(ret["verts"])
        faces = [f for f in self.bm.faces if all(v in verts for v in f.verts)]
        self._paint(faces, mat)

    def sphere(self, pos, radius, mat, segs=12, rings=8, scale=(1, 1, 1)):
        m = Matrix.Translation(Vector(pos)) @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
        ret = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=radius, matrix=m)
        verts = set(ret["verts"])
        faces = [f for f in self.bm.faces if all(v in verts for v in f.verts)]
        self._paint(faces, mat)

    def export(self, filename):
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        out = OUT_DIR / filename
        bpy.ops.export_scene.gltf(
            filepath=str(out),
            export_format="GLB",
            use_selection=True,
            export_yup=True,
            export_materials="EXPORT",
            export_animations=False,
        )
        print(f"[MOD] Exported {filename} ({out.stat().st_size / 1024:.1f} KB)", flush=True)


def build_pergola():
    mats = reset_scene()
    b = Builder("Mod_Roof_Pergola", mats)
    # Base deck
    b.box((0, 0, 0.12), (7.6, 5.4, 0.24), "cream")
    # 4 corner posts
    for sx in (-3.3, 3.3):
        for sy in (-2.2, 2.2):
            b.cyl((sx, sy, 1.45), 0.13, 2.65, "sea", 10)
            b.cyl((sx, sy, 0.28), 0.20, 0.14, "gold", 10)
    # Striped retro awning slats
    for i in range(9):
        x = -3.2 + i * 0.8
        b.box((x, 0, 2.86), (0.76, 5.1, 0.12), "coral" if i % 2 == 0 else "salt", (0.08, 0, 0))
    # Front scalloped fascia & warm bulbs
    b.box((0, -2.55, 2.68), (7.3, 0.12, 0.34), "sea")
    for i in range(11):
        b.sphere((-3.0 + i * 0.6, -2.65, 2.68), 0.09, "bulb", 8, 6)
    # Lounge chairs + umbrella pop
    for sx in (-1.4, 1.4):
        b.box((sx, 0.2, 0.48), (1.0, 2.1, 0.16), "mint")
        b.box((sx, 1.0, 0.88), (1.0, 0.22, 0.85), "lemon", (-0.35, 0, 0))
    b.export("mod_roof_pergola.glb")


def build_watertower():
    mats = reset_scene()
    b = Builder("Mod_Roof_Watertower", mats)
    # Steel legs
    for a in range(4):
        ang = a * math.pi * 0.5 + math.pi * 0.25
        lx, ly = math.cos(ang) * 1.4, math.sin(ang) * 1.4
        b.cyl((lx, ly, 1.4), 0.12, 2.8, "iron", 10)
    b.box((0, 0, 2.8), (3.4, 3.4, 0.24), "bronze")
    # Striped cylindrical tank
    b.cyl((0, 0, 4.4), 1.65, 3.0, "mint", 20)
    for z in (3.4, 4.4, 5.4):
        b.cyl((0, 0, z), 1.72, 0.18, "cream", 20)
    # Coral conical cap + finial
    b.cone((0, 0, 6.55), 1.85, 0.12, 1.35, "coral", 20)
    b.sphere((0, 0, 7.35), 0.24, "gold", 12, 8)
    # Daisy badge on front
    b.sphere((0, -1.72, 4.45), 0.35, "gold", 10, 6, (1, 0.35, 1))
    for i in range(8):
        ang = i * math.tau / 8
        b.sphere((math.cos(ang) * 0.58, -1.68, 4.45 + math.sin(ang) * 0.58), 0.22, "salt", 8, 6, (1, 0.3, 1))
    b.export("mod_roof_watertower.glb")


def build_billboard():
    mats = reset_scene()
    b = Builder("Mod_Roof_Billboard", mats)
    # Support truss legs
    for sx in (-3.2, 0.0, 3.2):
        b.box((sx, 0, 1.8), (0.24, 0.24, 3.6), "iron")
        b.box((sx, 0.85, 1.4), (0.16, 0.16, 3.1), "iron", (0.48, 0, 0))
    # Main rounded retro marquee board
    b.box((0, -0.1, 3.7), (8.2, 0.45, 2.5), "sea")
    b.box((0, -0.34, 3.7), (7.6, 0.12, 1.95), "coral")
    b.box((0, -0.42, 3.7), (6.9, 0.08, 1.35), "cream")
    # Graphic starburst / stripe accents
    b.box((-2.2, -0.48, 3.7), (1.3, 0.08, 0.85), "gold")
    b.box((0.2, -0.48, 3.95), (2.8, 0.08, 0.32), "wine")
    b.box((0.2, -0.48, 3.45), (2.4, 0.08, 0.26), "mint")
    b.sphere((2.5, -0.50, 3.7), 0.42, "lemon", 10, 6, (1, 0.3, 1))
    # Marquee bulbs around border
    for i in range(13):
        x = -3.6 + i * 0.6
        b.sphere((x, -0.42, 4.78), 0.09, "bulb", 8, 6)
        b.sphere((x, -0.42, 2.62), 0.09, "bulb", 8, 6)
    b.export("mod_roof_billboard.glb")


def build_skylight():
    mats = reset_scene()
    b = Builder("Mod_Roof_Skylight", mats)
    # Curbed skylight housing
    b.box((0, 0, 0.35), (6.8, 4.4, 0.7), "cream")
    b.box((0, 0, 0.72), (6.4, 4.0, 0.16), "sea")
    # Vaulted turquoise glass canopy + ribs
    b.cyl((0, 0, 0.85), 1.85, 6.1, "glass", 16, (0, math.pi * 0.5, 0))
    for i in range(6):
        x = -2.8 + i * 1.12
        b.cyl((x, 0, 0.85), 1.92, 0.14, "mint", 16, (0, math.pi * 0.5, 0))
    # Planter boxes along sides
    for sx in (-2.4, 2.4):
        b.box((sx, -2.8, 0.35), (1.8, 0.75, 0.7), "blush")
        for dx in (-0.5, 0.0, 0.5):
            b.sphere((sx + dx, -2.8, 0.92), 0.38, "leaf", 10, 8)
    b.export("mod_roof_skylight.glb")


def build_laundry_deck():
    mats = reset_scene()
    b = Builder("Mod_Roof_Laundry", mats)
    # Mechanical HVAC units
    b.box((-2.5, 0.8, 0.65), (1.9, 1.5, 1.3), "surf")
    b.cyl((-2.5, 0.8, 1.36), 0.52, 0.14, "iron", 14)
    b.box((-0.7, 1.0, 0.45), (1.1, 1.1, 0.9), "cream")
    # Clothesline posts & colorful hanging fabrics/flags
    for sx in (-2.8, 2.8):
        b.cyl((sx, -1.2, 1.1), 0.06, 2.2, "nickel", 8)
    b.cyl((0, -1.2, 2.1), 0.025, 5.6, "iron", 8, (0, math.pi * 0.5, 0))
    colors = ["coral", "lemon", "sky", "salt", "blush", "mint", "gold"]
    for i, c in enumerate(colors):
        x = -2.1 + i * 0.7
        b.box((x, -1.2, 1.62), (0.52, 0.06, 0.88), c, (0.12 if i % 2 else -0.08, 0, 0))
    # Small potted palm bush
    b.cyl((2.4, 1.1, 0.38), 0.55, 0.76, "coral", 12)
    b.sphere((2.4, 1.1, 1.15), 0.68, "leaf", 10, 8, (1.1, 1.1, 0.9))
    b.export("mod_roof_laundry.glb")


def build_broadcast_mast():
    mats = reset_scene()
    b = Builder("Mod_Roof_Broadcast", mats)
    # Base plinth
    b.cyl((0, 0, 0.35), 1.35, 0.7, "cream", 16)
    b.cyl((0, 0, 0.76), 1.45, 0.16, "coral", 16)
    # Central festive speaker mast
    b.cyl((0, 0, 2.6), 0.24, 3.8, "sea", 12)
    for z in (1.5, 2.6, 3.7):
        b.cyl((0, 0, z), 0.34, 0.18, "gold", 12)
    # 4 directional PA horns pointing out across town
    for i in range(4):
        ang = i * math.pi * 0.5
        hx, hy = math.cos(ang) * 0.65, math.sin(ang) * 0.65
        b.cone((hx, hy, 3.85), 0.16, 0.56, 0.95, "gold" if i % 2 == 0 else "coral", 14, (0, math.pi * 0.5, ang))
    # Crown globe bulb
    b.sphere((0, 0, 4.75), 0.36, "bulb", 12, 8)
    b.export("mod_roof_broadcast.glb")


if __name__ == "__main__":
    build_pergola()
    build_watertower()
    build_billboard()
    build_skylight()
    build_laundry_deck()
    build_broadcast_mast()
    print("[MOD] All 6 street-house modules exported!", flush=True)
