"""
Pass B Sculpted 3D Coastal Mountain-Foot Transition, River Gorge Integration,
and Architecturally Grounded Hillside Tree Terraces for 「翠岭私享」 & 「翠岭恒流源头」.

Built natively in Blender 5.3 using bmesh + living_craft_kit.CraftBucket:
  1. Organic stratified coastal limestone/granite boulders (subdivided deformed icospheres
     with natural flat geological bedding shelves, smooth beveled crag ribs, vertex-color
     base AO + moss bias + waterline dampness driving coastal_rock.gdshader!).
  2. Lush 3D botanical hillside greenery (arching tropical fern rosettes, broad-leaf
     coastal elephant-ear/banana shrubs, cascading ivy drapes, and sloped 3D grass tufts
     matching nursery.gdshader!).
  3. Continuous warm travertine stepped coastal retaining curbs & planted garden beds along
     the entire upstream pass (X=-54..-12.5, X=+9.5..+25.4, X=+38.5..+54.0), completely
     dissolving the razor-straight N=644 floor-meets-slope crease while keeping all walkways
     and street-tree root wells cleanly preserved!
  4. Natural Mountain-Gorge integration around the 3-arch River Headgate (west & east
     bedrock buttresses, mossy layered gorge crown behind the parapet, rocky spring vault
     wrapping the galvanized water-feed pipe behind the Flow Gauge Cabinet!).
  5. Grounded battered warm-stone retaining pads + deeply embedded bedrock shoulders for
     ALL hillside artificial trees (G-01, G-02, G-04, G-09, G-11, G-14, G-15), permanently
     eradicating floating rock-potato silhouettes from every viewing angle!
"""

import math
import random
import bmesh
from mathutils import Euler, Vector

from living_craft_kit import enc_col, enc_srgb_for_nursery

TERRACE_Z = 10.00


def _h3(x: float, y: float, z: float, seed: float) -> float:
    """Deterministic smooth 3D trigonometric pseudo-fBm for stratified geological rock sculpting."""
    a = math.sin(x * 1.7 + y * 0.9 + seed * 1.13) * math.cos(z * 1.4 - x * 0.6 + seed * 0.71)
    b = math.sin(y * 2.9 - z * 2.1 + seed * 2.37) * math.cos(x * 2.5 + y * 1.1 - seed * 1.53)
    c = math.sin(z * 4.3 + x * 3.7 - y * 3.1 + seed * 3.89)
    return 0.56 * a + 0.30 * b + 0.14 * c


def add_coastal_boulder(rock_bucket, origin, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0,
                        seed=101, moss_bias=0.52, damp_bias=0.0, flat_top=0.35, subdiv=2):
    """
    Sculpt a crisp, faceted coastal limestone/granite crag boulder directly into rock_bucket:
      - Uses 7-9 deterministic geological cleavage planes (Voronoi-style planar rock carving!)
        + stepped limestone strata ledges + beveled crisp edges -> ZERO smooth clay balloons!
      - Vertex Color encodes (R=AO/shade, G=moss_bias, B=damp_bias) read directly in linear space
        by coastal_rock.gdshader.
    """
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=subdiv, radius=1.0)
    rng = random.Random(seed)
    s_off = rng.uniform(0.0, 50.0)
    rot_m = Euler((pitch, roll, yaw), 'XYZ').to_matrix()
    ox, oy, oz = origin

    # Generate 8 deterministic geological cleavage planes carving crisp chiseled rock faces!
    planes = []
    for k in range(8):
        th = (k / 8.0) * math.tau + rng.uniform(-0.32, 0.32)
        ph = rng.uniform(-0.28, 0.68)
        pn = Vector((math.cos(ph) * math.cos(th), math.cos(ph) * math.sin(th), math.sin(ph))).normalized()
        pd = rng.uniform(0.74, 0.94)
        planes.append((pn, pd))
    # Horizontal top limestone bedding plane
    top_d = 1.0 - flat_top * rng.uniform(0.70, 1.05)

    v_map = {}
    v_meta = {}
    for v in tmp.verts:
        p = v.co.copy()
        nx, ny, nz = p.x, p.y, p.z
        # Soft geological strata irregularity
        n1 = _h3(nx * 1.25, ny * 1.25, nz * 1.45, s_off)
        strata = 0.065 * math.sin(nz * 5.8 + n1 * 1.4 + s_off)
        # Apply crisp cleavage plane clipping in unit sphere space (with slight rounded shoulder!)
        q = Vector((nx, ny, nz)) * (1.0 + 0.16 * n1 + strata)
        for pn, pd in planes:
            proj = q.dot(pn)
            if proj > pd:
                q -= pn * ((proj - pd) * 0.78)
        if q.z > top_d:
            q.z = top_d + (q.z - top_d) * 0.28

        px = q.x * rx
        py = q.y * ry
        pz = q.z * rz
        # Broad-base grounding flare so rock ledges sit solidly into mountain slopes
        if pz < 0.0:
            flare = 1.0 + min(0.24, (-pz / max(0.2, rz)) * 0.22)
            px *= flare
            py *= flare
            pz *= 1.15
        wp = rot_m @ Vector((px, py, pz)) + Vector((ox, oy, oz))
        nv = rock_bucket.bm.verts.new(wp)
        v_map[v] = nv
        h_frac = max(0.0, min(1.0, (nz + 1.0) * 0.5))
        ao = max(0.56, min(1.04, 0.62 + 0.40 * h_frac + 0.10 * n1))
        m_val = max(0.0, min(1.0, moss_bias + 0.18 * n1))
        v_meta[nv] = (ao, m_val, damp_bias)

    for f in tmp.faces:
        verts = [v_map[v] for v in f.verts]
        try:
            nf = rock_bucket.bm.faces.new(verts)
        except ValueError:
            continue
        # Crisp flat geological rock planes (eliminates smooth inflated clay-potato shading!)
        nf.smooth = False
        for l in nf.loops:
            ao, mv, dv = v_meta[l.vert]
            l[rock_bucket.uv].uv = (l.vert.co.x * 0.25, l.vert.co.z * 0.25)
            if rock_bucket.col:
                l[rock_bucket.col] = (ao, mv, dv, 1.0)
    tmp.free()


def add_rock_cluster(rock_bucket, ground_z, cx, cn, span_x, span_n, height, n_rocks=5,
                     seed=201, moss_bias=0.55, damp_bias=0.0, z_override=None, embed=0.45):
    """Build a cohesive interlocking cluster of 1 hero boulder + satellite coastal rocks sunk deeply into terrain."""
    rng = random.Random(seed)
    for i in range(n_rocks):
        if i == 0:
            dx, dn = 0.0, 0.0
            rx = span_x * rng.uniform(0.46, 0.62)
            ry = span_n * rng.uniform(0.46, 0.62)
            rz = height * rng.uniform(0.85, 1.05)
        else:
            ang = (i - 1) * (math.tau / max(1, n_rocks - 1)) + rng.uniform(-0.45, 0.45)
            dist_f = rng.uniform(0.32, 0.68)
            dx = math.cos(ang) * span_x * 0.48 * dist_f
            dn = math.sin(ang) * span_n * 0.48 * dist_f
            rx = span_x * rng.uniform(0.24, 0.44)
            ry = span_n * rng.uniform(0.24, 0.44)
            rz = height * rng.uniform(0.45, 0.82)
        wx, wn = cx + dx, cn + dn
        gz = z_override if z_override is not None else ground_z(wx, wn)
        oz = gz + rz * 0.42 - embed
        add_coastal_boulder(
            rock_bucket, (wx, wn, oz), rx, ry, rz,
            yaw=rng.uniform(0.0, math.tau),
            pitch=rng.uniform(-0.18, 0.18),
            roll=rng.uniform(-0.18, 0.18),
            seed=seed * 19 + i * 7,
            moss_bias=moss_bias + rng.uniform(-0.10, 0.10),
            damp_bias=damp_bias,
            flat_top=rng.uniform(0.25, 0.45),
            subdiv=2,
        )


def add_tropical_fern_rosette(foliage, origin, scale=1.0, seed=301, tilt_south=0.18, n_fronds=16):
    """Graceful arching 3D tropical coastal fern rosette with full multi-tier sculpted fronds."""
    rng = random.Random(seed)
    c_base_list = [
        enc_srgb_for_nursery((0.12, 0.35, 0.13))[:3],
        enc_srgb_for_nursery((0.16, 0.40, 0.15))[:3],
    ]
    c_tip_list = [
        enc_srgb_for_nursery((0.26, 0.54, 0.20))[:3],
        enc_srgb_for_nursery((0.35, 0.60, 0.22))[:3],
    ]
    for i in range(n_fronds):
        tier = 0 if i < int(n_fronds * 0.60) else 1
        ang = (i / max(1, n_fronds)) * math.tau + rng.uniform(-0.22, 0.22)
        pitch = rng.uniform(0.18, 0.48) if tier == 0 else rng.uniform(0.58, 1.02)
        pitch -= tilt_south * math.sin(ang)
        f_len = scale * (rng.uniform(0.82, 1.24) if tier == 0 else rng.uniform(0.55, 0.85))
        f_wid = f_len * rng.uniform(0.32, 0.44)
        foliage.add_sculpted_leaf(
            origin, 0.0, (rng.uniform(-0.08, 0.08) * scale, rng.uniform(-0.08, 0.08) * scale, 0.05 * scale),
            ang, pitch, f_len, f_wid, arch=rng.uniform(0.32, 0.50),
            color_base=rng.choice(c_base_list), color_tip=rng.choice(c_tip_list),
        )


def add_broadleaf_tropical_shrub(foliage, origin, scale=1.0, seed=401, bloom=False, n_leaves=26):
    """Lush South-American coastal broad-leaf shrub (philodendron / strelitzia / ginger foliage)."""
    rng = random.Random(seed)
    bases = [
        enc_srgb_for_nursery((0.11, 0.32, 0.14))[:3],
        enc_srgb_for_nursery((0.16, 0.40, 0.16))[:3],
        enc_srgb_for_nursery((0.20, 0.44, 0.15))[:3],
    ]
    tips = [
        enc_srgb_for_nursery((0.25, 0.52, 0.20))[:3],
        enc_srgb_for_nursery((0.34, 0.58, 0.23))[:3],
        enc_srgb_for_nursery((0.40, 0.62, 0.22))[:3],
    ]
    for i in range(n_leaves):
        ang = rng.uniform(0.0, math.tau)
        elev = rng.uniform(0.12, 0.92)
        off_r = rng.uniform(0.0, 0.44) * scale
        off_z = rng.uniform(0.04, 0.48) * scale
        l_len = scale * rng.uniform(0.75, 1.32)
        l_wid = l_len * rng.uniform(0.46, 0.66)
        foliage.add_sculpted_leaf(
            origin, 0.0, (off_r * math.cos(ang), off_r * math.sin(ang), off_z),
            ang + rng.uniform(-0.3, 0.3), elev, l_len, l_wid, arch=rng.uniform(0.22, 0.38),
            color_base=rng.choice(bases), color_tip=rng.choice(tips),
        )
    if bloom:
        b_col = enc_srgb_for_nursery(rng.choice([(0.84, 0.36, 0.24), (0.88, 0.66, 0.20)]))[:3]
        b_tip = enc_srgb_for_nursery((0.95, 0.74, 0.38))[:3]
        for k in range(7):
            a = rng.uniform(0.0, math.tau)
            rr = rng.uniform(0.14, 0.48) * scale
            foliage.add_sculpted_leaf(
                origin, 0.0, (rr * math.cos(a), rr * math.sin(a), rng.uniform(0.40, 0.68) * scale),
                a, rng.uniform(0.45, 0.95), 0.34 * scale, 0.22 * scale, arch=0.18,
                color_base=b_col, color_tip=b_tip,
            )


def add_cascading_vine_curtain(foliage, origin, yaw, width, drop, seed=501, density=18):
    """Organic trailing coastal ivy draping gently down over stone cornices, walls & gorge rocks."""
    rng = random.Random(seed)
    c_b = enc_srgb_for_nursery((0.14, 0.36, 0.15))[:3]
    c_t = enc_srgb_for_nursery((0.26, 0.50, 0.20))[:3]
    for i in range(density):
        u = ((i + 0.5) / density - 0.5) * width + rng.uniform(-0.14, 0.14)
        hang = rng.uniform(0.12, drop)
        n_steps = max(2, int(hang / 0.28))
        for s in range(n_steps):
            t = s / max(1, n_steps - 1)
            lz = -t * hang
            lx = 0.08 + 0.10 * math.sin(t * 2.6 + i)
            ly = u + rng.uniform(-0.08, 0.08)
            foliage.add_sculpted_leaf(
                origin, yaw, (lx, ly, lz),
                rng.uniform(-0.65, 0.65),
                rng.uniform(-1.15, -0.45),
                rng.uniform(0.24, 0.42), rng.uniform(0.16, 0.26), arch=0.20,
                color_base=c_b, color_tip=c_t,
            )


def add_hillside_grass_drift(foliage, ground_z, x0, x1, n0, n1, count=40, seed=601, z_max=17.5, bed_z=10.46):
    """Sloped 3D coastal meadow grass tufts feathering the seam between rocks, curbs, and mountain turf."""
    rng = random.Random(seed)
    g_b = enc_srgb_for_nursery((0.14, 0.36, 0.12))[:3]
    g_t = enc_srgb_for_nursery((0.30, 0.54, 0.18))[:3]
    for i in range(count):
        wx = rng.uniform(x0, x1)
        wn = rng.uniform(n0, n1)
        wz = ground_z(wx, wn)
        if wn < 645.2:
            wz = max(wz, bed_z)
        if wz > z_max or wz < 9.7:
            continue
        # Each tuft = 4 fanning grass blades rooted cleanly at the soil/slope surface!
        for b in range(4):
            ang = rng.uniform(0.0, math.tau)
            foliage.add_sculpted_leaf(
                (wx, wn, wz - 0.03), 0.0, (0, 0, 0),
                ang, rng.uniform(0.65, 1.15),
                rng.uniform(0.38, 0.68), rng.uniform(0.11, 0.17), arch=0.30,
                color_base=g_b, color_tip=g_t,
            )


def add_flank_grass_strip(foliage, ground_z, pts_xy, count=90, seed=2360, depth_min=0.45, depth_max=4.2, z_max=16.0):
    """Scatter 3D sloped grass tufts strictly BEHIND (left/mountain-ward of) a curved flank curb polyline — ZERO plaza bleed!"""
    rng = random.Random(seed)
    g_b = enc_srgb_for_nursery((0.14, 0.36, 0.12))[:3]
    g_t = enc_srgb_for_nursery((0.30, 0.54, 0.18))[:3]
    segs = []
    tot_l = 0.0
    for i in range(len(pts_xy) - 1):
        p0, p1 = pts_xy[i], pts_xy[i + 1]
        l = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if l > 0.1:
            z0 = p0[2] if len(p0) >= 3 else TERRACE_Z
            z1 = p1[2] if len(p1) >= 3 else TERRACE_Z
            segs.append((p0[0], p0[1], z0, p1[0], p1[1], z1, l))
            tot_l += l
    if tot_l <= 0.1:
        return
    for _ in range(count):
        s_pick = rng.uniform(0.0, tot_l)
        acc = 0.0
        for x0, n0, z0, x1, n1, z1, l in segs:
            if acc + l >= s_pick or (x0 == segs[-1][0] and n0 == segs[-1][1]):
                t = max(0.0, min(1.0, (s_pick - acc) / l))
                yaw = math.atan2(n1 - n0, x1 - x0)
                nx_in, ny_in = -math.sin(yaw), math.cos(yaw)
                d_in = rng.uniform(depth_min, depth_max)
                wx = x0 + (x1 - x0) * t + nx_in * d_in
                wn = n0 + (n1 - n0) * t + ny_in * d_in
                cz = z0 + (z1 - z0) * t
                wz = max(ground_z(wx, wn), cz + 0.44 if d_in < 2.2 else ground_z(wx, wn))
                if wz > z_max or wz < 8.0:
                    break
                for _b in range(4):
                    foliage.add_sculpted_leaf(
                        (wx, wn, wz - 0.03), 0.0, (0, 0, 0),
                        rng.uniform(0.0, math.tau), rng.uniform(0.65, 1.15),
                        rng.uniform(0.38, 0.68), rng.uniform(0.11, 0.17), arch=0.30,
                        color_base=g_b, color_tip=g_t,
                    )
                break
            acc += l


def add_curved_stone_retaining_curb(clay, satin, pts_xy, z_base=TERRACE_Z, height=0.58,
                                    width=0.46, add_cap=True, add_soil_bed=True, ground_z=None, back_depth=2.6):
    """
    Build a smooth segmented warm-travertine coastal garden retaining curb along polyline `pts_xy`!
    Supports 2-tuples `(x, n)` (at `z_base`) or 3-tuples `(x, n, z)` for smoothly sloped road ramps.
    - Front face (right side of polyline travel): dressed warm stone curb + beveled coping cap + teal trim bead.
    - Rear bed (left side of polyline travel): gently sloped mossy earth backfill tying cleanly into `ground_z`.
    """
    c_wall = (0.84, 0.81, 0.74)
    c_cap  = (0.91, 0.88, 0.81)
    c_trim = (0.11, 0.42, 0.44)
    c_soil = (0.28, 0.36, 0.20)

    pts_3 = [(p[0], p[1], p[2] if len(p) >= 3 else z_base) for p in pts_xy]
    for i in range(len(pts_3) - 1):
        x0, n0, z0 = pts_3[i]
        x1, n1, z1 = pts_3[i + 1]
        seg_l = math.hypot(x1 - x0, n1 - n0)
        if seg_l < 0.08:
            continue
        yaw = math.atan2(n1 - n0, x1 - x0)  # Local +X along segment, local +Y = LEFT/mountain-ward!
        pitch = -math.atan2(z1 - z0, seg_l)  # tilt_y tilts local +X downward for +tilt_y -> negate!
        mx, mn, mz = 0.5 * (x0 + x1), 0.5 * (n0 + n1), 0.5 * (z0 + z1)
        seg_3d = math.hypot(seg_l, z1 - z0)
        # Main masonry wall body extending -0.25m below plaza for 100% solid grounding
        clay.add_bevel_box((mx, mn, mz + height * 0.5 - 0.12), yaw, (0, 0, 0),
                           (seg_3d + 0.18, width, height + 0.24), color=c_wall, bevel=0.020, segs=2, tilt_y=pitch, uv_scale=0.65)
        if add_cap:
            clay.add_bevel_box((mx, mn, mz + height + 0.045), yaw, (0, 0, 0),
                               (seg_3d + 0.22, width + 0.12, 0.095), color=c_cap, bevel=0.016, segs=2, tilt_y=pitch, uv_scale=0.75)
            # Delicate coastal teal recessed shadow-reveal bead beneath coping cap!
            satin.add_bevel_box((mx, mn, mz + height - 0.02), yaw, (0, -width * 0.5 - 0.01, 0),
                                (seg_3d + 0.12, 0.03, 0.055), color=c_trim, bevel=0.004, tilt_y=pitch)
        # Sloped mossy earth fill sheet behind curb climbing cleanly into the mountain slope!
        if add_soil_bed and ground_z is not None:
            nx_in = -math.sin(yaw)
            ny_in =  math.cos(yaw)
            bx0, bn0 = x0 + nx_in * back_depth, n0 + ny_in * back_depth
            bx1, bn1 = x1 + nx_in * back_depth, n1 + ny_in * back_depth
            fx0, fn0 = x0 + nx_in * (width * 0.30), n0 + ny_in * (width * 0.30)
            fx1, fn1 = x1 + nx_in * (width * 0.30), n1 + ny_in * (width * 0.30)
            zf0 = z0 + height - 0.04
            zf1 = z1 + height - 0.04
            zb0 = max(zf0 + 0.15, ground_z(bx0, bn0) - 0.10)
            zb1 = max(zf1 + 0.15, ground_z(bx1, bn1) - 0.10)
            clay.add_quad_uv((0, 0, 0), 0.0,
                             [(fx0, fn0, zf0), (fx1, fn1, zf1), (bx1, bn1, zb1), (bx0, bn0, zb0)],
                             [(0, 0), (seg_l * 0.4, 0), (seg_l * 0.4, 1.0), (0, 1.0)], color=c_soil)


def _add_flank_curb_colliders(colliders, pts_xy, base_name, depth=3.0):
    """Emit oriented low curb colliders shifted inward (left of travel) behind diagonal flank curbs."""
    for i in range(len(pts_xy) - 1):
        p0, p1 = pts_xy[i], pts_xy[i + 1]
        x0, n0 = p0[0], p0[1]
        x1, n1 = p1[0], p1[1]
        z0 = p0[2] if len(p0) >= 3 else TERRACE_Z
        z1 = p1[2] if len(p1) >= 3 else TERRACE_Z
        seg_l = math.hypot(x1 - x0, n1 - n0)
        if seg_l < 0.5:
            continue
        yaw_b = math.atan2(n1 - n0, x1 - x0)
        nx_in, ny_in = -math.sin(yaw_b), math.cos(yaw_b)
        mx = 0.5 * (x0 + x1) + nx_in * (depth * 0.5 - 0.15)
        mn = 0.5 * (n0 + n1) + ny_in * (depth * 0.5 - 0.15)
        # Blender +Y = Godot -Z -> Godot Y-rotation matches Blender yaw_b directly for box along local +X!
        colliders.append({
            "name": f"{base_name}_{i}",
            "x": round(mx, 2), "y": round(min(z0, z1), 2), "z": round(-mn, 2),
            "sx": round(seg_l + 0.35, 2), "sy": 1.15, "sz": round(depth, 2),
            "yaw": round(yaw_b, 4),
        })


def _pave_ramp_z(n_val: float) -> float:
    """Exact pavement Z elevation on the gentle approach ramp south of N=608 (N=596: 8.08 -> N=608: 10.00)."""
    if n_val >= 608.0:
        return TERRACE_Z
    return max(7.80, 10.00 - (608.0 - n_val) * 0.16)


def build_grounded_hillside_terrace(B, origin, yaw, ground_z_fn, top_r=0.58, seed=101,
                                    connect_to_foot=False):
    """
    Replaces the old floating green-blob hillside berm on ALL 7 hillside artificial trees & stumps!
    Builds an architecturally grounded coastal stone retaining pad + deeply embedded bedrock
    boulders plunging -1.5m into the real Z(X, N) mountain mesh (ZERO floating undersides!)
    plus lush tropical fern & shrub skirts feathering seamlessly into the hillside!
    Returns `z_top` (local z of sawn wood annual-ring top surface).
    """
    wood, rings, clay, satin, rock, foliage = B["wood"], B["rings"], B["clay"], B["satin"], B["rock"], B["foliage"]
    ox, on, oz = origin
    cy, sy = math.cos(yaw), math.sin(yaw)
    segs = 28

    # Sample actual hillside elevation around the stump perimeter & pad perimeter
    inner_zs = []
    pad_zs = []
    for i in range(segs):
        a = math.tau * i / segs
        for r_s, arr in ((top_r * 1.05, inner_zs), (top_r * 1.95, pad_zs)):
            wx = ox + r_s * math.cos(a)
            wn = on + r_s * math.sin(a)
            arr.append(ground_z_fn(wx, wn) - oz)

    # Seat top of stone retaining terrace cleanly flush with uphill slope!
    z_pad_top = max(0.28, max(inner_zs) + 0.08)
    z_top = z_pad_top + 0.26  # Neat 26cm sawn old-growth bark collar emerging above the stone tree-well!
    z_skirt_bot = min(pad_zs) - 1.95  # Plunge deeply below downhill slope -> ZERO floating underside!

    # 1. Compact dark-wood sawn stump crown (top 26cm above stone planter coping!)
    c_bark = (0.30, 0.22, 0.16)
    c_bark_dk = (0.24, 0.17, 0.12)
    w_rows = []
    for frac, r_mult, flute in ((0.0, 1.08, 0.03), (0.5, 1.04, 0.02), (1.0, 1.00, 0.015)):
        row = []
        for i in range(segs):
            a = math.tau * i / segs
            wob = 1.0 + 0.030 * math.sin(a * 3.0 + 0.4) + 0.020 * math.sin(a * 5.0 - 1.1) + flute * math.sin(a * 7.0 + 0.9)
            rl = top_r * r_mult * wob
            zl = (z_pad_top - 0.16) + frac * (z_top - (z_pad_top - 0.16))
            row.append(wood.bm.verts.new(wood._xform((rl * math.cos(a), rl * math.sin(a), zl), origin, yaw)))
        w_rows.append((frac, row))
    c4_t, c4_b = enc_col(c_bark), enc_col(c_bark_dk)
    for ri in range(2):
        f0, r0 = w_rows[ri]
        f1, r1 = w_rows[ri + 1]
        c4 = c4_b if ri == 0 else c4_t
        for i in range(segs):
            ni = (i + 1) % segs
            f = wood.bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
            f.smooth = True
            for li, l in enumerate(f.loops):
                l[wood.uv].uv = [(i / segs * 3.0, f0), ((i + 1) / segs * 3.0, f0), ((i + 1) / segs * 3.0, f1), (i / segs * 3.0, f1)][li]
                if wood.col:
                    l[wood.col] = c4

    # 2. Grounded Battered Warm-Travertine Coastal Stone Tree-Well Pad (circular dressed coping + flared masonry base!)
    c_stone = (0.83, 0.80, 0.73)
    c_cap   = (0.90, 0.87, 0.80)
    c_soil  = (0.27, 0.34, 0.19)
    r_pad = top_r * 1.62
    # Battered masonry retaining cylinder plunging all the way down to z_skirt_bot (-1.35m inside mountain!)
    clay.add_lathe(origin, 0.0, (0, 0, z_skirt_bot), [
        (r_pad * 1.24, 0.0),
        (r_pad * 1.06, (z_pad_top - z_skirt_bot) * 0.72),
        (r_pad * 0.98, z_pad_top - z_skirt_bot - 0.12),
    ], segs=24, color=c_stone)
    # Crisp dressed travertine coping ring framing the artificial tree stump
    clay.add_lathe(origin, 0.0, (0, 0, z_pad_top - 0.14), [
        (r_pad * 1.05, 0.0),
        (r_pad * 1.06, 0.13),
        (r_pad * 1.01, 0.16),
        (r_pad * 0.80, 0.16),
        (r_pad * 0.78, 0.08),
        (0.0, 0.08),
    ], segs=24, color=c_cap)
    # Mossy mulch soil bed inside the stone well around the sawn stump
    clay.add_lathe(origin, 0.0, (0, 0, z_pad_top - 0.04), [
        (r_pad * 0.82, 0.0), (r_pad * 0.80, 0.06), (0.0, 0.06),
    ], segs=20, color=c_soil)
    # Subtle coastal teal bead ring just under the coping (ties right into the Pavilion & Archway language!)
    satin.add_lathe(origin, 0.0, (0, 0, z_pad_top - 0.21), [
        (r_pad * 1.02, 0.0), (r_pad * 1.02, 0.06),
    ], segs=24, color=(0.11, 0.42, 0.44))

    # 3. Sculpted Mossy Hillside Earth-Rock Shoulders deeply embedded into the slope (no perched gray stones from afar!)
    rng = random.Random(seed * 23 + 11)
    is_upper = oz > 15.2
    moss_b = 0.94 if is_upper else 0.78
    r_sc = 0.78 if is_upper else 0.96
    z_sink = -0.34 if is_upper else 0.04
    for k, (ang_deg, dist_m, rx_m, ry_m, rz_m) in enumerate([
        (-138.0, 1.18, 1.35 * r_sc, 1.15 * r_sc, 1.10 * r_sc),
        ( -90.0, 1.32, 1.65 * r_sc, 1.25 * r_sc, 1.28 * r_sc),
        ( -42.0, 1.18, 1.35 * r_sc, 1.15 * r_sc, 1.10 * r_sc),
    ]):
        a = math.radians(ang_deg) + rng.uniform(-0.14, 0.14)
        bx = ox + r_pad * dist_m * math.cos(a)
        bn = on + r_pad * dist_m * math.sin(a)
        bgz = ground_z_fn(bx, bn)
        bz_center = min(oz + z_pad_top - 0.62, bgz + z_sink)
        add_coastal_boulder(
            rock, (bx, bn, bz_center), rx_m, ry_m, rz_m,
            yaw=rng.uniform(0, math.tau), pitch=rng.uniform(-0.12, 0.12),
            seed=seed * 37 + k * 13, moss_bias=moss_b, flat_top=0.45, subdiv=2,
        )

    # Extra stepped rock ridge bridging G-02 / G-04 cleanly down toward the N=644 mountain-foot belt!
    if connect_to_foot:
        for step_k in range(2):
            dn_s = -(2.25 + step_k * 1.45)
            dx_s = rng.uniform(-0.65, 0.65)
            wx, wn = ox + dx_s, on + dn_s
            if wn < 643.8:
                continue
            wz = ground_z_fn(wx, wn)
            add_coastal_boulder(
                rock, (wx, wn, wz - 0.10),
                rng.uniform(1.45, 2.05), rng.uniform(1.10, 1.45), rng.uniform(0.95, 1.35),
                yaw=rng.uniform(0, math.tau), seed=seed * 53 + step_k * 17,
                moss_bias=0.72, flat_top=0.38, subdiv=2,
            )
            add_tropical_fern_rosette(foliage, (wx + rng.uniform(-0.7, 0.7), wn - 0.4, ground_z_fn(wx, wn - 0.4) - 0.05),
                                      scale=rng.uniform(0.95, 1.25), seed=seed * 61 + step_k, n_fronds=10)

    # 4. Lush 3D Hillside Ferns & Tropical Shrubs embracing the terrace skirt so it grows organically out of the slope!
    for fk in range(5):
        fa = math.radians(-165.0 + fk * 38.0) + rng.uniform(-0.15, 0.15)
        fr = r_pad * rng.uniform(1.18, 1.58)
        fx, fn = ox + fr * math.cos(fa), on + fr * math.sin(fa)
        fz = max(ground_z_fn(fx, fn), oz + z_pad_top - 0.72)
        if fk % 2 == 0:
            add_tropical_fern_rosette(foliage, (fx, fn, fz - 0.05), scale=rng.uniform(0.85, 1.18),
                                      seed=seed * 41 + fk, n_fronds=10)
        else:
            add_broadleaf_tropical_shrub(foliage, (fx, fn, fz - 0.08), scale=rng.uniform(0.68, 0.96),
                                         seed=seed * 43 + fk, bloom=(fk == 1), n_leaves=14)

    # 5. Crisp varnished concentric annual-ring sawn top disc (planar radial UVs!)
    c4 = enc_col((0.95, 0.92, 0.86))
    v_c = rings.bm.verts.new(rings._xform((0.0, 0.0, z_top + 0.003), origin, yaw))
    ring = []
    for i in range(segs):
        a = math.tau * i / segs
        wob = 1.0 + 0.030 * math.sin(a * 3.0 + 0.4) + 0.020 * math.sin(a * 5.0 - 1.1)
        px = top_r * 0.99 * wob * math.cos(a)
        py = top_r * 0.99 * wob * math.sin(a)
        ring.append((rings.bm.verts.new(rings._xform((px, py, z_top + 0.003), origin, yaw)), a, wob))
    for i in range(segs):
        v1, a1, w1 = ring[i]
        v2, a2, w2 = ring[(i + 1) % segs]
        f = rings.bm.faces.new((v_c, v1, v2))
        f.smooth = False
        uvs = [(0.5, 0.5),
               (0.5 + 0.47 * w1 * math.cos(a1), 0.5 + 0.47 * w1 * math.sin(a1)),
               (0.5 + 0.47 * w2 * math.cos(a2), 0.5 + 0.47 * w2 * math.sin(a2))]
        for li, l in enumerate(f.loops):
            l[rings.uv].uv = uvs[li]
            if rings.col:
                l[rings.col] = c4

    return z_top


def build_river_gorge_integration(B, ground_z, colliders):
    """
    Naturally embeds the 3-arch 「翠岭恒流源头 · 一级循环水闸」 river headgate into a sculpted
    rocky, fern-draped coastal mountain gorge so it feels carved out of living mountain bedrock
    rather than a rectangular box pasted onto a bare slope!
      - Keeps all 3 arches, brass plaque, 4 finials, Flow Gauge Cabinet (6.60, 640.50),
        and red/teal valve wheels (6.65/7.35, 642.4) 100% legible & unobstructed!
    """
    rock, foliage = B["rock"], B["foliage"]

    # --- 1. WEST GORGE BEDROCK BUTTRESS (X = -18.5 .. -12.1, N = 642.2 .. 654.0) ---
    # Interlocks firmly with west wing wall (X = -12.38, N = 642.2..649.8, Z = 10..13.8)
    west_gorge_rocks = [
        # Lower river-edge / quay-corner anchor boulders (damp_bias=0.85 near waterline!)
        (-13.4, 643.2, 2.25, 1.85, 2.15, 0.3,  0.42, 0.85, 11.10),
        (-15.5, 643.8, 2.45, 1.95, 1.80, 1.1,  0.52, 0.30, 10.95),
        (-17.8, 644.6, 2.30, 1.80, 1.55, 2.2,  0.60, 0.00, 10.90),
        # Mid-height gorge shoulder wrapping & softening the West parapet corner (Z = 12.5..15.2)
        (-13.6, 646.0, 2.75, 2.40, 2.65, 0.8,  0.58, 0.25, 13.05),
        (-16.2, 647.2, 2.90, 2.45, 2.45, 1.9,  0.66, 0.00, 13.20),
        # Upper bedrock shoulder tying smoothly into the mountain slope behind the west parapet!
        (-13.0, 649.6, 3.10, 2.65, 2.55, 2.7,  0.72, 0.00, 14.95),
        (-16.0, 651.2, 3.20, 2.70, 2.45, 0.5,  0.75, 0.00, 15.60),
    ]
    for idx, (rx, rn, sx, sy, sz, ryaw, mb, db, rz_c) in enumerate(west_gorge_rocks):
        add_coastal_boulder(rock, (rx, rn, rz_c), sx, sy, sz, yaw=ryaw,
                            seed=1100 + idx * 17, moss_bias=mb, damp_bias=db, flat_top=0.36, subdiv=2)

    # --- 2. EAST GORGE BEDROCK BUTTRESS (X = +5.3 .. +9.4, N = 643.8 .. 654.5) ---
    # Carefully clears Flow Gauge Cabinet (6.60, 640.50), valve manifold (6.65..7.45, 642.4), Palm 281 (10.4, 638.8),
    # AND Grove 121 trunk (10.0, 643.6) -> ZERO trunk slicing!
    east_gorge_rocks = [
        # Right behind the valve manifold & cradling the east wing wall (N >= 644.4!)
        ( 6.4, 644.9, 1.95, 1.70, 2.20, 0.6,  0.52, 0.45, 11.45),
        # Sculpted bedrock spring vault hugging behind & above concrete pipe bulkhead (8.6, 644.3) — well west of Grove 121 (X=10.0)!
        ( 8.6, 645.4, 1.45, 1.45, 1.85, 1.4,  0.60, 0.20, 11.55),
        ( 8.1, 646.6, 2.35, 1.95, 2.40, 2.3,  0.65, 0.15, 12.85),
        # Mid & upper east gorge shoulder climbing seamlessly onto the hillside behind the east parapet!
        ( 6.3, 648.4, 2.65, 2.30, 2.60, 0.9,  0.68, 0.00, 13.75),
        ( 9.2, 649.2, 2.65, 2.30, 2.40, 2.0,  0.74, 0.00, 14.35),
        ( 6.6, 651.2, 3.00, 2.55, 2.50, 1.3,  0.76, 0.00, 15.70),
    ]
    for idx, (rx, rn, sx, sy, sz, ryaw, mb, db, rz_c) in enumerate(east_gorge_rocks):
        add_coastal_boulder(rock, (rx, rn, rz_c), sx, sy, sz, yaw=ryaw,
                            seed=1200 + idx * 19, moss_bias=mb, damp_bias=db, flat_top=0.36, subdiv=2)

    # --- 3. LIVING GORGE CROWN OVER THE REAR OF THE HEADGATE PARAPET (X = -12.2 .. +5.4, N = 644.2 .. 653.0) ---
    # Keeps central plaque (X=[-6.1..-0.9], N=642.0, Z=13.7..15.5) and all 4 finials (N=641.9) 100% crisp & visible!
    # Builds terraced rocky gorge ledges behind the parapet so the mountain spills naturally right onto the water-gate roof!
    crown_rocks = [
        # West rear parapet ledges (X = -11.8..-7.0, N = 644.6..649.8)
        (-10.5, 645.2, 2.35, 1.85, 1.45, 0.4, 0.74, 14.15),
        ( -8.2, 646.2, 2.55, 2.05, 1.65, 1.5, 0.72, 14.40),
        (-10.0, 649.0, 3.00, 2.30, 2.00, 2.2, 0.78, 15.20),
        # Center rear gorge ledges cleanly behind central pediment (N >= 646.4 -> frames plaque with green/stone backdrop!)
        ( -5.2, 647.4, 2.85, 2.15, 1.95, 0.9, 0.75, 14.95),
        ( -2.0, 647.8, 2.95, 2.25, 2.05, 2.6, 0.74, 15.10),
        ( -3.6, 650.8, 3.60, 2.60, 2.35, 1.2, 0.80, 16.05),
        # East rear parapet ledges (X = +0.5..+4.8, N = 644.6..649.8)
        (  1.2, 646.0, 2.55, 2.05, 1.65, 1.8, 0.72, 14.45),
        (  3.8, 645.2, 2.30, 1.85, 1.45, 0.7, 0.74, 14.20),
        (  2.6, 649.0, 3.00, 2.30, 2.00, 2.9, 0.78, 15.40),
    ]
    for idx, (rx, rn, sx, sy, sz, ryaw, mb, rz_c) in enumerate(crown_rocks):
        add_coastal_boulder(rock, (rx, rn, rz_c), sx, sy, sz, yaw=ryaw,
                            seed=1300 + idx * 23, moss_bias=mb, damp_bias=0.0, flat_top=0.42, subdiv=2)

    # --- 4. LUSH GORGE VEGETATION: Ferns, Tropical Broad-Leaf Shrubs & Cascading Parapet Vines! ---
    # Flanking shrubs & ferns crowning West & East gorge ledges and behind parapet (framing plaque cleanly!)
    gorge_foliage_spots = [
        # West shoulder & cornice crown
        (-14.6, 644.5, 12.40, "shrub", 1.35, True),
        (-12.6, 645.4, 13.95, "fern",  1.40, False),
        (-10.8, 644.4, 14.25, "shrub", 1.30, False),
        ( -9.0, 644.8, 14.45, "fern",  1.30, False),
        ( -7.4, 645.5, 14.80, "shrub", 1.25, False),
        # High gorge framing behind central plaque (Z ~ 15.8..17.2)
        ( -6.2, 648.6, 15.85, "shrub", 1.55, False),
        ( -3.5, 649.8, 16.45, "shrub", 1.65, False),
        ( -0.6, 648.6, 15.95, "shrub", 1.55, False),
        # East cornice crown & bedrock vault shoulder
        (  0.6, 645.5, 14.80, "shrub", 1.25, False),
        (  2.2, 644.8, 14.45, "fern",  1.30, False),
        (  4.0, 644.4, 14.25, "shrub", 1.30, True),
        (  6.2, 645.8, 13.70, "fern",  1.35, False),
        (  8.6, 645.6, 13.10, "shrub", 1.35, False),
        ( 10.2, 645.4, 12.10, "fern",  1.25, False),
    ]
    for idx, (fx, fn, fz, kind_f, sc, blm) in enumerate(gorge_foliage_spots):
        if kind_f == "fern":
            add_tropical_fern_rosette(foliage, (fx, fn, fz), scale=sc, seed=1400 + idx * 11, n_fronds=12)
        else:
            add_broadleaf_tropical_shrub(foliage, (fx, fn, fz), scale=sc, seed=1450 + idx * 13, bloom=blm, n_leaves=20)

    # Graceful cascading ivy curtains draping down the side bays of the headgate cornice (clear of plaque!)
    # Headgate front parapet cornice sits at N = 642.0, Z = 13.75; yaw = -pi/2 faces SOUTH (+local X = -world N)!
    add_cascading_vine_curtain(foliage, (-11.2, 641.88, 13.80), -math.pi * 0.5, width=3.2, drop=1.35, seed=1501, density=16)
    add_cascading_vine_curtain(foliage, ( -7.8, 641.88, 13.80), -math.pi * 0.5, width=2.4, drop=0.95, seed=1502, density=12)
    add_cascading_vine_curtain(foliage, (  1.0, 641.88, 13.80), -math.pi * 0.5, width=2.4, drop=0.95, seed=1503, density=12)
    add_cascading_vine_curtain(foliage, (  4.2, 641.88, 13.80), -math.pi * 0.5, width=3.0, drop=1.35, seed=1504, density=16)

    # Sloped 3D grass tufts blending upper gorge ledges back into the mountain turf!
    add_hillside_grass_drift(foliage, ground_z, -16.5, 10.5, 648.5, 655.0, count=68, seed=1550, z_max=19.5)


def build_upstream_mountain_foot_belt(B, ground_z, colliders):
    """
    Erases the sharp straight N = 644 floor-meets-slope crease across the ENTIRE upstream valley
    (X = -54 .. +54) with stepped warm-travertine coastal retaining curbs, layered coastal limestone
    outcrops, tropical ferns/shrubs, and sloped 3D grass — while preserving EVERY walkway,
    existing street tree trunk, Pavilion plaza, Flow Gauge, and Private Grove stair gateway!
    """
    clay, satin, rock, foliage = B["clay"], B["satin"], B["rock"], B["foliage"]
    rng = random.Random(2026)

    # =========================================================================
    # SECTION A: COMPLETE WEST MOUNTAIN-FOOT BELT (26 · 赌场 -> West Diagonal Flank -> NW Corner -> River Headgate!)
    # ONE continuous curved stone retaining curb wrapping around Grove 098..119 with ZERO abrupt truncation!
    # Left of travel = West/North mountain slope (soil bed); Right of travel = plaza & 56 · 山口旅店 (teal trim)!
    # =========================================================================
    west_flank_pts = [
        (-91.4, 603.4, _pave_ramp_z(603.4)),  # Tucks cleanly behind 26 · 赌场 NW wall -> ZERO gap!
        (-89.8, 605.4, _pave_ramp_z(605.4)),
        (-88.0, 608.0, TERRACE_Z),
        (-85.6, 612.0, TERRACE_Z),
        (-83.4, 616.0, TERRACE_Z),
        (-81.0, 620.0, TERRACE_Z),
        (-78.6, 624.0, TERRACE_Z),
        (-76.0, 628.0, TERRACE_Z),
        (-73.4, 632.0, TERRACE_Z),
        (-71.2, 636.0, TERRACE_Z),
        (-69.5, 639.6, TERRACE_Z),
        (-68.6, 641.3, TERRACE_Z),            # Graceful curved NW corner dissolving the hard (-71, 644) seam!
        (-66.4, 642.05, TERRACE_Z),
        (-60.5, 641.95, TERRACE_Z),
        (-54.0, 642.15, TERRACE_Z),
    ]
    west_north_pts = [
        (-54.0, 642.15, TERRACE_Z), (-48.0, 641.85, TERRACE_Z), (-42.0, 642.20, TERRACE_Z), (-36.0, 641.90, TERRACE_Z),
        (-30.0, 642.15, TERRACE_Z), (-24.0, 641.85, TERRACE_Z), (-18.5, 642.10, TERRACE_Z), (-13.6, 642.35, TERRACE_Z),
    ]
    west_curb_pts = west_flank_pts[:-1] + west_north_pts
    add_curved_stone_retaining_curb(clay, satin, west_curb_pts, z_base=TERRACE_Z, height=0.52,
                                    width=0.44, add_cap=True, add_soil_bed=True, ground_z=ground_z, back_depth=3.2)
    # Continuous low curb colliders along both North belt & West diagonal flank (keeping spacious 4m-19m plaza!)
    colliders.append({"name": "WestMtnFootCurb", "x": -33.8, "y": TERRACE_Z, "z": -643.6,
                      "sx": 41.0, "sy": 1.10, "sz": 3.2, "yaw": 0.0})
    _add_flank_curb_colliders(colliders, [
        (-89.8, 605.4, _pave_ramp_z(605.4)), (-81.0, 620.0, TERRACE_Z), (-71.2, 636.0, TERRACE_Z),
        (-68.6, 641.3, TERRACE_Z), (-54.0, 642.15, TERRACE_Z),
    ], "WestFlankCurb", depth=3.2)

    # Sculpted layered limestone rock clusters along the West North belt & wrapped around the NW corner + West flank!
    for idx, (rx, rn, spx, spn, rh) in enumerate([
        # Original North-West belt (X = -52..-20)
        (-52.0, 645.4, 3.6, 2.4, 1.55),
        (-44.0, 645.2, 3.4, 2.3, 1.45),
        (-36.2, 645.0, 3.5, 2.3, 1.50),
        (-28.2, 645.1, 3.6, 2.4, 1.60),
        (-20.2, 645.2, 3.4, 2.4, 1.65),
        (-47.5, 648.6, 4.2, 2.8, 1.90),
        (-32.0, 648.4, 4.4, 2.8, 1.85),
        (-23.5, 648.8, 4.0, 2.6, 1.95),
        # NEW Outer North-West corner & West diagonal flank rock outcrops (dissolving the NW corner & flank seam!)
        (-60.2, 645.3, 3.6, 2.4, 1.55),
        (-67.2, 645.2, 3.8, 2.6, 1.70),
        (-71.8, 644.6, 4.2, 3.2, 2.05),  # Hero mossy boulder nest framing the NW valley corner!
        (-74.6, 638.0, 3.4, 3.6, 1.75),
        (-77.8, 631.0, 3.4, 3.6, 1.70),
        (-81.8, 624.0, 3.5, 3.6, 1.65),
        (-85.8, 617.0, 3.5, 3.6, 1.65),
        (-89.8, 610.2, 3.6, 3.4, 1.70),
        (-92.8, 605.8, 3.2, 2.8, 1.60),  # Natural rocky abutment tucking curb cleanly behind 26 · 赌场!
        (-93.8, 603.0, 2.8, 2.5, 1.50),
    ]):
        add_rock_cluster(rock, ground_z, rx, rn, spx, spn, rh, n_rocks=4, seed=2100 + idx * 17, moss_bias=0.66, embed=0.45)

    # Lush ferns, tropical shrubs & sloped grass weaving around Grove 098..119 along the entire West perimeter!
    for k in range(36):
        fx = -69.5 + k * 1.55 + rng.uniform(-0.25, 0.25)
        fn = 642.65 + rng.uniform(0.0, 2.20)
        fz = max(TERRACE_Z + 0.46, ground_z(fx, fn))
        if k % 3 == 0:
            add_broadleaf_tropical_shrub(foliage, (fx, fn, fz - 0.04), scale=rng.uniform(0.92, 1.30),
                                         seed=2200 + k, bloom=(k in (3, 9, 15, 21, 27, 33)), n_leaves=22)
        else:
            add_tropical_fern_rosette(foliage, (fx, fn, fz - 0.02), scale=rng.uniform(0.95, 1.35),
                                      seed=2250 + k, n_fronds=14)
    # West diagonal flank ferns & shrubs hugging Grove 098..107 (from N=606 up to N=642)!
    for k in range(22):
        t = k / 21.0
        # Interpolate cleanly along the mossy bed just West of the West flank curb
        fx = -90.6 + t * 20.4 + rng.uniform(-0.45, 0.35)
        fn =  606.2 + t * 35.6 + rng.uniform(-0.35, 0.35)
        fz = max(_pave_ramp_z(fn) + 0.46, ground_z(fx, fn))
        if k % 3 == 1:
            add_broadleaf_tropical_shrub(foliage, (fx, fn, fz - 0.04), scale=rng.uniform(0.92, 1.28),
                                         seed=2275 + k, bloom=(k in (4, 10, 16)), n_leaves=20)
        else:
            add_tropical_fern_rosette(foliage, (fx, fn, fz - 0.02), scale=rng.uniform(0.95, 1.32),
                                      seed=2295 + k, n_fronds=13)
    # Upper slope fern pockets behind West & NW rocks
    for k in range(18):
        fx = -68.0 + k * 2.95 + rng.uniform(-0.6, 0.6)
        fn = rng.uniform(646.2, 650.2)
        add_tropical_fern_rosette(foliage, (fx, fn, ground_z(fx, fn) - 0.06), scale=rng.uniform(1.10, 1.48),
                                  seed=2300 + k, n_fronds=13)
    add_hillside_grass_drift(foliage, ground_z, -69.0, -14.0, 642.8, 649.8, count=145, seed=2350, z_max=15.0)
    add_flank_grass_strip(foliage, ground_z, west_flank_pts, count=110, seed=2360, depth_min=0.45, depth_max=4.4, z_max=15.8)

    # =========================================================================
    # SECTION B: EAST PAVILION-BACK MOUNTAIN-FOOT BELT (X = +9.8 .. +25.4)
    # Connects East Gorge Rock Buttress cleanly behind Pavilion (N <= 639.4) & around Grove 121..124
    # (at X=10,14,18,22.2, N=643.5), tapering organically before Hero Servicing Tree G-07 (26.8, 642.8)!
    # =========================================================================
    pav_curb_pts = [
        ( 9.8, 643.40), (13.0, 642.30), (17.0, 642.05), (21.0, 642.20), (24.6, 642.85), (25.6, 643.80),
    ]
    add_curved_stone_retaining_curb(clay, satin, pav_curb_pts, z_base=TERRACE_Z, height=0.50,
                                    width=0.42, add_cap=True, add_soil_bed=True, ground_z=ground_z, back_depth=2.8)
    colliders.append({"name": "EastPavMtnCurb", "x": 17.5, "y": TERRACE_Z, "z": -643.8,
                      "sx": 14.8, "sy": 1.10, "sz": 3.0, "yaw": 0.0})

    for idx, (rx, rn, spx, spn, rh) in enumerate([
        (12.2, 645.2, 3.2, 2.2, 1.50),
        (16.6, 645.4, 3.5, 2.4, 1.65),
        (21.0, 645.5, 3.4, 2.3, 1.55),
        (25.2, 645.8, 3.2, 2.2, 1.60),  # Cradles right behind Hero Tree G-07 (26.8, 642.8) — ZERO walkway intrusion!
        (19.0, 648.6, 3.8, 2.5, 1.85),
    ]):
        add_rock_cluster(rock, ground_z, rx, rn, spx, spn, rh, n_rocks=4, seed=2400 + idx * 19, moss_bias=0.66, embed=0.45)

    for k in range(14):
        fx = 10.4 + k * 1.12 + rng.uniform(-0.20, 0.20)
        fn = 642.8 + rng.uniform(0.0, 1.9)
        fz = max(TERRACE_Z + 0.48, ground_z(fx, fn))
        if k % 3 == 1:
            add_broadleaf_tropical_shrub(foliage, (fx, fn, fz - 0.04), scale=rng.uniform(0.90, 1.20),
                                         seed=2450 + k, bloom=(k in (4, 10)), n_leaves=20)
        else:
            add_tropical_fern_rosette(foliage, (fx, fn, fz - 0.02), scale=rng.uniform(0.90, 1.24),
                                      seed=2480 + k, n_fronds=14)
    add_hillside_grass_drift(foliage, ground_z, 10.2, 26.2, 642.8, 650.0, count=72, seed=2500, z_max=15.5)

    # =========================================================================
    # SECTION C: STAIRWAY CHEEKS, GATEWAY BACKDROP & FAR-EAST MOUNTAIN FOOT (X = +26.4 .. +55.0)
    # 1. Keep Check-In Archway (X=27.5..34.9, N=639.4), G-07 (26.8, 642.8), G-12 (35.3, 643.0),
    #    Parts Crate (37.2, 642.5), Stairway (X=29.6..32.8, N=640.3..649.1), and Z=15.0 Overlook
    #    100% unobstructed & walkable!
    # 2. Tuck natural sculpted hillside rock ledges & ferns RIGHT BEHIND G-07, beneath the stair
    #    cheeks/cantilever wings, and right behind G-12 + Crate, then sweep smoothly east along
    #    Grove 129..131 behind 59 · 山口旅店!
    # =========================================================================
    # Low curving stone mountain-foot border immediately behind G-07 (left of stairs) & continuously wrapping
    # behind G-12 -> Grove 129..134 -> NE corner -> East diagonal flank (Grove 135..143) -> 52 · 东岸街屋 (N=597.4)!
    add_curved_stone_retaining_curb(clay, satin, [(25.6, 643.80), (27.6, 643.95), (29.4, 643.95)],
                                    z_base=TERRACE_Z, height=0.44, width=0.38, add_cap=True, add_soil_bed=True, ground_z=ground_z, back_depth=2.0)
    east_full_curb_pts = [
        (33.0, 643.95, TERRACE_Z), (35.2, 644.10, TERRACE_Z), (38.0, 643.85, TERRACE_Z),
        (41.5, 642.60, TERRACE_Z), (47.0, 642.40, TERRACE_Z), (54.5, 642.50, TERRACE_Z),
        (60.5, 642.30, TERRACE_Z),
        (63.4, 642.00, TERRACE_Z),            # Clears 59 · 山口旅店 NE wall (X<=64.27, N<=640.10) cleanly!
        (64.8, 640.60, TERRACE_Z),            # Graceful curved NE corner dissolving the hard (+65, 644) seam!
        (65.6, 638.20, TERRACE_Z),
        (66.9, 635.20, TERRACE_Z),
        (69.5, 631.40, TERRACE_Z),
        (72.8, 627.40, TERRACE_Z),
        (76.8, 623.20, TERRACE_Z),
        (80.8, 619.20, TERRACE_Z),
        (84.4, 615.40, TERRACE_Z),
        (87.8, 611.40, TERRACE_Z),
        (91.0, 608.00, TERRACE_Z),
        (94.4, 604.00, _pave_ramp_z(604.0)),  # Follows the East ramp smoothly down to 52 · 东岸街屋!
        (97.8, 600.00, _pave_ramp_z(600.0)),
        (99.6, 597.40, _pave_ramp_z(597.4)),  # Tucks cleanly into 52 · 东岸街屋 north corner -> ZERO cut-off!
    ]
    add_curved_stone_retaining_curb(clay, satin, east_full_curb_pts, z_base=TERRACE_Z, height=0.48,
                                    width=0.42, add_cap=True, add_soil_bed=True, ground_z=ground_z, back_depth=3.0)
    # Low curb colliders only east of Parts Crate (X >= 39.2) wrapping cleanly down the entire East flank!
    colliders.append({"name": "FarEastMtnCurb", "x": 51.6, "y": TERRACE_Z, "z": -643.9,
                      "sx": 24.8, "sy": 1.10, "sz": 3.0, "yaw": 0.0})
    _add_flank_curb_colliders(colliders, [
        (64.8, 640.60, TERRACE_Z), (69.5, 631.40, TERRACE_Z), (80.8, 619.20, TERRACE_Z),
        (91.0, 608.00, TERRACE_Z), (99.6, 597.40, _pave_ramp_z(597.4)),
    ], "EastFlankCurb", depth=3.0)

    # Sculpted rock & fern cheek-pockets flanking the mountain stairs + FULL East corner & diagonal flank outcrops!
    stair_flank_rocks = [
        # West stair cheek (X = 27.6..28.9, N = 645.2..648.6)
        (28.0, 645.4, 1.45, 1.25, 1.15, 0.7, 0.68),
        (27.8, 647.5, 1.55, 1.35, 1.25, 1.9, 0.70),
        # East stair cheek (X = 33.5..35.0, N = 645.2..648.6)
        (34.4, 645.4, 1.45, 1.25, 1.15, 2.4, 0.68),
        (34.8, 647.5, 1.60, 1.35, 1.25, 1.1, 0.70),
        # Behind G-12 & Parts Crate connecting smoothly toward G-04 & far-east mountain foot
        (36.8, 645.4, 1.95, 1.60, 1.35, 0.5, 0.68),
        (40.2, 646.0, 2.05, 1.75, 1.65, 1.7, 0.72),
        (45.6, 645.6, 2.55, 2.00, 1.75, 2.8, 0.70),
        (50.6, 645.5, 2.85, 2.15, 1.75, 0.9, 0.68),
        # Upper slope rock ribs bridging around G-04
        (42.2, 649.4, 2.85, 2.25, 1.95, 1.4, 0.78),
        (46.5, 649.8, 3.05, 2.35, 2.05, 2.3, 0.76),
        # NEW Outer North-East corner & East diagonal flank outcrops wrapping Grove 132..143 down to 52 · 东岸街屋!
        (56.5, 645.4, 2.95, 2.20, 1.75, 1.2, 0.68),
        (63.2, 645.2, 3.30, 2.55, 1.95, 2.5, 0.70),
        (67.2, 643.8, 3.60, 2.90, 2.10, 0.6, 0.72),  # Hero mossy boulder nest framing the NE valley corner!
        (69.8, 636.8, 3.10, 3.20, 1.75, 1.8, 0.68),
        (73.8, 630.2, 3.20, 3.30, 1.75, 0.4, 0.68),
        (78.6, 624.0, 3.30, 3.40, 1.70, 2.2, 0.68),
        (83.8, 618.2, 3.30, 3.40, 1.70, 1.0, 0.66),
        (90.6, 613.0, 3.20, 3.10, 1.65, 2.7, 0.66),
        (96.4, 606.8, 3.00, 2.80, 1.55, 0.8, 0.66),  # Seated cleanly behind East ramp curb -> ZERO curb overlap!
        (101.4, 600.8, 2.80, 2.60, 1.50, 1.9, 0.66),
    ]
    for idx, (rx, rn, sx, sy, sz, ryaw, mb) in enumerate(stair_flank_rocks):
        gz = ground_z(rx, rn)
        # Clamp top safely below overlook deck (14.8m) if near X in [27.2..35.2], N < 650.8
        oz = gz + sz * 0.25 - 0.35
        if 27.0 <= rx <= 35.4 and rn <= 650.8:
            oz = min(oz, 14.35 - sz * 0.85)
        add_coastal_boulder(rock, (rx, rn, oz), sx, sy, sz, yaw=ryaw,
                            seed=2600 + idx * 17, moss_bias=mb, flat_top=0.38, subdiv=2)

    # Lush ferns & tropical shrubs framing BOTH sides of the gateway, behind G-07/G-12, and around NE corner + East flank!
    east_foliage = [
        (26.2, 644.4, "fern",  1.05, False),
        (28.3, 644.6, "fern",  1.00, False),
        (27.5, 646.5, "shrub", 0.95, False),
        (34.1, 644.6, "fern",  1.00, False),
        (35.8, 644.8, "fern",  1.05, False),
        (37.8, 644.6, "shrub", 1.00, True),
        (39.8, 644.2, "fern",  1.15, False),
        (41.5, 643.8, "shrub", 1.15, False),
        (43.8, 643.6, "fern",  1.18, False),
        (46.5, 643.5, "shrub", 1.20, True),
        (49.2, 643.6, "fern",  1.15, False),
        (52.0, 643.8, "shrub", 1.15, False),
        (55.5, 643.6, "fern",  1.18, False),
        (59.0, 643.5, "shrub", 1.20, True),
        (62.4, 643.4, "fern",  1.22, False),
        (65.0, 642.2, "shrub", 1.25, False),
        # Upper slope shrubs visually uniting G-04, G-11, and the mountain ridge!
        (35.8, 647.2, "fern",  1.15, False),
        (40.2, 647.8, "shrub", 1.30, False),
        (43.5, 648.5, "shrub", 1.35, False),
        (24.5, 647.5, "shrub", 1.15, False),
    ]
    for idx, (fx, fn, kf, sc, blm) in enumerate(east_foliage):
        fz = max(TERRACE_Z + 0.48, ground_z(fx, fn))
        if kf == "fern":
            add_tropical_fern_rosette(foliage, (fx, fn, fz - 0.04), scale=sc, seed=2700 + idx * 11, n_fronds=14)
        else:
            add_broadleaf_tropical_shrub(foliage, (fx, fn, fz - 0.06), scale=sc, seed=2750 + idx * 13, bloom=blm, n_leaves=22)

    # East diagonal flank ferns & shrubs hugging Grove 134..143 down to 52 · 东岸街屋!
    for k in range(24):
        t = k / 23.0
        fx = 66.2 + t * 34.4 + rng.uniform(-0.35, 0.45)
        fn = 640.5 - t * 42.0 + rng.uniform(-0.35, 0.35)
        fz = max(_pave_ramp_z(fn) + 0.46, ground_z(fx, fn))
        if k % 3 == 0:
            add_broadleaf_tropical_shrub(foliage, (fx, fn, fz - 0.04), scale=rng.uniform(0.92, 1.28),
                                         seed=2780 + k, bloom=(k in (3, 12, 21)), n_leaves=20)
        else:
            add_tropical_fern_rosette(foliage, (fx, fn, fz - 0.02), scale=rng.uniform(0.95, 1.32),
                                      seed=2795 + k, n_fronds=13)

    # Sloped 3D grass tufts along the East mountain foot, NE corner & East diagonal flank!
    add_hillside_grass_drift(foliage, ground_z, 25.5, 29.3, 644.0, 650.0, count=24, seed=2801, z_max=14.6)
    add_hillside_grass_drift(foliage, ground_z, 33.1, 64.5, 643.6, 650.5, count=90, seed=2802, z_max=16.5)
    add_flank_grass_strip(foliage, ground_z, east_full_curb_pts[7:], count=115, seed=2804, depth_min=0.45, depth_max=4.4, z_max=15.8)
    # Upper slope grass & fern accents around G-01, G-09, G-11, G-14 (N=651..662)
    add_hillside_grass_drift(foliage, ground_z, 13.0, 42.0, 651.2, 661.5, count=72, seed=2803, z_max=25.0)
