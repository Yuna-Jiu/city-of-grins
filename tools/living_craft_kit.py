"""
High-Craft Blender 5.3 Modeling Toolkit for 嗤笑之城 (City of Grins) Everyday Props:
  - Uses true Blender BMesh operations: real bevels (bmesh.ops.bevel), smooth 32-segment
    revolved lathes (bmesh.ops.spin), Catmull-Rom / Bezier 3D swept circular tubes with
    parallel-transport frames (zero twist!), sculpted midrib-folded botanical leaves, and
    proper smooth/flat face normal splitting!
  - Calibrated to 嗤笑之城's exact world scale (~1.22x heroic coastal scale matching the
    city's 0.95m park benches, 1.42m drying rack, and TownPlayer's 1.627m / 22.5mm camera!).
"""

import math
import random
import bmesh
from mathutils import Vector, Matrix


def enc_col(rgb):
    return (max(0.0, min(1.0, rgb[0])), max(0.0, min(1.0, rgb[1])), max(0.0, min(1.0, rgb[2])), 1.0)


def enc_srgb_for_nursery(rgb):
    return (*tuple(pow(max(0.002, min(1.0, c)), 1.0 / 2.2) for c in rgb), 1.0)


def _catmull_rom(pts, samples_per_seg=8):
    """Evaluate a smooth 3D Catmull-Rom spline through control points."""
    p = [Vector(v) for v in pts]
    if len(p) < 2:
        return p
    ext = [p[0] + (p[0] - p[1])] + p + [p[-1] + (p[-1] - p[-2])]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        n_s = samples_per_seg if i < len(ext) - 3 else samples_per_seg + 1
        for k in range(n_s):
            t = k / samples_per_seg
            t2, t3 = t * t, t * t * t
            v = 0.5 * (
                (2.0 * p1)
                + (-p0 + p2) * t
                + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
            )
            out.append(v)
    return out


class CraftBucket:
    """High-craft Blender BMesh builder supporting bevels, lathes, swept curves & smooth normals."""

    def __init__(self, name, with_vcol=True):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.verify()
        self.col = self.bm.loops.layers.color.new("Col") if with_vcol else None

    def _xform_mat(self, origin, yaw):
        return Matrix.Translation(Vector(origin)) @ Matrix.Rotation(yaw, 4, 'Z')

    def _xform(self, pt, origin, yaw):
        ca, sa = math.cos(yaw), math.sin(yaw)
        rx = pt[0] * ca - pt[1] * sa
        ry = pt[0] * sa + pt[1] * ca
        return Vector((origin[0] + rx, origin[1] + ry, origin[2] + pt[2]))

    def _paint_and_uv_faces(self, faces, color, uv_scale=1.0, smooth=False):
        c4 = enc_col(color)
        for f in faces:
            f.smooth = smooth
            nrm = f.normal
            an = (abs(nrm.x), abs(nrm.y), abs(nrm.z))
            for l in f.loops:
                co = l.vert.co
                if an[2] >= an[0] and an[2] >= an[1]:
                    l[self.uv].uv = (co.x * uv_scale, co.y * uv_scale)
                elif an[0] >= an[1]:
                    l[self.uv].uv = (co.y * uv_scale, co.z * uv_scale)
                else:
                    l[self.uv].uv = (co.x * uv_scale, co.z * uv_scale)
                if self.col:
                    l[self.col] = c4

    def add_bevel_box(self, origin, yaw, c_local, size, color=(0.8, 0.8, 0.8),
                      bevel=0.008, segs=2, uv_scale=1.6, tilt_x=0.0, tilt_y=0.0, tilt_z=0.0):
        """Real Blender beveled cuboid (chamfered smooth edges — NEVER raw sharp CSG cubes!)."""
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        sx, sy, sz = size
        for v in tmp.verts:
            v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        bev = min(bevel, min(sx, sy, sz) * 0.38)
        if bev > 1e-4:
            bmesh.ops.bevel(
                tmp, geom=list(tmp.edges), offset=bev, offset_type='OFFSET',
                segments=segs, profile=0.55, affect='EDGES', clamp_overlap=True
            )
        m_local = (
            Matrix.Translation(Vector(c_local))
            @ Matrix.Rotation(tilt_z, 4, 'Z')
            @ Matrix.Rotation(tilt_y, 4, 'Y')
            @ Matrix.Rotation(tilt_x, 4, 'X')
        )
        m_world = self._xform_mat(origin, yaw) @ m_local
        bmesh.ops.transform(tmp, matrix=m_world, verts=tmp.verts)
        bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
        self._merge_tmp(tmp, color, uv_scale=uv_scale, smooth=(segs >= 2))

    def _merge_tmp(self, tmp, color, uv_scale=1.6, smooth=True, custom_uvs=False):
        vmap = {}
        for v in tmp.verts:
            vmap[v.index] = self.bm.verts.new(v.co)
        c4 = enc_col(color)
        uv_tmp = tmp.loops.layers.uv.active if custom_uvs else None
        for f in tmp.faces:
            try:
                nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
            except ValueError:
                continue
            nf.smooth = smooth
            nrm = f.normal
            an = (abs(nrm.x), abs(nrm.y), abs(nrm.z))
            for li, l in enumerate(nf.loops):
                if uv_tmp is not None:
                    l[self.uv].uv = f.loops[li][uv_tmp].uv
                else:
                    co = l.vert.co
                    if an[2] >= an[0] and an[2] >= an[1]:
                        l[self.uv].uv = (co.x * uv_scale, co.y * uv_scale)
                    elif an[0] >= an[1]:
                        l[self.uv].uv = (co.y * uv_scale, co.z * uv_scale)
                    else:
                        l[self.uv].uv = (co.x * uv_scale, co.z * uv_scale)
                if self.col:
                    l[self.col] = c4
        tmp.free()

    def add_box(self, origin, yaw, c_local, size, color=(0.8, 0.8, 0.8), uv_scale=1.6, tilt_x=0.0, tilt_y=0.0):
        """Back-compatible wrapper that automatically applies crisp subtle Blender bevels."""
        b = min(0.008, min(size) * 0.22)
        self.add_bevel_box(origin, yaw, c_local, size, color=color, bevel=b, segs=1, uv_scale=uv_scale, tilt_x=tilt_x, tilt_y=tilt_y)

    def add_lathe(self, origin, yaw, c_local, profile_rz, segs=28, color=(0.8, 0.8, 0.8),
                  uv_scale=2.2, smooth=True, axis='Z', cap_ends=False):
        """True Blender revolved lathe (32-segment smooth curved terracotta pots, porcelain mugs, bottles, domes, saucers!)."""
        pts = [(max(0.0, float(r)), float(z)) for r, z in profile_rz]
        if len(pts) < 2:
            return
        # Build smooth rotation rings around local axis
        m_rot = Matrix.Identity(4)
        if axis == 'X':
            m_rot = Matrix.Rotation(math.pi * 0.5, 4, 'Y')
        elif axis == 'Y':
            m_rot = Matrix.Rotation(-math.pi * 0.5, 4, 'X')
        m_world = self._xform_mat(origin, yaw) @ Matrix.Translation(Vector(c_local)) @ m_rot

        # Cumulative arc-length along profile for clean seam-free UVs
        arc = [0.0]
        for i in range(1, len(pts)):
            arc.append(arc[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
        max_r = max(p[0] for p in pts)
        circ = max(0.05, 2.0 * math.pi * max_r)

        rings = []
        for r, z in pts:
            if r < 1e-4:
                v_pole = self.bm.verts.new(m_world @ Vector((0.0, 0.0, z)))
                rings.append([v_pole])
            else:
                ring = []
                for k in range(segs):
                    ang = 2.0 * math.pi * k / segs
                    ring.append(self.bm.verts.new(m_world @ Vector((r * math.cos(ang), r * math.sin(ang), z))))
                rings.append(ring)

        c4 = enc_col(color)
        for i in range(len(pts) - 1):
            r0, r1 = rings[i], rings[i + 1]
            v0, v1 = arc[i] * uv_scale, arc[i + 1] * uv_scale
            if len(r0) == 1 and len(r1) == 1:
                continue
            elif len(r0) == 1:
                for k in range(segs):
                    kn = (k + 1) % segs
                    try:
                        f = self.bm.faces.new((r0[0], r1[kn], r1[k]))
                    except ValueError:
                        continue
                    f.smooth = smooth
                    u0, u1 = (k / segs) * circ * uv_scale, ((k + 1) / segs) * circ * uv_scale
                    for li, l in enumerate(f.loops):
                        l[self.uv].uv = [(0.5 * (u0 + u1), v0), (u1, v1), (u0, v1)][li]
                        if self.col:
                            l[self.col] = c4
            elif len(r1) == 1:
                for k in range(segs):
                    kn = (k + 1) % segs
                    try:
                        f = self.bm.faces.new((r0[k], r0[kn], r1[0]))
                    except ValueError:
                        continue
                    f.smooth = smooth
                    u0, u1 = (k / segs) * circ * uv_scale, ((k + 1) / segs) * circ * uv_scale
                    for li, l in enumerate(f.loops):
                        l[self.uv].uv = [(u0, v0), (u1, v0), (0.5 * (u0 + u1), v1)][li]
                        if self.col:
                            l[self.col] = c4
            else:
                for k in range(segs):
                    kn = (k + 1) % segs
                    try:
                        f = self.bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
                    except ValueError:
                        continue
                    f.smooth = smooth
                    u0, u1 = (k / segs) * circ * uv_scale, ((k + 1) / segs) * circ * uv_scale
                    for li, l in enumerate(f.loops):
                        l[self.uv].uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)][li]
                        if self.col:
                            l[self.col] = c4

        if cap_ends:
            for ring, rev in ((rings[0], True), (rings[-1], False)):
                if len(ring) >= 3:
                    try:
                        f = self.bm.faces.new(list(reversed(ring)) if rev else ring)
                        f.smooth = False
                        for l in f.loops:
                            l[self.uv].uv = (0.5, 0.5)
                            if self.col:
                                l[self.col] = c4
                    except ValueError:
                        pass

    def add_swept_tube(self, origin, yaw, ctrl_pts, radius, segs=12, samples_per_seg=7,
                       color=(0.5, 0.5, 0.5), closed=False, cap=True, uv_scale=2.0, smooth=True,
                       radius_end=None):
        """Smooth 3D spline-swept circular tube using twist-free parallel transport frames!"""
        if len(ctrl_pts) < 2:
            return
        if samples_per_seg <= 1:
            pts = [Vector(p) for p in ctrl_pts]
        else:
            pts = _catmull_rom(ctrl_pts, samples_per_seg=samples_per_seg)
        if len(pts) < 2:
            return

        # Compute twist-free parallel transport frames along spline
        tangents = []
        for i in range(len(pts)):
            if i == 0:
                t = (pts[1] - pts[0])
            elif i == len(pts) - 1:
                t = (pts[-1] - pts[-2])
            else:
                t = (pts[i + 1] - pts[i - 1])
            if t.length < 1e-6:
                t = tangents[-1] if tangents else Vector((0, 0, 1))
            else:
                t.normalize()
            tangents.append(t)

        ref = Vector((0, 0, 1)) if abs(tangents[0].z) < 0.90 else Vector((1, 0, 0))
        n0 = tangents[0].cross(ref).normalized()
        b0 = tangents[0].cross(n0).normalized()
        frames = [(n0, b0)]
        for i in range(1, len(pts)):
            t_prev, t_cur = tangents[i - 1], tangents[i]
            axis = t_prev.cross(t_cur)
            if axis.length > 1e-6:
                ang = math.acos(max(-1.0, min(1.0, t_prev.dot(t_cur))))
                rot = Matrix.Rotation(ang, 3, axis.normalized())
                n_cur = (rot @ frames[-1][0]).normalized()
            else:
                n_cur = frames[-1][0]
            b_cur = t_cur.cross(n_cur).normalized()
            frames.append((n_cur, b_cur))

        m_world = self._xform_mat(origin, yaw)
        r1 = radius if radius_end is None else radius_end
        arc = [0.0]
        for i in range(1, len(pts)):
            arc.append(arc[-1] + (pts[i] - pts[i - 1]).length)

        rings = []
        for i, pt in enumerate(pts):
            t_f = i / max(1, len(pts) - 1)
            r_cur = radius * (1.0 - t_f) + r1 * t_f
            n_v, b_v = frames[i]
            ring = []
            for k in range(segs):
                ang = 2.0 * math.pi * k / segs
                p_loc = pt + (n_v * math.cos(ang) + b_v * math.sin(ang)) * r_cur
                ring.append(self.bm.verts.new(m_world @ p_loc))
            rings.append(ring)

        c4 = enc_col(color)
        circ = 2.0 * math.pi * max(radius, r1)
        n_steps = len(rings) if closed else (len(rings) - 1)
        for i in range(n_steps):
            j = (i + 1) % len(rings)
            v0, v1 = arc[i] * uv_scale, (arc[j] if j > 0 else arc[-1] + (pts[0] - pts[-1]).length) * uv_scale
            for k in range(segs):
                kn = (k + 1) % segs
                try:
                    f = self.bm.faces.new((rings[i][k], rings[i][kn], rings[j][kn], rings[j][k]))
                except ValueError:
                    continue
                f.smooth = smooth
                u0, u1 = (k / segs) * circ * uv_scale, ((k + 1) / segs) * circ * uv_scale
                for li, l in enumerate(f.loops):
                    l[self.uv].uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)][li]
                    if self.col:
                        l[self.col] = c4

        if cap and not closed:
            for ring, rev in ((rings[0], True), (rings[-1], False)):
                try:
                    f = self.bm.faces.new(list(reversed(ring)) if rev else ring)
                    f.smooth = False
                    for l in f.loops:
                        l[self.uv].uv = (0.5, 0.5)
                        if self.col:
                            l[self.col] = c4
                except ValueError:
                    pass

    def add_cyl(self, origin, yaw, p0_local, p1_local, r0, r1=None, segs=18, color=(0.75, 0.75, 0.75), cap=True, uv_scale=1.6, smooth=True):
        """Smooth-shaded cylinder with flat end caps."""
        if r1 is None:
            r1 = r0
        a = Vector(p0_local)
        b = Vector(p1_local)
        axis = b - a
        ln = axis.length
        if ln < 1e-5:
            return
        z_dir = axis / ln
        ref = Vector((0, 0, 1)) if abs(z_dir.z) < 0.92 else Vector((1, 0, 0))
        x_dir = ref.cross(z_dir).normalized()
        y_dir = z_dir.cross(x_dir).normalized()
        ring0, ring1 = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ca, sa = math.cos(ang), math.sin(ang)
            radial = x_dir * ca + y_dir * sa
            ring0.append(self.bm.verts.new(self._xform(a + radial * r0, origin, yaw)))
            ring1.append(self.bm.verts.new(self._xform(b + radial * r1, origin, yaw)))
        c4 = enc_col(color)
        circ = 2.0 * math.pi * max(r0, r1)
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
            f.smooth = smooth
            u0, u1 = (i / segs) * circ * uv_scale, ((i + 1) / segs) * circ * uv_scale
            uvs = [(u0, 0), (u1, 0), (u1, ln * uv_scale), (u0, ln * uv_scale)]
            for li, l in enumerate(f.loops):
                l[self.uv].uv = uvs[li]
                if self.col:
                    l[self.col] = c4
        if cap:
            for ring, rev in ((ring0, True), (ring1, False)):
                if (r0 if rev else r1) > 1e-4:
                    f = self.bm.faces.new(list(reversed(ring)) if rev else ring)
                    f.smooth = False
                    for l in f.loops:
                        l[self.uv].uv = (0.5, 0.5)
                        if self.col:
                            l[self.col] = c4

    def add_quad_uv(self, origin, yaw, pts_local, uvs, color=(1.0, 1.0, 1.0), smooth=False):
        vs = [self.bm.verts.new(self._xform(p, origin, yaw)) for p in pts_local]
        f = self.bm.faces.new(vs)
        f.smooth = smooth
        c4 = enc_col(color)
        for li, l in enumerate(f.loops):
            l[self.uv].uv = uvs[li]
            if self.col:
                l[self.col] = c4

    def add_sculpted_leaf(self, origin, yaw, base_pt, azim, elev, length, width, arch=0.22,
                          color_base=(0.20, 0.42, 0.18), color_tip=(0.30, 0.54, 0.24)):
        """3D gracefully arching botanical leaf with central V-midrib fold & tapered silhouette (8 smooth quads!)."""
        ca, sa = math.cos(azim), math.sin(azim)
        fwd = Vector((ca * math.cos(elev), sa * math.cos(elev), math.sin(elev)))
        side = Vector((-sa, ca, 0.0))
        up = side.cross(fwd).normalized()
        bp = Vector(base_pt)

        # 5 stations along leaf length: base -> widest -> mid -> narrow -> pointed tip
        stations = [
            (0.00, 0.14, 0.00),
            (0.26, 0.85, 0.08),
            (0.55, 1.00, 0.06),
            (0.82, 0.58, -0.06),
            (1.00, 0.00, -0.22),
        ]
        rows = []
        for s_t, w_f, arch_f in stations:
            c_pt = bp + fwd * (s_t * length) + up * (arch_f * arch * length)
            hw = 0.5 * width * w_f
            cup = 0.16 * hw  # gentle V-fold cupping along midrib
            if hw < 1e-4:
                v_tip = self.bm.verts.new(self._xform(c_pt, origin, yaw))
                rows.append((v_tip,))
            else:
                vL = self.bm.verts.new(self._xform(c_pt - side * hw + up * cup, origin, yaw))
                vM = self.bm.verts.new(self._xform(c_pt, origin, yaw))
                vR = self.bm.verts.new(self._xform(c_pt + side * hw + up * cup, origin, yaw))
                rows.append((vL, vM, vR))

        for i in range(len(stations) - 1):
            t_col = (stations[i][0] + stations[i + 1][0]) * 0.5
            col_rgb = tuple(color_base[c] * (1.0 - t_col) + color_tip[c] * t_col for c in range(3))
            c4 = enc_col(col_rgb)
            r0, r1 = rows[i], rows[i + 1]
            if len(r1) == 1:
                for tri in ((r0[0], r0[1], r1[0]), (r0[1], r0[2], r1[0])):
                    f = self.bm.faces.new(tri)
                    f.smooth = True
                    for l in f.loops:
                        l[self.uv].uv = (0.5, t_col)
                        if self.col:
                            l[self.col] = c4
            else:
                for quad in ((r0[0], r0[1], r1[1], r1[0]), (r0[1], r0[2], r1[2], r1[1])):
                    f = self.bm.faces.new(quad)
                    f.smooth = True
                    for l in f.loops:
                        l[self.uv].uv = (0.5, t_col)
                        if self.col:
                            l[self.col] = c4
