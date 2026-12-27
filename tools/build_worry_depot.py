"""
Build 「轻装寄存处 · 烦恼托管与彩纸工坊」 (Plot 44, East Outer District) natively in Blender 5.3!

Craft & Architecture Highlights:
  - Built in clean local building coordinates (mounted in Godot at (80, 2, -373), rot_y=-84 deg).
  - Sunlit vintage coastal civic hall & open-glass light-industrial workshop (22.4m x 18.0m body +
    2.4m West colonnade porch + 2.4m East loading veranda + octagonal glazed skylight lantern).
  - Real beveled trim, recessed multi-pane arched windows, fluted colonnade columns, coral-cream
    striped awnings, terrazzo floor with inlaid teal runner, exposed ceiling roof trusses, and a
    sculpted rooftop brass-and-coral confetti popper emblem.
  - Interior 3-act spatial reveal:
      1. Front Lobby (ly = -9..-2): 72 numbered cream steel worry lockers (3 ajar with pastel slips),
         freestanding welcome easel, "凭票取回处 · 永久免予归还" claim booth with receipt stacks,
         and curved teak-and-marble self-service deposit counter with readable Worry Deposit Slips,
         tethered brass pens, live flip-counter housing, and animated green daisy push-button +
         animated traveling worry envelope.
      2. Hall Centerpiece (lx=0, ly=+0.4): 5.3m-tall transparent acrylic "Instant Celebration
         Confetti Column" with octagonal turquoise-tile pedestal, pressure gauges, sculpted
         multicolored 3D confetti mound, brass air-nozzle manifold, overhead pneumatic acrylic
         tubes connecting counter -> shredder -> column, and 8 marquee bulbs.
      3. Rear Glass-Rail Workshop (ly = +3.9..+7.3): 3 sculpted mint-teal & brass vintage machines
         (Station 1 Shredder with rotating rollers, brass gears & unshredded worry-envelope hopper;
         Station 2 3-Color Pigment Fog Dyeing Chamber with Coral/Gold/Teal glass dye tanks;
         Station 3 Pneumatic Confetti Loader & striped cartridge packing table) + East loading
         veranda stacked with stenciled wooden supply crates for Sky Festa Floats, Courtesy Bus
         Terminal, and East Bank Candy Shop!

Outputs:
  - godot/assets/modules/worry_depot.glb
  - godot/assets/data/worry_depot_colliders.json
  - work/promenade_sample/worry_depot.blend
"""

import json
import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from living_craft_kit import CraftBucket, enc_col, enc_srgb_for_nursery


class DepotBucket(CraftBucket):
    """Thin convenience adapter over CraftBucket for architectural walls, cylinders & tubes."""
    @property
    def uv_layer(self):
        return self.uv

    @property
    def col_layer(self):
        return self.col

    def add_beveled_box(self, origin, yaw, c_local, size, color=(0.8, 0.8, 0.8), bevel=0.012, segs=2):
        self.add_bevel_box(origin, yaw, c_local, size, color=color, bevel=bevel, segs=segs)

    def add_cylinder(self, origin, yaw, c_local, radius, height, color=(0.8, 0.8, 0.8), segs=18, cap=True):
        cx, cy, cz = c_local
        self.add_cyl(origin, yaw, (cx, cy, cz - height * 0.5), (cx, cy, cz + height * 0.5),
                     radius, radius, segs=segs, color=color, cap=cap)

    def add_tube(self, origin, yaw, ctrl_pts, radius, color=(0.8, 0.8, 0.8), segs=12):
        samples = 1 if len(ctrl_pts) <= 2 else 6
        self.add_swept_tube(origin, yaw, ctrl_pts, radius, segs=segs, samples_per_seg=samples, color=color)

    def add_lathe_c(self, origin, yaw, c_local, profile_rz, color=(0.8, 0.8, 0.8), segs=24, cap_ends=True):
        self.add_lathe(origin, yaw, c_local, profile_rz, segs=segs, color=color, cap_ends=cap_ends)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_GLB  = os.path.join(ROOT, "godot", "assets", "modules", "worry_depot.glb")
OUT_COLS = os.path.join(ROOT, "godot", "assets", "data", "worry_depot_colliders.json")
WORK_DIR = os.path.join(ROOT, "work", "promenade_sample")
os.makedirs(WORK_DIR, exist_ok=True)

O0 = (0.0, 0.0, 0.0)
Y0 = 0.0

# Refined sunlit coastal retro-civic palette (linear-friendly sRGB tuples)
C_CREAM      = (0.94, 0.90, 0.82)
C_CREAM_WARM = (0.92, 0.86, 0.75)
C_PLASTER    = (0.96, 0.92, 0.84)
C_STONE      = (0.85, 0.81, 0.73)
C_STONE_DK   = (0.68, 0.64, 0.56)
C_TERRAZZO   = (0.78, 0.74, 0.67)
C_TEAL       = (0.12, 0.48, 0.50)
C_TEAL_DK    = (0.08, 0.32, 0.35)
C_TEAL_LT    = (0.34, 0.68, 0.66)
C_MINT_MACH  = (0.44, 0.72, 0.65)
C_MINT_DK    = (0.26, 0.50, 0.46)
C_CORAL      = (0.86, 0.34, 0.27)
C_CORAL_DK   = (0.66, 0.23, 0.19)
C_CORAL_LT   = (0.94, 0.56, 0.48)
C_GOLD       = (0.92, 0.72, 0.24)
C_BRASS      = (0.78, 0.58, 0.22)
C_BRASS_DK   = (0.52, 0.38, 0.16)
C_COPPER     = (0.76, 0.44, 0.26)
C_STEEL      = (0.62, 0.66, 0.68)
C_IRON       = (0.20, 0.25, 0.28)
C_TEAK       = (0.48, 0.30, 0.17)
C_TEAK_LT    = (0.66, 0.46, 0.28)
C_CRATE      = (0.76, 0.60, 0.39)
C_CRATE_DK   = (0.56, 0.42, 0.26)
C_PAPER      = (0.96, 0.94, 0.89)
C_PAPER_BLUE = (0.82, 0.90, 0.95)
C_GREEN_BTN  = (0.18, 0.74, 0.46)
C_BULB       = (1.00, 0.94, 0.74)
C_BELT       = (0.24, 0.28, 0.30)


def uv_rect(x0, y0, x1, y1, W=2048.0, H=2048.0):
    """Convert pixel coords (top-left origin) to Blender/glTF UVs (bottom-left origin)."""
    return (x0 / W, 1.0 - y1 / H, x1 / W, 1.0 - y0 / H)


def add_uv_quad(bucket: CraftBucket, p0, p1, p2, p3, uvr, origin=O0, yaw=Y0):
    """Add a crisp UV-mapped quad (p0=BL, p1=BR, p2=TR, p3=TL facing outward CCW)."""
    u0, v0, u1, v1 = uvr
    vs = [bucket.bm.verts.new(bucket._xform(p, origin, yaw)) for p in (p0, p1, p2, p3)]
    try:
        f = bucket.bm.faces.new(vs)
        f.smooth = False
        uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        for loop, uv in zip(f.loops, uvs):
            loop[bucket.uv_layer].uv = uv
    except ValueError:
        pass


def add_framed_sign(B, cx, cy, cz, w, h, facing, uvr, frame_col=C_BRASS, back_col=C_TEAL_DK, thick=0.055):
    """Place a beveled 4-rail framed sign with recessed backplate (ZERO coplanar overlap behind the UV face!).
    Facings: 'W'(-Y), 'E'(+Y), 'N'(-X), 'S'(+X), 'UP'(+Z read facing +Y), 'UP_W'(+Z read facing -Y)."""
    hw, hh = w * 0.5, h * 0.5
    ft = 0.048
    if facing == 'W':  # faces -Y
        # Backplate sits clearly 1.6cm behind the UV face -> ZERO Z-fighting!
        B["satin"].add_beveled_box(O0, Y0, (cx, cy + 0.016, cz), (w + ft * 1.4, thick * 0.65, h + ft * 1.4), back_col, bevel=0.010)
        # 4 distinct outer perimeter frame bars (no center face behind UV!)
        for sx in (-1, 1):
            B["satin"].add_beveled_box(O0, Y0, (cx + sx * (hw + ft * 0.5), cy, cz), (ft, thick, h + ft * 2), frame_col, bevel=0.008)
        for sz in (-1, 1):
            B["satin"].add_beveled_box(O0, Y0, (cx, cy, cz + sz * (hh + ft * 0.5)), (w, thick, ft), frame_col, bevel=0.008)
        y_f = cy - thick * 0.28
        add_uv_quad(B["signs"], (cx - hw, y_f, cz - hh), (cx + hw, y_f, cz - hh),
                    (cx + hw, y_f, cz + hh), (cx - hw, y_f, cz + hh), uvr)
    elif facing == 'E':  # faces +Y
        B["satin"].add_beveled_box(O0, Y0, (cx, cy - 0.016, cz), (w + ft * 1.4, thick * 0.65, h + ft * 1.4), back_col, bevel=0.010)
        for sx in (-1, 1):
            B["satin"].add_beveled_box(O0, Y0, (cx + sx * (hw + ft * 0.5), cy, cz), (ft, thick, h + ft * 2), frame_col, bevel=0.008)
        for sz in (-1, 1):
            B["satin"].add_beveled_box(O0, Y0, (cx, cy, cz + sz * (hh + ft * 0.5)), (w, thick, ft), frame_col, bevel=0.008)
        y_f = cy + thick * 0.28
        add_uv_quad(B["signs"], (cx + hw, y_f, cz - hh), (cx - hw, y_f, cz - hh),
                    (cx - hw, y_f, cz + hh), (cx + hw, y_f, cz + hh), uvr)
    elif facing == 'N':  # faces -X
        B["satin"].add_beveled_box(O0, Y0, (cx + 0.016, cy, cz), (thick * 0.65, w + ft * 1.4, h + ft * 1.4), back_col, bevel=0.010)
        for sy in (-1, 1):
            B["satin"].add_beveled_box(O0, Y0, (cx, cy + sy * (hw + ft * 0.5), cz), (thick, ft, h + ft * 2), frame_col, bevel=0.008)
        for sz in (-1, 1):
            B["satin"].add_beveled_box(O0, Y0, (cx, cy, cz + sz * (hh + ft * 0.5)), (thick, w, ft), frame_col, bevel=0.008)
        x_f = cx - thick * 0.28
        add_uv_quad(B["signs"], (x_f, cy + hw, cz - hh), (x_f, cy - hw, cz - hh),
                    (x_f, cy - hw, cz + hh), (x_f, cy + hw, cz + hh), uvr)
    elif facing == 'S':  # faces +X
        B["satin"].add_beveled_box(O0, Y0, (cx - 0.016, cy, cz), (thick * 0.65, w + ft * 1.4, h + ft * 1.4), back_col, bevel=0.010)
        for sy in (-1, 1):
            B["satin"].add_beveled_box(O0, Y0, (cx, cy + sy * (hw + ft * 0.5), cz), (thick, ft, h + ft * 2), frame_col, bevel=0.008)
        for sz in (-1, 1):
            B["satin"].add_beveled_box(O0, Y0, (cx, cy, cz + sz * (hh + ft * 0.5)), (thick, w, ft), frame_col, bevel=0.008)
        x_f = cx + thick * 0.28
        add_uv_quad(B["signs"], (x_f, cy - hw, cz - hh), (x_f, cy + hw, cz - hh),
                    (x_f, cy + hw, cz + hh), (x_f, cy - hw, cz + hh), uvr)
    elif facing == 'UP':  # lies flat facing +Z (readable standing on -Y looking +Y)
        add_uv_quad(B["signs"], (cx - hw, cy - hh, cz), (cx + hw, cy - hh, cz),
                    (cx + hw, cy + hh, cz), (cx - hw, cy + hh, cz), uvr)
    elif facing == 'UP_W':  # lies flat facing +Z (readable standing on +Y looking -Y!)
        add_uv_quad(B["signs"], (cx + hw, cy + hh, cz), (cx - hw, cy + hh, cz),
                    (cx - hw, cy - hh, cz), (cx + hw, cy - hh, cz), uvr)


def add_paper_stack(B, cx, cy, z_bottom, w, d, h, uvr, facing='UP', side_col=C_PAPER):
    """Build a solid paper stack whose top face IS the UV-mapped printed sheet (ZERO coplanar Z-fighting!)."""
    hw, hd = w * 0.5, d * 0.5
    z_top = z_bottom + h
    # 4 vertical side walls of the paper stack (no duplicate top face!)
    side_quads = [
        [(cx - hw, cy - hd, z_bottom), (cx + hw, cy - hd, z_bottom), (cx + hw, cy - hd, z_top), (cx - hw, cy - hd, z_top)],
        [(cx + hw, cy + hd, z_bottom), (cx - hw, cy + hd, z_bottom), (cx - hw, cy + hd, z_top), (cx + hw, cy + hd, z_top)],
        [(cx - hw, cy + hd, z_bottom), (cx - hw, cy - hd, z_bottom), (cx - hw, cy - hd, z_top), (cx - hw, cy + hd, z_top)],
        [(cx + hw, cy - hd, z_bottom), (cx + hw, cy + hd, z_bottom), (cx + hw, cy + hd, z_top), (cx + hw, cy - hd, z_top)],
    ]
    c4 = enc_col(side_col)
    for sq in side_quads:
        vs = [B["satin"].bm.verts.new(Vector(p)) for p in sq]
        try:
            f = B["satin"].bm.faces.new(vs)
            f.smooth = False
            for lp in f.loops:
                lp[B["satin"].uv_layer].uv = (0.5, 0.5)
                lp[B["satin"].col_layer] = c4
        except ValueError:
            pass
    # Printed top sheet directly at z_top (no solid face underneath!)
    add_framed_sign(B, cx, cy, z_top, w, d, facing, uvr)


def add_wall_with_windows(B, x_or_y_const, span_ranges, z0, z1, thick, axis, wall_col, dado_h=1.10, dado_col=C_TEAL):
    """Build a plaster wall along X (axis='X', constant Y) or Y (axis='Y', constant X) with dado & trim."""
    for a, b in span_ranges:
        mid = 0.5 * (a + b)
        length = abs(b - a)
        if length < 0.02:
            continue
        if dado_h > z0:
            dz0, dz1 = z0, min(z1, dado_h)
            if dz1 > dz0 + 0.01:
                if axis == 'X':
                    B["satin"].add_beveled_box(O0, Y0, (mid, x_or_y_const, 0.5 * (dz0 + dz1)),
                                               (length, thick + 0.03, dz1 - dz0), dado_col, bevel=0.012)
                else:
                    B["satin"].add_beveled_box(O0, Y0, (x_or_y_const, mid, 0.5 * (dz0 + dz1)),
                                               (thick + 0.03, length, dz1 - dz0), dado_col, bevel=0.012)
        pz0 = max(z0, dado_h)
        if z1 > pz0 + 0.01:
            if axis == 'X':
                B["clay"].add_beveled_box(O0, Y0, (mid, x_or_y_const, 0.5 * (pz0 + z1)),
                                          (length, thick, z1 - pz0), wall_col, bevel=0.015)
            else:
                B["clay"].add_beveled_box(O0, Y0, (x_or_y_const, mid, 0.5 * (pz0 + z1)),
                                          (thick, length, z1 - pz0), wall_col, bevel=0.015)


def add_window_frame(B, cx, cy, z0, z1, width, axis, panes_x=3, panes_z=2, glass_bucket="glass"):
    """Recessed architectural multi-pane window with travertine sill, brass mullions, and clear glazing."""
    h = z1 - z0
    cz = 0.5 * (z0 + z1)
    ft = 0.09
    if axis == 'X':  # window lies in XZ plane at Y = cy
        # Stone sill + cornice lintel
        B["clay"].add_beveled_box(O0, Y0, (cx, cy, z0 - 0.06), (width + 0.28, 0.54, 0.14), C_STONE, bevel=0.02)
        B["clay"].add_beveled_box(O0, Y0, (cx, cy, z1 + 0.07), (width + 0.26, 0.50, 0.14), C_CREAM_WARM, bevel=0.02)
        # Outer teak/teal frame
        for sx in (-1, 1):
            B["satin"].add_beveled_box(O0, Y0, (cx + sx * (width * 0.5 - ft * 0.5), cy, cz), (ft, 0.28, h), C_TEAL_DK, bevel=0.01)
        for sz in (z0 + ft * 0.5, z1 - ft * 0.5):
            B["satin"].add_beveled_box(O0, Y0, (cx, cy, sz), (width, 0.28, ft), C_TEAL_DK, bevel=0.01)
        # Brass mullions
        for i in range(1, panes_x):
            mx = cx - width * 0.5 + width * (i / panes_x)
            B["metal"].add_beveled_box(O0, Y0, (mx, cy, cz), (0.045, 0.12, h - ft * 1.5), C_BRASS, bevel=0.006)
        for j in range(1, panes_z):
            mz = z0 + h * (j / panes_z)
            B["metal"].add_beveled_box(O0, Y0, (cx, cy, mz), (width - ft * 1.5, 0.12, 0.045), C_BRASS, bevel=0.006)
        # Glazing pane
        B[glass_bucket].add_box(O0, Y0, (cx, cy, cz), (width - ft, 0.024, h - ft), (0.90, 0.97, 0.98))
    else:  # window lies in YZ plane at X = cx
        B["clay"].add_beveled_box(O0, Y0, (cx, cy, z0 - 0.06), (0.54, width + 0.28, 0.14), C_STONE, bevel=0.02)
        B["clay"].add_beveled_box(O0, Y0, (cx, cy, z1 + 0.07), (0.50, width + 0.26, 0.14), C_CREAM_WARM, bevel=0.02)
        for sy in (-1, 1):
            B["satin"].add_beveled_box(O0, Y0, (cx, cy + sy * (width * 0.5 - ft * 0.5), cz), (0.28, ft, h), C_TEAL_DK, bevel=0.01)
        for sz in (z0 + ft * 0.5, z1 - ft * 0.5):
            B["satin"].add_beveled_box(O0, Y0, (cx, cy, sz), (0.28, width, ft), C_TEAL_DK, bevel=0.01)
        for i in range(1, panes_x):
            my = cy - width * 0.5 + width * (i / panes_x)
            B["metal"].add_beveled_box(O0, Y0, (cx, my, cz), (0.12, 0.045, h - ft * 1.5), C_BRASS, bevel=0.006)
        for j in range(1, panes_z):
            mz = z0 + h * (j / panes_z)
            B["metal"].add_beveled_box(O0, Y0, (cx, cy, mz), (0.12, width - ft * 1.5, 0.045), C_BRASS, bevel=0.006)
        B[glass_bucket].add_box(O0, Y0, (cx, cy, cz), (0.024, width - ft, h - ft), (0.90, 0.97, 0.98))


def add_striped_awning(B, cx, y_wall, z_top, width, depth, outward_sign, n_stripes=10):
    """Sloped coral-and-cream striped canvas awning with scalloped valance & brass support arms."""
    sw = width / n_stripes
    drop = depth * 0.34
    angle = math.atan2(drop, depth)
    slope_len = math.hypot(depth, drop)
    for i in range(n_stripes):
        sx = cx - width * 0.5 + (i + 0.5) * sw
        col = C_CORAL if (i % 2 == 0) else C_CREAM
        # Sloped panel built via thin quad prism along Y
        y0 = y_wall
        y1 = y_wall + outward_sign * depth
        z0 = z_top
        z1 = z_top - drop
        # Build oriented slab using 8 verts
        hx = sw * 0.495
        th = 0.032
        pts = [
            (sx - hx, y0, z0), (sx + hx, y0, z0),
            (sx + hx, y1, z1), (sx - hx, y1, z1),
            (sx - hx, y0, z0 - th), (sx + hx, y0, z0 - th),
            (sx + hx, y1, z1 - th), (sx - hx, y1, z1 - th),
        ]
        vs = [B["satin"].bm.verts.new(Vector(p)) for p in pts]
        c4 = enc_col(col)
        faces_idx = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (3, 7, 4, 0)]
        for fi in faces_idx:
            try:
                f = B["satin"].bm.faces.new([vs[k] for k in fi])
                f.smooth = False
                for loop in f.loops:
                    loop[B["satin"].col_layer] = c4
            except ValueError:
                pass
        # Front vertical valance tab
        B["satin"].add_beveled_box(O0, Y0, (sx, y1, z1 - 0.14), (sw * 0.96, 0.035, 0.24), col, bevel=0.005)
    # Brass side brackets
    for sx in (cx - width * 0.46, cx + width * 0.46):
        B["metal"].add_tube(O0, Y0, [(sx, y_wall, z_top - drop - 0.25), (sx, y_wall + outward_sign * (depth - 0.08), z_top - drop - 0.02)],
                            0.022, C_BRASS, segs=10)


def add_open_archway_trim(B, cx, cy, z0, z_spring, half_w, thick, axis='X'):
    """Architectural molded cream & brass open archway surround wrapping cleanly around wall jambs (ZERO coplanar faces!)."""
    # Side pilasters wrap 5cm INTO the doorway past wall end +/-half_w and 9cm PROUD of wall & dado faces!
    for sx in (-1, 1):
        px = cx + sx * (half_w + 0.14)
        B["clay"].add_beveled_box(O0, Y0, (px, cy, 0.5 * (z0 + z_spring)), (0.38, thick + 0.18, z_spring - z0), C_STONE, bevel=0.022)
        B["metal"].add_beveled_box(O0, Y0, (px, cy, z_spring), (0.46, thick + 0.24, 0.12), C_BRASS, bevel=0.015)
        B["satin"].add_beveled_box(O0, Y0, (px, cy, z0 + 0.22), (0.44, thick + 0.24, 0.44), C_TEAL_DK, bevel=0.018)
    # Arch lintel header + stepped brass reveal
    B["clay"].add_beveled_box(O0, Y0, (cx, cy, z_spring + 0.20), (half_w * 2 + 0.96, thick + 0.20, 0.32), C_STONE, bevel=0.022)
    B["metal"].add_beveled_box(O0, Y0, (cx, cy, z_spring + 0.04), (half_w * 2 + 0.12, thick + 0.24, 0.06), C_BRASS, bevel=0.01)
    # Center keystone ornament
    B["satin"].add_beveled_box(O0, Y0, (cx, cy, z_spring + 0.22), (0.48, thick + 0.28, 0.46), C_CORAL, bevel=0.018)
    B["metal"].add_beveled_box(O0, Y0, (cx, cy, z_spring + 0.22), (0.28, thick + 0.32, 0.28), C_GOLD, bevel=0.012)


def add_shell_and_roof(B, colliders):
    """Build the 22.4m x 18.0m coastal hall, colonnade porch, East veranda, trusses & octagonal skylight."""
    W_HALF = 11.20
    Y_W = -9.00
    Y_E = +9.00
    H_CEIL = 6.20
    FLOOR_Z = 0.035

    # 1. Ground terrazzo floor partitioned cleanly into NON-OVERLAPPING side-by-side slabs (ZERO coplanar Z-fighting!)
    # Outer North & South terrazzo decks: lx in [-11.6, -1.75] and [+1.75, +11.6]
    B["clay"].add_beveled_box(O0, Y0, (-6.675, 0.0, FLOOR_Z - 0.09), (9.85, 23.2, 0.18), C_TERRAZZO, bevel=0.015)
    B["clay"].add_beveled_box(O0, Y0, (+6.675, 0.0, FLOOR_Z - 0.09), (9.85, 23.2, 0.18), C_TERRAZZO, bevel=0.015)
    # Inlaid turquoise border runner strips (full-depth solid strips — zero overlap underneath!)
    B["satin"].add_box(O0, Y0, (-1.64, 0.0, FLOOR_Z - 0.09), (0.22, 23.2, 0.18), C_TEAL)
    B["satin"].add_box(O0, Y0, (+1.64, 0.0, FLOOR_Z - 0.09), (0.22, 23.2, 0.18), C_TEAL)
    # Center warm cream stone runner slab (lx in [-1.53, +1.53], zero overlap with turquoise or terrazzo!)
    B["clay"].add_box(O0, Y0, (0.0, 0.0, FLOOR_Z - 0.09), (3.06, 23.2, 0.18), C_CREAM_WARM)
    # Circular stepped mosaic dais around the Central Confetti Column (real 2.6cm physical steps — ZERO Z-fighting!)
    B["satin"].add_cylinder(O0, Y0, (0.0, 0.40, FLOOR_Z + 0.013), 2.82, 0.026, C_TEAL, segs=32)
    B["satin"].add_cylinder(O0, Y0, (0.0, 0.40, FLOOR_Z + 0.028), 2.54, 0.032, C_GOLD, segs=32)
    B["clay"].add_cylinder(O0, Y0, (0.0, 0.40, FLOOR_Z + 0.044), 2.34, 0.036, C_CREAM_WARM, segs=32)

    # Walkable floor collider (local Godot coords: X=lx, Y=lz, Z=-ly)
    colliders.append({"kind": "depot_floor", "pos": [0.0, -0.20, 0.0], "size": [23.4, 0.235, 23.4]})

    # 2. WEST MAIN FACADE (ly = -9.0): 4.6m wide open entrance + 2 grand flanking shop windows!
    # Solid piers: [-11.2, -9.6], [-3.4, -2.3], [+2.3, +3.4], [+9.6, +11.2]
    add_wall_with_windows(B, Y_W, [(-11.2, -9.6), (-3.4, -2.3), (2.3, 3.4), (9.6, 11.2)],
                          FLOOR_Z, H_CEIL, 0.44, 'X', C_PLASTER)
    # Below & above the 2 flanking shop windows ([-9.6, -3.4] and [+3.4, +9.6], z=0.88..3.65)
    add_wall_with_windows(B, Y_W, [(-9.6, -3.4), (3.4, 9.6)], FLOOR_Z, 0.88, 0.44, 'X', C_PLASTER)
    add_wall_with_windows(B, Y_W, [(-9.6, -3.4), (3.4, 9.6)], 3.65, H_CEIL, 0.44, 'X', C_PLASTER, dado_h=0.0)
    # Above center entrance doorway ([-2.3, +2.3], z=3.85..6.20)
    add_wall_with_windows(B, Y_W, [(-2.3, 2.3)], 3.85, H_CEIL, 0.44, 'X', C_PLASTER, dado_h=0.0)
    # Shop window frames & open archway trim
    add_window_frame(B, -6.50, Y_W, 0.88, 3.65, 6.20, 'X', panes_x=3, panes_z=2)
    add_window_frame(B, +6.50, Y_W, 0.88, 3.65, 6.20, 'X', panes_x=3, panes_z=2)
    add_open_archway_trim(B, 0.0, Y_W, FLOOR_Z, 3.68, 2.30, 0.44, 'X')

    # West Wall Colliders (left & right of 4.6m open doorway)
    colliders.append({"kind": "wall_w_n", "pos": [-6.78, 0.0, 9.00], "size": [8.84, 6.2, 0.56]})
    colliders.append({"kind": "wall_w_s", "pos": [+6.78, 0.0, 9.00], "size": [8.84, 6.2, 0.56]})

    # 3. WEST COLONNADE PORCH (ly = -11.4..-9.0): 4 fluted turquoise columns + striped awnings + fascia band
    # Continuous cantilevered porch canopy soffit at lz = 4.02..4.34 (leaves crisp sightline for 3D marquee sign above!)
    B["clay"].add_beveled_box(O0, Y0, (0.0, -10.25, 4.18), (22.6, 2.50, 0.30), C_CREAM_WARM, bevel=0.025)
    B["satin"].add_beveled_box(O0, Y0, (0.0, -11.48, 4.18), (22.7, 0.14, 0.34), C_TEAL, bevel=0.015)
    B["metal"].add_beveled_box(O0, Y0, (0.0, -11.54, 4.35), (22.75, 0.10, 0.07), C_BRASS, bevel=0.008)
    for cx in (-10.2, -3.5, +3.5, +10.2):
        # Fluted teal column with warm stone plinth & brass capital
        B["clay"].add_beveled_box(O0, Y0, (cx, -11.15, 0.28), (0.56, 0.56, 0.52), C_STONE, bevel=0.02)
        B["satin"].add_cylinder(O0, Y0, (cx, -11.15, 2.26), 0.21, 3.48, C_TEAL, segs=16)
        B["metal"].add_cylinder(O0, Y0, (cx, -11.15, 0.60), 0.25, 0.12, C_BRASS, segs=16)
        B["metal"].add_cylinder(O0, Y0, (cx, -11.15, 3.94), 0.27, 0.16, C_BRASS, segs=16)
        colliders.append({"kind": "porch_col", "pos": [cx, 0.0, 11.15], "radius": 0.28, "height": 4.2})
    # Striped coral-and-cream awnings flanking the entry under the canopy
    add_striped_awning(B, -6.85, -9.22, 3.92, 5.80, 1.85, -1.0, n_stripes=10)
    add_striped_awning(B, +6.85, -9.22, 3.92, 5.80, 1.85, -1.0, n_stripes=10)

    # 4. EAST REAR FACADE (ly = +9.0): 4.2m wide open rear doorway + 2 wide workshop glass viewing windows!
    add_wall_with_windows(B, Y_E, [(-11.2, -9.6), (-3.2, -2.1), (2.1, 3.2), (9.6, 11.2)],
                          FLOOR_Z, H_CEIL, 0.44, 'X', C_PLASTER)
    add_wall_with_windows(B, Y_E, [(-9.6, -3.2), (3.2, 9.6)], FLOOR_Z, 1.00, 0.44, 'X', C_PLASTER)
    add_wall_with_windows(B, Y_E, [(-9.6, -3.2), (3.2, 9.6)], 3.85, H_CEIL, 0.44, 'X', C_PLASTER, dado_h=0.0)
    add_wall_with_windows(B, Y_E, [(-2.1, 2.1)], 3.75, H_CEIL, 0.44, 'X', C_PLASTER, dado_h=0.0)
    add_window_frame(B, -6.40, Y_E, 1.00, 3.85, 6.40, 'X', panes_x=3, panes_z=2)
    add_window_frame(B, +6.40, Y_E, 1.00, 3.85, 6.40, 'X', panes_x=3, panes_z=2)
    add_open_archway_trim(B, 0.0, Y_E, FLOOR_Z, 3.58, 2.10, 0.44, 'X')

    colliders.append({"kind": "wall_e_n", "pos": [-6.68, 0.0, -9.00], "size": [9.04, 6.2, 0.56]})
    colliders.append({"kind": "wall_e_s", "pos": [+6.68, 0.0, -9.00], "size": [9.04, 6.2, 0.56]})

    # East Loading Veranda Canopy + Striped Awnings + East Banner Sign (Panel 7A)
    B["clay"].add_beveled_box(O0, Y0, (0.0, +10.25, 4.35), (22.4, 2.40, 0.30), C_CREAM_WARM, bevel=0.025)
    B["satin"].add_beveled_box(O0, Y0, (0.0, +11.42, 4.35), (22.5, 0.14, 0.34), C_TEAL, bevel=0.015)
    for cx in (-10.2, -3.3, +3.3, +10.2):
        B["clay"].add_beveled_box(O0, Y0, (cx, +11.10, 0.25), (0.50, 0.50, 0.46), C_STONE, bevel=0.02)
        B["satin"].add_cylinder(O0, Y0, (cx, +11.10, 2.32), 0.19, 3.70, C_TEAL, segs=16)
        B["metal"].add_cylinder(O0, Y0, (cx, +11.10, 4.10), 0.25, 0.14, C_BRASS, segs=16)
        colliders.append({"kind": "east_col", "pos": [cx, 0.0, -11.10], "radius": 0.25, "height": 4.3})
    add_striped_awning(B, -6.75, +9.22, 4.02, 5.60, 1.75, +1.0, n_stripes=10)
    add_striped_awning(B, +6.75, +9.22, 4.02, 5.60, 1.75, +1.0, n_stripes=10)
    # East Loading Bay Facade Sign (Panel 7A) mounted cleanly on outer veranda canopy lip (100% unobstructed!)
    add_framed_sign(B, 0.0, +11.48, 4.86, 6.20, 1.25, 'E', uv_rect(0, 1792, 1024, 2048))

    # 5. NORTH (lx = -11.0) & SOUTH (lx = +11.0) SIDE WALLS with 3 tall gallery windows each!
    win_ys = [(-7.4, -3.6), (-1.9, +1.9), (+3.6, +7.4)]
    solid_ys = [(-9.0, -7.4), (-3.6, -1.9), (+1.9, +3.6), (+7.4, +9.0)]
    for sx in (-1, 1):
        wx = sx * 11.0
        add_wall_with_windows(B, wx, solid_ys, FLOOR_Z, H_CEIL, 0.44, 'Y', C_PLASTER)
        add_wall_with_windows(B, wx, win_ys, FLOOR_Z, 1.15, 0.44, 'Y', C_PLASTER)
        add_wall_with_windows(B, wx, win_ys, 4.55, H_CEIL, 0.44, 'Y', C_PLASTER, dado_h=0.0)
        for ya, yb in win_ys:
            add_window_frame(B, wx, 0.5 * (ya + yb), 1.15, 4.55, yb - ya, 'Y', panes_x=2, panes_z=2)
        # Decorative exterior vertical pilasters separating bays
        for py in (-9.0, -2.75, +2.75, +9.0):
            B["clay"].add_beveled_box(O0, Y0, (wx + sx * 0.24, py, 3.15), (0.18, 0.62, 6.15), C_STONE, bevel=0.02)
        colliders.append({"kind": f"wall_side_{sx}", "pos": [wx, 0.0, 0.0], "size": [0.56, 6.2, 18.4]})

    # 6. ROOF SLAB WITH CENTRAL SKYLIGHT OPENING (r = 3.2m around lx=0, ly=+0.4) + PARAPET + TRUSSES!
    # Single clean thick roof deck panels (ZERO stacked quasi-coplanar roof sheets!)
    roof_slabs = [
        (-7.20,  0.00, 8.00, 18.4),  # North slab: lx [-11.2, -3.2]
        (+7.20,  0.00, 8.00, 18.4),  # South slab: lx [+3.2, +11.2]
        ( 0.00, -6.00, 6.40,  6.4),  # West slab:  ly [-9.2, -2.8]
        ( 0.00, +6.40, 6.40,  5.6),  # East slab:  ly [+3.6, +9.2]
    ]
    for rx, ry, rw, rd in roof_slabs:
        B["clay"].add_box(O0, Y0, (rx, ry, H_CEIL + 0.19), (rw, rd, 0.38), C_STONE)

    # Interior exposed teal-painted steel ceiling beams (gives genuine workshop architecture!)
    for ty in (-6.6, -3.1, +3.9, +6.8):
        B["metal"].add_beveled_box(O0, Y0, (0.0, ty, H_CEIL - 0.18), (21.6, 0.22, 0.34), C_TEAL_DK, bevel=0.015)
        for bx in (-7.2, -3.6, +3.6, +7.2):
            B["metal"].add_beveled_box(O0, Y0, (bx, ty, H_CEIL - 0.38), (0.14, 0.28, 0.14), C_BRASS, bevel=0.01)

    # Exterior parapet cornice + coral accent band + turquoise coping
    parapet_h = 0.88
    pz = H_CEIL + 0.38 + parapet_h * 0.5
    for sy in (-1, 1):
        B["clay"].add_beveled_box(O0, Y0, (0.0, sy * 9.02, pz), (22.7, 0.42, parapet_h), C_CREAM, bevel=0.02)
        B["satin"].add_beveled_box(O0, Y0, (0.0, sy * 9.26, H_CEIL + 0.18), (22.9, 0.16, 0.26), C_CORAL, bevel=0.015)
        B["satin"].add_beveled_box(O0, Y0, (0.0, sy * 9.02, H_CEIL + 0.38 + parapet_h + 0.06), (22.9, 0.54, 0.14), C_TEAL, bevel=0.018)
    for sx in (-1, 1):
        B["clay"].add_beveled_box(O0, Y0, (sx * 11.02, 0.0, pz), (0.42, 18.0, parapet_h), C_CREAM, bevel=0.02)
        B["satin"].add_beveled_box(O0, Y0, (sx * 11.26, 0.0, H_CEIL + 0.18), (0.16, 18.6, 0.26), C_CORAL, bevel=0.015)
        B["satin"].add_beveled_box(O0, Y0, (sx * 11.02, 0.0, H_CEIL + 0.38 + parapet_h + 0.06), (0.54, 18.6, 0.14), C_TEAL, bevel=0.018)

    # Rooftop architectural hollow border curbs & vintage brass roof vents (4-bar open frames — ZERO overlapping center slabs!)
    def add_roof_curb_frame(fx, fy, fw, fd, z_base, col):
        ch, ct = 0.14, 0.24
        cz = z_base + ch * 0.5
        B["satin"].add_beveled_box(O0, Y0, (fx, fy - fd * 0.5 + ct * 0.5, cz), (fw, ct, ch), col, bevel=0.015)
        B["satin"].add_beveled_box(O0, Y0, (fx, fy + fd * 0.5 - ct * 0.5, cz), (fw, ct, ch), col, bevel=0.015)
        B["satin"].add_beveled_box(O0, Y0, (fx - fw * 0.5 + ct * 0.5, fy, cz), (ct, fd - ct * 2, ch), col, bevel=0.015)
        B["satin"].add_beveled_box(O0, Y0, (fx + fw * 0.5 - ct * 0.5, fy, cz), (ct, fd - ct * 2, ch), col, bevel=0.015)

    for sx in (-7.2, +7.2):
        add_roof_curb_frame(sx, 0.0, 5.2, 13.8, H_CEIL + 0.38, C_TEAL_LT)
        for vy in (-4.8, +4.8):
            B["satin"].add_cylinder(O0, Y0, (sx, vy, H_CEIL + 0.68), 0.46, 0.58, C_TEAL, segs=18)
            B["metal"].add_lathe_c(O0, Y0, (sx, vy, H_CEIL + 0.96),
                                   [(0.60, 0.0), (0.62, 0.08), (0.36, 0.28), (0.0, 0.34)], C_BRASS, segs=18)
    for ry in (-6.1, +6.4):
        add_roof_curb_frame(0.0, ry, 6.4, 3.6, H_CEIL + 0.38, C_CORAL_LT)

    # 7. CENTRAL OCTAGONAL GLAZED SKYLIGHT LANTERN + ROOFTOP CONFETTI POPPER EMBLEM (lx=0, ly=+0.4)
    sky_x, sky_y = 0.0, 0.40
    # Raised cream curb around the 6.4m skylight opening
    for sy in (-3.25, +3.25):
        B["clay"].add_beveled_box(O0, Y0, (sky_x, sky_y + sy, H_CEIL + 0.58), (6.8, 0.38, 0.62), C_CREAM, bevel=0.02)
    for sx in (-3.25, +3.25):
        B["clay"].add_beveled_box(O0, Y0, (sky_x + sx, sky_y, H_CEIL + 0.58), (0.38, 6.8, 0.62), C_CREAM, bevel=0.02)
    # 8 turquoise & brass lantern mullions + clear sloped skylight glass panes
    r_base, r_top = 3.20, 1.35
    z_l0, z_l1, z_cap = H_CEIL + 0.85, H_CEIL + 2.65, H_CEIL + 3.15
    for k in range(8):
        a0 = k * math.pi * 0.25 + math.pi * 0.125
        a1 = (k + 1) * math.pi * 0.25 + math.pi * 0.125
        p_b0 = (sky_x + r_base * math.cos(a0), sky_y + r_base * math.sin(a0), z_l0)
        p_t0 = (sky_x + r_top  * math.cos(a0), sky_y + r_top  * math.sin(a0), z_l1)
        p_b1 = (sky_x + r_base * math.cos(a1), sky_y + r_base * math.sin(a1), z_l0)
        p_t1 = (sky_x + r_top  * math.cos(a1), sky_y + r_top  * math.sin(a1), z_l1)
        # Sloped structural mullion
        B["satin"].add_tube(O0, Y0, [p_b0, p_t0], 0.085, C_TEAL, segs=10)
        B["metal"].add_tube(O0, Y0, [p_b0, p_b1], 0.065, C_BRASS, segs=8)
        B["metal"].add_tube(O0, Y0, [p_t0, p_t1], 0.065, C_BRASS, segs=8)
        # Clear glass skylight panel (double-sided quad via thin quad)
        vs = [B["glass"].bm.verts.new(Vector(p)) for p in (p_b0, p_b1, p_t1, p_t0)]
        c4 = enc_col((0.92, 0.98, 1.00))
        try:
            f = B["glass"].bm.faces.new(vs)
            f.smooth = False
            for lp in f.loops:
                lp[B["glass"].col_layer] = c4
        except ValueError:
            pass
    # Copper-teal domed crown cap
    B["satin"].add_lathe_c(O0, Y0, (sky_x, sky_y, z_l1),
                           [(r_top + 0.15, 0.0), (r_top + 0.18, 0.12), (r_top * 0.85, 0.45),
                            (r_top * 0.42, 0.72), (0.28, 0.82), (0.0, 0.82)],
                           C_TEAL, segs=24)
    B["metal"].add_cylinder(O0, Y0, (sky_x, sky_y, z_l1 + 0.08), r_top + 0.20, 0.10, C_BRASS, segs=24)

    # Rooftop Iconic Sculpture: Oversized Vintage Brass & Coral Confetti Popper + Sunburst Chips!
    emb_z = z_l1 + 0.90
    B["metal"].add_cylinder(O0, Y0, (sky_x, sky_y, emb_z + 0.12), 0.36, 0.24, C_BRASS, segs=20)
    # Tilted giant popper cone facing West-Upward so it reads unmistakably from the East Bank street!
    pop_origin = (sky_x, sky_y, emb_z + 1.05)
    # Build popper via tube of growing radii along tilted axis toward West (-Y) & Up (+Z)
    axis_dir = Vector((0.0, -0.45, 0.89)).normalized()
    for step_i in range(12):
        u0 = step_i / 12.0
        u1 = (step_i + 1) / 12.0
        p0 = Vector(pop_origin) + axis_dir * (u0 * 1.45 - 0.65)
        p1 = Vector(pop_origin) + axis_dir * (u1 * 1.45 - 0.65)
        r_mid = 0.16 + 0.44 * (0.5 * (u0 + u1))
        col_s = C_GOLD if step_i in (1, 5, 11) else (C_CORAL if step_i % 2 == 0 else C_CREAM)
        b_key = "metal" if step_i in (1, 5, 11) else "satin"
        B[b_key].add_tube(O0, Y0, [(p0.x, p0.y, p0.z), (p1.x, p1.y, p1.z)], r_mid, col_s, segs=20)
    # Bursting giant 3D sculptural confetti flakes around the rooftop popper mouth!
    mouth = Vector(pop_origin) + axis_dir * 0.95
    rooftop_flakes = [
        (-0.55, -0.55, 0.65, C_GOLD,    0.34, 0.22),
        (+0.58, -0.48, 0.72, C_TEAL_LT, 0.32, 0.24),
        (-0.18, -0.82, 0.95, C_CORAL,   0.36, 0.22),
        (+0.32, -0.78, 1.08, C_CREAM,   0.30, 0.24),
        (-0.78, -0.25, 0.42, C_CORAL_LT,0.28, 0.20),
        (+0.82, -0.22, 0.38, C_GOLD,    0.30, 0.20),
        ( 0.00, -0.42, 1.28, C_TEAL,    0.34, 0.24),
    ]
    for fx, fy, fz, fcol, fw, fh in rooftop_flakes:
        p_f = mouth + Vector((fx, fy, fz))
        # Thin brass wire stem connecting each sculptural flake to the mouth (realistic resort sign craft!)
        B["metal"].add_tube(O0, Y0, [(mouth.x, mouth.y, mouth.z - 0.12), (p_f.x, p_f.y, p_f.z)], 0.018, C_BRASS, segs=6)
        B["satin"].add_beveled_box(O0, Y0, (p_f.x, p_f.y, p_f.z), (fw, 0.06, fh), fcol, bevel=0.012)


def add_front_lobby(B, colliders):
    """Build Zone 1 Front Lobby: 72 numbered lockers, Welcome Easel, Claim Booth, and Deposit Counter."""
    FZ = 0.035

    # 1. NORTH & SOUTH CONSTANT-TEMP WORRY LOCKER BANKS (36 lockers each = 72 total!)
    for side in (-1, 1):
        # Flush against North (lx=-10.35) & South (lx=+10.35) walls, ly in [-7.8, -2.6]
        wx = side * 10.32
        face_in = -side  # +1 on North wall, -1 on South wall
        bank_len = 5.20
        bank_h = 2.38
        # Steel cabinet body & plinth
        B["satin"].add_beveled_box(O0, Y0, (wx, -5.20, FZ + 0.08), (0.64, bank_len + 0.08, 0.16), C_TEAL_DK, bevel=0.01)
        B["satin"].add_beveled_box(O0, Y0, (wx, -5.20, FZ + 0.16 + bank_h * 0.5), (0.60, bank_len, bank_h), C_CREAM, bevel=0.018)
        B["metal"].add_beveled_box(O0, Y0, (wx, -5.20, FZ + 0.16 + bank_h + 0.04), (0.66, bank_len + 0.10, 0.08), C_BRASS, bevel=0.012)
        # 9 columns x 4 rows of individual locker doors with brass number plates & pulls
        cols, rows = 9, 4
        cw = (bank_len - 0.24) / cols
        rh = (bank_h - 0.20) / rows
        for c in range(cols):
            cy = -5.20 - (bank_len - 0.24) * 0.5 + (c + 0.5) * cw
            for r in range(rows):
                cz = FZ + 0.26 + (r + 0.5) * rh
                is_ajar = (side == -1 and c == 2 and r == 2) or (side == 1 and c == 5 and r == 1) or (side == -1 and c == 6 and r == 1)
                door_x = wx + face_in * (0.324 + (0.09 if is_ajar else 0.0))
                door_col = C_CREAM_WARM if ((c + r) % 2 == 0) else C_PLASTER
                B["satin"].add_beveled_box(O0, Y0, (door_x, cy, cz), (0.036, cw - 0.04, rh - 0.04), door_col, bevel=0.006)
                # Brass serial tag + knob (cleanly proud of door face -> zero grazing flicker!)
                B["metal"].add_box(O0, Y0, (door_x + face_in * 0.026, cy, cz + rh * 0.24), (0.016, 0.14, 0.055), C_BRASS)
                B["metal"].add_cylinder(O0, Y0, (door_x + face_in * 0.036, cy + 0.16, cz), 0.018, 0.036, C_GOLD, segs=10)
                if is_ajar:
                    # Peek of neatly folded pastel worry envelopes sticking out of the ajar compartment!
                    B["satin"].add_beveled_box(O0, Y0, (wx + face_in * 0.28, cy, cz - 0.06), (0.18, 0.24, 0.05), C_PAPER_BLUE, bevel=0.005)
                    B["satin"].add_beveled_box(O0, Y0, (wx + face_in * 0.30, cy - 0.03, cz), (0.16, 0.20, 0.04), C_PAPER, bevel=0.005)
        colliders.append({"kind": f"lockers_{side}", "pos": [wx, 0.0, 5.20], "size": [0.76, 2.7, 5.35]})

    # 2. WELCOME GUIDE EASEL (Panel 1) just inside North-West of entrance (lx=-4.8, ly=-7.3, facing South-West)
    ex, ey = -4.90, -7.25
    # Two teak A-frame legs + brass crossbars + wide welcome board angled toward entering players
    ew, eh = 2.30, 1.18
    ez = FZ + 1.52
    for sx in (-0.85, +0.85):
        # Front uprights sit cleanly BEHIND the signboard backplate (ey+0.04..+0.08), rear struts brace behind (+0.52) -> ZERO pass-through!
        B["wood"].add_tube(O0, Y0, [(ex + sx, ey + 0.03, FZ), (ex + sx, ey + 0.08, ez + 0.65)], 0.036, C_TEAK, segs=10)
        B["wood"].add_tube(O0, Y0, [(ex + sx, ey + 0.54, FZ), (ex + sx, ey + 0.08, ez + 0.65)], 0.032, C_TEAK, segs=10)
    B["metal"].add_tube(O0, Y0, [(ex - 0.90, ey + 0.04, FZ + 0.85), (ex + 0.90, ey + 0.04, FZ + 0.85)], 0.022, C_BRASS, segs=8)
    add_framed_sign(B, ex, ey - 0.05, ez, ew, eh, 'W', uv_rect(0, 0, 1024, 512))
    colliders.append({"kind": "welcome_easel", "pos": [ex, 0.0, -ey], "size": [2.45, 2.2, 0.70]})

    # 3. CLAIM WINDOW BOOTH ("凭票取回处 · 永久免予归还", South-West Alcove lx=+5.6, ly=-7.85, facing +Y/East-North)
    cx, cy = +5.60, -7.85
    # Cream & turquoise service counter against the West interior window sill!
    B["satin"].add_beveled_box(O0, Y0, (cx, cy, FZ + 0.50), (3.10, 0.95, 1.00), C_TEAL, bevel=0.02)
    B["clay"].add_beveled_box(O0, Y0, (cx, cy, FZ + 1.03), (3.24, 1.08, 0.08), C_CREAM, bevel=0.015)
    # Brass teller window grille above counter
    for gx in (-1.35, +1.35):
        B["metal"].add_cylinder(O0, Y0, (cx + gx, cy - 0.30, FZ + 1.68), 0.035, 1.26, C_BRASS, segs=12)
    for bi in range(-5, 6):
        B["metal"].add_cylinder(O0, Y0, (cx + bi * 0.22, cy - 0.30, FZ + 1.62), 0.014, 1.10, C_BRASS_DK, segs=8)
    # Sign Panel 4 Top ("凭票取回处 · 温馨提醒") mounted neatly above the grille facing +Y (into the hall!)
    add_framed_sign(B, cx, cy - 0.25, FZ + 2.52, 2.75, 0.72, 'E', uv_rect(1024, 512, 2048, 768))
    # Stack of printed claim receipts (Panel 4 Bottom: "已免予归还") right-side-up when read from lobby (facing='UP_W') & ZERO Z-fighting!
    add_paper_stack(B, cx - 0.35, cy + 0.14, FZ + 1.072, 0.86, 0.38, 0.062, uv_rect(1024, 768, 2048, 1024), facing='UP_W')
    # Brass receipt dispenser box next to the stack
    B["metal"].add_beveled_box(O0, Y0, (cx + 0.68, cy + 0.10, FZ + 1.24), (0.48, 0.36, 0.34), C_BRASS, bevel=0.015)
    B["satin"].add_box(O0, Y0, (cx + 0.68, cy + 0.30, FZ + 1.16), (0.28, 0.06, 0.02), C_PAPER)
    colliders.append({"kind": "claim_booth", "pos": [cx, 0.0, -cy], "size": [3.35, 2.8, 1.20]})

    # 4. HERO SELF-SERVICE DEPOSIT COUNTER (lx in [-2.85, +2.85], ly in [-5.15, -3.90])
    ct_y = -4.52
    ct_h = 0.96
    # Curved teak front body with brass vertical flutes + green-marble/cream top slab
    B["wood"].add_beveled_box(O0, Y0, (0.0, ct_y, FZ + ct_h * 0.5), (5.50, 1.16, ct_h), C_TEAK, bevel=0.04)
    B["satin"].add_beveled_box(O0, Y0, (0.0, ct_y, FZ + 0.10), (5.62, 1.24, 0.20), C_TEAL_DK, bevel=0.015)
    B["clay"].add_beveled_box(O0, Y0, (0.0, ct_y, FZ + ct_h + 0.045), (5.74, 1.32, 0.09), C_CREAM, bevel=0.02)
    # Brass horizontal trim & decorative flutes proudly clear of teak face (zero grazing flicker!)
    for rx in range(-10, 11):
        B["metal"].add_cylinder(O0, Y0, (rx * 0.25, ct_y - 0.602, FZ + 0.56), 0.016, 0.64, C_BRASS, segs=8)
    B["metal"].add_tube(O0, Y0, [(-2.75, ct_y - 0.67, FZ + 0.96), (+2.75, ct_y - 0.67, FZ + 0.96)], 0.022, C_BRASS, segs=10)

    top_z = FZ + ct_h + 0.09  # ~1.085m

    # Left counter station (lx = -1.96): Readable stack of Worry Deposit Slips (Panel 2) with ZERO coplanar Z-fighting!
    B["wood"].add_beveled_box(O0, Y0, (-1.96, ct_y - 0.04, top_z + 0.026), (1.02, 0.62, 0.052), C_TEAK_LT, bevel=0.008)
    add_paper_stack(B, -1.96, ct_y - 0.04, top_z + 0.052, 0.94, 0.54, 0.045, uv_rect(1024, 0, 2048, 512), facing='UP')
    # Two brass pen holders cleanly beside the slip pad (zero overlap with center placard!)
    for px in (-2.56, -1.38):
        B["metal"].add_cylinder(O0, Y0, (px, ct_y - 0.24, top_z + 0.03), 0.045, 0.06, C_BRASS, segs=14)
        B["metal"].add_tube(O0, Y0, [(px, ct_y - 0.24, top_z + 0.04), (px + 0.03, ct_y - 0.16, top_z + 0.21)], 0.009, C_GOLD, segs=8)

    # Center counter station (lx = 0.0): Deeper Deposit Machine separating Front Daisy Button (ly=-4.68) from Rear Pneumatic Tube (ly=-4.22)!
    B["satin"].add_beveled_box(O0, Y0, (0.0, ct_y + 0.06, top_z + 0.15), (0.96, 0.86, 0.30), C_TEAL_DK, bevel=0.025)
    B["metal"].add_beveled_box(O0, Y0, (0.0, ct_y - 0.33, top_z + 0.18), (0.58, 0.16, 0.14), C_BRASS, bevel=0.015)
    # Dark slot recess mouth cleanly proud of front brass escutcheon
    B["satin"].add_box(O0, Y0, (0.0, ct_y - 0.415, top_z + 0.18), (0.44, 0.03, 0.055), C_IRON)
    # Brass button collar bezel on FRONT half of deposit box (ly = ct_y - 0.16 = -4.68 -> 46cm clear of tube!)
    B["metal"].add_cylinder(O0, Y0, (0.0, ct_y - 0.16, top_z + 0.31), 0.145, 0.048, C_BRASS, segs=24)
    # Tiered brass mounting flange on REAR half of deposit box (ly = ct_y + 0.30 = -4.22) cleanly seating the clear pneumatic tube!
    B["metal"].add_cylinder(O0, Y0, (0.0, ct_y + 0.30, top_z + 0.325), 0.205, 0.055, C_BRASS, segs=24)
    B["metal"].add_cylinder(O0, Y0, (0.0, ct_y + 0.30, top_z + 0.385), 0.172, 0.070, C_GOLD, segs=24)
    # Standing counter placard (Panel 7B: "在此寄存今日烦恼 / 按下绿色雏菊键 [E]") cleanly to the left with ZERO clip!
    add_framed_sign(B, -0.94, ct_y - 0.06, top_z + 0.26, 0.78, 0.42, 'W', uv_rect(1024, 1792, 1536, 2048), thick=0.04)

    # Right counter station (lx = +1.78): Retro Flip-Counter Display Housing (Panel 7C)
    B["satin"].add_beveled_box(O0, Y0, (+1.78, ct_y + 0.12, top_z + 0.36), (1.22, 0.34, 0.68), C_TEAL_DK, bevel=0.025)
    add_framed_sign(B, +1.78, ct_y - 0.08, top_z + 0.36, 1.06, 0.56, 'W', uv_rect(1536, 1792, 2048, 2048), thick=0.04)

    colliders.append({"kind": "deposit_counter", "pos": [0.0, 0.0, -ct_y], "size": [5.85, 1.55, 1.45]})


def add_central_confetti_column(B, colliders):
    """Build Zone 2 Centerpiece: 5.3m Transparent Acrylic Instant-Celebration Confetti Column + Pneumatic Tubes!"""
    FZ = 0.035
    cx, cy = 0.0, +0.40

    # 1. Octagonal Turquoise-Tile & Brass Pedestal rotated 22.5 deg (math.pi/8) so FLAT FACES face cardinal W/E/N/S!
    #    Flat face apothem = 1.58 * cos(22.5 deg) = 1.460m, flat face width = 2 * 1.58 * sin(22.5 deg) = 1.209m!
    oct_yaw = math.pi / 8.0
    oct_o = (cx, cy, 0.0)
    B["clay"].add_cylinder(oct_o, oct_yaw, (0.0, 0.0, FZ + 0.10), 1.72, 0.16, C_STONE, segs=8)
    B["satin"].add_cylinder(oct_o, oct_yaw, (0.0, 0.0, FZ + 0.54), 1.58, 0.74, C_TEAL, segs=8)
    B["metal"].add_cylinder(oct_o, oct_yaw, (0.0, 0.0, FZ + 0.94), 1.66, 0.09, C_BRASS, segs=8)
    B["metal"].add_cylinder(oct_o, oct_yaw, (0.0, 0.0, FZ + 0.21), 1.62, 0.06, C_BRASS_DK, segs=8)
    # 4 brass pressure gauges centered cleanly on the 4 diagonal flat faces (45, 135, 225, 315 deg -> apothem 1.46m!)
    for ang_deg in (45, 135, 225, 315):
        ang = math.radians(ang_deg)
        gx, gy = cx + 1.48 * math.cos(ang), cy + 1.48 * math.sin(ang)
        B["metal"].add_cylinder(O0, Y0, (gx, gy, FZ + 0.58), 0.13, 0.10, C_BRASS, segs=16)
        B["satin"].add_cylinder(O0, Y0, (gx, gy, FZ + 0.64), 0.10, 0.025, C_CREAM, segs=16)

    # Front-facing pedestal plaque (Panel 3: "即时欢庆礼花柱 · NO.02") seated FLUSH on the flat West face (ly = cy - 1.460m)!
    # Width 1.08m x height 0.54m fits cleanly inside the 1.21m flat octagonal face between lower & upper brass rings!
    add_framed_sign(B, cx, cy - 1.488, FZ + 0.56, 1.08, 0.54, 'W', uv_rect(0, 512, 1024, 1024), thick=0.05)

    # 2. Central Brass Air-Jet Nozzle & Sculpted Colorful 3D Confetti Mound inside Base!
    base_z = FZ + 0.98
    # Central tapered brass jet diffuser nozzle
    B["metal"].add_lathe_c(O0, Y0, (cx, cy, base_z),
                           [(0.42, 0.0), (0.36, 0.12), (0.24, 0.34), (0.28, 0.44), (0.18, 0.44), (0.16, 0.10)],
                           C_BRASS, segs=24)
    # Sculpted confetti mound around nozzle carpeted densely with 260 multicolored 3D paper confetti chips!
    B["clay"].add_lathe_c(O0, Y0, (cx, cy, base_z),
                          [(1.03, 0.0), (1.02, 0.16), (0.85, 0.31), (0.62, 0.39), (0.38, 0.34), (0.26, 0.20)],
                          (0.92, 0.78, 0.66), segs=24)
    rng = random.Random(4402)
    confetti_cols = [C_CORAL, C_GOLD, C_TEAL_LT, C_CORAL_LT, (0.32, 0.72, 0.88), C_CREAM]
    for i in range(260):
        ang = rng.uniform(0.0, math.tau)
        rad = rng.uniform(0.28, 0.97)
        mz = base_z + 0.40 * math.exp(-((rad - 0.60) / 0.39) ** 2) + rng.uniform(-0.01, 0.045)
        fx, fy = cx + rad * math.cos(ang), cy + rad * math.sin(ang)
        fw, fd, fh = rng.uniform(0.08, 0.15), rng.uniform(0.06, 0.11), 0.015
        B["satin"].add_box((fx, fy, mz), rng.uniform(0.0, math.tau), (0.0, 0.0, 0.0), (fw, fd, fh),
                           confetti_cols[i % len(confetti_cols)], tilt_x=rng.uniform(-0.35, 0.35), tilt_y=rng.uniform(-0.35, 0.35))

    # 3. Transparent 2.16m-diameter Acrylic Cylinder (lz = 0.98..5.35) + 6 Brass Ribs & Rings!
    col_r = 1.08
    col_h = 4.36
    B["glass"].add_cylinder(O0, Y0, (cx, cy, base_z + col_h * 0.5), col_r, col_h, (0.92, 0.98, 0.99), segs=32, cap=False)
    for k in range(6):
        ang = k * (math.tau / 6.0) + math.pi / 6.0
        rx, ry = cx + (col_r + 0.03) * math.cos(ang), cy + (col_r + 0.03) * math.sin(ang)
        B["metal"].add_cylinder(O0, Y0, (rx, ry, base_z + col_h * 0.5), 0.032, col_h + 0.06, C_BRASS, segs=10)
    for rz in (base_z + 0.04, base_z + 2.18, base_z + col_h - 0.04):
        pts_ring = [(cx + (col_r + 0.04) * math.cos(a), cy + (col_r + 0.04) * math.sin(a), rz)
                    for a in [i * math.tau / 32.0 for i in range(33)]]
        B["metal"].add_tube(O0, Y0, pts_ring, 0.038, C_BRASS, segs=10)

    # 4. Ornate Brass & Coral Crown Bell Canopy at Top of Column (lz = 5.34..6.05)
    top_z = base_z + col_h
    B["satin"].add_lathe_c(O0, Y0, (cx, cy, top_z),
                           [(1.26, 0.0), (1.30, 0.14), (1.12, 0.36), (0.68, 0.58), (0.42, 0.66), (0.0, 0.66)],
                           C_CORAL, segs=24)
    B["metal"].add_cylinder(O0, Y0, (cx, cy, top_z + 0.05), 1.32, 0.08, C_GOLD, segs=24)

    # 5. OVERHEAD PNEUMATIC TRANSPARENT ACRYLIC FEED TUBES (Visually telling the whole story!)
    # Tube A starts cleanly from REAR brass flange on Deposit Box (0, -4.22, 1.44) — 46cm BEHIND the green daisy button!
    tube_a = [
        (0.0, -4.22, 1.44), (0.0, -4.22, 3.85), (0.0, -3.70, 4.35),
        (-2.2, -1.80, 4.45), (-4.4, +1.50, 4.45), (-4.8, +4.90, 4.35),
        (-4.8, +5.60, 3.60), (-4.8, +5.60, 2.45),
    ]
    B["glass"].add_tube(O0, Y0, tube_a, 0.145, (0.90, 0.98, 1.00), segs=14)
    # Brass flange rings & ceiling hanger rods along Tube A
    for p_fl in [tube_a[1], tube_a[3], tube_a[4], tube_a[5]]:
        B["metal"].add_cylinder(O0, Y0, p_fl, 0.185, 0.09, C_BRASS, segs=14)
        B["metal"].add_tube(O0, Y0, [(p_fl[0], p_fl[1], p_fl[2] + 0.16), (p_fl[0], p_fl[1], 6.18)], 0.022, C_BRASS_DK, segs=8)

    # Tube B: Station 3 Blower (+4.8, +5.6, 2.45) -> arcs overhead -> feeds Central Confetti Column top & base manifold!
    tube_b = [
        (+4.8, +5.60, 2.35), (+4.8, +5.60, 4.25), (+3.6, +3.60, 4.65),
        (+1.6, +1.50, 4.75), (+0.85, +0.40, 5.15), (+0.65, +0.40, 5.45),
    ]
    B["glass"].add_tube(O0, Y0, tube_b, 0.155, (0.94, 0.98, 0.96), segs=14)
    for p_fl in [tube_b[1], tube_b[2], tube_b[3]]:
        B["metal"].add_cylinder(O0, Y0, p_fl, 0.195, 0.09, C_BRASS, segs=14)
        B["metal"].add_tube(O0, Y0, [(p_fl[0], p_fl[1], p_fl[2] + 0.17), (p_fl[0], p_fl[1], 6.18)], 0.022, C_BRASS_DK, segs=8)
    # Also a curved brass pressurized floor-duct from Station 3 directly into the bottom nozzle of the column!
    tube_c = [(+4.3, +5.20, 0.55), (+3.0, +3.20, 0.35), (+1.45, +1.10, 0.35)]
    B["metal"].add_tube(O0, Y0, tube_c, 0.125, C_COPPER, segs=14)

    colliders.append({"kind": "confetti_column", "pos": [cx, 0.0, -cy], "radius": 1.72, "height": 5.8})


def add_workshop_and_crates(B, colliders):
    """Build Zone 3 Rear Open-Glass Confetti Conversion Workshop & East Veranda Supply Crates!"""
    FZ = 0.035
    WY = +5.60  # workshop centerline

    # 1. Waist-High Brass & Glass Viewing Safety Railing around Workshop Island (leaves generous 1.95m East rear corridor!)
    rx0, rx1, ry0, ry1 = -7.25, +7.25, +4.05, +7.05
    rh = 1.04
    # Corner + intermediate brass posts
    posts = [
        (rx0, ry0), (-3.65, ry0), (0.0, ry0), (+3.65, ry0), (rx1, ry0),
        (rx0, ry1), (-3.65, ry1), (0.0, ry1), (+3.65, ry1), (rx1, ry1),
        (rx0, WY), (rx1, WY),
    ]
    for px, py in posts:
        B["metal"].add_cylinder(O0, Y0, (px, py, FZ + rh * 0.5), 0.036, rh, C_BRASS, segs=12)
        B["metal"].add_cylinder(O0, Y0, (px, py, FZ + rh + 0.02), 0.052, 0.04, C_GOLD, segs=12)
    # Top teak handrail & lower brass rail + clear glass safety panels
    for py in (ry0, ry1):
        B["wood"].add_beveled_box(O0, Y0, (0.0, py, FZ + rh), (rx1 - rx0 + 0.12, 0.09, 0.06), C_TEAK, bevel=0.01)
        B["metal"].add_beveled_box(O0, Y0, (0.0, py, FZ + 0.18), (rx1 - rx0, 0.04, 0.04), C_BRASS, bevel=0.005)
        B["glass"].add_box(O0, Y0, (0.0, py, FZ + 0.58), (rx1 - rx0 - 0.12, 0.02, 0.72), (0.90, 0.97, 0.98))
    for px in (rx0, rx1):
        B["wood"].add_beveled_box(O0, Y0, (px, WY, FZ + rh), (0.09, ry1 - ry0 + 0.12, 0.06), C_TEAK, bevel=0.01)
        B["metal"].add_beveled_box(O0, Y0, (px, WY, FZ + 0.18), (0.04, ry1 - ry0, 0.04), C_BRASS, bevel=0.005)
        B["glass"].add_box(O0, Y0, (px, WY, FZ + 0.58), (0.02, ry1 - ry0 - 0.12, 0.72), (0.90, 0.97, 0.98))
    # Raised rubberized workshop platform slab inside railing
    B["clay"].add_beveled_box(O0, Y0, (0.0, WY, FZ + 0.04), (14.4, 3.15, 0.08), C_STONE_DK, bevel=0.015)

    # 2. CONTINUOUS SLATTED CONVEYOR BELT connecting Station 1 (-4.8) -> Station 2 (0.0) -> Station 3 (+4.8)
    belt_z = FZ + 0.96
    B["metal"].add_beveled_box(O0, Y0, (0.0, WY, belt_z - 0.08), (11.2, 0.92, 0.16), C_MINT_DK, bevel=0.015)
    B["satin"].add_box(O0, Y0, (0.0, WY, belt_z + 0.01), (11.0, 0.76, 0.03), C_BELT)
    for leg_x in (-5.2, -2.6, 0.0, +2.6, +5.2):
        for ly_o in (-0.38, +0.38):
            B["metal"].add_cylinder(O0, Y0, (leg_x, WY + ly_o, FZ + 0.46), 0.045, 0.86, C_IRON, segs=10)
    # Paper shreds traveling on belt: pale gray/blue paper BEFORE Station 2 (lx < 0), bright festive confetti AFTER (lx > 0)!
    # (Pivot at each shred's own position so ZERO shreds ever scatter onto the lobby floor!)
    rng = random.Random(4403)
    for i in range(44):
        bx = -4.2 + i * 0.19 + rng.uniform(-0.05, 0.05)
        by = WY + rng.uniform(-0.26, 0.26)
        if bx < -0.6:
            pcol = C_PAPER if (i % 2 == 0) else C_PAPER_BLUE
        else:
            pcol = [C_CORAL, C_GOLD, C_TEAL_LT, C_CORAL_LT][i % 4]
        B["satin"].add_box((bx, by, belt_z + 0.035), rng.uniform(0, 3.14), (0.0, 0.0, 0.0), (0.10, 0.07, 0.012), pcol)

    # 3. STATION ① (lx = -4.8, ly = WY): WORRY UNSEALER & ROTARY SHREDDER
    s1x = -4.80
    # Mint-teal cast-iron housing
    B["satin"].add_beveled_box(O0, Y0, (s1x, WY, FZ + 1.05), (2.15, 1.56, 1.95), C_MINT_MACH, bevel=0.04)
    B["metal"].add_beveled_box(O0, Y0, (s1x, WY, FZ + 0.18), (2.30, 1.70, 0.24), C_TEAL_DK, bevel=0.02)
    # Clear front inspection window shifted slightly right of the left gear cluster (ZERO overlap with gears or iron backing!)
    win_cx, win_w, win_h = s1x + 0.26, 1.04, 0.72
    win_z = FZ + 1.28
    # Dark iron backing recessed cleanly 1.8cm proud of mint-teal wall (WY - 0.78 -> front at WY - 0.798)
    B["satin"].add_box(O0, Y0, (win_cx, WY - 0.788, win_z), (win_w, 0.020, win_h), C_IRON)
    # Clear glass pane cleanly 2.4cm IN FRONT of iron backing (WY - 0.822, thick 0.012 -> ZERO coplanar Z-fighting!)
    B["glass"].add_box(O0, Y0, (win_cx, WY - 0.822, win_z), (win_w - 0.04, 0.012, win_h - 0.04), (0.90, 0.98, 1.00))
    # 4 perimeter brass frame bars around the window (clean stepped depth, zero center overlap!)
    for sx_w in (-1, 1):
        B["metal"].add_beveled_box(O0, Y0, (win_cx + sx_w * (win_w * 0.5 + 0.025), WY - 0.808, win_z), (0.05, 0.058, win_h + 0.10), C_BRASS, bevel=0.006)
    for sz_w in (-1, 1):
        B["metal"].add_beveled_box(O0, Y0, (win_cx, WY - 0.808, win_z + sz_w * (win_h * 0.5 + 0.025)), (win_w, 0.058, 0.05), C_BRASS, bevel=0.006)
    # Brass mounting axle stubs projecting from solid mint-teal flank for Gear 1 & Gear 2 (completely clear of window!)
    for gx, gz in ((-5.54, FZ + 1.56), (-5.28, FZ + 1.18)):
        B["metal"].add_tube(O0, Y0, [(gx, WY - 0.77, gz), (gx, WY - 0.855, gz)], 0.042, C_BRASS_DK, segs=12)
    # Flared brass input hopper on top (lz = 2.02..2.52) brimming with readable Worry Envelopes (Panel 6D)!
    B["metal"].add_lathe_c(O0, Y0, (s1x, WY, FZ + 1.98),
                           [(0.58, 0.0), (0.86, 0.52), (0.90, 0.56), (0.78, 0.56), (0.52, 0.05)],
                           C_BRASS, segs=4)  # 4-sided pyramid hopper!
    # Unshredded worry envelope pile sticking up inside the hopper + tilted letter board (Panel 6D)
    B["satin"].add_beveled_box(O0, Y0, (s1x, WY, FZ + 2.38), (0.98, 0.78, 0.22), C_PAPER, bevel=0.015)
    add_framed_sign(B, s1x, WY - 0.36, FZ + 2.52, 0.72, 0.50, 'W', uv_rect(1760, 1408, 2048, 1792), frame_col=C_CREAM, thick=0.03)
    # Overhead Station ① Sign (Panel 5A) hanging cleanly above machine facing West!
    add_framed_sign(B, s1x, WY - 0.40, FZ + 3.68, 1.85, 1.25, 'W', uv_rect(0, 1024, 512, 1408))
    for hx in (-0.75, +0.75):
        B["metal"].add_tube(O0, Y0, [(s1x + hx, WY - 0.40, FZ + 4.32), (s1x + hx, WY - 0.40, 6.18)], 0.02, C_BRASS_DK, segs=8)

    # 4. STATION ② (lx = 0.0, ly = WY): 3-COLOR SUMMER PIGMENT FOG DYEING CHAMBER
    s2x = 0.0
    # Lower machine pedestal + glass-walled spray chamber straddling the conveyor belt
    B["satin"].add_beveled_box(O0, Y0, (s2x, WY, FZ + 0.52), (2.40, 1.62, 0.92), C_MINT_MACH, bevel=0.035)
    B["satin"].add_beveled_box(O0, Y0, (s2x, WY, FZ + 2.08), (2.46, 1.68, 0.34), C_TEAL, bevel=0.03)
    # 4 corner brass columns + clear glass viewing panes around the dyeing spray hood
    for cxo in (-1.12, +1.12):
        for cyo in (-0.74, +0.74):
            B["metal"].add_cylinder(O0, Y0, (s2x + cxo, WY + cyo, FZ + 1.46), 0.048, 0.96, C_BRASS, segs=12)
    B["glass"].add_box(O0, Y0, (s2x, WY - 0.75, FZ + 1.46), (2.16, 0.024, 0.88), (0.94, 0.96, 0.98))
    B["glass"].add_box(O0, Y0, (s2x, WY + 0.75, FZ + 1.46), (2.16, 0.024, 0.88), (0.94, 0.96, 0.98))
    # 3 Cylindrical Glass Pigment Tanks on top filled with Coral Red, Sunflower Gold & Lagoon Teal dye!
    tank_specs = [(-0.74, C_CORAL), (0.0, C_GOLD), (+0.74, C_TEAL_LT)]
    for tx_off, t_col in tank_specs:
        tx = s2x + tx_off
        # Brass base & cap
        B["metal"].add_cylinder(O0, Y0, (tx, WY, FZ + 2.30), 0.27, 0.10, C_BRASS, segs=20)
        B["metal"].add_cylinder(O0, Y0, (tx, WY, FZ + 3.06), 0.27, 0.10, C_BRASS, segs=20)
        # Inner colored liquid core + outer transparent glass cylinder
        B["satin"].add_cylinder(O0, Y0, (tx, WY, FZ + 2.64), 0.21, 0.56, t_col, segs=20)
        B["glass"].add_cylinder(O0, Y0, (tx, WY, FZ + 2.68), 0.245, 0.68, (0.95, 0.99, 1.00), segs=20)
        # Copper feed pipe going down into spray nozzle inside chamber
        B["metal"].add_tube(O0, Y0, [(tx, WY - 0.12, FZ + 2.26), (tx, WY - 0.12, FZ + 1.72)], 0.028, C_COPPER, segs=10)
        B["metal"].add_cylinder(O0, Y0, (tx, WY - 0.12, FZ + 1.68), 0.065, 0.07, C_BRASS, segs=12)
    # Overhead Station ② Sign (Panel 5B)
    add_framed_sign(B, s2x, WY - 0.40, FZ + 3.92, 1.85, 1.25, 'W', uv_rect(512, 1024, 1024, 1408))
    for hx in (-0.75, +0.75):
        B["metal"].add_tube(O0, Y0, [(s2x + hx, WY - 0.40, FZ + 4.56), (s2x + hx, WY - 0.40, 6.18)], 0.02, C_BRASS_DK, segs=8)

    # Brass mounting axle stubs for Station 2 Gear 3 & Station 3 Gear 4
    B["metal"].add_tube(O0, Y0, [(s2x, WY - 0.80, FZ + 0.56), (s2x, WY - 0.875, FZ + 0.56)], 0.042, C_BRASS_DK, segs=12)
    # 5. STATION ③ (lx = +4.8, ly = WY): PNEUMATIC CONFETTI LOADER & CARTRIDGE PACKER
    s3x = +4.80
    B["satin"].add_beveled_box(O0, Y0, (s3x, WY, FZ + 0.98), (2.20, 1.56, 1.82), C_MINT_MACH, bevel=0.04)
    B["metal"].add_beveled_box(O0, Y0, (s3x, WY, FZ + 0.18), (2.34, 1.70, 0.24), C_TEAL_DK, bevel=0.02)
    B["metal"].add_tube(O0, Y0, [(s3x, WY - 0.77, FZ + 1.35), (s3x, WY - 0.855, FZ + 1.35)], 0.052, C_BRASS_DK, segs=12)
    # Cylindrical brass centrifugal blower housing on top
    B["metal"].add_cylinder(O0, Y0, (s3x, WY, FZ + 2.25), 0.56, 0.68, C_BRASS, segs=24)
    B["satin"].add_cylinder(O0, Y0, (s3x, WY, FZ + 2.25), 0.44, 0.72, C_CORAL, segs=24)
    # Side cartridge packing shelf lined with 6 festive striped confetti cannon tubes!
    B["wood"].add_beveled_box(O0, Y0, (s3x + 1.55, WY, FZ + 0.84), (0.96, 1.32, 0.08), C_TEAK_LT, bevel=0.012)
    for lx_s in (s3x + 1.18, s3x + 1.92):
        for ly_s in (WY - 0.52, WY + 0.52):
            B["metal"].add_cylinder(O0, Y0, (lx_s, ly_s, FZ + 0.42), 0.032, 0.80, C_IRON, segs=8)
    for ci in range(6):
        cx_t = s3x + 1.30 + (ci % 2) * 0.42
        cy_t = WY - 0.40 + (ci // 2) * 0.40
        B["satin"].add_cylinder(O0, Y0, (cx_t, cy_t, FZ + 1.18), 0.11, 0.60, C_CORAL if (ci % 2 == 0) else C_TEAL_LT, segs=16)
        B["metal"].add_cylinder(O0, Y0, (cx_t, cy_t, FZ + 1.47), 0.124, 0.06, C_GOLD, segs=16)
        B["satin"].add_cylinder(O0, Y0, (cx_t, cy_t, FZ + 1.18), 0.122, 0.12, C_CREAM, segs=16)
    # Overhead Station ③ Sign (Panel 5C)
    add_framed_sign(B, s3x, WY - 0.40, FZ + 3.68, 1.85, 1.25, 'W', uv_rect(1024, 1024, 1536, 1408))
    for hx in (-0.75, +0.75):
        B["metal"].add_tube(O0, Y0, [(s3x + hx, WY - 0.40, FZ + 4.32), (s3x + hx, WY - 0.40, 6.18)], 0.02, C_BRASS_DK, segs=8)

    colliders.append({"kind": "workshop_bay", "pos": [0.0, 0.0, -5.55], "size": [14.6, 3.8, 3.10]})

    # 6. CITY-WIDE DISPATCH SCHEDULE BOARD (Panel 5D) on East Interior Wall (lx=-6.4, ly=+8.72, facing West!)
    add_framed_sign(B, -6.40, +8.70, FZ + 2.40, 2.30, 1.65, 'W', uv_rect(1536, 1024, 2048, 1408))

    # 7. STENCILED WOODEN SUPPLY CRATES (Linking Sky Festa + Courtesy Bus Terminal + East Candy Shop!)
    def add_supply_crate(cx, cy, cz, w, d, h, uvr, open_top=False, face_dir='W'):
        # Outer slatted wood crate
        B["wood"].add_beveled_box(O0, Y0, (cx, cy, cz + h * 0.5), (w, d, h), C_CRATE, bevel=0.015)
        # Corner wooden battens
        for bx in (-w * 0.46, +w * 0.46):
            for by in (-d * 0.46, +d * 0.46):
                B["wood"].add_box(O0, Y0, (cx + bx, cy + by, cz + h * 0.5), (0.09, 0.09, h + 0.02), C_CRATE_DK)
        # Stencil panel cleanly offset 1.8cm proud inside a wood border frame -> ZERO coplanar Z-fighting!
        sw, sh = w * 0.78, h * 0.74
        if face_dir in ('W', 'WE'):
            y_f = cy - d * 0.5 - 0.018
            add_uv_quad(B["signs"], (cx - sw * 0.5, y_f, cz + h * 0.5 - sh * 0.5),
                        (cx + sw * 0.5, y_f, cz + h * 0.5 - sh * 0.5),
                        (cx + sw * 0.5, y_f, cz + h * 0.5 + sh * 0.5),
                        (cx - sw * 0.5, y_f, cz + h * 0.5 + sh * 0.5), uvr)
        if face_dir in ('E', 'WE'):
            y_f = cy + d * 0.5 + 0.018
            add_uv_quad(B["signs"], (cx + sw * 0.5, y_f, cz + h * 0.5 - sh * 0.5),
                        (cx - sw * 0.5, y_f, cz + h * 0.5 - sh * 0.5),
                        (cx - sw * 0.5, y_f, cz + h * 0.5 + sh * 0.5),
                        (cx + sw * 0.5, y_f, cz + h * 0.5 + sh * 0.5), uvr)
        if open_top:
            # Colorful striped confetti cartridges poking out the top!
            for ti in range(4):
                tx = cx - w * 0.27 + ti * (w * 0.18)
                B["satin"].add_cylinder(O0, Y0, (tx, cy, cz + h + 0.14), 0.085, 0.34,
                                        [C_CORAL, C_GOLD, C_TEAL_LT, C_CORAL_LT][ti % 4], segs=12)
                B["metal"].add_cylinder(O0, Y0, (tx, cy, cz + h + 0.30), 0.09, 0.04, C_GOLD, segs=12)

    uv_festa = uv_rect(0, 1408, 640, 1792)
    uv_bus   = uv_rect(640, 1408, 1280, 1792)
    uv_candy = uv_rect(1280, 1408, 1760, 1792)

    # Indoor South-East Dispatch Corner (lx=+8.6, ly=+7.8, facing West toward walking players!)
    add_supply_crate(+8.60, +7.85, FZ, 1.48, 1.05, 0.92, uv_festa, open_top=False, face_dir='W')
    add_supply_crate(+8.50, +7.88, FZ + 0.92, 1.24, 0.92, 0.78, uv_bus, open_top=True, face_dir='W')
    add_supply_crate(+6.85, +8.10, FZ, 1.26, 0.94, 0.82, uv_candy, open_top=True, face_dir='W')
    colliders.append({"kind": "crates_indoor", "pos": [+7.90, 0.0, -7.95], "size": [3.20, 1.9, 1.30]})

    # Outdoor East Loading Veranda Crates (flanking the East exit archway, visible from East Festive Plaza!)
    add_supply_crate(-5.60, +10.25, FZ, 1.56, 1.08, 0.94, uv_festa, open_top=True, face_dir='WE')
    add_supply_crate(-7.45, +10.28, FZ, 1.42, 1.02, 0.86, uv_bus, open_top=False, face_dir='WE')
    add_supply_crate(-7.40, +10.28, FZ + 0.86, 1.18, 0.88, 0.72, uv_candy, open_top=True, face_dir='WE')
    colliders.append({"kind": "crates_east_n", "pos": [-6.50, 0.0, -10.26], "size": [3.60, 1.8, 1.25]})

    add_supply_crate(+5.75, +10.25, FZ, 1.50, 1.06, 0.92, uv_candy, open_top=True, face_dir='WE')
    add_supply_crate(+7.55, +10.25, FZ, 1.48, 1.06, 0.92, uv_festa, open_top=False, face_dir='WE')
    colliders.append({"kind": "crates_east_s", "pos": [+6.65, 0.0, -10.25], "size": [3.45, 1.4, 1.25]})


def add_exterior_courtyard_details(B, colliders):
    """Restrained coastal benches, brass wall lanterns, and side planters tying Plot 44 into East Bank."""
    FZ = 0.035
    # Two warm teak benches tucked cleanly inside the West colonnade flanking the wide doorway!
    for sx in (-1, 1):
        bx = sx * 6.85
        by = -10.45
        B["wood"].add_beveled_box(O0, Y0, (bx, by, FZ + 0.44), (2.10, 0.52, 0.07), C_TEAK_LT, bevel=0.012)
        B["wood"].add_beveled_box(O0, Y0, (bx, by + 0.22, FZ + 0.76), (2.10, 0.06, 0.34), C_TEAK_LT, bevel=0.012)
        for lx_l in (-0.82, +0.82):
            B["metal"].add_beveled_box(O0, Y0, (bx + lx_l, by, FZ + 0.22), (0.08, 0.48, 0.42), C_TEAL_DK, bevel=0.008)
            B["metal"].add_beveled_box(O0, Y0, (bx + lx_l, by + 0.22, FZ + 0.62), (0.06, 0.06, 0.42), C_TEAL_DK, bevel=0.006)
        colliders.append({"kind": f"porch_bench_{sx}", "pos": [bx, 0.0, -by], "size": [2.25, 1.0, 0.68]})

    # Hanging warm brass & opal pendant lamps inside the hall (6 ceiling pendants!)
    for px in (-6.5, 0.0, +6.5):
        for py in (-5.6, +5.6):
            if px == 0.0 and py > 0:
                continue  # skip directly over Station 2 dye tanks
            B["metal"].add_tube(O0, Y0, [(px, py, 6.18), (px, py, 4.95)], 0.018, C_BRASS, segs=8)
            B["metal"].add_lathe_c(O0, Y0, (px, py, 4.72),
                                   [(0.34, 0.0), (0.28, 0.14), (0.12, 0.24), (0.06, 0.24)], C_TEAL, segs=18)
            B["emissive"].add_cylinder(O0, Y0, (px, py, 4.66), 0.16, 0.20, C_BULB, segs=16)


def make_animated_parts(col, root, mats):
    """Create cleanly named individual animated sub-objects for Godot real-time interaction!"""
    FZ = 0.035
    ct_y = -4.52
    top_z = FZ + 0.96 + 0.09  # 1.085m
    WY = +5.60

    def finalize_part(name, bucket, mat, loc):
        mesh = bpy.data.meshes.new(name)
        bucket.bm.normal_update()
        bucket.bm.to_mesh(mesh)
        bucket.bm.free()
        mesh.materials.append(mat)
        if bucket.col and mesh.color_attributes:
            mesh.color_attributes.active_color_index = 0
            mesh.color_attributes.render_color_index = 0
        obj = bpy.data.objects.new(name, mesh)
        col.objects.link(obj)
        obj.parent = root
        obj.location = loc
        return obj

    # 1. WD_Btn_Deposit — Pressable Green Daisy Button cleanly on FRONT half of deposit box (ly = ct_y - 0.16 = -4.68)!
    b_btn = DepotBucket("WD_Btn_Deposit", with_vcol=True)
    b_btn.add_cylinder(O0, Y0, (0.0, 0.0, 0.03), 0.115, 0.065, C_GREEN_BTN, segs=24)
    b_btn.add_cylinder(O0, Y0, (0.0, 0.0, 0.072), 0.042, 0.018, C_GOLD, segs=16)
    for k in range(8):
        a = k * math.tau / 8.0
        b_btn.add_cylinder(O0, Y0, (0.062 * math.cos(a), 0.062 * math.sin(a), 0.070), 0.022, 0.014, C_CREAM, segs=10)
    finalize_part("WD_Btn_Deposit", b_btn, mats["Depot_Satin"], (0.0, ct_y - 0.16, top_z + 0.31))

    # 2. WD_Envelope — Traveling Worry Envelope sliding into slot & zipping through rear overhead tube!
    b_env = DepotBucket("WD_Envelope", with_vcol=True)
    b_env.add_beveled_box(O0, Y0, (0.0, 0.0, 0.0), (0.34, 0.22, 0.028), C_PAPER_BLUE, bevel=0.004)
    b_env.add_box(O0, Y0, (0.0, 0.0, 0.020), (0.12, 0.06, 0.010), C_CORAL)  # red "已受理" stamp
    finalize_part("WD_Envelope", b_env, mats["Depot_Satin"], (0.0, ct_y - 0.48, top_z + 0.18))

    # 3. WD_Shredder_A & WD_Shredder_B — Twin rotating cutter rollers inside Station 1 window!
    for idx, (nm, dy) in enumerate((("WD_Shredder_A", -0.18), ("WD_Shredder_B", +0.18))):
        b_sh = DepotBucket(nm, with_vcol=True)
        b_sh.add_tube(O0, Y0, [(-0.58, 0.0, 0.0), (+0.58, 0.0, 0.0)], 0.11, C_STEEL, segs=14)
        for ti in range(-5, 6):
            # Cutter teeth flanges so rotation is super crisp and readable!
            b_sh.add_box(O0, Y0, (ti * 0.10, 0.0, 0.0), (0.03, 0.28, 0.28), C_BRASS if ti % 2 == 0 else C_IRON)
        finalize_part(nm, b_sh, mats["Depot_Metal"], (-4.80, WY + dy, FZ + 1.28))

    # 4. External spinning brass spur gears on Station 1, 2, 3 (spin around Y axis so clearly visible from West!)
    def make_gear(name, loc, radius, teeth, color):
        bg = DepotBucket(name, with_vcol=True)
        bg.add_tube(O0, Y0, [(0.0, -0.04, 0.0), (0.0, +0.04, 0.0)], radius * 0.82, color, segs=20)
        bg.add_tube(O0, Y0, [(0.0, -0.06, 0.0), (0.0, +0.06, 0.0)], radius * 0.26, C_IRON, segs=12)
        for t in range(teeth):
            a = t * math.tau / teeth
            tx, tz = radius * 0.94 * math.cos(a), radius * 0.94 * math.sin(a)
            bg.add_box(O0, Y0, (tx, 0.0, tz), (radius * 0.24, 0.075, radius * 0.24), color)
        finalize_part(name, bg, mats["Depot_Metal"], loc)

    # Gears mounted proudly on brass axle standoffs (>3cm clear in front of every housing wall & window — ZERO slicing!)
    make_gear("WD_Gear_1", (-5.54, WY - 0.855, FZ + 1.56), 0.22, 10, C_BRASS)
    make_gear("WD_Gear_2", (-5.28, WY - 0.855, FZ + 1.18), 0.16, 8,  C_GOLD)
    make_gear("WD_Gear_3", ( 0.00, WY - 0.875, FZ + 0.56), 0.22, 10, C_BRASS)
    make_gear("WD_Gear_4", (+4.80, WY - 0.855, FZ + 1.35), 0.34, 12, C_GOLD)

    # 5. WD_Col_Bulbs — 8 Warm Glowing Marquee Bulbs ringing the top canopy of the Central Confetti Column!
    for k in range(8):
        a = k * math.tau / 8.0
        bx, by = 1.24 * math.cos(a), 0.40 + 1.24 * math.sin(a)
        bb = DepotBucket(f"WD_Bulb_{k}", with_vcol=True)
        bb.add_cylinder(O0, Y0, (0.0, 0.0, 0.0), 0.065, 0.085, C_BULB, segs=12)
        finalize_part(f"WD_Bulb_{k}", bb, mats["Depot_Emissive"], (bx, by, FZ + 5.38))


def make_mat(name, base_col=(0.8, 0.8, 0.8, 1.0), rough=0.5, metallic=0.0, use_vcol=True):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = base_col
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metallic
        if use_vcol:
            vc = nt.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = "Col"
            nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def finalize_bucket(col, root, bucket: CraftBucket, mat):
    mesh = bpy.data.meshes.new(bucket.name)
    bucket.bm.normal_update()
    bucket.bm.to_mesh(mesh)
    bucket.bm.free()
    mesh.materials.append(mat)
    if bucket.col and mesh.color_attributes:
        mesh.color_attributes.active_color_index = 0
        mesh.color_attributes.render_color_index = 0
    obj = bpy.data.objects.new(bucket.name, mesh)
    col.objects.link(obj)
    obj.parent = root
    return obj


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = bpy.data.collections.new("WorryDepot")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("WorryDepot_Root", None)
    col.objects.link(root)

    mats = {
        "Depot_Metal":    make_mat("Depot_Metal_PBR",       (0.85, 0.78, 0.65, 1.0), 0.34, 0.72),
        "Depot_Wood":     make_mat("Depot_Wood_PBR",        (0.65, 0.45, 0.28, 1.0), 0.58, 0.02),
        "Depot_Clay":     make_mat("Depot_PlasterClay_PBR", (0.94, 0.90, 0.82, 1.0), 0.78, 0.00),
        "Depot_Satin":    make_mat("Depot_Satin_Craft",     (0.90, 0.88, 0.84, 1.0), 0.28, 0.05),
        "Depot_Glass":    make_mat("Depot_Glass_Clear",     (0.88, 0.96, 0.98, 1.0), 0.06, 0.05),
        "Depot_Signs":    make_mat("Depot_Signs_Atlas",     (1.00, 1.00, 1.00, 1.0), 0.30, 0.00, use_vcol=False),
        "Depot_Emissive": make_mat("Depot_Emissive_Bulb",   (1.00, 0.94, 0.74, 1.0), 0.15, 0.00),
    }

    B = {
        "metal":    DepotBucket("Depot_Metal_PBR",       with_vcol=True),
        "wood":     DepotBucket("Depot_Wood_PBR",        with_vcol=True),
        "clay":     DepotBucket("Depot_PlasterClay_PBR", with_vcol=True),
        "satin":    DepotBucket("Depot_Satin_Craft",     with_vcol=True),
        "glass":    DepotBucket("Depot_Glass_Clear",     with_vcol=True),
        "signs":    DepotBucket("Depot_Signs_Atlas",     with_vcol=False),
        "emissive": DepotBucket("Depot_Emissive_Bulb",   with_vcol=True),
    }
    colliders = []

    add_shell_and_roof(B, colliders)
    add_front_lobby(B, colliders)
    add_central_confetti_column(B, colliders)
    add_workshop_and_crates(B, colliders)
    add_exterior_courtyard_details(B, colliders)

    mat_map = {
        "metal":    mats["Depot_Metal"],
        "wood":     mats["Depot_Wood"],
        "clay":     mats["Depot_Clay"],
        "satin":    mats["Depot_Satin"],
        "glass":    mats["Depot_Glass"],
        "signs":    mats["Depot_Signs"],
        "emissive": mats["Depot_Emissive"],
    }
    for k, bucket in B.items():
        finalize_bucket(col, root, bucket, mat_map[k])

    make_animated_parts(col, root, mats)

    with open(OUT_COLS, "w", encoding="utf-8") as f:
        json.dump(colliders, f, ensure_ascii=False, indent=2)

    bpy.ops.object.select_all(action="DESELECT")
    for obj in col.objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=True,
        export_vertex_color="MATERIAL",
    )
    print(f"[DEPOT] Exported Worry Depot GLB -> {OUT_GLB} ({os.path.getsize(OUT_GLB):,} bytes), colliders={len(colliders)}")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK_DIR, "worry_depot.blend"))


if __name__ == "__main__":
    main()
