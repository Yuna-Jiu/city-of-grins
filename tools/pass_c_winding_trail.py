"""
Direction 2 Coastal Hillside Timber Boardwalk on Wooden Pilings & Cross-Bracing,
Elliptical Slatted-Teak River-Source Overlook, Hidden West Woodland Private Clearing,
and Underground Water/Conduit World-Building Props for 「翠岭私享 · 山林包场处」.

Design Principles (Approved by User):
  - Airy elevated coastal-teak slatted timber boardwalk on slender grounded round timber pilings
    (木头栈道 + 圆木桩 + 斜撑 + 铁抱箍) -> ZERO heavy solid stone piers ("石墩") or opaque retaining walls!
    Mountain grass, mossy coastal rocks, and lush ferns remain naturally visible right through the
    open timber trestle underneath.
  - Low contour-hugging elevation (Z = 15.00m -> 18.67m -> 17.61m, strict <= 17.0 deg grade cap)
    nestled organically into the lower-mid hillside foliage so Harbor & Midtown long vistas remain
    100% pure & serene.
  - Uses hillside buckets (`B_hill`) so all weathered teak timber, dark iron brackets, and railings
    share the exact Pass A proximity-clearing coastal mist curve (crisp 0-45m, soft coastal mist afar!).
  - Exports seamless vertical-seam-free walkable quad-strip & edge-guard collision geometry
    (`private_grove_trail_walk.json`) for effortless TownPlayer traversal!
"""

import math
import random

from living_craft_kit import _catmull_rom
from pass_b_mountain_foot import (
    add_broadleaf_tropical_shrub,
    add_coastal_boulder,
    add_tropical_fern_rosette,
)

# Master control points (X, N) hugging the natural lower-mid hillside contour:
TRAIL_CTRL_XY = [
    ( 28.0, 649.18),  # Dead-on flush join onto West viewing wing of Z=15.00 Overlook Deck (N=648.00..650.35)!
    ( 26.2, 649.48),  # Flat contour exit off deck (~5° roll-off -> guaranteed smooth walkability!)
    ( 22.8, 651.10),  # Winding between G-02 (south) & G-09 (north)
    ( 18.2, 652.50),  # Gliding between G-01 (south) & G-03 (north)
    ( 13.0, 653.80),  # Entering the East Gorge woodland shoulder
    (  8.2, 654.80),  # Past Hydrological Inspection Hatch #02 & Conduit Split!
    (  3.2, 655.60),  # Approaching River-Source Overlook deck smoothly
    ( -3.5, 655.90),  # HERO CENTER: Elliptical Timber River-Source Overlook (dead-center on canal & Twin Spires!)
    ( -9.2, 655.60),  # Gentle descent west across the gorge crown
    (-14.2, 655.20),  # Past West empty stump G-18 (on uphill shoulder at -13.8, 658.4)
    (-18.0, 654.90),  # Entering hidden West Woodland Private Clearing
    (-20.4, 654.85),  # Terminus timber deck center ("西岭私享 · 秘境席")
]

CENTER_OV_XY = (-3.5, 655.90)
CENTER_OV_R  = (3.85, 2.15)  # (rx, rn): generous 7.7m panoramic timber balcony, shallow 4.3m N-S depth
WEST_SEAT_XY = (-20.4, 654.85)
WEST_SEAT_R  = (3.15, 2.30)  # (rx, rn): cozy sunlit woodland timber deck tucked into hillside

# Coastal Hillside Timber Boardwalk Palette (multiplied by aged_wood / weathered_metal PBR textures!)
C_PLANK_A = (0.60, 0.43, 0.27)  # Warm sunlit oiled teak plank A
C_PLANK_B = (0.54, 0.38, 0.23)  # Matching Z=15 Overlook teak plank B
C_PLANK_C = (0.65, 0.48, 0.31)  # Slightly sun-bleached coastal cedar plank C
C_BEAM    = (0.40, 0.27, 0.16)  # Dark-stained structural fascia & stringer girder beam
C_PILING  = (0.34, 0.23, 0.14)  # Deep weathered dark-teak round timber piling & X-brace
C_POST    = (0.38, 0.26, 0.16)  # Chamfered balustrade timber post
C_RAIL    = (0.58, 0.41, 0.25)  # Smooth oiled-teak top handrail
C_IRON    = (0.19, 0.22, 0.24)  # Dark forged iron collar straps & tension mid-rails
C_TEAL    = (0.11, 0.42, 0.44)  # Coastal resort teal sleeve & subtle fascia reveal
C_GOLD    = (0.84, 0.66, 0.24)  # Subtle brushed brass post cap & table accent
C_FOOTING = (0.52, 0.51, 0.46)  # Compact mossy stone footing pad around piling ground entry


def _ell_dist(x: float, n: float, cxy, rr) -> float:
    return math.hypot((x - cxy[0]) / rr[0], (n - cxy[1]) / rr[1])


def sample_trail_centerline(ground_z_fn, samples_per_seg=8):
    """
    Evaluate smooth 3D boardwalk centerline (X, N, Z_walk) cleanly above uphill terrain across full width
    + elliptical timber decks, with a STRICT <= 17.0 deg slope-envelope guarantee across ALL segments!
    """
    pts_2d = [(x, n, 0.0) for (x, n) in TRAIL_CTRL_XY]
    raw = _catmull_rom(pts_2d, samples_per_seg=samples_per_seg)
    n_pts = len(raw)

    # Minimum clear deck elevation so ZERO mountain grass ever pokes through the slatted timber planks!
    z_center_min = max(
        ground_z_fn(CENTER_OV_XY[0] + dx, CENTER_OV_XY[1] + dn)
        for dx in (-2.8, -1.4, 0.0, 1.4, 2.8)
        for dn in (0.0, 1.2, CENTER_OV_R[1] * 0.96)
    ) + 0.22
    z_west_min = max(
        ground_z_fn(WEST_SEAT_XY[0] + dx, WEST_SEAT_XY[1] + dn)
        for dx in (-2.3, -1.1, 0.0, 1.1, 2.3)
        for dn in (0.0, 1.2, WEST_SEAT_R[1] * 0.96)
    ) + 0.22

    def req_z(i: int, wx: float, wn: float) -> float:
        d_start = math.hypot(wx - 28.0, wn - 649.30)
        up_off = 1.32 * min(1.0, d_start / 1.45)
        z_base = max(ground_z_fn(wx, wn) + 0.30, ground_z_fn(wx, wn + up_off) + 0.18)
        if _ell_dist(wx, wn, CENTER_OV_XY, (CENTER_OV_R[0] + 0.45, CENTER_OV_R[1] + 0.45)) < 1.0:
            z_base = max(z_base, z_center_min)
        if _ell_dist(wx, wn, WEST_SEAT_XY, (WEST_SEAT_R[0] + 0.45, WEST_SEAT_R[1] + 0.45)) < 1.0:
            z_base = max(z_base, z_west_min)
        return z_base

    zs = [req_z(i, float(raw[i].x), float(raw[i].y)) for i in range(n_pts)]
    zs[0] = 15.00

    ds_list = [math.hypot(raw[i + 1].x - raw[i].x, raw[i + 1].y - raw[i].y) for i in range(n_pts - 1)]
    max_tan = math.tan(math.radians(17.0))

    center_idxs = [i for i in range(n_pts) if _ell_dist(raw[i].x, raw[i].y, CENTER_OV_XY, CENTER_OV_R) <= 1.02]
    west_idxs   = [i for i in range(n_pts) if _ell_dist(raw[i].x, raw[i].y, WEST_SEAT_XY, WEST_SEAT_R) <= 1.02]

    for _ in range(36):
        nxt = list(zs)
        for i in range(1, n_pts - 1):
            nxt[i] = 0.25 * zs[i - 1] + 0.50 * zs[i] + 0.25 * zs[i + 1]
        for i in range(1, n_pts):
            rz = req_z(i, float(raw[i].x), float(raw[i].y))
            if nxt[i] < rz:
                nxt[i] = rz
        if center_idxs:
            zc = max(z_center_min, max(nxt[i] for i in center_idxs))
            for i in center_idxs:
                nxt[i] = zc
        if west_idxs:
            zw = max(z_west_min, max(nxt[i] for i in west_idxs))
            for i in west_idxs:
                nxt[i] = zw
        nxt[0] = 15.00
        for i in range(n_pts - 2, 0, -1):
            lim = ds_list[i] * max_tan
            if nxt[i + 1] - nxt[i] > lim:
                nxt[i] = nxt[i + 1] - lim
        for i in range(n_pts - 1):
            lim = ds_list[i] * max_tan
            if nxt[i] - nxt[i + 1] > lim:
                nxt[i + 1] = nxt[i] - lim
            if i < 6 and nxt[i + 1] - nxt[i] > lim:
                nxt[i + 1] = nxt[i] + lim
        if center_idxs:
            zc = max(nxt[i] for i in center_idxs)
            for i in center_idxs:
                nxt[i] = zc
        if west_idxs:
            zw = max(nxt[i] for i in west_idxs)
            for i in west_idxs:
                nxt[i] = zw
        zs = nxt

    for _ in range(12):
        for i in range(n_pts - 2, 0, -1):
            lim = ds_list[i] * max_tan
            if zs[i + 1] - zs[i] > lim:
                zs[i] = zs[i + 1] - lim
        for i in range(n_pts - 1):
            lim = ds_list[i] * max_tan
            if zs[i] - zs[i + 1] > lim:
                zs[i + 1] = zs[i] - lim
            if zs[i + 1] - zs[i] > lim:
                zs[i + 1] = zs[i] + lim

    max_slope = max(
        math.degrees(math.atan2(abs(zs[i + 1] - zs[i]), max(1e-5, ds_list[i])))
        for i in range(n_pts - 1)
    )
    print(f"[TRAIL] Timber boardwalk max_slope={max_slope:.1f}deg (start={zs[0]:.2f}->{zs[1]:.2f}, center_z={zs[center_idxs[0]]:.2f}, west_z={zs[west_idxs[0]]:.2f})")
    return [(float(raw[i].x), float(raw[i].y), float(zs[i])) for i in range(n_pts)]


def _add_timber_piling(B_hill, px, pn, z_beam_top, ground_z_fn, radius=0.115):
    """
    Place ONE grounded round weathered-teak timber piling plunging -1.65m into the real slope,
    complete with dark riveted iron collar strap at beam junction & compact mossy stone footing pad at ground entry!
    Returns ground elevation `gz` at piling base.
    """
    wood, metal, clay = B_hill["wood"], B_hill["metal"], B_hill["clay"]
    gz = ground_z_fn(px, pn)
    z_bot = min(gz - 1.65, z_beam_top - 1.40)
    z_top = z_beam_top - 0.06
    # Round weathered timber post
    wood.add_cyl((px, pn, z_bot), 0.0, (0, 0, 0), (0, 0, z_top - z_bot), radius, segs=10, color=C_PILING)
    # Dark forged-iron bolt collar strap directly beneath the timber girder/joist
    metal.add_cyl((px, pn, z_top - 0.24), 0.0, (0, 0, 0), (0, 0, 0.16), radius + 0.016, segs=10, color=C_IRON)
    # Compact mossy stone footing pad right where the piling enters the slope (if piling is taller than 0.45m)
    if z_top - gz > 0.42:
        clay.add_lathe((px, pn, gz - 0.26), 0.0, (0, 0, 0), [
            (radius * 1.65, 0.0), (radius * 1.48, 0.34), (radius * 1.22, 0.42), (0.0, 0.42),
        ], segs=10, color=C_FOOTING)
    return gz


def _add_balustrade_post(B_hill, px, pn, z_deck, height=0.96):
    """
    Place ONE refined coastal-resort timber balustrade post:
    chamfered dark-teak post + iron deck shoe + subtle coastal-teal sleeve band + tiny brushed-brass finial cap!
    """
    wood, metal, satin = B_hill["wood"], B_hill["metal"], B_hill["satin"]
    # Dark iron base bracket anchoring post into timber fascia
    metal.add_bevel_box((px, pn, z_deck + 0.04), 0.0, (0, 0, 0), (0.105, 0.105, 0.09), color=C_IRON, bevel=0.005)
    # Chamfered dark-teak wooden post
    wood.add_bevel_box((px, pn, z_deck + height * 0.5), 0.0, (0, 0, 0), (0.078, 0.078, height), color=C_POST, bevel=0.010)
    # Subtle coastal-teal accent band just below handrail & tiny brushed-brass top cap echoing Pavilion
    satin.add_bevel_box((px, pn, z_deck + height - 0.14), 0.0, (0, 0, 0), (0.086, 0.086, 0.055), color=C_TEAL, bevel=0.004)
    satin.add_bevel_box((px, pn, z_deck + height + 0.025), 0.0, (0, 0, 0), (0.094, 0.094, 0.032), color=C_GOLD, bevel=0.006)


def _add_elliptical_timber_deck(B_hill, B_raw, cx, cn, z_top, rx, rn, ground_z_fn, walk_quads, guard_quads,
                                open_angles, seed=4001, add_bench_yaw=None, add_table_set=False,
                                light_gorge_rocks=False):
    """
    Build an airy, contour-hugging elliptical coastal-teak slatted timber viewing deck supported
    on slender round timber pilings, radial joists, and diagonal X-bracing (ZERO solid stone drums!).
    """
    wood, metal, satin, rock, foliage = B_hill["wood"], B_hill["metal"], B_hill["satin"], B_raw["rock"], B_hill["foliage"]
    rng = random.Random(seed)
    planks_pal = (C_PLANK_A, C_PLANK_B, C_PLANK_C)

    z_vis = z_top + 0.008  # +8mm proud of overlapping trail approach deck planks -> ZERO gap & ZERO Z-fighting!
    segs = 28

    # 1. Crisp 3D slatted weathered-teak deck planks running East-West (clipped cleanly to the elliptical rim!)
    plank_pitch = 0.245
    plank_w = 0.220
    plank_t = 0.058
    n_rows = int(math.floor((2.0 * rn - 0.16) / plank_pitch))
    for ri in range(n_rows + 1):
        dn = -rn + 0.12 + ri * plank_pitch
        if abs(dn) >= rn - 0.08:
            continue
        span_x = 2.0 * (rx - 0.07) * math.sqrt(max(0.0, 1.0 - (dn / (rn - 0.07)) ** 2))
        if span_x < 0.45:
            continue
        col_p = planks_pal[(ri + seed) % 3]
        wood.add_bevel_box((cx, cn + dn, z_vis - plank_t * 0.5), 0.0, (0, 0, 0),
                           (max(0.25, span_x - 0.14), plank_w, plank_t), color=col_p, bevel=0.006, uv_scale=1.35)

    # Thin dark shadowed sub-plank backing sheet (-5.5cm below top) so crisp gaps show dark depth rather than sky!
    ring_top = []
    ring_bot = []
    for i in range(segs):
        a = math.tau * i / segs
        ca, sa = math.cos(a), math.sin(a)
        ring_top.append((cx + rx * ca, cn + rn * sa, z_vis))
        ring_bot.append((cx + (rx + 0.05) * ca, cn + (rn + 0.05) * sa, z_vis - 0.22))

    # Determine which perimeter segments are closed vs open trail mouths!
    closed = []
    for i in range(segs):
        am = math.tau * (i + 0.5) / segs
        is_open = False
        for oa, half_w in open_angles:
            if abs(math.atan2(math.sin(am - oa), math.cos(am - oa))) < half_w:
                is_open = True
                break
        closed.append(not is_open)

    pc_walk = (cx, cn, z_top)
    pc_sub  = (cx, cn, z_vis - 0.055)
    for i in range(segs):
        j = (i + 1) % segs
        # Seamless flat collision floor fan
        walk_quads.append([pc_walk, (ring_top[i][0], ring_top[i][1], z_top),
                           (ring_top[j][0], ring_top[j][1], z_top), (ring_top[j][0], ring_top[j][1], z_top)])
        # Dark recessed plank-gap backing disc (slightly inset)
        p0s = (cx + (rx - 0.06) * math.cos(math.tau * i / segs), cn + (rn - 0.06) * math.sin(math.tau * i / segs), z_vis - 0.055)
        p1s = (cx + (rx - 0.06) * math.cos(math.tau * j / segs), cn + (rn - 0.06) * math.sin(math.tau * j / segs), z_vis - 0.055)
        wood.add_quad_uv((0, 0, 0), 0.0, [pc_sub, p0s, p1s, p1s], [(0, 0), (1, 0), (1, 1), (1, 1)], color=(0.20, 0.14, 0.09))

        # Crisp dark-stained timber perimeter fascia rim beam (flush at open mouths, +1.5cm proud curb on closed rim!)
        z_rim = (z_vis + 0.015) if closed[i] else (z_vis - 0.004)
        p0t = (cx + (rx + 0.04) * math.cos(math.tau * i / segs), cn + (rn + 0.04) * math.sin(math.tau * i / segs), z_rim)
        p1t = (cx + (rx + 0.04) * math.cos(math.tau * j / segs), cn + (rn + 0.04) * math.sin(math.tau * j / segs), z_rim)
        wood.add_quad_uv((0, 0, 0), 0.0, [ring_bot[i], p0t, p1t, ring_bot[j]], [(0, 0), (0.8, 0), (0.8, 0.35), (0, 0.35)], color=C_BEAM)
        # Top cap edge of perimeter rim beam
        p0in = (cx + (rx - 0.10) * math.cos(math.tau * i / segs), cn + (rn - 0.10) * math.sin(math.tau * i / segs), z_rim)
        p1in = (cx + (rx - 0.10) * math.cos(math.tau * j / segs), cn + (rn - 0.10) * math.sin(math.tau * j / segs), z_rim)
        wood.add_quad_uv((0, 0, 0), 0.0, [p0in, p0t, p1t, p1in], [(0, 0), (0.8, 0), (0.8, 0.2), (0, 0.2)], color=C_BEAM)
        # Thin coastal-teal trim strip tucked along bottom edge of wooden fascia
        t0a = (ring_bot[i][0] + 0.01 * math.cos(math.tau * i / segs), ring_bot[i][1] + 0.01 * math.sin(math.tau * i / segs), z_vis - 0.15)
        t0b = (ring_bot[i][0] + 0.01 * math.cos(math.tau * i / segs), ring_bot[i][1] + 0.01 * math.sin(math.tau * i / segs), z_vis - 0.21)
        t1a = (ring_bot[j][0] + 0.01 * math.cos(math.tau * j / segs), ring_bot[j][1] + 0.01 * math.sin(math.tau * j / segs), z_vis - 0.15)
        t1b = (ring_bot[j][0] + 0.01 * math.cos(math.tau * j / segs), ring_bot[j][1] + 0.01 * math.sin(math.tau * j / segs), z_vis - 0.21)
        satin.add_quad_uv((0, 0, 0), 0.0, [t0b, t0a, t1a, t1b], [(0, 0), (1, 0), (1, 1), (0, 1)], color=C_TEAL)

    # 2. OPEN TIMBER TRESTLE SUBSTRUCTURE: Slender round wooden pilings + radial joists + airy X-bracing!
    n_piles = 8
    pile_ring = []
    # Central king piling underneath deck
    _add_timber_piling(B_hill, cx, cn, z_vis - 0.10, ground_z_fn, radius=0.13)
    for pi in range(n_piles):
        a = math.radians(-162.0 + pi * (360.0 / n_piles))
        px = cx + (rx * 0.80) * math.cos(a)
        pn = cn + (rn * 0.78) * math.sin(a)
        gz_p = _add_timber_piling(B_hill, px, pn, z_vis - 0.10, ground_z_fn, radius=0.12)
        pile_ring.append((px, pn, gz_p, a))
        # Radial dark-teak structural joist running from center king piling out to rim piling!
        wood.add_cyl((cx, cn, z_vis - 0.15), 0.0, (0, 0, 0), (px - cx, pn - cn, 0.0), 0.072, segs=8, color=C_BEAM)

    # Perimeter structural tie-beams & crisp diagonal X-bracing between taller downhill pilings (open air underneath!)
    for pi in range(n_piles):
        p0x, p0n, gz0, _ = pile_ring[pi]
        p1x, p1n, gz1, _ = pile_ring[(pi + 1) % n_piles]
        z_top_b = z_vis - 0.22
        # Upper perimeter timber girder connecting pilings
        wood.add_cyl((p0x, p0n, z_top_b), 0.0, (0, 0, 0), (p1x - p0x, p1n - p0n, 0.0), 0.068, segs=8, color=C_BEAM)
        # Add airy diagonal timber X-bracing whenever exposed piling clearance exceeds 0.90m!
        h0 = z_top_b - gz0
        h1 = z_top_b - gz1
        if min(h0, h1) >= 0.85:
            z_b0 = max(gz0 + 0.22, z_top_b - 2.15)
            z_b1 = max(gz1 + 0.22, z_top_b - 2.15)
            wood.add_cyl((p0x, p0n, z_top_b - 0.08), 0.0, (0, 0, 0), (p1x - p0x, p1n - p0n, z_b1 - (z_top_b - 0.08)), 0.048, segs=6, color=C_PILING)
            wood.add_cyl((p1x, p1n, z_top_b - 0.08), 0.0, (0, 0, 0), (p0x - p1x, p0n - p1n, z_b0 - (z_top_b - 0.08)), 0.048, segs=6, color=C_PILING)
            # Mid-level horizontal ledger tie-beam if tall (> 1.7m)
            if min(h0, h1) >= 1.65:
                zm = 0.5 * (z_top_b + max(z_b0, z_b1))
                wood.add_cyl((p0x, p0n, zm), 0.0, (0, 0, 0), (p1x - p0x, p1n - p0n, 0.0), 0.052, segs=6, color=C_PILING)

    # 3. Refined Timber-and-Iron Coastal Safety Railings (crisp vertical end-posts at BOTH open edges -> ZERO overhangs!)
    mouth_posts = []  # Record exact (x, n, z_vis) of every open-mouth termination post for watertight trail bridging!
    r_rx, r_rn = rx - 0.10, rn - 0.10
    for i in range(segs):
        j = (i + 1) % segs
        a0, a1 = math.tau * i / segs, math.tau * j / segs
        r0x, r0n = cx + r_rx * math.cos(a0), cn + r_rn * math.sin(a0)
        r1x, r1n = cx + r_rx * math.cos(a1), cn + r_rn * math.sin(a1)
        if closed[i]:
            # Warm oiled-teak top handrail + two slender dark-iron/teal horizontal mid-rails (visually airy!)
            wood.add_cyl((r0x, r0n, z_vis + 0.96), 0.0, (0, 0, 0), (r1x - r0x, r1n - r0n, 0.0), 0.036, segs=8, color=C_RAIL)
            metal.add_cyl((r0x, r0n, z_vis + 0.64), 0.0, (0, 0, 0), (r1x - r0x, r1n - r0n, 0.0), 0.014, segs=6, color=C_IRON)
            metal.add_cyl((r0x, r0n, z_vis + 0.34), 0.0, (0, 0, 0), (r1x - r0x, r1n - r0n, 0.0), 0.014, segs=6, color=C_IRON)
            guard_quads.append([
                (r0x, r0n, z_top - 0.1), (r1x, r1n, z_top - 0.1),
                (r1x, r1n, z_top + 1.65), (r0x, r0n, z_top + 1.65),
            ])
        prev_closed = closed[(i - 1) % segs]
        is_mouth_end = (closed[i] and not prev_closed) or (prev_closed and not closed[i])
        if is_mouth_end:
            mouth_posts.append((r0x, r0n, z_vis))
        if is_mouth_end or (closed[i] and i % 3 == 0):
            _add_balustrade_post(B_hill, r0x, r0n, z_vis, height=0.96)

    # 4. Restrained, Natural Low Mossy Rocks & Ferns tucked UNDER & AROUND the open timber pilings (NEVER blocking the airy trestle!)
    if light_gorge_rocks:
        # Just 4 low mossy gorge-apron limestone outcrops down near the natural slope below the pilings
        for k, (dx, dn, sx, sy, sz) in enumerate([
            (-3.4, -3.50, 2.35, 1.90, 1.75),
            (-0.7, -3.85, 2.65, 2.10, 1.85),
            ( 2.0, -3.65, 2.40, 1.95, 1.75),
            ( 4.2, -3.10, 2.05, 1.65, 1.55),
        ]):
            bx, bn = cx + dx, cn + dn
            bgz = ground_z_fn(bx, bn)
            add_coastal_boulder(rock, (bx, bn, bgz - 0.25), sx, sy, sz,
                                yaw=rng.uniform(0, math.tau), seed=seed + 100 + k * 19, moss_bias=0.84, flat_top=0.38, subdiv=2)
            add_tropical_fern_rosette(foliage, (bx + rng.uniform(-0.35, 0.35), bn - 0.25, bgz + sz * 0.25),
                                      scale=rng.uniform(0.95, 1.32), seed=seed + 200 + k * 11, n_fronds=11)
    # Lush ferns & coastal shrubs peeking naturally up around the timber pilings and uphill edge!
    for fk in range(7):
        fa = math.radians(-168.0 + fk * 52.0) + rng.uniform(-0.14, 0.14)
        fx = cx + (rx + rng.uniform(0.45, 1.05)) * math.cos(fa)
        fn = cn + (rn + rng.uniform(0.45, 1.05)) * math.sin(fa)
        fz = ground_z_fn(fx, fn)
        if fk % 2 == 0:
            add_tropical_fern_rosette(foliage, (fx, fn, fz - 0.04), scale=rng.uniform(0.90, 1.25), seed=seed + 50 + fk, n_fronds=11)
        else:
            add_broadleaf_tropical_shrub(foliage, (fx, fn, fz - 0.05), scale=rng.uniform(0.80, 1.12), seed=seed + 70 + fk, bloom=(fk == 3), n_leaves=15)

    # 5. Optional panoramic teak viewing bench facing SOUTH dead-down the River Canal & Twin Cathedral Spires!
    if add_bench_yaw is not None:
        bo = (cx, cn + rn * 0.50, z_vis)
        for lx in (-0.72, 0.0, 0.72):
            satin.add_bevel_box(bo, add_bench_yaw, (0.0, lx, 0.24), (0.50, 0.06, 0.46), color=C_TEAL, bevel=0.008)
            # Solid angled coastal-teal backrest upright connecting rear of each leg cleanly up behind both slats!
            satin.add_bevel_box(bo, add_bench_yaw, (-0.275, lx, 0.66), (0.055, 0.06, 0.46), color=C_TEAL, bevel=0.006, tilt_y=-0.14)
        for k in range(5):
            wood.add_bevel_box(bo, add_bench_yaw, (-0.18 + k * 0.095, 0.0, 0.48), (0.08, 1.72, 0.036), color=C_PLANK_B, bevel=0.006)
        for k in range(2):
            wood.add_bevel_box(bo, add_bench_yaw, (-0.245 - k * 0.021, 0.0, 0.68 + k * 0.15), (0.032, 1.72, 0.11), color=C_PLANK_B, bevel=0.006, tilt_y=-0.14)

    # 6. Optional hidden "Private Reserved Seat" bistro table + 2 sunlit coastal resort chairs + little brass tent card!
    if add_table_set:
        to = (cx - 0.35, cn + 0.05, z_vis)
        satin.add_lathe(to, 0.0, (0, 0, 0.0), [(0.34, 0.0), (0.30, 0.05), (0.055, 0.08), (0.05, 0.72), (0.18, 0.74)], segs=18, color=C_TEAL)
        wood.add_lathe(to, 0.0, (0, 0, 0.74), [(0.52, 0.0), (0.53, 0.04), (0.50, 0.05), (0.0, 0.05)], segs=24, color=C_PLANK_B)
        satin.add_bevel_box(to, 0.3, (0.05, 0.0, 0.84), (0.08, 0.18, 0.11), color=C_GOLD, bevel=0.004)
        satin.add_lathe(to, 0.0, (-0.18, 0.16, 0.79), [(0.045, 0.0), (0.055, 0.08), (0.048, 0.085)], segs=14, color=(0.94, 0.92, 0.86))
        for ch_off, ch_yaw in (((-1.10, -0.20), -0.35), ((0.85, 0.55), -2.45)):
            co = (to[0] + ch_off[0], to[1] + ch_off[1], z_vis)
            for lx in (-0.22, 0.22):
                for ly in (-0.22, 0.22):
                    satin.add_cyl(co, ch_yaw, (lx, ly, 0.0), (lx, ly, 0.45), 0.018, segs=8, color=C_TEAL)
            for k in range(4):
                wood.add_bevel_box(co, ch_yaw, (-0.16 + k * 0.11, 0.0, 0.46), (0.09, 0.50, 0.028), color=C_PLANK_B, bevel=0.005)
            for ly in (-0.22, 0.22):
                satin.add_cyl(co, ch_yaw, (-0.22, ly, 0.45), (-0.28, ly, 0.88), 0.018, segs=8, color=C_TEAL)
            for k in range(2):
                wood.add_bevel_box(co, ch_yaw, (-0.26, 0.0, 0.66 + k * 0.14), (0.028, 0.48, 0.095), color=C_PLANK_B, bevel=0.005, tilt_y=-0.14)

    return mouth_posts


def build_conduit_and_water_hatch_props(B_hill, B_raw, ground_z_fn):
    """
    Quiet world-building props tying the 「翠岭恒流源头 · 一级循环水闸」 river loop
    straight into the expanded Artificial Mountain Grove (100% clear of the timber boardwalk!):
    """
    clay, metal, satin = B_hill["clay"], B_hill["metal"], B_hill["satin"]
    c_stone  = (0.80, 0.78, 0.72)
    c_galv   = (0.64, 0.67, 0.69)
    c_teal_d = (0.08, 0.28, 0.30)
    c_coral  = (0.80, 0.24, 0.18)

    # 1. Hydrological Inspection Hatch #02 perched cleanly on the mossy uphill bank at (8.6, 657.8)
    hx, hn = 8.6, 657.8
    hz = ground_z_fn(hx, hn) + 0.22
    clay.add_lathe((hx, hn, hz - 1.40), 0.0, (0, 0, 0), [(0.74, 0.0), (0.66, 1.40), (0.64, 1.44), (0.0, 1.44)], segs=20, color=c_stone)
    metal.add_lathe((hx, hn, hz + 0.04), 0.0, (0, 0, 0), [(0.52, 0.0), (0.52, 0.05), (0.48, 0.07), (0.0, 0.07)], segs=20, color=C_IRON)
    for sy in (-0.28, 0.28):
        metal.add_bevel_box((hx, hn + sy, hz + 0.09), 0.0, (0, 0, 0), (0.16, 0.035, 0.04), color=c_galv, bevel=0.004)
    p_in = [(hx - 0.35, hn - 0.50, hz - 1.25), (hx - 0.24, hn - 0.26, hz - 0.35), (hx, hn, hz - 0.18)]
    metal.add_swept_tube((0, 0, 0), 0.0, p_in, radius=0.11, segs=12, samples_per_seg=3, color=c_galv)
    metal.add_cyl((hx - 0.72, hn + 0.12, hz - 0.25), 0.0, (0, 0, 0), (0, 0, 0.72), 0.032, segs=10, color=C_IRON)
    satin.add_lathe((hx - 0.72, hn + 0.12, hz + 0.45), 0.0, (0, 0, 0), [(0.19, 0.0), (0.19, 0.04), (0.15, 0.04), (0.15, 0.0)], segs=16, color=c_coral)

    # 2. Buried low-profile steel conduit pipes climbing into nearby uphill fake-tree bases
    conduit_runs = [
        [(hx, hn, hz - 0.10), (10.6, 660.0, ground_z_fn(10.6, 660.0) + 0.06), (12.8, 662.2, ground_z_fn(12.8, 662.2) + 0.05)],   # -> G-06
        [(hx, hn, hz - 0.10), ( 7.2, 659.5, ground_z_fn( 7.2, 659.5) + 0.06), ( 5.8, 661.2, ground_z_fn( 5.8, 661.2) + 0.05)],   # -> G-08
        [(-18.2, 658.4, ground_z_fn(-18.2, 658.4) + 0.08), (-17.0, 661.0, ground_z_fn(-17.0, 661.0) + 0.06), (-15.8, 663.6, ground_z_fn(-15.8, 663.6) + 0.05)],  # -> G-17
        [(-18.2, 658.4, ground_z_fn(-18.2, 658.4) + 0.08), (-19.8, 660.0, ground_z_fn(-19.8, 660.0) + 0.06), (-21.2, 661.4, ground_z_fn(-21.2, 661.4) + 0.05)],  # -> G-20
    ]
    for run in conduit_runs:
        metal.add_swept_tube((0, 0, 0), 0.0, run, radius=0.068, segs=10, samples_per_seg=3, color=c_galv)

    # 3. Compact West Woodland Junction & Birdsong-Speaker Control Box north of West Clearing (-18.2, 658.4)
    jx, jn = -18.2, 658.4
    jz = ground_z_fn(jx, jn)
    j_yaw = -math.pi * 0.5 - 0.35
    clay.add_bevel_box((jx, jn, jz - 0.35), j_yaw, (0, 0, 0), (0.62, 0.78, 0.90), color=c_stone, bevel=0.02, segs=2)
    satin.add_bevel_box((jx, jn, jz + 0.62), j_yaw, (0, 0, 0), (0.42, 0.62, 1.06), color=C_TEAL, bevel=0.02, segs=2)
    satin.add_bevel_box((jx, jn, jz + 1.18), j_yaw, (0.03, 0, 0), (0.54, 0.72, 0.06), color=c_teal_d, bevel=0.01, tilt_y=0.14)
    satin.add_bevel_box((jx, jn, jz + 0.86), j_yaw, (0.22, 0, 0), (0.03, 0.42, 0.24), color=C_GOLD, bevel=0.005)
    satin.add_cyl((jx, jn, jz + 0.86), j_yaw, (0.23, -0.11, 0), (0.25, -0.11, 0), 0.028, segs=10, color=(0.24, 0.82, 0.44))
    metal.add_cyl((jx, jn, jz + 0.86), j_yaw, (0.23,  0.10, 0), (0.26,  0.10, 0), 0.024, segs=10, color=c_galv)


def build_winding_mountain_trail(B_hill, B_raw, ground_z_fn):
    """
    Build the complete ~75m Direction 2 Elevated Coastal-Teak Timber Boardwalk on Grounded Wooden Pilings
    & Cross-Bracing, Elliptical Timber River-Source Overlook, Hidden West Timber Clearing, conduit props,
    and return exact collision geometry dictionary for Godot.
    """
    wood, metal, satin, rock, foliage = B_hill["wood"], B_hill["metal"], B_hill["satin"], B_raw["rock"], B_hill["foliage"]
    planks_pal = (C_PLANK_A, C_PLANK_B, C_PLANK_C)

    pts = sample_trail_centerline(ground_z_fn, samples_per_seg=8)
    n_pts = len(pts)
    half_w = 1.18  # Spacious 2.36m walkable timber boardwalk matching Z=15 Overlook Deck width dead-on!

    idx_center = min(range(n_pts), key=lambda i: _ell_dist(pts[i][0], pts[i][1], CENTER_OV_XY, CENTER_OV_R))
    cx_ov, cn_ov, cz_ov = CENTER_OV_XY[0], CENTER_OV_XY[1], pts[idx_center][2]
    cx_w,  cn_w,  cz_w  = WEST_SEAT_XY[0], WEST_SEAT_XY[1], pts[-1][2]

    walk_quads = []
    guard_quads = []

    tangents = []
    for i in range(n_pts):
        p_prev = pts[max(0, i - 1)]
        p_next = pts[min(n_pts - 1, i + 1)]
        dx, dn = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        l = max(1e-5, math.hypot(dx, dn))
        tangents.append((dx / l, dn / l))

    rng = random.Random(7702)
    rail_dist_accum = 0.0
    pile_dist_accum = 1.40  # Start first timber bent ~1.2m west of deck exit
    prev_rail_drawn = False
    plank_idx = 0
    prev_bent_south = None  # Store previous downhill piling (x, n, z_top, gz) for crisp longitudinal sway braces!
    trail_rail_ends_s = []  # Exact (x, n, z) South trail rail endpoints at terrace mouths -> welded watertight!
    trail_edge_ends_n = []  # Exact (x, n, z) North uphill trail guard endpoints at terrace mouths -> welded watertight!
    first_rl0 = None
    first_r0 = None

    for i in range(n_pts - 1):
        x0, n0, z0 = pts[i]
        x1, n1, z1 = pts[i + 1]
        tx0, tn0 = tangents[i]
        tx1, tn1 = tangents[i + 1]
        sx0, sn0 = -tn0, tx0
        sx1, sn1 = -tn1, tx1
        if sn0 > 0: sx0, sn0 = -sx0, -sn0
        if sn1 > 0: sx1, sn1 = -sx1, -sn1

        l0 = (x0 + sx0 * half_w, n0 + sn0 * half_w, z0)
        r0 = (x0 - sx0 * half_w, n0 - sn0 * half_w, z0)
        l1 = (x1 + sx1 * half_w, n1 + sn1 * half_w, z1)
        r1 = (x1 - sx1 * half_w, n1 - sn1 * half_w, z1)

        seg_len = math.hypot(x1 - x0, n1 - n0)
        dc0 = _ell_dist(x0, n0, CENTER_OV_XY, CENTER_OV_R)
        dc1 = _ell_dist(x1, n1, CENTER_OV_XY, CENTER_OV_R)
        dw0 = _ell_dist(x0, n0, WEST_SEAT_XY, WEST_SEAT_R)
        dw1 = _ell_dist(x1, n1, WEST_SEAT_XY, WEST_SEAT_R)

        in_center = max(dc0, dc1) < 0.86
        in_west   = max(dw0, dw1) < 0.86
        rail_cut  = (min(dc0, dc1) < 1.04) or (min(dw0, dw1) < 1.04)
        curb_cut  = (min(dc0, dc1) < 1.02) or (min(dw0, dw1) < 1.02)
        pile_cut  = (min(dc0, dc1) < 1.08) or (min(dw0, dw1) < 1.08)

        walk_quads.append([l0, r0, r1, l1])

        if not in_center and not in_west:
            # 1. CRISP 3D SLATTED COASTAL-TEAK DECK PLANKS along this curved segment!
            n_sub = max(2, int(round(seg_len / 0.255)))
            seg_yaw = math.atan2(n1 - n0, x1 - x0)  # Local +X along path, local +Y across path
            seg_pitch = -math.atan2(z1 - z0, max(1e-5, seg_len))  # tilt_y tilts local +X downward for +tilt_y -> negate!
            step_len = seg_len / n_sub
            plank_w = min(0.228, step_len * 0.88)
            for si in range(n_sub):
                t = (si + 0.5) / n_sub
                px = x0 + (x1 - x0) * t
                pn = n0 + (n1 - n0) * t
                pz = z0 + (z1 - z0) * t
                col_p = planks_pal[plank_idx % 3]
                plank_idx += 1
                wood.add_bevel_box((px, pn, pz - 0.028), seg_yaw, (0, 0, 0),
                                   (plank_w, half_w * 2.0 - 0.14, 0.056), color=col_p, bevel=0.005,
                                   tilt_y=seg_pitch, uv_scale=1.35)

            # Dark recessed sub-plank backing sheet (-5.2cm) so crisp plank shadow gaps read richly!
            l0s = (l0[0] - sx0 * 0.08, l0[1] - sn0 * 0.08, z0 - 0.052)
            r0s = (r0[0] + sx0 * 0.08, r0[1] + sn0 * 0.08, z0 - 0.052)
            l1s = (l1[0] - sx1 * 0.08, l1[1] - sn1 * 0.08, z1 - 0.052)
            r1s = (r1[0] + sx1 * 0.08, r1[1] + sn1 * 0.08, z1 - 0.052)
            wood.add_quad_uv((0, 0, 0), 0.0, [l0s, r0s, r1s, l1s], [(0, 0), (1, 0), (1, 1), (0, 1)], color=(0.20, 0.14, 0.09))

            # 2. CLEAN TIMBER FASCIA SIDE BEAMS & TWIN LONGITUDINAL UNDER-STRINGERS (airy, zero solid wall!)
            # Downhill South timber fascia beam (18cm tall, +4.5cm kick-curb lip!)
            lf0t = (l0[0] + sx0 * 0.02, l0[1] + sn0 * 0.02, z0 + 0.045)
            lf1t = (l1[0] + sx1 * 0.02, l1[1] + sn1 * 0.02, z1 + 0.045)
            lf0b = (l0[0] + sx0 * 0.02, l0[1] + sn0 * 0.02, z0 - 0.19)
            lf1b = (l1[0] + sx1 * 0.02, l1[1] + sn1 * 0.02, z1 - 0.19)
            lf0i = (l0[0] - sx0 * 0.09, l0[1] - sn0 * 0.09, z0 + 0.045)
            lf1i = (l1[0] - sx1 * 0.09, l1[1] - sn1 * 0.09, z1 + 0.045)
            wood.add_quad_uv((0, 0, 0), 0.0, [lf0b, lf0t, lf1t, lf1b], [(0, 0), (1, 0), (1, 0.35), (0, 0.35)], color=C_BEAM)
            wood.add_quad_uv((0, 0, 0), 0.0, [lf0i, lf0t, lf1t, lf1i], [(0, 0), (1, 0), (1, 0.2), (0, 0.2)], color=C_BEAM)
            # Subtle coastal-teal reveal line tucked along bottom of downhill timber fascia
            lt0a = (l0[0] + sx0 * 0.028, l0[1] + sn0 * 0.028, z0 - 0.13)
            lt0b = (l0[0] + sx0 * 0.028, l0[1] + sn0 * 0.028, z0 - 0.18)
            lt1a = (l1[0] + sx1 * 0.028, l1[1] + sn1 * 0.028, z1 - 0.13)
            lt1b = (l1[0] + sx1 * 0.028, l1[1] + sn1 * 0.028, z1 - 0.18)
            satin.add_quad_uv((0, 0, 0), 0.0, [lt0b, lt0a, lt1a, lt1b], [(0, 0), (1, 0), (1, 1), (0, 1)], color=C_TEAL)

            # Uphill North wooden edge kick-curb beam (stops cleanly at terrace rim!)
            if not curb_cut:
                rf0t = (r0[0] - sx0 * 0.02, r0[1] - sn0 * 0.02, z0 + 0.085)
                rf1t = (r1[0] - sx1 * 0.02, r1[1] - sn1 * 0.02, z1 + 0.085)
                rf0i = (r0[0] + sx0 * 0.09, r0[1] + sn0 * 0.09, z0 + 0.085)
                rf1i = (r1[0] + sx1 * 0.09, r1[1] + sn1 * 0.09, z1 + 0.085)
                rf0b = (r0[0] + sx0 * 0.09, r0[1] + sn0 * 0.09, z0 - 0.14)
                rf1b = (r1[0] + sx1 * 0.09, r1[1] + sn1 * 0.09, z1 - 0.14)
                wood.add_quad_uv((0, 0, 0), 0.0, [rf0b, rf0i, rf1i, rf1b], [(0, 0), (1, 0), (1, 0.3), (0, 0.3)], color=C_BEAM)
                wood.add_quad_uv((0, 0, 0), 0.0, [rf0i, rf0t, rf1t, rf1i], [(0, 0), (1, 0), (1, 0.2), (0, 0.2)], color=C_BEAM)

            # Twin longitudinal dark-teak structural stringer girders directly beneath deck planks!
            for off_s in (0.86, -0.86):
                g0 = (x0 + sx0 * off_s, n0 + sn0 * off_s, z0 - 0.15)
                g1 = (x1 + sx1 * off_s, n1 + sn1 * off_s, z1 - 0.15)
                wood.add_cyl(g0, 0.0, (0, 0, 0), (g1[0] - g0[0], g1[1] - g0[1], g1[2] - g0[2]), 0.072, segs=8, color=C_BEAM)

            # 3. GROUNDED ROUND TIMBER PILING BENTS + CROSS-BEAMS + DIAGONAL X-BRACING every ~2.65m!
            pile_dist_accum += seg_len
            if (not pile_cut) and pile_dist_accum >= 2.65:
                pile_dist_accum = 0.0
                psx, psn = x0 + sx0 * 0.86, n0 + sn0 * 0.86
                pnx, pnn = x0 - sx0 * 0.86, n0 - sn0 * 0.86
                gz_s = _add_timber_piling(B_hill, psx, psn, z0 - 0.12, ground_z_fn, radius=0.115)
                gz_n = _add_timber_piling(B_hill, pnx, pnn, z0 - 0.12, ground_z_fn, radius=0.105)
                # Transverse timber cross-beam spanning under both stringers
                c_s = (x0 + sx0 * 1.12, n0 + sn0 * 1.12, z0 - 0.18)
                c_n = (x0 - sx0 * 1.12, n0 - sn0 * 1.12, z0 - 0.18)
                wood.add_cyl(c_s, 0.0, (0, 0, 0), (c_n[0] - c_s[0], c_n[1] - c_s[1], 0.0), 0.075, segs=8, color=C_BEAM)
                # Transverse diagonal knee-brace from lower downhill piling up to uphill cross-beam joint!
                h_s = (z0 - 0.22) - gz_s
                if h_s >= 0.85:
                    z_low_s = max(gz_s + 0.18, z0 - 1.95)
                    wood.add_cyl((psx, psn, z_low_s), 0.0, (0, 0, 0),
                                 (pnx - psx, pnn - psn, (z0 - 0.22) - z_low_s), 0.050, segs=6, color=C_PILING)
                # Longitudinal sway X-brace connecting adjacent downhill timber pilings along the hillside!
                if prev_bent_south is not None:
                    ox, on, oz, ogz = prev_bent_south
                    if math.hypot(psx - ox, psn - on) < 4.2 and min(h_s, (oz - 0.22) - ogz) >= 0.90:
                        z_b0 = max(ogz + 0.22, oz - 1.85)
                        z_b1 = max(gz_s + 0.22, z0 - 1.85)
                        wood.add_cyl((ox, on, oz - 0.28), 0.0, (0, 0, 0),
                                     (psx - ox, psn - on, z_b1 - (oz - 0.28)), 0.046, segs=6, color=C_PILING)
                        wood.add_cyl((psx, psn, z0 - 0.28), 0.0, (0, 0, 0),
                                     (ox - psx, on - psn, z_b0 - (z0 - 0.28)), 0.046, segs=6, color=C_PILING)
                prev_bent_south = (psx, psn, z0, gz_s)
            elif pile_cut:
                prev_bent_south = None

            # 4. REFINED TIMBER-AND-IRON DOWNHILL SAFETY RAILING (stops cleanly on balustrade post at terrace rim!)
            rl0 = (l0[0] - sx0 * 0.06, l0[1] - sn0 * 0.06, z0)
            rl1 = (l1[0] - sx1 * 0.06, l1[1] - sn1 * 0.06, z1)
            if not rail_cut:
                if first_rl0 is None:
                    first_rl0 = rl0
                    first_r0 = r0
                elif not prev_rail_drawn:
                    # Resumed railing immediately after exiting a terrace -> record exit endpoint for watertight weld!
                    trail_rail_ends_s.append(rl0)
                    trail_edge_ends_n.append(r0)
                wood.add_cyl((rl0[0], rl0[1], rl0[2] + 0.96), 0.0, (0, 0, 0),
                             (rl1[0] - rl0[0], rl1[1] - rl0[1], rl1[2] - rl0[2]), 0.036, segs=8, color=C_RAIL)
                metal.add_cyl((rl0[0], rl0[1], rl0[2] + 0.64), 0.0, (0, 0, 0),
                              (rl1[0] - rl0[0], rl1[1] - rl0[1], rl1[2] - rl0[2]), 0.014, segs=6, color=C_IRON)
                metal.add_cyl((rl0[0], rl0[1], rl0[2] + 0.34), 0.0, (0, 0, 0),
                              (rl1[0] - rl0[0], rl1[1] - rl0[1], rl1[2] - rl0[2]), 0.014, segs=6, color=C_IRON)
                rail_dist_accum += seg_len
                if (not prev_rail_drawn) or rail_dist_accum >= 2.25:
                    rail_dist_accum = 0.0
                    _add_balustrade_post(B_hill, rl0[0], rl0[1], rl0[2], height=0.96)
                prev_rail_drawn = True

                guard_quads.append([(rl0[0], rl0[1], z0 - 0.1), (rl1[0], rl1[1], z1 - 0.1),
                                    (rl1[0], rl1[1], z1 + 1.65), (rl0[0], rl0[1], z0 + 1.65)])
                guard_quads.append([(r1[0], r1[1], z1 - 0.1), (r0[0], r0[1], z0 - 0.1),
                                    (r0[0], r0[1], z0 + 1.65), (r1[0], r1[1], z1 + 1.65)])
            else:
                if prev_rail_drawn:
                    _add_balustrade_post(B_hill, rl0[0], rl0[1], rl0[2], height=0.96)
                    # Stopped railing immediately before entering a terrace -> record entry endpoint for watertight weld!
                    trail_rail_ends_s.append(rl0)
                    trail_edge_ends_n.append(r0)
                prev_rail_drawn = False

            # 5. Natural mossy slope rocks & lush ferns peeking gently under and beside the open wooden pilings!
            if i % 7 == 3:
                bx = l0[0] + sx0 * rng.uniform(0.55, 1.25)
                bn = l0[1] + sn0 * rng.uniform(0.55, 1.25)
                bgz = ground_z_fn(bx, bn)
                add_coastal_boulder(rock, (bx, bn, bgz - 0.30),
                                    rng.uniform(1.15, 1.75), rng.uniform(0.95, 1.40), rng.uniform(0.90, 1.35),
                                    yaw=rng.uniform(0, math.tau), seed=7800 + i * 13, moss_bias=0.82, flat_top=0.40, subdiv=2)
            if i % 3 == 1:
                # Plant uphill ferns cleanly >=1.15m back from the north boardwalk edge so ZERO fronds ever poke through timber planks!
                fx = r0[0] - sx0 * rng.uniform(1.15, 1.75)
                fn = r0[1] - sn0 * rng.uniform(1.15, 1.75)
                add_tropical_fern_rosette(foliage, (fx, fn, ground_z_fn(fx, fn) - 0.08),
                                          scale=rng.uniform(0.75, 1.02), seed=7900 + i * 7, n_fronds=11)
            if i % 5 == 3:
                fx2 = l0[0] + sx0 * rng.uniform(0.30, 0.95)
                fn2 = l0[1] + sn0 * rng.uniform(0.30, 0.95)
                add_broadleaf_tropical_shrub(foliage, (fx2, fn2, ground_z_fn(fx2, fn2) - 0.04),
                                             scale=rng.uniform(0.75, 1.08), seed=7950 + i * 11, bloom=(i % 15 == 3), n_leaves=14)
        else:
            prev_rail_drawn = False
            prev_bent_south = None

    # 6. HERO CENTER RIVER-SOURCE ELLIPTICAL TIMBER OVERLOOK (dead center over X = -3.53 canal & Twin Spires!)
    ov_posts = _add_elliptical_timber_deck(
        B_hill, B_raw, cx_ov, cn_ov, cz_ov, CENTER_OV_R[0], CENTER_OV_R[1], ground_z_fn, walk_quads, guard_quads,
        open_angles=[(-0.08, 0.62), (math.pi + 0.08, 0.62)],
        seed=8100, add_bench_yaw=-math.pi * 0.5, add_table_set=False, light_gorge_rocks=True,
    )

    # 7. HIDDEN WEST WOODLAND PRIVATE TIMBER CLEARING ("西岭私享 · 秘境席") at trail west terminus (-20.4, 654.85)!
    ws_posts = _add_elliptical_timber_deck(
        B_hill, B_raw, cx_w, cn_w, cz_w, WEST_SEAT_R[0], WEST_SEAT_R[1], ground_z_fn, walk_quads, guard_quads,
        open_angles=[(0.06, 0.60)],
        seed=8200, add_bench_yaw=None, add_table_set=True, light_gorge_rocks=False,
    )

    # 7B. WATERTIGHT RAILING & GUARD-WALL BRIDGES AT ALL TRAIL-TO-TERRACE & OVERLOOK-DECK JUNCTIONS (ZERO FALL GAPS!)
    def _bridge_rail_and_guard(p_a, p_b, visual_rail=True):
        if math.hypot(p_b[0] - p_a[0], p_b[1] - p_a[1]) < 0.03:
            return
        if visual_rail:
            wood.add_cyl((p_a[0], p_a[1], p_a[2] + 0.96), 0.0, (0, 0, 0),
                         (p_b[0] - p_a[0], p_b[1] - p_a[1], p_b[2] - p_a[2]), 0.036, segs=8, color=C_RAIL)
            metal.add_cyl((p_a[0], p_a[1], p_a[2] + 0.64), 0.0, (0, 0, 0),
                          (p_b[0] - p_a[0], p_b[1] - p_a[1], p_b[2] - p_a[2]), 0.014, segs=6, color=C_IRON)
            metal.add_cyl((p_a[0], p_a[1], p_a[2] + 0.34), 0.0, (0, 0, 0),
                          (p_b[0] - p_a[0], p_b[1] - p_a[1], p_b[2] - p_a[2]), 0.014, segs=6, color=C_IRON)
        guard_quads.append([
            (p_a[0], p_a[1], p_a[2] - 0.15), (p_b[0], p_b[1], p_b[2] - 0.15),
            (p_b[0], p_b[1], p_b[2] + 1.65), (p_a[0], p_a[1], p_a[2] + 1.65),
        ])

    # Weld Overlook Deck West corner posts (28.08, 648.10) & (28.08, 650.25) cleanly into the boardwalk start!
    if first_rl0 is not None:
        _bridge_rail_and_guard((28.08, 648.10, 15.00), first_rl0, visual_rail=True)
    if first_r0 is not None:
        _bridge_rail_and_guard((28.08, 650.25, 15.00), first_r0, visual_rail=False)

    # Weld EVERY South trail railing endpoint + North uphill edge endpoint cleanly into the nearest terrace mouth post!
    all_mouth_posts = list(ov_posts) + list(ws_posts)
    for ep_s in trail_rail_ends_s:
        near_p = min(all_mouth_posts, key=lambda mp: math.hypot(mp[0] - ep_s[0], mp[1] - ep_s[1]))
        if math.hypot(near_p[0] - ep_s[0], near_p[1] - ep_s[1]) < 3.2:
            _bridge_rail_and_guard(ep_s, near_p, visual_rail=True)
    for ep_n in trail_edge_ends_n:
        near_p = min(all_mouth_posts, key=lambda mp: math.hypot(mp[0] - ep_n[0], mp[1] - ep_n[1]))
        if math.hypot(near_p[0] - ep_n[0], near_p[1] - ep_n[1]) < 3.2:
            _bridge_rail_and_guard(ep_n, near_p, visual_rail=False)

    # 8. World-building hydrological hatch & buried conduit trenches tying the River Headgate to the Artificial Forest!
    build_conduit_and_water_hatch_props(B_hill, B_raw, ground_z_fn)

    # 9. Guaranteed-clean BMesh foliage pruner: remove any stray hillside grass/fern face poking into the boardwalk walkway!
    import bmesh as _bm
    pruned_f = 0
    for fol_b in (B_hill["foliage"], B_raw["foliage"]):
        bm_f = fol_b.bm
        kill_faces = []
        for f in bm_f.faces:
            c = f.calc_center_median()
            for (px, pn, pz) in pts:
                if abs(c.x - px) < 1.32 and abs(c.y - pn) < 1.32:
                    if math.hypot(c.x - px, c.y - pn) < 1.28 and (pz - 0.14) <= c.z <= (pz + 1.50):
                        kill_faces.append(f)
                        break
        if kill_faces:
            _bm.ops.delete(bm_f, geom=kill_faces, context='FACES')
            pruned_f += len(kill_faces)
    if pruned_f:
        print(f"[TRAIL] Pruned {pruned_f} stray foliage faces encroaching on boardwalk deck!")

    print(f"[TRAIL] Built Direction 2 coastal timber boardwalk on pilings ({n_pts} spline samples, {plank_idx} curved planks, center_overlook=({cx_ov:.1f},{cn_ov:.1f},z={cz_ov:.2f}), west_seat=({cx_w:.1f},{cn_w:.1f},z={cz_w:.2f}))")
    return {
        "trail_pts_xy": [(round(p[0], 2), round(p[1], 2)) for p in pts],
        "center_overlook": [round(cx_ov, 2), round(cz_ov, 2), round(-cn_ov, 2)],
        "west_clearing": [round(cx_w, 2), round(cz_w, 2), round(-cn_w, 2)],
        "walk_quads": [[[round(v[0], 3), round(v[2], 3), round(-v[1], 3)] for v in q] for q in walk_quads],
        "guard_quads": [[[round(v[0], 3), round(v[2], 3), round(-v[1], 3)] for v in q] for q in guard_quads],
    }
