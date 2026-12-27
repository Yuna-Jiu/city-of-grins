"""
Generate high-resolution seamless realistic PBR textures (Albedo, Normal, Roughness)
for the 3D coastal boardwalk hardwood, sculpted coastal turf mound, and bush-hammered
granite curbstones. Pure NumPy + zlib (runs in ~2s via Blender's bundled Python).

Outputs -> godot/assets/modules/promenade_tex/:
  - boardwalk_wood_{albedo,normal,rough}.png  (1024x1024)
  - coastal_turf_{albedo,normal,rough}.png    (1024x1024)
  - granite_curb_{albedo,normal,rough}.png    (512x512)
"""

import os
import struct
import zlib
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(ROOT, "godot", "assets", "modules", "promenade_tex")
os.makedirs(OUT_DIR, exist_ok=True)


def save_png_rgb(path: str, arr_u8: np.ndarray) -> None:
    """Write HxWx3 uint8 array as a valid PNG using zlib."""
    h, w, c = arr_u8.shape
    assert c == 3
    raw = b"".join(b"\x00" + arr_u8[y].tobytes() for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def tileable_noise(h: int, w: int, fy: int, fx: int, rng: np.random.Generator) -> np.ndarray:
    """Smooth tileable bilinear value noise with exact integer frequency (fy, fx)."""
    grid = rng.random((fy, fx), dtype=np.float32)
    ys = np.linspace(0, fy, h, endpoint=False, dtype=np.float32)
    xs = np.linspace(0, fx, w, endpoint=False, dtype=np.float32)
    y0 = np.floor(ys).astype(np.int32) % fy
    x0 = np.floor(xs).astype(np.int32) % fx
    y1 = (y0 + 1) % fy
    x1 = (x0 + 1) % fx
    ty = ys - np.floor(ys)
    tx = xs - np.floor(xs)
    sy = ty * ty * (3.0 - 2.0 * ty)
    sx = tx * tx * (3.0 - 2.0 * tx)

    c00 = grid[y0[:, None], x0[None, :]]
    c10 = grid[y0[:, None], x1[None, :]]
    c01 = grid[y1[:, None], x0[None, :]]
    c11 = grid[y1[:, None], x1[None, :]]
    top = c00 * (1.0 - sx[None, :]) + c10 * sx[None, :]
    bot = c01 * (1.0 - sx[None, :]) + c11 * sx[None, :]
    return top * (1.0 - sy[:, None]) + bot * sy[:, None]


def fbm_tileable(h: int, w: int, octaves, rng: np.random.Generator) -> np.ndarray:
    acc = np.zeros((h, w), dtype=np.float32)
    norm = 0.0
    for fy, fx, amp in octaves:
        acc += tileable_noise(h, w, fy, fx, rng) * amp
        norm += amp
    return acc / max(norm, 1e-6)


def height_to_normal(height: np.ndarray, strength: float = 2.0) -> np.ndarray:
    """Compute tileable tangent-space OpenGL normal map (RGB uint8) from height [0..1]."""
    gx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * 0.5 * strength
    gy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * 0.5 * strength
    nx = -gx
    ny = -gy
    nz = np.ones_like(height)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    rgb = np.stack([(nx * inv * 0.5 + 0.5), (ny * inv * 0.5 + 0.5), (nz * inv * 0.5 + 0.5)], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def build_boardwalk_wood():
    """Realistic sun-aged Brazilian coastal Ipe / weathered silvered harbor teak (1024x1024)."""
    S = 1024
    rng = np.random.default_rng(104729)
    # Stretch grain along X (plank length direction in UV)
    u = np.linspace(0, 1, S, endpoint=False, dtype=np.float32)[None, :]
    v = np.linspace(0, 1, S, endpoint=False, dtype=np.float32)[:, None]

    # Cathedral growth-ring warp + stretched fibers + fine open pores + seasoning micro-checks
    warp = fbm_tileable(S, S, [(4, 2, 1.0), (8, 4, 0.5), (16, 8, 0.25)], rng)
    rings = np.sin((v * 14.0 + warp * 3.8 + np.sin(u * 2.0 * np.pi) * 0.35) * 2.0 * np.pi) * 0.5 + 0.5
    rings = np.power(rings, 1.35)
    fibers = fbm_tileable(S, S, [(64, 6, 1.0), (128, 12, 0.7), (256, 24, 0.45), (512, 48, 0.25)], rng)
    pores = fbm_tileable(S, S, [(256, 32, 1.0), (512, 64, 0.65)], rng)
    pore_pits = np.clip((0.36 - pores) * 4.5, 0.0, 1.0)
    # Subtle salt-sun weathering patches (desaturated silvery driftwood patina)
    weather = fbm_tileable(S, S, [(4, 2, 1.0), (10, 4, 0.6), (24, 10, 0.3)], rng)
    # Fine horizontal seasoning checks
    checks = np.clip((0.17 - fbm_tileable(S, S, [(192, 6, 1.0), (384, 12, 0.5)], rng)) * 12.0, 0.0, 1.0)

    # Desaturated realistic weathered coastal hardwood (muted taupe-walnut & sun-silvered teak)
    # NOT cartoonish orange-beige!
    dark_heart = np.array([0.34, 0.28, 0.22], dtype=np.float32)
    warm_teak  = np.array([0.50, 0.43, 0.35], dtype=np.float32)
    salt_drift = np.array([0.57, 0.54, 0.49], dtype=np.float32)

    t_ring = np.clip(rings * 0.62 + fibers * 0.38, 0.0, 1.0)[..., None]
    col = dark_heart * (1.0 - t_ring) + warm_teak * t_ring
    # Apply subtle coastal silvering on sun-worn fiber crests
    silver_mask = np.clip((weather - 0.46) * 2.2, 0.0, 0.48)[..., None]
    col = col * (1.0 - silver_mask) + salt_drift * silver_mask
    # Darken fine pores and micro seasoning checks
    col *= (1.0 - pore_pits[..., None] * 0.26 - checks[..., None] * 0.34)
    col *= (0.94 + 0.12 * fibers[..., None])

    height = np.clip(0.55 + (rings - 0.5) * 0.18 + (fibers - 0.5) * 0.34 - pore_pits * 0.28 - checks * 0.45, 0.0, 1.0)
    rough = np.clip(0.66 + pore_pits * 0.22 + checks * 0.20 + silver_mask[..., 0] * 0.14 - (fibers - 0.5) * 0.14, 0.48, 0.96)

    save_png_rgb(os.path.join(OUT_DIR, "boardwalk_wood_albedo.png"), np.clip(col * 255.0, 0, 255).astype(np.uint8))
    save_png_rgb(os.path.join(OUT_DIR, "boardwalk_wood_normal.png"), height_to_normal(height, strength=4.2))
    r_u8 = np.clip(rough * 255.0, 0, 255).astype(np.uint8)
    save_png_rgb(os.path.join(OUT_DIR, "boardwalk_wood_rough.png"), np.stack([r_u8, r_u8, r_u8], axis=-1))
    print("[TEX] Built boardwalk_wood PBR set (1024x1024)")


def build_coastal_turf():
    """Realistic dense sunlit coastal grass turf & thatch base (1024x1024)."""
    S = 1024
    rng = np.random.default_rng(202612)
    macro = fbm_tileable(S, S, [(3, 3, 1.0), (6, 6, 0.6), (12, 12, 0.35)], rng)
    clump = fbm_tileable(S, S, [(16, 16, 1.0), (32, 32, 0.7), (64, 64, 0.45)], rng)
    # Criss-crossing micro grass blade directional streaks
    b1 = fbm_tileable(S, S, [(128, 32, 1.0), (256, 64, 0.65)], rng)
    b2 = fbm_tileable(S, S, [(32, 128, 1.0), (64, 256, 0.65)], rng)
    fine = fbm_tileable(S, S, [(192, 192, 1.0), (384, 384, 0.6)], rng)
    blades = np.maximum(b1, b2) * 0.65 + fine * 0.35

    # Natural sunlit coastal meadow palette (rich thatch base + vibrant olive/meadow grass tips)
    thatch = np.array([0.24, 0.30, 0.14], dtype=np.float32)
    mid_g  = np.array([0.36, 0.51, 0.22], dtype=np.float32)
    sun_g  = np.array([0.52, 0.64, 0.28], dtype=np.float32)
    dry_st = np.array([0.58, 0.55, 0.30], dtype=np.float32)

    t1 = np.clip((blades - 0.28) * 1.9, 0.0, 1.0)[..., None]
    col = thatch * (1.0 - t1) + mid_g * t1
    t_sun = np.clip((macro * 0.55 + clump * 0.45 - 0.38) * 1.85, 0.0, 0.75)[..., None]
    col = col * (1.0 - t_sun) + sun_g * t_sun
    # Tiny realistic dried sunlit thatch flecks (<6%)
    dry_mask = np.clip((fine - 0.76) * 5.0, 0.0, 0.38)[..., None]
    col = col * (1.0 - dry_mask) + dry_st * dry_mask
    col *= (0.86 + 0.26 * blades[..., None])

    height = np.clip(blades * 0.65 + clump * 0.25 + fine * 0.10, 0.0, 1.0)
    rough = np.clip(0.84 + (1.0 - blades) * 0.12, 0.76, 0.98)

    save_png_rgb(os.path.join(OUT_DIR, "coastal_turf_albedo.png"), np.clip(col * 255.0, 0, 255).astype(np.uint8))
    save_png_rgb(os.path.join(OUT_DIR, "coastal_turf_normal.png"), height_to_normal(height, strength=5.0))
    r_u8 = np.clip(rough * 255.0, 0, 255).astype(np.uint8)
    save_png_rgb(os.path.join(OUT_DIR, "coastal_turf_rough.png"), np.stack([r_u8, r_u8, r_u8], axis=-1))
    print("[TEX] Built coastal_turf PBR set (1024x1024)")


def build_granite_curb():
    """Realistic bush-hammered warm coastal granite curbstone (512x512)."""
    S = 512
    rng = np.random.default_rng(7719)
    macro = fbm_tileable(S, S, [(4, 4, 1.0), (8, 8, 0.55), (16, 16, 0.35)], rng)
    grain = fbm_tileable(S, S, [(48, 48, 1.0), (96, 96, 0.75), (192, 192, 0.5)], rng)
    mica  = rng.random((S, S), dtype=np.float32)

    base = np.array([0.66, 0.64, 0.59], dtype=np.float32)
    warm = np.array([0.71, 0.67, 0.60], dtype=np.float32)
    col = base * (1.0 - macro[..., None] * 0.55) + warm * (macro[..., None] * 0.55)
    # Fine salt-and-pepper granite feldspar/mica flecks
    dark_fleck = (mica < 0.14).astype(np.float32) * 0.22
    lite_fleck = (mica > 0.88).astype(np.float32) * 0.10
    col *= (0.90 + 0.18 * grain[..., None] - dark_fleck[..., None] + lite_fleck[..., None])

    height = np.clip(0.5 + (grain - 0.5) * 0.55 + (macro - 0.5) * 0.25 - dark_fleck * 0.2, 0.0, 1.0)
    rough = np.clip(0.78 + (1.0 - grain) * 0.14 - lite_fleck * 0.35, 0.62, 0.95)

    save_png_rgb(os.path.join(OUT_DIR, "granite_curb_albedo.png"), np.clip(col * 255.0, 0, 255).astype(np.uint8))
    save_png_rgb(os.path.join(OUT_DIR, "granite_curb_normal.png"), height_to_normal(height, strength=3.4))
    r_u8 = np.clip(rough * 255.0, 0, 255).astype(np.uint8)
    save_png_rgb(os.path.join(OUT_DIR, "granite_curb_rough.png"), np.stack([r_u8, r_u8, r_u8], axis=-1))
    print("[TEX] Built granite_curb PBR set (512x512)")


def build_coastal_asphalt():
    """Realistic sun-bleached coastal asphalt (1024x1024): fine crushed stone
    aggregate, gentle weathered tonal patches, subtle micro tar hairline cracks,
    and tactile roughness/normal depth — sunlit coastal grey, never dead black."""
    S = 1024
    rng = np.random.default_rng(55901)
    macro = fbm_tileable(S, S, [(3, 3, 1.0), (6, 6, 0.55), (12, 12, 0.35)], rng)
    med   = fbm_tileable(S, S, [(24, 24, 1.0), (48, 48, 0.65)], rng)
    grit  = fbm_tileable(S, S, [(128, 128, 1.0), (256, 256, 0.8), (512, 512, 0.55)], rng)
    pebble = rng.random((S, S), dtype=np.float32)

    # Subtle weathered hairline tar cracks (very restrained, realistic sun-baked tarmac)
    crack_field = fbm_tileable(S, S, [(6, 6, 1.0), (14, 14, 0.5), (32, 32, 0.25)], rng)
    crack = np.clip((0.016 - np.abs(crack_field - 0.50)) * 45.0, 0.0, 1.0)
    crack *= np.clip((macro - 0.42) * 3.0, 0.0, 1.0)

    # Sun-bleached coastal warm slate-grey base (harmonizes with sunny pastel facades!)
    base = np.array([0.415, 0.428, 0.442], dtype=np.float32)
    warm = np.array([0.465, 0.468, 0.462], dtype=np.float32)
    col = base * (1.0 - macro[..., None] * 0.60) + warm * (macro[..., None] * 0.60)
    # Fine crushed limestone & basalt aggregate speckles
    lite_stone = (pebble > 0.86).astype(np.float32) * 0.14
    dark_stone = (pebble < 0.14).astype(np.float32) * 0.16
    col *= (0.88 + 0.22 * grit[..., None] + 0.07 * (med[..., None] - 0.5) + lite_stone[..., None] - dark_stone[..., None])
    # Darken hairline cracks slightly
    col *= (1.0 - crack[..., None] * 0.36)

    height = np.clip(0.50 + (grit - 0.5) * 0.65 + (med - 0.5) * 0.20 + lite_stone * 0.4 - dark_stone * 0.35 - crack * 0.55, 0.0, 1.0)
    rough = np.clip(0.76 + (1.0 - grit) * 0.16 - lite_stone * 0.28 + crack * 0.15, 0.55, 0.96)

    save_png_rgb(os.path.join(OUT_DIR, "asphalt_road_albedo.png"), np.clip(col * 255.0, 0, 255).astype(np.uint8))
    save_png_rgb(os.path.join(OUT_DIR, "asphalt_road_normal.png"), height_to_normal(height, strength=3.6))
    r_u8 = np.clip(rough * 255.0, 0, 255).astype(np.uint8)
    save_png_rgb(os.path.join(OUT_DIR, "asphalt_road_rough.png"), np.stack([r_u8, r_u8, r_u8], axis=-1))
    print("[TEX] Built asphalt_road PBR set (1024x1024)")


if __name__ == "__main__":
    build_boardwalk_wood()
    build_coastal_turf()
    build_granite_curb()
    build_coastal_asphalt()
