"""
Generate bespoke high-resolution textures for 「翠岭私享 · 山林包场处」 & Artificial Mountain Grove
(Zero third-party dependency: pure NumPy+zlib for wood-ring PBR textures + Windows GDI+ via PowerShell
for razor-sharp antialiased Chinese signage atlas!):
  1. godot/assets/modules/grove_tex/grove_signs_atlas.png (2048x1024)
       - TL (0..1024, 0..512):     Main Roof Crest Sign "翠岭私享 · 山林包场处 / 把一整面盛夏，只留给您"
       - TR (1024..2048, 0..512):  Top: Arch Banner "翠岭入口 · 山林包场专线 / 今日全山已约满 · 凭证入林"
                                   Bot: Enamel Serial Plates G-07, G-12, G-04, G-15 + 3 Swatch Labels
       - BL (0..1024, 512..1024):  Resort Service & Custom Options Board
       - BR (1024..2048, 512..1024): Today's Mountain Booking Schedule Board (all stamped 已约满)
  2. godot/assets/modules/grove_tex/stump_rings_albedo.png (512x512)
  3. godot/assets/modules/grove_tex/stump_rings_normal.png (512x512)
"""

import math
import os
import struct
import subprocess
import tempfile
import zlib
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(ROOT, "godot", "assets", "modules", "grove_tex")
os.makedirs(OUT_DIR, exist_ok=True)


def save_png(path: str, arr: np.ndarray):
    h, w, _ = arr.shape
    raw = b"".join(b"\x00" + arr[y].tobytes() for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def build_stump_rings():
    N = 512
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    u = (xx - N * 0.5) / (N * 0.5)
    v = (yy - N * 0.5) / (N * 0.5)
    r = np.sqrt(u * u + v * v)
    ang = np.arctan2(v, u)

    wobble = (
        0.032 * np.sin(ang * 3.0 + 0.4)
        + 0.022 * np.sin(ang * 5.0 - 1.1)
        + 0.014 * np.cos(ang * 7.0 + 2.0)
        + 0.008 * np.sin(ang * 13.0 + r * 6.0)
    )
    rw = np.clip(r + wobble * np.clip(r, 0.0, 1.0), 0.0, 1.2)

    ring_phase = (rw * 32.0 + 10.0 * (rw ** 1.65)) * math.pi * 2.0
    rings = 0.5 + 0.5 * np.sin(ring_phase)
    rings_sharp = np.power(rings, 2.2)

    rays = 0.5 + 0.5 * np.sin(ang * 48.0 + rw * 3.0)
    crack_mask = np.zeros_like(r)
    for c_ang, r_start, r_end, w_ang in (
        (0.45, 0.14, 0.84, 0.022),
        (2.15, 0.22, 0.88, 0.018),
        (-1.35, 0.18, 0.78, 0.020),
        (-2.65, 0.30, 0.86, 0.016),
    ):
        da = np.abs(np.arctan2(np.sin(ang - c_ang), np.cos(ang - c_ang)))
        m = (
            np.exp(-((da / w_ang) ** 2))
            * np.clip((rw - r_start) * 10.0, 0.0, 1.0)
            * np.clip((r_end - rw) * 10.0, 0.0, 1.0)
        )
        crack_mask = np.maximum(crack_mask, m)

    heart = np.clip(1.0 - np.clip((rw - 0.58) / 0.24, 0.0, 1.0), 0.0, 1.0)
    bark = np.clip((rw - 0.88) / 0.06, 0.0, 1.0)

    sap_r, sap_g, sap_b = 0.80, 0.64, 0.43
    hrt_r, hrt_g, hrt_b = 0.58, 0.39, 0.22
    brk_r, brk_g, brk_b = 0.25, 0.18, 0.13

    cr = sap_r * (1.0 - heart) + hrt_r * heart
    cg = sap_g * (1.0 - heart) + hrt_g * heart
    cb = sap_b * (1.0 - heart) + hrt_b * heart

    ring_shade = 1.0 - 0.30 * rings_sharp - 0.04 * rays
    cr = cr * ring_shade * (1.0 - 0.60 * crack_mask)
    cg = cg * ring_shade * (1.0 - 0.62 * crack_mask)
    cb = cb * ring_shade * (1.0 - 0.64 * crack_mask)

    bark_var = 0.84 + 0.16 * np.sin(ang * 36.0)
    cr = cr * (1.0 - bark) + brk_r * bark_var * bark
    cg = cg * (1.0 - bark) + brk_g * bark_var * bark
    cb = cb * (1.0 - bark) + brk_b * bark_var * bark

    rgb = np.stack([np.clip(cr, 0, 1), np.clip(cg, 0, 1), np.clip(cb, 0, 1)], axis=-1)
    albedo_p = os.path.join(OUT_DIR, "stump_rings_albedo.png")
    save_png(albedo_p, (rgb * 255).astype(np.uint8))

    h = 0.55 - 0.18 * rings_sharp - 0.44 * crack_mask + 0.26 * bark * bark_var
    gx = np.gradient(h, axis=1) * 4.5
    gy = np.gradient(h, axis=0) * 4.5
    nz = np.ones_like(gx)
    inv_l = 1.0 / np.sqrt(gx * gx + gy * gy + nz * nz)
    nrm = np.stack([(-gx * inv_l) * 0.5 + 0.5, (-gy * inv_l) * 0.5 + 0.5, (nz * inv_l) * 0.5 + 0.5], axis=-1)
    nrm_p = os.path.join(OUT_DIR, "stump_rings_normal.png")
    save_png(nrm_p, (np.clip(nrm, 0, 1) * 255).astype(np.uint8))
    print(f"[GROVE_TEX] saved {albedo_p} & {nrm_p}")


def build_signs_atlas():
    out_p = os.path.join(OUT_DIR, "grove_signs_atlas.png")
    ps_code = r'''
param([string]$OutPath)
Add-Type -AssemblyName System.Drawing
$W = 2048; $H = 1024
$bmp = New-Object System.Drawing.Bitmap($W, $H, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit

function Brush([int]$r, [int]$gr, [int]$b) { New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, $r, $gr, $b)) }
function Pen([int]$r, [int]$gr, [int]$b, [float]$w) { New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, $r, $gr, $b), $w) }
function Font([float]$sz, [bool]$bold=$true) {
    $st = if ($bold) { [System.Drawing.FontStyle]::Bold } else { [System.Drawing.FontStyle]::Regular }
    New-Object System.Drawing.Font("Microsoft YaHei", $sz, $st, [System.Drawing.GraphicsUnit]::Pixel)
}
$sfCenter = New-Object System.Drawing.StringFormat
$sfCenter.Alignment = [System.Drawing.StringAlignment]::Center
$sfCenter.LineAlignment = [System.Drawing.StringAlignment]::Center

$sfLeft = New-Object System.Drawing.StringFormat
$sfLeft.Alignment = [System.Drawing.StringAlignment]::Near
$sfLeft.LineAlignment = [System.Drawing.StringAlignment]::Center

function DrawRoundRect($g, $brush, $pen, [float]$x, [float]$y, [float]$w, [float]$h, [float]$rad) {
    $path = New-Object System.Drawing.Drawing2D.GraphicsPath
    $d = $rad * 2
    $path.AddArc($x, $y, $d, $d, 180, 90)
    $path.AddArc($x + $w - $d, $y, $d, $d, 270, 90)
    $path.AddArc($x + $w - $d, $y + $h - $d, $d, $d, 0, 90)
    $path.AddArc($x, $y + $h - $d, $d, $d, 90, 90)
    $path.CloseFigure()
    if ($brush) { $g.FillPath($brush, $path) }
    if ($pen) { $g.DrawPath($pen, $path) }
    $path.Dispose()
}

$bTeal    = Brush 22 94 98
$bTealDk  = Brush 14 62 66
$bCream   = Brush 246 239 223
$bCreamDk = Brush 232 222 200
$bGold    = Brush 224 178 72
$bGoldLt  = Brush 246 218 132
$bCoral   = Brush 210 78 64
$bInk     = Brush 32 46 48
$bMuted   = Brush 86 102 100
$bGreen   = Brush 48 132 76
$bLightT  = Brush 184 218 214
$bBrown   = Brush 76 48 20

$pGold6   = Pen 224 178 72 6
$pGold3   = Pen 224 178 72 3
$pCream3  = Pen 246 239 223 3
$pTeal6   = Pen 22 94 98 6
$pTeal4   = Pen 22 94 98 4
$pTealDk5 = Pen 14 62 66 5
$pCoral3  = Pen 210 78 64 3.5
$pLine    = Pen 210 200 182 2

# =========================================================================
# 1. TOP-LEFT (0..1024, 0..512): Main Roof Crest Signboard
# =========================================================================
$g.FillRectangle($bTeal, 0, 0, 1024, 512)
$g.DrawRectangle($pGold6, 18, 18, 988, 476)
$g.DrawRectangle($pCream3, 32, 32, 960, 448)
foreach ($pt in @(@(58,58), @(966,58), @(58,454), @(966,454))) {
    $cx = $pt[0]; $cy = $pt[1]
    $poly = [System.Drawing.PointF[]]@(
        (New-Object System.Drawing.PointF($cx, ($cy-14))),
        (New-Object System.Drawing.PointF(($cx+14), $cy)),
        (New-Object System.Drawing.PointF($cx, ($cy+14))),
        (New-Object System.Drawing.PointF(($cx-14), $cy))
    )
    $g.FillPolygon($bGold, $poly)
}
$g.FillEllipse($bGold, 484, 52, 56, 56)
$g.FillEllipse($bTeal, 494, 62, 36, 36)
$g.FillEllipse($bGoldLt, 503, 71, 18, 18)
$g.DrawLine($pGold3, 290, 80, 466, 80)
$g.DrawLine($pGold3, 558, 80, 734, 80)

$g.DrawString("翠岭私享 · 山林包场处", (Font 78 $true), $bCream, (New-Object System.Drawing.RectangleF(40, 128, 944, 130)), $sfCenter)
$g.DrawLine($pGold3, 150, 286, 874, 286)
$g.DrawString("把一整面盛夏，只留给您", (Font 42 $false), $bGoldLt, (New-Object System.Drawing.RectangleF(40, 304, 944, 84)), $sfCenter)
$g.DrawString("PRIVATE HILLSIDE GROVE  ·  RESERVATION PAVILION", (Font 24 $true), $bLightT, (New-Object System.Drawing.RectangleF(40, 396, 944, 52)), $sfCenter)

# =========================================================================
# 2. TOP-RIGHT (1024..2048, 0..512): Archway Sign (top) + Serial Plates & Swatches (bot)
# =========================================================================
$g.FillRectangle($bCream, 1024, 0, 1024, 256)
$g.DrawRectangle($pTeal6, 1040, 16, 992, 224)
$g.DrawRectangle($pGold3, 1052, 28, 968, 200)
$g.DrawString("翠岭入口 · 山林包场专线", (Font 58 $true), $bTealDk, (New-Object System.Drawing.RectangleF(1056, 38, 960, 96)), $sfCenter)
DrawRoundRect $g $bCoral $null 1286 144 500 62 24
$g.DrawString("今日全山已约满 · 凭证入林", (Font 32 $true), $bCream, (New-Object System.Drawing.RectangleF(1286, 144, 500, 62)), $sfCenter)

# Serial Plates Row (256..390)
$g.FillRectangle($bCreamDk, 1024, 256, 1024, 256)
$serials = @(@("G-07","检修中"), @("G-12","已腾景"), @("G-04","东坡位"), @("G-15","预留桩"))
for ($i = 0; $i -lt 4; $i++) {
    $x0 = 1036 + $i * 252; $y0 = 268
    DrawRoundRect $g $bGold $pTealDk5 $x0 $y0 236 114 12
    $g.FillEllipse($bTealDk, ($x0+12), ($y0+51), 12, 12)
    $g.FillEllipse($bTealDk, ($x0+212), ($y0+51), 12, 12)
    $g.DrawString($serials[$i][0], (Font 48 $true), $bTealDk, (New-Object System.Drawing.RectangleF($x0, ($y0+8), 236, 62)), $sfCenter)
    $g.DrawString($serials[$i][1], (Font 22 $true), $bBrown,  (New-Object System.Drawing.RectangleF($x0, ($y0+72), 236, 34)), $sfCenter)
}
# Swatch Labels Row (398..496)
$swatches = @(
    @("01 · 盛夏翠", (Brush 54 128 66)),
    @("02 · 庆典金", (Brush 216 164 52)),
    @("03 · 落霞粉", (Brush 218 120 128))
)
for ($i = 0; $i -lt 3; $i++) {
    $x0 = 1044 + $i * 332; $y0 = 398
    DrawRoundRect $g $bCream $pTeal4 $x0 $y0 312 96 10
    DrawRoundRect $g $swatches[$i][1] $pTealDk5 ($x0+16) ($y0+16) 60 64 8
    $g.DrawString($swatches[$i][0], (Font 32 $true), $bInk, (New-Object System.Drawing.RectangleF(($x0+88), $y0, 214, 96)), $sfCenter)
}

# =========================================================================
# 3. BOTTOM-LEFT (0..1024, 512..1024): Resort Service & Custom Options Board
# =========================================================================
$g.FillRectangle($bCream, 0, 512, 1024, 512)
$g.DrawRectangle($pTeal6, 16, 528, 992, 480)
$g.DrawRectangle($pGold3, 28, 540, 968, 456)
$g.FillRectangle($bTeal, 28, 540, 968, 86)
$g.DrawString("山林私人包场 · 定制选配", (Font 42 $true), $bCream, (New-Object System.Drawing.RectangleF(28, 540, 968, 86)), $sfCenter)

$rows = @(
    @("01  整坡清场独享",   "半日 / 全日私享，谢绝闲杂游人",   "标配",     $bGreen),
    @("02  零落叶静音林冠", "无枯枝、无蚊虫、无鸟鸣风噪",     "默认开启", $bGreen),
    @("03  树位疏密微调",   "按宾客视野现拆移位，15 分钟完工", "提前勾单", $bCoral),
    @("04  林冠换色定制",   "盛夏翠 / 庆典金 / 落霞粉 任选",   "免费换装", $bGreen)
)
for ($i = 0; $i -lt 4; $i++) {
    $ry = 640 + $i * 70
    if ($i -gt 0) { $g.DrawLine($pLine, 54, ($ry - 4), 970, ($ry - 4)) }
    $g.DrawString($rows[$i][0], (Font 30 $true),  $bTealDk, (New-Object System.Drawing.RectangleF(54, $ry, 310, 56)), $sfLeft)
    $g.DrawString($rows[$i][1], (Font 23 $false), $bMuted,  (New-Object System.Drawing.RectangleF(366, $ry, 450, 56)), $sfLeft)
    DrawRoundRect $g $rows[$i][3] $null 824 ($ry + 8) 140 40 8
    $g.DrawString($rows[$i][2], (Font 22 $true),  $bCream,  (New-Object System.Drawing.RectangleF(824, ($ry + 8), 140, 40)), $sfCenter)
}
DrawRoundRect $g (Brush 238 225 198) $pCoral3 48 928 928 54 8
$g.DrawString("温馨提示：请勿自行拧动树脚螺栓，如需移树腾景请洽前台。", (Font 24 $true), $bCoral, (New-Object System.Drawing.RectangleF(48, 928, 928, 54)), $sfCenter)

# =========================================================================
# 4. BOTTOM-RIGHT (1024..2048, 512..1024): Today's Booking Schedule Board
# =========================================================================
$g.FillRectangle($bCream, 1024, 512, 1024, 512)
$g.DrawRectangle($pTeal6, 1040, 528, 992, 480)
$g.FillRectangle($bTealDk, 1052, 540, 968, 86)
$g.DrawString("今日山坡包场排期 · 实时看板", (Font 42 $true), $bGoldLt, (New-Object System.Drawing.RectangleF(1052, 540, 968, 86)), $sfCenter)

$cols = @("时段", "临河观景坡", "山腰晴空台", "东坡一号林")
$colX = @(1060, 1272, 1516, 1760, 2012)
$g.FillRectangle($bCreamDk, 1060, 638, 952, 52)
for ($ci = 0; $ci -lt 4; $ci++) {
    $g.DrawString($cols[$ci], (Font 26 $true), $bTealDk, (New-Object System.Drawing.RectangleF($colX[$ci], 638, ($colX[$ci+1]-$colX[$ci]), 52)), $sfCenter)
}
$slots = @("08:30 - 11:30", "12:00 - 15:00", "15:30 - 18:30", "19:00 - 22:00")
for ($ri = 0; $ri -lt 4; $ri++) {
    $ry0 = 696 + $ri * 62
    $g.DrawLine($pLine, 1060, $ry0, 2012, $ry0)
    $g.DrawString($slots[$ri], (Font 23 $true), $bInk, (New-Object System.Drawing.RectangleF($colX[0], $ry0, ($colX[1]-$colX[0]), 56)), $sfCenter)
    for ($ci = 1; $ci -lt 4; $ci++) {
        $cx = 0.5 * ($colX[$ci] + $colX[$ci+1])
        $cy = $ry0 + 28
        DrawRoundRect $g $null $pCoral3 ($cx - 64) ($cy - 19) 128 38 6
        $g.DrawString("已约满", (Font 25 $true), $bCoral, (New-Object System.Drawing.RectangleF(($cx - 64), ($cy - 19), 128, 38)), $sfCenter)
    }
}
$g.DrawString("明日起开放下周整坡预约 · 含全套树位调整与清场保障", (Font 22 $false), $bMuted, (New-Object System.Drawing.RectangleF(1056, 948, 960, 48)), $sfCenter)

$bmp.Save($OutPath, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
Write-Host "[GROVE_TEX] saved $OutPath"
'''
    with tempfile.NamedTemporaryFile("w", suffix=".ps1", delete=False, encoding="utf-8-sig") as tf:
        tf.write(ps_code)
        ps_path = tf.name
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_path, "-OutPath", out_p],
            check=True,
        )
    finally:
        if os.path.exists(ps_path):
            os.remove(ps_path)


def build_culvert_signs_atlas():
    out_p = os.path.join(OUT_DIR, "culvert_signs_atlas.png")
    ps_code = r'''
param([string]$OutPath)
Add-Type -AssemblyName System.Drawing
$W = 1024; $H = 512
$bmp = New-Object System.Drawing.Bitmap($W, $H, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit

function Brush([int]$r, [int]$gr, [int]$b) { New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, $r, $gr, $b)) }
function Pen([int]$r, [int]$gr, [int]$b, [float]$w) { New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, $r, $gr, $b), $w) }
function Font([float]$sz, [bool]$bold=$true) {
    $st = if ($bold) { [System.Drawing.FontStyle]::Bold } else { [System.Drawing.FontStyle]::Regular }
    New-Object System.Drawing.Font("Microsoft YaHei", $sz, $st, [System.Drawing.GraphicsUnit]::Pixel)
}
$sfC = New-Object System.Drawing.StringFormat
$sfC.Alignment = [System.Drawing.StringAlignment]::Center
$sfC.LineAlignment = [System.Drawing.StringAlignment]::Center
$sfL = New-Object System.Drawing.StringFormat
$sfL.Alignment = [System.Drawing.StringAlignment]::Near
$sfL.LineAlignment = [System.Drawing.StringAlignment]::Center

$bTeal    = Brush 20 86 90
$bTealDk  = Brush 13 56 60
$bCream   = Brush 244 237 220
$bCreamDk = Brush 228 218 196
$bGold    = Brush 222 176 70
$bGoldLt  = Brush 246 218 134
$bCoral   = Brush 210 72 58
$bGreen   = Brush 46 154 88
$bInk     = Brush 28 42 44
$bLightT  = Brush 176 212 208

$pGold5   = Pen 222 176 70 5
$pGold3   = Pen 222 176 70 3
$pCream2  = Pen 244 237 220 2.5
$pTealDk4 = Pen 13 56 60 4
$pTeal4   = Pen 20 86 90 4
$pGreen14 = Pen 46 154 88 14
$pCoral14 = Pen 210 72 58 14
$pGold14  = Pen 226 182 68 14
$pNeedle  = Pen 212 58 46 6

# =========================================================================
# 1. TOP HALF (0..1024, 0..256): Culvert Headwall Plaque
# =========================================================================
$g.FillRectangle($bTeal, 0, 0, 1024, 256)
$g.DrawRectangle($pGold5, 14, 14, 996, 228)
$g.DrawRectangle($pCream2, 26, 26, 972, 204)
foreach ($pt in @(@(46,46), @(978,46), @(46,210), @(978,210))) {
    $g.FillEllipse($bGold, ($pt[0]-7), ($pt[1]-7), 14, 14)
}
$g.DrawString("翠岭恒流源头 · 一级循环水闸", (Font 56 $true), $bCream, (New-Object System.Drawing.RectangleF(40, 38, 944, 96)), $sfC)
$g.DrawLine($pGold3, 180, 142, 844, 142)
$g.DrawString("CONSTANT-FLOW HEADGATE  ·  SECTOR 01  ·  24H RECIRCULATED", (Font 22 $true), $bGoldLt, (New-Object System.Drawing.RectangleF(40, 154, 944, 58)), $sfC)

# =========================================================================
# 2. BOTTOM-LEFT (0..512, 256..512): Circular Hydrological Flow-Gauge Dial
# =========================================================================
$g.FillRectangle($bTealDk, 0, 256, 512, 256)
$cx = 256; $cy = 384; $rad = 116
$g.FillEllipse($bGold,   ($cx - $rad - 8), ($cy - $rad - 8), (($rad + 8)*2), (($rad + 8)*2))
$g.FillEllipse($bCream,  ($cx - $rad), ($cy - $rad), ($rad*2), ($rad*2))
$g.DrawEllipse($pTealDk4,($cx - $rad + 4), ($cy - $rad + 4), (($rad - 4)*2), (($rad - 4)*2))

# Colored arc scale: Red low (135..195 deg), Yellow mid (195..235 deg), Green optimal (235..345 deg), Red over (345..405 deg)
$arcR = New-Object System.Drawing.RectangleF(($cx - 94), ($cy - 94), 188, 188)
$g.DrawArc($pCoral14, $arcR, 140, 55)
$g.DrawArc($pGold14,  $arcR, 195, 40)
$g.DrawArc($pGreen14, $arcR, 235, 115)
$g.DrawArc($pCoral14, $arcR, 350, 50)

# Crisp radial tick marks
for ($i = 0; $i -le 12; $i++) {
    $ang = (140.0 + $i * (260.0 / 12.0)) * [Math]::PI / 180.0
    $r0 = if ($i % 3 -eq 0) { 78 } else { 86 }
    $r1 = 102
    $tw = if ($i % 3 -eq 0) { 3.5 } else { 2.0 }
    $pTick = Pen 24 44 46 $tw
    $g.DrawLine($pTick,
        [float]($cx + $r0 * [Math]::Cos($ang)), [float]($cy + $r0 * [Math]::Sin($ang)),
        [float]($cx + $r1 * [Math]::Cos($ang)), [float]($cy + $r1 * [Math]::Sin($ang)))
}
$g.DrawString("恒定丰水", (Font 22 $true), $bGreen, (New-Object System.Drawing.RectangleF(($cx-70), ($cy-62), 140, 32)), $sfC)
$g.DrawString("100%",     (Font 26 $true), $bTealDk, (New-Object System.Drawing.RectangleF(($cx-60), ($cy+32), 120, 34)), $sfC)
$g.DrawString("闭环恒流正常", (Font 16 $true), $bInk, (New-Object System.Drawing.RectangleF(($cx-80), ($cy+64), 160, 26)), $sfC)

# Bold red needle pegged squarely in the green "恒定丰水" zone (-68 deg = ~292 deg)
$na = 292.0 * [Math]::PI / 180.0
$g.DrawLine($pNeedle,
    [float]($cx - 22 * [Math]::Cos($na)), [float]($cy - 22 * [Math]::Sin($na)),
    [float]($cx + 88 * [Math]::Cos($na)), [float]($cy + 88 * [Math]::Sin($na)))
$g.FillEllipse($bTealDk, ($cx-12), ($cy-12), 24, 24)
$g.FillEllipse($bGold,   ($cx-6),  ($cy-6),  12, 12)

# =========================================================================
# 3. BOTTOM-RIGHT (512..1024, 256..512): Hydrological Station Instruction Plate
# =========================================================================
$g.FillRectangle($bCream, 512, 256, 512, 256)
$g.DrawRectangle($pTeal4, 524, 268, 488, 232)
$g.FillRectangle($bTeal,  532, 276, 472, 52)
$g.DrawString("翠岭河道循环供水站 · 一号表箱", (Font 24 $true), $bCream, (New-Object System.Drawing.RectangleF(532, 276, 472, 52)), $sfC)

$lines = @(
    "· 维持标准丰水水位：9.03 m（自动补压）",
    "· 运行模式：24H 闭环内循环恒流",
    "· 东侧支管直供山坡林木滴灌与清洗",
    "· 非养护人员请勿旋动红/青主循环阀"
)
for ($i = 0; $i -lt 4; $i++) {
    $col = if ($i -eq 3) { $bCoral } else { $bInk }
    $g.DrawString($lines[$i], (Font 20 ($i -eq 3)), $col, (New-Object System.Drawing.RectangleF(548, (338 + $i * 38), 448, 34)), $sfL)
}

$bmp.Save($OutPath, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
Write-Host "[GROVE_TEX] saved $OutPath"
'''
    with tempfile.NamedTemporaryFile("w", suffix=".ps1", delete=False, encoding="utf-8-sig") as tf:
        tf.write(ps_code)
        ps_path = tf.name
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_path, "-OutPath", out_p],
            check=True,
        )
    finally:
        if os.path.exists(ps_path):
            os.remove(ps_path)


if __name__ == "__main__":
    build_stump_rings()
    build_signs_atlas()
    build_culvert_signs_atlas()
