"""
Extended High-Craft Blender 5.3 Neighborhood Prop Families for 嗤笑之城 (City of Grins) Full-City Rollout:
  12 distinct, context-specific coastal-town prop families crafted with real Blender bevels,
  28-36-segment lathes, twist-free Catmull-Rom swept curves, and city-calibrated proportions:
    1. Harbor Cast-Iron Mooring Bollards + Coiled Braided Rope (South Ferry Seawall)
    2. Coastal Lifebuoy Safety Stand (South Ferry Seawall)
    3. Ferry Timetable & Tide Board Vitrine (South Ferry Seawall)
    4. Fluted Cast-Iron & Porcelain Public Drinking Fountain (South Island & Basketball Court)
    5. Vintage Art-Deco Cinema Poster Display Vitrine (Seaside Cinema 07)
    6. Tubular-Steel U-Loop Bicycle Parking Rack (Cinema, Pool, South Island)
    7. Basketball Court Sideline Bench + Basketball + Folded Towel + Thermos (West Sports Corner)
    8. Retro Coastal Cold-Drink Vending Machine + Bottle Recycle Bin (Basketball Court & Skate Rink)
    9. Park Gardener's Potting Bench + Galvanized Watering Can + Broom (East Promenade 42)
   10. Skate-Lacing Bench + Sculpted Retro Quad Roller Skates + Canvas Tote (East Skate Rink 44)
   11. Oak Vinyl Record Crate Stand + A-Frame Chalkboard Easel (Island Vinyl Shop 36)
   12. Classic Coastal Glass Street Telephone Booth, Wooden Step-Ladder & Crates, & Roof HVAC Unit
"""

import math
import random
from mathutils import Vector
from living_craft_kit import enc_col, _catmull_rom


def build_harbor_bollard_and_rope(B, origin, yaw, with_rope=True):
    """Smooth 28-segment lathed cast-iron harbor mooring bollard (H=0.68m) with coiled hemp mooring rope."""
    satin, wood = B["satin"], B["wood"]
    c_iron = (0.14, 0.16, 0.18)
    c_rope = (0.72, 0.61, 0.43)
    prof = [
        (0.24, 0.0), (0.24, 0.045), (0.19, 0.065), (0.155, 0.11),
        (0.138, 0.44), (0.195, 0.48), (0.205, 0.56), (0.18, 0.62), (0.11, 0.665), (0.0, 0.68),
    ]
    satin.add_lathe(origin, yaw, (0, 0, 0.0), prof, segs=28, color=c_iron)
    for k in range(6):
        ang = 2.0 * math.pi * k / 6.0
        satin.add_cyl(origin, yaw, (0.205 * math.cos(ang), 0.205 * math.sin(ang), 0.04), (0.205 * math.cos(ang), 0.205 * math.sin(ang), 0.068), 0.014, segs=6, color=(0.24, 0.26, 0.28))
    if with_rope:
        # 2.8 neat turns of thick braided hemp rope wrapped around bollard waist + loose coiled tail on stone!
        pts = []
        for i in range(56):
            u = i / 20.0
            ang = 2.0 * math.pi * u
            r = 0.162 + 0.008 * math.sin(ang * 2.0)
            z = 0.14 + u * 0.055
            pts.append((r * math.cos(ang), r * math.sin(ang), z))
        # Tail curving softly onto stone quay beside bollard
        pts.extend([(0.24, 0.16, 0.04), (0.42, 0.26, 0.024), (0.56, 0.12, 0.024), (0.48, -0.08, 0.024), (0.34, -0.02, 0.024)])
        wood.add_swept_tube(origin, yaw, pts, radius=0.022, segs=10, samples_per_seg=1, color=c_rope)


def build_coastal_lifebuoy_stand(B, origin, yaw):
    """Weathered coastal teal steel stand holding a smooth toroidal ivory-and-coral lifebuoy ring + grab rope."""
    metal, satin, wood = B["metal"], B["satin"], B["wood"]
    c_post  = (0.14, 0.26, 0.28)
    c_white = (0.94, 0.92, 0.87)
    c_coral = (0.82, 0.26, 0.20)
    c_rope  = (0.76, 0.66, 0.48)
    # Bolted steel post with curved double bracket & finial cap
    metal.add_lathe(origin, yaw, (0, 0, 0.0), [(0.14, 0.0), (0.13, 0.05), (0.055, 0.08), (0.048, 1.72), (0.068, 1.75), (0.0, 1.79)], segs=22, color=c_post)
    metal.add_bevel_box(origin, yaw, (0.08, 0.0, 1.48), (0.16, 0.06, 0.04), color=c_post, bevel=0.006)
    metal.add_cyl(origin, yaw, (0.15, 0.0, 1.48), (0.15, 0.0, 1.56), 0.018, segs=10, color=c_post)

    # Smooth toroidal lifebuoy ring (outer dia = 0.72m, hanging cleanly on +X face at z = 1.24m!)
    cx, cz, R, r_tube = 0.11, 1.24, 0.30, 0.072
    n_ring = 32
    for seg_i in range(n_ring):
        a0 = 2.0 * math.pi * seg_i / n_ring
        a1 = 2.0 * math.pi * (seg_i + 1) / n_ring
        # 4 classic maritime coral-red safety stripes at 45/135/225/315 deg!
        deg = (seg_i / n_ring) * 360.0
        is_red = any(abs((deg - c_deg + 180) % 360 - 180) < 16.0 for c_deg in (45, 135, 225, 315))
        col = c_coral if is_red else c_white
        p0 = (cx, R * math.cos(a0), cz + R * math.sin(a0))
        p1 = (cx, R * math.cos(a1), cz + R * math.sin(a1))
        satin.add_cyl(origin, yaw, p0, p1, r_tube, segs=14, color=col, cap=False)
    # 4 scalloped perimeter grab-rope loops around the ring!
    for q in range(4):
        a_s = math.radians(q * 90 + 45)
        a_e = math.radians((q + 1) * 90 + 45)
        a_m = 0.5 * (a_s + a_e)
        r_pts = [
            (cx + 0.02, (R + 0.068) * math.cos(a_s), cz + (R + 0.068) * math.sin(a_s)),
            (cx + 0.04, (R + 0.125) * math.cos(a_m), cz + (R + 0.125) * math.sin(a_m)),
            (cx + 0.02, (R + 0.068) * math.cos(a_e), cz + (R + 0.068) * math.sin(a_e)),
        ]
        wood.add_swept_tube(origin, yaw, r_pts, radius=0.011, segs=8, samples_per_seg=4, color=c_rope)


def build_ferry_tide_board(B, origin, yaw, colliders):
    """Nautical-teak & navy-steel harbor timetable & tide vitrine displaying '滨海渡口·班船与潮汐表'."""
    metal, wood, clay, glass, sign_d = B["metal"], B["wood"], B["clay"], B["glass"], B["district"]
    c_navy = (0.12, 0.22, 0.30)
    c_teak = (0.56, 0.40, 0.26)
    for py in (-0.82, 0.82):
        clay.add_bevel_box(origin, yaw, (0.0, py, 0.09), (0.30, 0.30, 0.18), color=(0.74, 0.72, 0.68), bevel=0.016, segs=2)
        metal.add_bevel_box(origin, yaw, (0.0, py, 1.22), (0.09, 0.09, 2.28), color=c_navy, bevel=0.010, segs=2)
    wood.add_bevel_box(origin, yaw, (0.0, 0.0, 1.56), (0.16, 1.66, 1.54), color=c_teak, bevel=0.014, segs=2, uv_scale=2.2)
    metal.add_bevel_box(origin, yaw, (0.04, 0.0, 2.38), (0.44, 1.88, 0.05), color=c_navy, bevel=0.010, segs=2, tilt_y=0.22)
    # TL quadrant of district_signs_atlas.png: u in [0.02, 0.48], v_blender in [0.52, 0.98]!
    sign_d.add_quad_uv(origin, yaw, [(0.086, -0.74, 0.86), (0.086, 0.74, 0.86), (0.086, 0.74, 2.24), (0.086, -0.74, 2.24)], [(0.02, 0.52), (0.48, 0.52), (0.48, 0.98), (0.02, 0.98)])
    glass.add_quad_uv(origin, yaw, [(0.104, -0.74, 0.86), (0.104, 0.74, 0.86), (0.104, 0.74, 2.24), (0.104, -0.74, 2.24)], [(0,0),(1,0),(1,1),(0,1)], color=(0.90, 0.94, 0.94))
    colliders.append({"name": "FerryBoard", "x": origin[0], "z": -origin[1], "sx": 0.46, "sz": 1.9, "sy": 2.4, "yaw": yaw})


def build_drinking_fountain(B, origin, yaw):
    """City-scale fluted cast-iron & porcelain coastal public drinking fountain (H=1.06m) with brass bubbler."""
    satin = B["satin"]
    c_iron  = (0.14, 0.25, 0.25)
    c_porc  = (0.94, 0.93, 0.89)
    c_brass = (0.76, 0.62, 0.28)
    # Turned cast-iron pedestal + molded base plinth
    ped_prof = [
        (0.26, 0.0), (0.26, 0.06), (0.21, 0.11), (0.16, 0.18),
        (0.135, 0.74), (0.17, 0.80), (0.19, 0.86), (0.0, 0.86),
    ]
    satin.add_lathe(origin, yaw, (0, 0, 0.0), ped_prof, segs=28, color=c_iron)
    # Sculpted hollow porcelain catch basin (dia = 0.48m, z = 0.86..1.02m!)
    basin_prof = [
        (0.0, 0.86), (0.18, 0.86), (0.23, 0.92), (0.245, 0.99), (0.235, 1.02),
        (0.205, 1.02), (0.18, 0.94), (0.04, 0.91), (0.0, 0.91),
    ]
    satin.add_lathe(origin, yaw, (0, 0, 0.0), basin_prof, segs=28, color=c_porc)
    # Chrome drain grate + curved brass bubbler spout + push button
    satin.add_cyl(origin, yaw, (0, 0, 0.91), (0, 0, 0.918), 0.036, segs=14, color=(0.72, 0.74, 0.76))
    satin.add_swept_tube(origin, yaw, [(-0.19, 0, 1.01), (-0.19, 0, 1.08), (-0.14, 0, 1.11), (-0.09, 0, 1.08)], radius=0.013, segs=10, samples_per_seg=4, color=c_brass)
    satin.add_cyl(origin, yaw, (0.22, 0, 0.96), (0.275, 0, 0.96), 0.018, segs=12, color=c_brass)


def build_cinema_poster_vitrine(B, origin, yaw, colliders):
    """Vintage Art-Deco brushed-brass & deep-teal cinema poster vitrine displaying '《夏日午后的长堤》'."""
    metal, satin, clay, glass, sign_d = B["metal"], B["satin"], B["clay"], B["glass"], B["district"]
    c_teal  = (0.14, 0.26, 0.28)
    c_brass = (0.74, 0.58, 0.28)
    # Stepped Art-Deco stone plinth
    clay.add_bevel_box(origin, yaw, (0, 0, 0.07), (0.48, 1.56, 0.14), color=(0.78, 0.75, 0.70), bevel=0.016, segs=2)
    # Twin fluted columns + deep-teal vitrine cabinet + brushed-brass outer frame & pediment!
    for py in (-0.68, 0.68):
        satin.add_lathe(origin, yaw, (0, py, 0.14), [(0.065, 0.0), (0.052, 0.08), (0.048, 2.08), (0.068, 2.14), (0.0, 2.20)], segs=18, color=c_brass)
    metal.add_bevel_box(origin, yaw, (0, 0, 1.38), (0.18, 1.32, 1.56), color=c_teal, bevel=0.014, segs=2)
    satin.add_bevel_box(origin, yaw, (0, 0, 2.20), (0.34, 1.52, 0.09), color=c_brass, bevel=0.012, segs=2)
    satin.add_bevel_box(origin, yaw, (0, 0, 2.28), (0.22, 1.12, 0.08), color=c_teal, bevel=0.010, segs=2)
    # TR quadrant of district_signs_atlas.png: u in [0.51, 0.99], v_blender in [0.52, 0.98] (both front +X and back -X!)
    sign_d.add_quad_uv(origin, yaw, [(0.096, -0.58, 0.68), (0.096, 0.58, 0.68), (0.096, 0.58, 2.06), (0.096, -0.58, 2.06)], [(0.51, 0.52), (0.99, 0.52), (0.99, 0.98), (0.51, 0.98)])
    sign_d.add_quad_uv(origin, yaw, [(-0.096, 0.58, 0.68), (-0.096, -0.58, 0.68), (-0.096, -0.58, 2.06), (-0.096, 0.58, 2.06)], [(0.51, 0.52), (0.99, 0.52), (0.99, 0.98), (0.51, 0.98)])
    glass.add_quad_uv(origin, yaw, [(0.112, -0.58, 0.68), (0.112, 0.58, 0.68), (0.112, 0.58, 2.06), (0.112, -0.58, 2.06)], [(0,0),(1,0),(1,1),(0,1)], color=(0.90, 0.94, 0.94))
    colliders.append({"name": "CinemaPoster", "x": origin[0], "z": -origin[1], "sx": 0.50, "sz": 1.60, "sy": 2.30, "yaw": yaw})


def build_bike_parking_rack(B, origin, yaw, n_loops=4):
    """Sleek architectural galvanized tubular-steel U-bar bicycle parking rack."""
    metal, satin = B["metal"], B["satin"]
    c_steel = (0.34, 0.39, 0.40)
    span = (n_loops - 1) * 0.72 + 0.50
    for sx in (-0.36, 0.36):
        metal.add_bevel_box(origin, yaw, (sx, 0.0, 0.018), (0.09, span, 0.036), color=(0.24, 0.28, 0.30), bevel=0.006)
    for k in range(n_loops):
        py = -0.5 * (n_loops - 1) * 0.72 + k * 0.72
        arch = [(-0.36, py, 0.03), (-0.36, py, 0.64), (-0.28, py, 0.80), (0.0, py, 0.84), (0.28, py, 0.80), (0.36, py, 0.64), (0.36, py, 0.03)]
        satin.add_swept_tube(origin, yaw, arch, radius=0.024, segs=12, samples_per_seg=4, color=c_steel)


def build_sports_sideline_bench(B, origin, yaw, colliders):
    """Basketball-court aluminum/teak sideline bench (L=2.45m, seat H=0.50m) + sculpted Basketball, folded towel & stainless thermos!"""
    metal, wood, satin, cloth = B["metal"], B["wood"], B["satin"], B["cloth"]
    c_alu   = (0.68, 0.71, 0.73)
    c_wood  = (0.72, 0.56, 0.38)
    c_ball  = (0.76, 0.33, 0.14)
    c_seam  = (0.14, 0.12, 0.11)
    # 3 sturdy tubular aluminum bench A-legs + crossbar
    for py in (-1.02, 0.0, 1.02):
        metal.add_bevel_box(origin, yaw, (0.0, py, 0.025), (0.56, 0.075, 0.05), color=(0.45, 0.48, 0.50), bevel=0.008)
        metal.add_bevel_box(origin, yaw, (-0.18, py, 0.25), (0.06, 0.06, 0.44), color=c_alu, bevel=0.008)
        metal.add_bevel_box(origin, yaw, ( 0.18, py, 0.25), (0.06, 0.06, 0.44), color=c_alu, bevel=0.008)
        metal.add_bevel_box(origin, yaw, (0.0, py, 0.46), (0.50, 0.06, 0.045), color=c_alu, bevel=0.008)
    metal.add_cyl(origin, yaw, (0.0, -1.04, 0.22), (0.0, 1.04, 0.22), 0.022, segs=10, color=c_alu)
    for k in range(3):
        wood.add_bevel_box(origin, yaw, (-0.17 + k * 0.17, 0.0, 0.505), (0.145, 2.46, 0.042), color=c_wood, bevel=0.008, segs=2, uv_scale=2.0)

    # Sculpted 28-segment orange-brown rubber Basketball resting on north end of bench (dia = 0.25m)!
    bx, by, bz, br = 0.02, 0.78, 0.526 + 0.125, 0.125
    ball_prof = [(br * math.sin(math.pi * i / 16.0), -br * math.cos(math.pi * i / 16.0)) for i in range(17)]
    satin.add_lathe(origin, yaw, (bx, by, bz), ball_prof, segs=28, color=c_ball)
    # Dark basketball rib seams around equator & meridians
    for axis_i in range(2):
        pts_s = []
        for i in range(28):
            a = 2.0 * math.pi * i / 28.0
            if axis_i == 0:
                pts_s.append((bx + (br + 0.002) * math.cos(a), by + (br + 0.002) * math.sin(a), bz))
            else:
                pts_s.append((bx + (br + 0.002) * math.cos(a), by, bz + (br + 0.002) * math.sin(a)))
        satin.add_swept_tube(origin, yaw, pts_s, radius=0.0045, segs=6, samples_per_seg=1, color=c_seam, closed=True)

    # Lathed stainless-steel insulated sports bottle (H = 0.26m) + folded white/teal sports towel!
    bot_prof = [(0.0, 0.0), (0.042, 0.0), (0.044, 0.19), (0.032, 0.225), (0.030, 0.245), (0.034, 0.25), (0.034, 0.275), (0.0, 0.275)]
    satin.add_lathe(origin, yaw, (-0.06, -0.64, 0.526), bot_prof, segs=22, color=(0.76, 0.80, 0.82))
    satin.add_lathe(origin, yaw, (-0.06, -0.64, 0.770), [(0.035, 0.0), (0.035, 0.032), (0.0, 0.032)], segs=20, color=(0.16, 0.34, 0.38))
    cloth.add_bevel_box(origin, yaw, (0.02, -0.26, 0.555), (0.32, 0.38, 0.055), color=(0.88, 0.90, 0.88), bevel=0.016, segs=2)
    colliders.append({"name": "SportsBench", "x": origin[0], "z": -origin[1], "sx": 0.62, "sz": 2.52, "sy": 0.60, "yaw": yaw})


def build_vending_machine(B, origin, yaw, colliders):
    """High-craft city-scale retro coastal cold-drink vending machine (W=1.22m, D=0.78m, H=2.12m) + side bottle bin!"""
    metal, satin, glass, sign_d = B["metal"], B["satin"], B["glass"], B["district"]
    c_cream = (0.91, 0.88, 0.80)
    c_teal  = (0.14, 0.38, 0.40)
    c_dark  = (0.14, 0.16, 0.18)
    c_alu   = (0.72, 0.75, 0.76)

    # Flush back wall at X=0, extending +X out by 0.78m!
    # Rubber leveling feet + beveled main cream enamel body + deep-teal top canopy!
    for fx in (0.10, 0.68):
        for fy in (-0.52, 0.52):
            satin.add_cyl(origin, yaw, (fx, fy, 0.0), (fx, fy, 0.06), 0.042, segs=12, color=c_dark)
    satin.add_bevel_box(origin, yaw, (0.39, 0.0, 1.08), (0.76, 1.22, 2.02), color=c_cream, bevel=0.028, segs=2)
    satin.add_bevel_box(origin, yaw, (0.40, 0.0, 1.96), (0.78, 1.24, 0.28), color=c_teal, bevel=0.022, segs=2)

    # Front printed menu panel (BR quadrant of district_signs_atlas.png: u in [0.51, 0.99], v_bl in [0.02, 0.48])
    satin.add_bevel_box(origin, yaw, (0.768, 0.0, 1.46), (0.036, 1.06, 1.06), color=c_dark, bevel=0.010)
    sign_d.add_quad_uv(origin, yaw, [(0.790, -0.50, 0.96), (0.790, 0.50, 0.96), (0.790, 0.50, 1.94), (0.790, -0.50, 1.94)], [(0.51, 0.02), (0.99, 0.02), (0.99, 0.48), (0.51, 0.48)])
    glass.add_quad_uv(origin, yaw, [(0.802, -0.50, 0.96), (0.802, 0.50, 0.96), (0.802, 0.50, 1.94), (0.802, -0.50, 1.94)], [(0,0),(1,0),(1,1),(0,1)], color=(0.90, 0.95, 0.95))

    # Coin bezel, 6 tactile selection buttons & recessed dispensing flap below!
    satin.add_bevel_box(origin, yaw, (0.772, 0.42, 0.74), (0.032, 0.18, 0.26), color=c_alu, bevel=0.008)
    satin.add_bevel_box(origin, yaw, (0.790, 0.42, 0.80), (0.012, 0.03, 0.05), color=c_dark, bevel=0.002)
    # Recessed lower bottle pickup tray + hinged push flap
    satin.add_bevel_box(origin, yaw, (0.755, -0.10, 0.44), (0.06, 0.76, 0.30), color=c_dark, bevel=0.012)
    satin.add_bevel_box(origin, yaw, (0.776, -0.10, 0.48), (0.022, 0.70, 0.18), color=c_alu, bevel=0.006, tilt_y=0.14)

    # Matching side plastic-bottle recycling bin (at y = +0.86m beside machine!)
    metal.add_bevel_box(origin, yaw, (0.36, 0.88, 0.46), (0.44, 0.40, 0.90), color=(0.76, 0.78, 0.76), bevel=0.016, segs=2)
    satin.add_bevel_box(origin, yaw, (0.36, 0.88, 0.94), (0.46, 0.42, 0.12), color=c_teal, bevel=0.014, segs=2)
    satin.add_cyl(origin, yaw, (0.58, 0.88, 0.76), (0.60, 0.88, 0.76), 0.09, segs=18, color=c_dark)

    ca, sa = math.cos(yaw), math.sin(yaw)
    colliders.append({"name": "VendingMachine", "x": round(origin[0] + 0.40 * ca, 2), "z": round(-(origin[1] + 0.40 * sa), 2), "sx": 0.84, "sz": 1.78, "sy": 2.15, "yaw": yaw})


def build_gardening_potting_bench(B, origin, yaw, colliders):
    """Weathered cedar park gardener's potting bench + high-craft lathed Galvanized Watering Can, stacked terracotta saucers & courtyard broom!"""
    wood, metal, clay, satin = B["wood"], B["metal"], B["clay"], B["satin"]
    c_wd  = (0.62, 0.47, 0.31)
    c_gal = (0.70, 0.73, 0.75)
    c_ter = (0.70, 0.39, 0.26)
    # 4 corner posts + slatted lower shelf + beveled worktop (W=1.36m, D=0.62m, H=0.96m, wall at X=0!)
    for lx in (0.08, 0.56):
        for ly in (-0.62, 0.62):
            h_leg = 1.38 if lx < 0.2 else 0.94
            wood.add_bevel_box(origin, yaw, (lx, ly, h_leg * 0.5), (0.065, 0.065, h_leg), color=c_wd, bevel=0.008)
    wood.add_bevel_box(origin, yaw, (0.32, 0.0, 0.96), (0.62, 1.38, 0.044), color=c_wd, bevel=0.008, segs=2, uv_scale=2.0)
    wood.add_bevel_box(origin, yaw, (0.32, 0.0, 0.32), (0.54, 1.28, 0.032), color=c_wd, bevel=0.006, uv_scale=2.0)
    # Raised tool backboard + narrow top ledge
    wood.add_bevel_box(origin, yaw, (0.055, 0.0, 1.18), (0.032, 1.32, 0.36), color=c_wd, bevel=0.006, uv_scale=2.0)
    wood.add_bevel_box(origin, yaw, (0.14, 0.0, 1.38), (0.20, 1.36, 0.032), color=c_wd, bevel=0.006, uv_scale=2.0)

    # HIGH-CRAFT LATHED GALVANIZED STEEL WATERING CAN resting on worktop (z = 0.982m)!
    wx, wy, wz = 0.34, -0.26, 0.982
    can_prof = [(0.0, 0.0), (0.125, 0.0), (0.132, 0.02), (0.120, 0.25), (0.126, 0.265), (0.095, 0.265), (0.092, 0.23)]
    satin.add_lathe(origin, yaw, (wx, wy, wz), can_prof, segs=24, color=c_gal)
    # Long tapered spout + flared brass sprinkler rose head!
    satin.add_cyl(origin, yaw, (wx + 0.08, wy - 0.04, wz + 0.05), (wx + 0.28, wy - 0.16, wz + 0.28), 0.022, 0.011, segs=12, color=c_gal)
    satin.add_cyl(origin, yaw, (wx + 0.27, wy - 0.155, wz + 0.27), (wx + 0.33, wy - 0.19, wz + 0.33), 0.015, 0.046, segs=16, color=(0.74, 0.58, 0.26))
    # Continuous arched carrying handle + rear pouring handle!
    hdl_pts = [(wx - 0.11, wy + 0.04, wz + 0.06), (wx - 0.21, wy + 0.08, wz + 0.18), (wx - 0.12, wy + 0.04, wz + 0.34), (wx + 0.05, wy - 0.02, wz + 0.36), (wx + 0.11, wy - 0.04, wz + 0.25)]
    satin.add_swept_tube(origin, yaw, hdl_pts, radius=0.010, segs=8, samples_per_seg=4, color=c_gal)

    # 3 nested empty terracotta pots stacked neatly on right side of bench + gardening gloves & leaning broom!
    for k in range(3):
        cz = 0.982 + k * 0.055
        clay.add_lathe(origin, yaw, (0.34, 0.38, cz), [(0.0, 0.0), (0.09, 0.0), (0.12, 0.15), (0.132, 0.175), (0.115, 0.175), (0.10, 0.13)], segs=22, color=c_ter)
    # Courtyard straw broom leaning casually against bench right corner!
    wood.add_cyl(origin, yaw, (0.48, 0.78, 0.12), (0.24, 0.66, 1.48), 0.015, segs=10, color=(0.72, 0.58, 0.38))
    wood.add_bevel_box(origin, yaw, (0.49, 0.79, 0.12), (0.07, 0.28, 0.24), color=(0.78, 0.66, 0.40), bevel=0.012, tilt_x=0.08, tilt_y=-0.16)

    ca, sa = math.cos(yaw), math.sin(yaw)
    colliders.append({"name": "PottingBench", "x": round(origin[0] + 0.32 * ca, 2), "z": round(-(origin[1] + 0.32 * sa), 2), "sx": 0.68, "sz": 1.46, "sy": 1.4, "yaw": yaw})


def build_skate_lacing_bench(B, origin, yaw, colliders):
    """East Skate Rink changing bench (L=2.10m, seat H=0.50m) with sculpted retro Quad Roller Skates & canvas tote!"""
    wood, satin, cloth = B["wood"], B["satin"], B["cloth"]
    c_iron  = (0.16, 0.24, 0.26)
    c_teak  = (0.68, 0.52, 0.34)
    c_boot  = (0.94, 0.91, 0.85)
    c_wheel = (0.22, 0.64, 0.66)
    c_coral = (0.84, 0.38, 0.32)

    # Sturdy tubular steel bench frame + 4 beveled teak slats
    for py in (-0.82, 0.82):
        satin.add_swept_tube(origin, yaw, [(-0.22, py, 0.0), (-0.22, py, 0.46), (0.22, py, 0.46), (0.22, py, 0.0)], radius=0.022, segs=10, samples_per_seg=3, color=c_iron)
    satin.add_cyl(origin, yaw, (0.0, -0.84, 0.22), (0.0, 0.84, 0.22), 0.018, segs=8, color=c_iron)
    for k in range(4):
        wood.add_bevel_box(origin, yaw, (-0.18 + k * 0.12, 0.0, 0.50), (0.10, 2.10, 0.036), color=c_teak, bevel=0.007, segs=2, uv_scale=2.2)

    # Pair of sculpted retro Quad Roller Skates resting on the bench!
    for sx, sy, s_ang in ((-0.02, 0.44, 0.28), (0.06, 0.68, -0.18)):
        ca, sa = math.cos(yaw), math.sin(yaw)
        so = (origin[0] + sx * ca - sy * sa, origin[1] + sx * sa + sy * ca, origin[2] + 0.518)
        ay = yaw + s_ang
        # 4 urethane quad wheels + aluminum sole plate + coral toe-stop!
        for wx_w in (-0.055, 0.055):
            for wy_w in (-0.075, 0.075):
                satin.add_cyl(so, ay, (wx_w - 0.016, wy_w, 0.030), (wx_w + 0.016, wy_w, 0.030), 0.030, segs=14, color=c_wheel)
        satin.add_bevel_box(so, ay, (0.0, 0.0, 0.058), (0.09, 0.24, 0.018), color=(0.74, 0.76, 0.78), bevel=0.004)
        satin.add_cyl(so, ay, (0.0, 0.125, 0.026), (0.0, 0.135, 0.050), 0.022, 0.016, segs=12, color=c_coral)  # front toe-stop
        # High-top ivory retro leather boot + ankle cuff + coral stripe!
        satin.add_bevel_box(so, ay, (0.0, 0.01, 0.105), (0.096, 0.245, 0.085), color=c_boot, bevel=0.024, segs=2)
        satin.add_bevel_box(so, ay, (0.0, -0.055, 0.185), (0.088, 0.115, 0.135), color=c_boot, bevel=0.020, segs=2)
        satin.add_bevel_box(so, ay, (0.0, -0.055, 0.245), (0.094, 0.122, 0.022), color=c_coral, bevel=0.006)
    # Slumped canvas skate tote bag resting on the other end
    cloth.add_bevel_box(origin, yaw, (0.0, -0.52, 0.62), (0.24, 0.38, 0.22), color=(0.86, 0.81, 0.70), bevel=0.036, segs=2, tilt_x=0.14)
    colliders.append({"name": "SkateBench", "x": origin[0], "z": -origin[1], "sx": 0.56, "sz": 2.15, "sy": 0.60, "yaw": yaw})


def build_vinyl_crate_and_chalkboard(B, origin, yaw, colliders):
    """Oak sidewalk Vinyl Record Display Crate Stand + matching A-Frame Chalkboard Easel ('今日推荐黑胶')!"""
    wood, satin, sign_d = B["wood"], B["satin"], B["district"]
    c_oak  = (0.64, 0.48, 0.30)
    c_dark = (0.16, 0.18, 0.20)

    # 1. Angled Slatted Oak Vinyl Record Crate Stand (W=1.22m, D=0.56m, H=0.98m)
    for lx in (-0.22, 0.22):
        for ly in (-0.54, 0.54):
            wood.add_bevel_box(origin, yaw, (lx, ly, 0.36), (0.05, 0.05, 0.72), color=c_oak, bevel=0.006)
    wood.add_bevel_box(origin, yaw, (0.0, 0.0, 0.22), (0.44, 1.08, 0.028), color=c_oak, bevel=0.005)
    # Open slatted record bin box on top (z = 0.70..0.98m)
    wood.add_bevel_box(origin, yaw, (0.0, 0.0, 0.72), (0.50, 1.18, 0.030), color=c_oak, bevel=0.006)
    for sx in (-0.24, 0.24):
        wood.add_bevel_box(origin, yaw, (sx, 0.0, 0.86), (0.024, 1.18, 0.24), color=c_oak, bevel=0.005)
    for py in (-0.58, -0.19, 0.19, 0.58):
        wood.add_bevel_box(origin, yaw, (0.0, py, 0.87), (0.48, 0.022, 0.26), color=c_oak, bevel=0.005)
    # 14 tilted colorful LP 12-inch record sleeves sticking invitingly out of the 3 bins!
    sleeve_cols = [
        (0.84, 0.42, 0.32), (0.24, 0.54, 0.56), (0.88, 0.72, 0.30), (0.90, 0.87, 0.78),
        (0.28, 0.38, 0.54), (0.72, 0.46, 0.36), (0.36, 0.56, 0.42),
    ]
    for bin_i, by in enumerate((-0.385, 0.0, 0.385)):
        for k in range(5):
            rx = -0.14 + k * 0.068
            tilt = 0.18 + (k - 2) * 0.04
            col = sleeve_cols[(bin_i * 5 + k) % len(sleeve_cols)]
            satin.add_bevel_box(origin, yaw, (rx, by, 0.94), (0.012, 0.34, 0.34), color=col, bevel=0.002, tilt_y=tilt)

    # 2. Matching Beveled Oak A-Frame Chalkboard Easel standing slightly angled beside the crate (at local y = +1.08m!)
    ca, sa = math.cos(yaw), math.sin(yaw)
    eo = (origin[0] + 0.10 * ca - 1.12 * sa, origin[1] + 0.10 * sa + 1.12 * ca, origin[2])
    eyaw = yaw + 0.28
    # Front (+X tilted) & Rear (-X tilted) oak A-frame leaves + brass chain stay!
    for side, ang_y in ((1.0, -0.22), (-1.0, 0.22)):
        wood.add_bevel_box(eo, eyaw, (side * 0.15, 0.0, 0.62), (0.042, 0.74, 1.18), color=c_oak, bevel=0.008, segs=2, tilt_y=ang_y)
    satin.add_cyl(eo, eyaw, (-0.18, -0.34, 0.32), (0.18, -0.34, 0.32), 0.006, segs=6, color=(0.74, 0.60, 0.28))
    satin.add_cyl(eo, eyaw, (-0.18,  0.34, 0.32), (0.18,  0.34, 0.32), 0.006, segs=6, color=(0.74, 0.60, 0.28))
    # Printed chalkboard face on +X side (BL quadrant of district_signs_atlas.png: u in [0.02, 0.48], v_bl in [0.02, 0.48]!)
    # Tilt corners cleanly matching tilt_y = -0.22 around center (0.15, 0, 0.62)!
    ct, st = math.cos(-0.22), math.sin(-0.22)
    def tf(lx, ly, lz):
        return (0.15 + lx * ct + lz * st, ly, 0.62 - lx * st + lz * ct)
    pts_cb = [tf(0.024, -0.32, -0.44), tf(0.024, 0.32, -0.44), tf(0.024, 0.32, 0.44), tf(0.024, -0.32, 0.44)]
    sign_d.add_quad_uv(eo, eyaw, pts_cb, [(0.02, 0.02), (0.48, 0.02), (0.48, 0.48), (0.02, 0.48)])
    colliders.append({"name": "VinylCrate", "x": origin[0], "z": -origin[1], "sx": 0.65, "sz": 1.30, "sy": 1.1, "yaw": yaw})


def build_street_phone_booth(B, origin, yaw, colliders):
    """Classic coastal deep-teal cast-iron & mullioned glass public telephone booth (1.06x1.06x2.52m) with interior payphone!"""
    metal, satin, clay, glass = B["metal"], B["satin"], B["clay"], B["glass"]
    c_booth = (0.12, 0.30, 0.28)
    c_dark  = (0.09, 0.14, 0.14)
    c_alu   = (0.72, 0.75, 0.76)

    # Chamfered stone step pad
    clay.add_bevel_box(origin, yaw, (0, 0, 0.045), (1.18, 1.18, 0.09), color=(0.76, 0.74, 0.70), bevel=0.014, segs=2)
    # 4 corner structural cast-iron pilasters + low kick panels + horizontal window mullions!
    for sx in (-0.48, 0.48):
        for sy in (-0.48, 0.48):
            satin.add_bevel_box(origin, yaw, (sx, sy, 1.24), (0.095, 0.095, 2.30), color=c_booth, bevel=0.012, segs=2)
    # Solid back panel (-X) + kick panels & mullioned glass on left/right sides (front +X open entry!)
    satin.add_bevel_box(origin, yaw, (-0.48, 0.0, 1.22), (0.045, 0.92, 2.26), color=c_booth, bevel=0.008)
    for sy in (-0.48, 0.48):
        satin.add_bevel_box(origin, yaw, (0.0, sy, 0.38), (0.92, 0.045, 0.56), color=c_booth, bevel=0.008)
        for mz in (1.12, 1.62, 2.12):
            satin.add_bevel_box(origin, yaw, (0.0, sy, mz), (0.90, 0.036, 0.034), color=c_booth, bevel=0.004)
        glass.add_box(origin, yaw, (0.0, sy, 1.38), (0.86, 0.016, 1.48), color=(0.86, 0.93, 0.93))
    # Transom header lintel + gently domed coastal cast-iron roof crown!
    satin.add_bevel_box(origin, yaw, (0.0, 0.0, 2.26), (1.12, 1.12, 0.16), color=c_booth, bevel=0.016, segs=2)
    satin.add_bevel_box(origin, yaw, (0.0, 0.0, 2.40), (1.02, 1.02, 0.12), color=c_booth, bevel=0.028, segs=2)
    satin.add_bevel_box(origin, yaw, (0.485, 0.0, 2.26), (0.022, 0.72, 0.10), color=(0.94, 0.91, 0.82), bevel=0.004)  # illuminated header band!

    # Interior payphone console + stainless shelf + handset & swept cord!
    metal.add_bevel_box(origin, yaw, (-0.34, 0.0, 1.04), (0.24, 0.72, 0.036), color=c_alu, bevel=0.006)
    satin.add_bevel_box(origin, yaw, (-0.36, 0.0, 1.46), (0.16, 0.28, 0.42), color=c_dark, bevel=0.012, segs=2)
    satin.add_bevel_box(origin, yaw, (-0.275, 0.0, 1.46), (0.020, 0.18, 0.16), color=c_alu, bevel=0.004)
    # Coiled phone cord + curved black handset hooked on side
    satin.add_swept_tube(origin, yaw, [(-0.34, -0.15, 1.36), (-0.34, -0.17, 1.48), (-0.34, -0.15, 1.58)], radius=0.022, segs=10, samples_per_seg=4, color=(0.08, 0.09, 0.10))
    satin.add_swept_tube(origin, yaw, [(-0.34, -0.15, 1.36), (-0.30, -0.16, 1.16), (-0.32, -0.06, 1.12), (-0.34, -0.04, 1.26)], radius=0.008, segs=8, samples_per_seg=4, color=(0.08, 0.09, 0.10))

    colliders.append({"name": "PhoneBooth", "x": origin[0], "z": -origin[1], "sx": 1.16, "sz": 1.16, "sy": 2.50, "yaw": yaw})


def build_wooden_ladder_and_crates(B, origin, yaw):
    """Weathered folded painter's wooden step-ladder leaning flush against a quiet back-wall + 2 stacked produce crates."""
    wood, satin = B["wood"], B["satin"]
    c_wd = (0.68, 0.54, 0.36)
    c_cr = (0.62, 0.47, 0.30)
    # Wooden ladder rails leaning cleanly at 12 deg against wall (X=0 flush!)
    for sy in (-0.22, 0.22):
        wood.add_cyl(origin, yaw, (0.42, sy, 0.0), (0.04, sy, 1.98), 0.022, segs=10, color=c_wd)
    for k in range(6):
        t = (k + 0.7) / 6.5
        rx = 0.42 * (1.0 - t) + 0.04 * t
        rz = 1.98 * t
        wood.add_bevel_box(origin, yaw, (rx, 0.0, rz), (0.075, 0.44, 0.024), color=c_wd, bevel=0.005)
    # 2 stacked beveled slatted wooden produce crates beside ladder (with sunlit coastal oranges peeking out!)
    for idx, (cx, cy, cz, cyaw) in enumerate(((0.32, 0.74, 0.0, 0.06), (0.34, 0.76, 0.32, -0.18))):
        ca, sa = math.cos(yaw), math.sin(yaw)
        co = (origin[0] + cx * ca - cy * sa, origin[1] + cx * sa + cy * ca, origin[2] + cz)
        ay = yaw + cyaw
        wood.add_bevel_box(co, ay, (0, 0, 0.018), (0.46, 0.58, 0.024), color=c_cr, bevel=0.004)
        for sx in (-0.22, 0.22):
            for sz in (0.08, 0.23):
                wood.add_bevel_box(co, ay, (sx, 0, sz), (0.020, 0.58, 0.095), color=c_cr, bevel=0.004)
        for sy in (-0.28, 0.28):
            for sz in (0.08, 0.23):
                wood.add_bevel_box(co, ay, (0, sy, sz), (0.46, 0.020, 0.095), color=c_cr, bevel=0.004)
        if idx == 1:
            for ox, oy in ((-0.09, -0.12), (0.06, -0.06), (-0.04, 0.10), (0.09, 0.14), (0.0, 0.0)):
                satin.add_lathe(co, ay, (ox, oy, 0.04 + (0.06 if ox == 0 else 0.0)), [(0.0, 0.0), (0.048, 0.018), (0.056, 0.048), (0.046, 0.080), (0.0, 0.092)], segs=14, color=(0.90, 0.50, 0.14))


def build_rooftop_hvac_unit(B, origin, yaw):
    """Commercial-grade galvanized rooftop HVAC chiller unit with twin top exhaust fan shrouds & sheet-metal duct elbow."""
    metal, satin = B["metal"], B["satin"]
    c_galv = (0.68, 0.71, 0.72)
    c_dark = (0.16, 0.18, 0.20)
    # Twin vibration-isolation steel curb rails + main beveled HVAC cabinet (1.95 x 1.12 x 1.05m)
    for sx in (-0.42, 0.42):
        metal.add_bevel_box(origin, yaw, (sx, 0.0, 0.08), (0.12, 1.98, 0.16), color=(0.38, 0.41, 0.43), bevel=0.008)
    metal.add_bevel_box(origin, yaw, (0.0, 0.0, 0.66), (1.08, 1.92, 1.00), color=c_galv, bevel=0.022, segs=2)
    # Twin circular top exhaust fan shrouds + recessed dark fan wells
    for py in (-0.46, 0.46):
        metal.add_lathe(origin, yaw, (0.0, py, 1.16), [(0.34, 0.0), (0.34, 0.14), (0.30, 0.15), (0.29, 0.02)], segs=22, color=(0.56, 0.59, 0.61))
        satin.add_cyl(origin, yaw, (0.0, py, 1.16), (0.0, py, 1.19), 0.29, segs=20, color=c_dark)
    # Side intake louver bands
    for k in range(5):
        satin.add_bevel_box(origin, yaw, (0.545, 0.0, 0.34 + k * 0.12), (0.018, 1.52, 0.036), color=(0.34, 0.37, 0.38), bevel=0.004)
    # Galvanized supply duct elbow plunging cleanly into the roof slab!
    metal.add_bevel_box(origin, yaw, (0.0, 1.18, 0.56), (0.52, 0.54, 0.44), color=c_galv, bevel=0.014, segs=2)
    metal.add_bevel_box(origin, yaw, (0.0, 1.32, 0.24), (0.50, 0.42, 0.50), color=c_galv, bevel=0.012, segs=2)
