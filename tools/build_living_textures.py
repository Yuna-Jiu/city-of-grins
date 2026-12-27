"""
Generate realistic 1024px seamless PBR textures (Albedo, Normal, Roughness)
for Direction 3's realistic everyday coastal-city living layer:
  - weathered_metal_{albedo,normal,rough}.png   (painted steel / galvanized zinc / cast iron)
  - aged_wood_{albedo,normal,rough}.png         (oiled coastal teak / cedar grain)
  - linen_fabric_{albedo,normal,rough}.png      (sun-dried woven cotton & linen fabric)
  - terracotta_plaster_{albedo,normal,rough}.png (sun-baked clay & coastal lime plaster)

Outputs to: godot/assets/modules/living_tex/
"""
import math, os, struct, zlib
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "godot", "assets", "modules", "living_tex")
os.makedirs(OUT, exist_ok=True)


def save_png(path, arr):
    if arr.ndim == 2:
        h, w = arr.shape
        col_type = 0
        raw = b"".join(b"\x00" + arr[y].tobytes() for y in range(h))
    else:
        h, w, _ = arr.shape
        col_type = 2
        raw = b"".join(b"\x00" + arr[y].tobytes() for y in range(h))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, col_type, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def fbm_tile(size, freqs, weights, seed):
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    ys = np.linspace(0, 1, size, endpoint=False)[:, None]
    xs = np.linspace(0, 1, size, endpoint=False)[None, :]
    for freq, w in zip(freqs, weights):
        grid = rng.random((freq, freq), dtype=np.float32)
        gx = xs * freq
        gy = ys * freq
        ix = np.floor(gx).astype(np.int32) % freq
        iy = np.floor(gy).astype(np.int32) % freq
        fx = gx - np.floor(gx)
        fy = gy - np.floor(gy)
        ux = fx * fx * (3.0 - 2.0 * fx)
        uy = fy * fy * (3.0 - 2.0 * fy)
        v00 = grid[iy, ix]
        v10 = grid[iy, (ix + 1) % freq]
        v01 = grid[(iy + 1) % freq, ix]
        v11 = grid[(iy + 1) % freq, (ix + 1) % freq]
        val = (v00 * (1 - ux) + v10 * ux) * (1 - uy) + (v01 * (1 - ux) + v11 * ux) * uy
        acc += val * w
    return acc / sum(weights)


def height_to_normal(h, strength=3.0):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    nz = np.ones_like(h)
    ln = np.sqrt(dx * dx + dy * dy + nz * nz) + 1e-6
    nx = (-dx / ln) * 0.5 + 0.5
    ny = (-dy / ln) * 0.5 + 0.5
    nz = (nz / ln) * 0.5 + 0.5
    rgb = np.stack([nx, ny, nz], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def build_weathered_metal(size=512):
    base = fbm_tile(size, [4, 12, 32, 96], [0.40, 0.30, 0.20, 0.10], 1101)
    brush = fbm_tile(size, [8, 64], [0.3, 0.7], 1102)
    # Subtle vertical rain-streak weathering + horizontal brushed steel
    streak = np.repeat(fbm_tile(size // 4, [4, 16], [0.5, 0.5], 1103)[::1, :], 4, axis=0)
    streak = np.repeat(streak, 4, axis=1)[:size, :size]
    h = base * 0.55 + brush * 0.25 + streak * 0.20
    # Neutral light grey-warm base (tinted by vertex color / tint_color per prop!)
    val = 0.72 + 0.22 * (h - 0.5)
    # Subtle coastal mineral speckles
    speck = (fbm_tile(size, [48, 128], [0.5, 0.5], 1104) > 0.76).astype(np.float32) * 0.08
    alb = np.stack([val - speck * 0.4, val - speck * 0.6, val - speck * 0.9], axis=-1)
    rough = np.clip(0.46 + 0.28 * (1.0 - base) + speck * 1.8, 0.28, 0.88)
    save_png(os.path.join(OUT, "weathered_metal_albedo.png"), np.clip(alb * 255, 0, 255).astype(np.uint8))
    save_png(os.path.join(OUT, "weathered_metal_normal.png"), height_to_normal(h, 2.8))
    save_png(os.path.join(OUT, "weathered_metal_rough.png"), np.clip(rough * 255, 0, 255).astype(np.uint8))


def build_aged_wood(size=512):
    n_coarse = fbm_tile(size, [4, 8, 24], [0.5, 0.3, 0.2], 2201)
    n_fine = fbm_tile(size, [32, 96], [0.5, 0.5], 2202)
    ys = np.linspace(0, 1, size, endpoint=False)[:, None]
    xs = np.linspace(0, 1, size, endpoint=False)[None, :]
    # Longitudinal wood grain rings + fine fibers
    ring = 0.5 + 0.5 * np.sin((xs * 14.0 + n_coarse * 2.8 + np.sin(ys * 2 * math.pi) * 0.35) * 2 * math.pi)
    fiber = 0.5 + 0.5 * np.sin((xs * 96.0 + n_fine * 2.2) * 2 * math.pi)
    h = ring * 0.45 + fiber * 0.25 + n_coarse * 0.30
    # Warm sun-weathered oiled teak (neutral warm so vertex colors can shift cedar/oak/painted wood!)
    r = 0.68 + 0.20 * (h - 0.5)
    g = 0.54 + 0.17 * (h - 0.5)
    b = 0.39 + 0.13 * (h - 0.5)
    alb = np.stack([r, g, b], axis=-1)
    rough = np.clip(0.62 + 0.24 * (1.0 - ring) + 0.10 * n_fine, 0.45, 0.94)
    save_png(os.path.join(OUT, "aged_wood_albedo.png"), np.clip(alb * 255, 0, 255).astype(np.uint8))
    save_png(os.path.join(OUT, "aged_wood_normal.png"), height_to_normal(h, 3.6))
    save_png(os.path.join(OUT, "aged_wood_rough.png"), np.clip(rough * 255, 0, 255).astype(np.uint8))


def build_linen_fabric(size=512):
    ys = np.linspace(0, 1, size, endpoint=False)[:, None]
    xs = np.linspace(0, 1, size, endpoint=False)[None, :]
    # Crisp woven warp/weft cotton linen threads + soft billowing cloth folds
    warp = 0.5 + 0.5 * np.sin(xs * 160.0 * 2 * math.pi)
    weft = 0.5 + 0.5 * np.sin(ys * 160.0 * 2 * math.pi)
    weave = warp * 0.5 + weft * 0.5
    fold = fbm_tile(size, [3, 6, 16], [0.55, 0.30, 0.15], 3301)
    h = fold * 0.72 + weave * 0.28
    val = 0.84 + 0.16 * (fold - 0.5) + 0.05 * (weave - 0.5)
    alb = np.stack([val, val * 0.99, val * 0.97], axis=-1)
    rough = np.clip(0.82 + 0.14 * (1.0 - weave), 0.72, 0.98)
    save_png(os.path.join(OUT, "linen_fabric_albedo.png"), np.clip(alb * 255, 0, 255).astype(np.uint8))
    save_png(os.path.join(OUT, "linen_fabric_normal.png"), height_to_normal(h, 2.4))
    save_png(os.path.join(OUT, "linen_fabric_rough.png"), np.clip(rough * 255, 0, 255).astype(np.uint8))


def build_terracotta_plaster(size=512):
    base = fbm_tile(size, [4, 12, 36, 96], [0.42, 0.28, 0.18, 0.12], 4401)
    pits = fbm_tile(size, [48, 128], [0.45, 0.55], 4402)
    h = base * 0.70 + pits * 0.30
    val = 0.78 + 0.22 * (h - 0.5)
    alb = np.stack([val, val * 0.97, val * 0.93], axis=-1)
    rough = np.clip(0.76 + 0.20 * (1.0 - base), 0.62, 0.97)
    save_png(os.path.join(OUT, "terracotta_plaster_albedo.png"), np.clip(alb * 255, 0, 255).astype(np.uint8))
    save_png(os.path.join(OUT, "terracotta_plaster_normal.png"), height_to_normal(h, 4.2))
    save_png(os.path.join(OUT, "terracotta_plaster_rough.png"), np.clip(rough * 255, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    build_weathered_metal()
    build_aged_wood()
    build_linen_fabric()
    build_terracotta_plaster()
    print("[TEX] Generated 12 realistic PBR maps in", OUT)
