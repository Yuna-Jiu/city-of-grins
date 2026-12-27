"""Fit Gardens-11 to the main dam at export time, in Blender's east/north axes."""
import math
import bmesh
import bpy
from mathutils import Vector

LEGACY = {"穹顶塔 · 东", "穹顶塔 · 西", "跨河楼 · 高位水口",
          "瀑布 · 静态弧面与落水轮廓", "水口背面 · 引水墙与台阶灯"}
BANK_RAILS = {"栏杆 · 第 1 岸", "栏杆 · 第 4 岸"}


def rectangle(r, south, north):
    return [(-r, south), (r, south), (r, north), (-r, north)]


def subtract(mesh, outline):
    """Split only intersecting faces. Each outside fragment keeps its source winding and material."""
    x, y = zip(*outline)
    west, east, south, north = min(x), max(x), min(y), max(y)
    planes = []
    for (a, b), (c, d) in zip(outline, outline[1:] + outline[:1]):
        normal = Vector((b-d, c-a, 0)).normalized()
        planes.append((normal, normal.x*a + normal.y*b))
    for face in list(mesh.faces):
        points = [v.co.copy() for v in face.verts]
        if (max(p.x for p in points) <= west or min(p.x for p in points) >= east or
                max(p.y for p in points) <= south or min(p.y for p in points) >= north):
            continue
        fragments = []
        for normal, offset in planes:
            ds = [normal.dot(p)-offset for p in points]
            if max(ds) <= 0:
                points = []
                break
            if min(ds) >= 0:
                continue
            inside, outside = [], []
            for i, p in enumerate(points):
                d, prev = ds[i], ds[i-1]
                if (d < 0 < prev) or (prev < 0 < d):
                    q = p.lerp(points[i-1], d/(d-prev))
                    inside.append(q)
                    outside.append(q)
                if d >= 0:
                    inside.append(p)
                if d <= 0:
                    outside.append(p)
            fragments.append(outside)
            points = inside
        if not points:
            continue
        for poly in fragments:
            vs = []
            for p in poly:
                if all((v.co-p).length > .0001 for v in vs):
                    vs.append(mesh.verts.new(p))
            if len(vs) >= 3:
                new = mesh.faces.new(vs, face)
                if new.calc_area() < 1e-7:
                    mesh.faces.remove(new)
        mesh.faces.remove(face)


def bridge_landings():
    """Blend the level timber deck into the two sloping stone banks."""
    bridge = bpy.data.objects["06 · 山涧桥"]
    mesh = bmesh.new()
    mesh.from_mesh(bridge.data)
    mesh.transform(bridge.matrix_world)
    inks = {m.name: i for i, m in enumerate(bridge.data.materials) if m}

    def face(vs, ink):
        f = mesh.faces.new(vs)
        f.material_index = inks[ink]
        return f

    for side, lip in [(-1, -7.673), (1, 6.751)]:
        rows = []
        # The deck is horizontal but the towpath climbs 16 cm per metre.
        # Taper the slope to zero at the abutment, with a ceramic edge band.
        for j in range(9):
            u = j/8
            x = lip + side*(u*4.4-.018)
            row = []
            for n in (601.13, 601.29, 601.38, 605.62, 605.71, 605.87):
                ground = 2 + (n-558)*.16
                z = 10.036*(1-u) + (ground+.026)*u
                row.append(mesh.verts.new((x, n, z)))
            rows.append(row)
        for left, right in zip(rows, rows[1:]):
            if side < 0:
                left, right = right, left
            for i, mat in enumerate(("VTile", "VDeep", "VPlank", "VDeep", "VTile")):
                face([left[i],right[i],right[i+1],left[i+1]], mat)
            # A splayed stone shoulder meets grade on both sides. Keeping a
            # vertical cheek here caught walkers arriving across the slope.
            for i, span in ((0, -2.42), (-1, 1.32)):
                a, b = left[i], right[i]
                apron = []
                for v in (a, b):
                    n = v.co.y + span
                    apron.append(mesh.verts.new((v.co.x, n, 2+(n-558)*.16-.014)))
                c, d = apron
                face([c,d,b,a] if i == 0 else [a,b,d,c], "VTile")
        # Only the two returns against the end of the bridge have a vertical face.
        for i, span in ((0, -2.42), (-1, 1.32)):
            v = rows[0][i]
            n = v.co.y
            low = mesh.verts.new((v.co.x,n,2+(n-558)*.16-.014))
            foot = mesh.verts.new((v.co.x,n+span,2+(n+span-558)*.16-.014))
            face([v,foot,low] if span*side > 0 else [v,low,foot], "VTile")
    mesh.transform(bridge.matrix_world.inverted())
    mesh.normal_update()
    mesh.to_mesh(bridge.data)
    mesh.free()
    bridge.data.update()


def upstream(mesh, river):
    # The old reservoir continued at 9.02 m all the way through a rising
    # valley. Keep the water and its foam below both banks on the way down.
    for vert in mesh.verts:
        p = vert.co
        if p.y > 588 and (river or abs(p.z-9.10) < .001):
            p.z -= max(0, 608-p.y)*.16


def intake():
    """Short curved trash racks at the upstream end. Entirely over water."""
    verts, faces, indices, palette = [], [], [], []

    def block(ink, x, z, width, height, back, front, slope=0.0, rail=None):
        if ink not in palette:
            palette.append(ink)
        start = len(verts)
        for h in (z, z+height):
            for d, dx in ((back,-1), (back,1), (front,1), (front,-1)):
                u = x + dx * width / 2
                n = rail if rail else 579 + 15.70*math.sqrt(1-(u/17.83)**2)
                verts.append((u, n+d-(h-z)*slope, h))
        for order in ((3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)):
            faces.append(tuple(start+k for k in order))
            indices.append(palette.index(ink))

    # Blunt cutwaters between five recessed bays. Segment the coping so the
    # edge follows the real half-ellipse without penetrating the apse floor.
    for i in range(-2,3):
        x = i*2.12
        block("Rack shadow",x,6.17,2.1,3.54,.02,.165)
        for j in range(-5,6):
            block("VMetal",x+j*.155,6.14,.056,3.51,.64,.78,.122)
        for h in (7.24,8.52,9.49):
            d = .78 - (h-6.14)*.122
            block("VDeep",x,h,1.88,.113,d-.05,d+.048)
        for h in (9.625,10.06):
            block("VMetal",x,h,2.10,.11,.015,.47)
        for j in (-1,1):
            block("RGold",x+j*.47,9.827,.22,.036,.43,.48)
        block("VDeep",x,9.733,2.09,.325,.01,.442)
        for u in (-.53,.53):
            block("VTile",x+u,10.18,1.06,.245,-.04,.691)
            block("VSeaWall",x+u,10.425,1.06,.086,-.035,.638)
    for i in range(6):
        x = (i-2.5)*2.12
        block("VGrout",x,6.13,.37,4.0,.04,1.18,.142)
        block("VTile",x,6.24,.24,3.98,1.14,1.245,.142)
        block("VMetal",x,9.61,.39,.45,.60,.766)
        block("RGold",x,9.78,.094,.094,.758,.795)
        block("VTile",x,10.103,.49,.28,.53,.868)
    # End the handrails at the two ford approaches instead of leaving open tubes.
    for hand in (-1,1):
        for x,n in ((16.77,493.55),(18.53,504.56),(18.747,505.82)):
            block("VDeep",hand*x,2.01,.22,.24,-.11,.11,rail=n)
            block("VMetal",hand*x,2.17,.108,.83,-.054,.054,rail=n)
            block("RGold",hand*x,2.91,.158,.15,-.079,.079,rail=n)

    for x, n in ((-7.31,593.31),(7.39,593.31),(-6.78,601.23),(6.96,601.23),
                 (-6.60,605.77),(6.74,605.77)):
        z = 2+(n-558)*.16
        block("VMetal",x,z,.16,.99,-.08,.08,rail=n)
        block("RPorc",x,z+.929,.19,.13,-.095,.095,rail=n)
    mesh = bpy.data.meshes.new("Upstream intake and handrail terminals")
    mesh.from_pydata(verts, [], faces)
    shade = bpy.data.materials.new("Rack shadow")
    shade.diffuse_color = (.003, .009, .013, 1)
    for ink in palette:
        mesh.materials.append(bpy.data.materials[ink])
    for face, color in zip(mesh.polygons, indices):
        face.material_index = color
    obj = bpy.data.objects.new("坝后 · 取水格栅与汀步栏头", mesh)
    bpy.data.objects["河面 · 两股清水"].users_collection[0].objects.link(obj)
    bevel = obj.modifiers.new("Painted steel edge", "BEVEL")
    bevel.width = .012
    bevel.segments = 2


def fit_site():
    bridge_landings()
    intake()
    # Keep the new cut 10-20 cm inside the masonry, including where the
    # upstream banks rise by 16 cm/m. The bridge and both approaches stay intact.
    arc = [(17.68*math.cos(i*math.pi/32), 579.02+15.54*math.sin(i*math.pi/32))
           for i in range(33)]
    for name in sorted(BANK_RAILS | {"铺地 · 从码头到山口", "岸墙与分色 · 1", "岸墙与分色 · 4",
                                    "河面 · 两股清水", "海岸、岛尖与两岸的铺花"}):
        ob = bpy.data.objects[name]
        mesh = bmesh.new()
        mesh.from_mesh(ob.data)
        mesh.transform(ob.matrix_world)
        if name == "河面 · 两股清水" or "岸墙" in name:
            upstream(mesh, name == "河面 · 两股清水")
        subtract(mesh, rectangle(20.38, 514, 579.03))
        subtract(mesh, rectangle(76.76, 526, 578.2))
        subtract(mesh, arc)
        if name in BANK_RAILS:
            subtract(mesh, rectangle(20.55, 493.55, 504.56))
            subtract(mesh, rectangle(20.55, 505.82, 514.1))
            subtract(mesh, rectangle(10, 601.26, 605.74))
        for e in [e for e in mesh.edges if not e.link_faces]:
            mesh.edges.remove(e)
        for v in [v for v in mesh.verts if not v.link_edges]:
            mesh.verts.remove(v)
        mesh.transform(ob.matrix_world.inverted())
        mesh.normal_update()
        mesh.to_mesh(ob.data)
        mesh.free()
        ob.data.update()
    return LEGACY


def add_to_map(project):
    """Use the game shell at the game anchor. A low-poly lens caps the roof aperture on the map."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(project / "assets/studies/church_hall_v3/church_dam_shell.glb"))
    for obj in set(bpy.data.objects) - before:
        if not obj.parent:
            obj.location += Vector((0, 514, 2.055))
        if obj.name.startswith("Track"):
            obj.hide_render = True
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=(0, 566.5, 29.74))
    lens = bpy.context.object
    lens.scale = (11.69, 10.29, 5.52)
    glass = bpy.data.materials.new("Map · opal dome")
    glass.diffuse_color = (.57, .81, .80, 1)
    lens.data.materials.append(glass)
    bpy.context.view_layer.update()
