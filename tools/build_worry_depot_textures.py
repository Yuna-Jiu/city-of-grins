"""
Generate crisp 2048x2048 high-DPI Chinese signage & prop-label atlas for
「轻装寄存处 · 烦恼托管与彩纸工坊」 (Plot 44, East Outer District).

Uses Windows GDI+ via PowerShell (zero external dependencies) for razor-sharp
antialiased typography matching the sunlit retro coastal resort aesthetic.

Output:
  - godot/assets/modules/depot_tex/depot_signs_atlas.png (2048x2048)
"""

import os
import subprocess
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(ROOT, "godot", "assets", "modules", "depot_tex")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PATH = os.path.join(OUT_DIR, "depot_signs_atlas.png")


def build_atlas():
    ps_code = r'''
param([string]$OutPath)
Add-Type -AssemblyName System.Drawing
$W = 2048; $H = 2048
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

function RoundRect($g, $brush, $pen, [float]$x, [float]$y, [float]$w, [float]$h, [float]$rad) {
    $p = New-Object System.Drawing.Drawing2D.GraphicsPath
    $d = $rad * 2
    $p.AddArc($x, $y, $d, $d, 180, 90)
    $p.AddArc($x + $w - $d, $y, $d, $d, 270, 90)
    $p.AddArc($x + $w - $d, $y + $h - $d, $d, $d, 0, 90)
    $p.AddArc($x, $y + $h - $d, $d, $d, 90, 90)
    $p.CloseFigure()
    if ($brush) { $g.FillPath($brush, $p) }
    if ($pen) { $g.DrawPath($pen, $p) }
    $p.Dispose()
}

function DrawConfettiDots($g, [float]$x0, [float]$y0, [float]$w, [float]$h, [int]$seed) {
    $rnd = New-Object System.Random($seed)
    $cols = @(
        (Brush 222 82 66),
        (Brush 238 188 58),
        (Brush 46 164 156),
        (Brush 242 138 122),
        (Brush 92 178 214)
    )
    for ($i = 0; $i -lt 18; $i++) {
        $cx = $x0 + [float]$rnd.NextDouble() * $w
        $cy = $y0 + [float]$rnd.NextDouble() * $h
        $cw = 10 + $rnd.Next(10)
        $ch = 6 + $rnd.Next(8)
        $br = $cols[$i % $cols.Length]
        $state = $g.Save()
        $g.TranslateTransform($cx, $cy)
        $g.RotateTransform($rnd.Next(0, 180))
        $g.FillRectangle($br, -$cw/2, -$ch/2, $cw, $ch)
        $g.Restore($state)
    }
}

$bTeal    = Brush 20 96 102
$bTealDk  = Brush 13 60 66
$bTealLt  = Brush 58 148 146
$bMintBg  = Brush 226 242 238
$bCream   = Brush 248 241 226
$bCreamDk = Brush 235 224 202
$bPaper   = Brush 246 243 234
$bBlueP   = Brush 228 238 244
$bGold    = Brush 222 174 68
$bGoldLt  = Brush 248 220 132
$bCoral   = Brush 214 78 62
$bCoralDk = Brush 166 52 44
$bInk     = Brush 30 46 50
$bMuted   = Brush 84 102 104
$bCrate   = Brush 208 174 128
$bCrateDk = Brush 164 126 84
$bKraft   = Brush 224 198 158
$bNavy    = Brush 24 44 58

$pGold6   = Pen 222 174 68 6
$pGold3   = Pen 222 174 68 3
$pCream3  = Pen 248 241 226 3
$pTeal6   = Pen 20 96 102 6
$pTeal3   = Pen 20 96 102 3
$pCoral4  = Pen 214 78 62 4
$pInk2    = Pen 30 46 50 2.5
$pLine    = Pen 194 184 166 2
$pStencil = Pen 56 42 30 5

$g.FillRectangle($bCream, 0, 0, $W, $H)

# =========================================================================
# PANEL 1 (0..1024, 0..512): Main Lobby Welcome & 3-Step Guide Board
# =========================================================================
$g.FillRectangle($bTeal, 0, 0, 1024, 512)
$g.DrawRectangle($pGold6, 18, 18, 988, 476)
$g.DrawRectangle($pCream3, 32, 32, 960, 448)
DrawConfettiDots $g 42 40 88 92 11
DrawConfettiDots $g 894 40 88 92 23

$g.DrawString("轻装寄存处 · 烦恼自助托管站", (Font 56 $true), $bCream, (New-Object System.Drawing.RectangleF(40, 44, 944, 96)), $sfC)
$g.DrawLine($pGold3, 120, 148, 904, 148)
$g.DrawString("把沉重留在门口，轻装走进盛夏", (Font 36 $false), $bGoldLt, (New-Object System.Drawing.RectangleF(40, 160, 944, 58)), $sfC)

$steps = @(
    @("① 写单封口", "勾出今日心事", 64),
    @("② 投入格口", "自动恒温收纳", 374),
    @("③ 尽兴再取", "全程免费寄存", 684)
)
foreach ($st in $steps) {
    RoundRect $g $bCream $pGold3 $st[2] 236 276 156 18
    $g.DrawString($st[0], (Font 34 $true), $bTealDk, (New-Object System.Drawing.RectangleF($st[2], 254, 276, 62)), $sfC)
    $g.DrawString($st[1], (Font 26 $false), $bMuted, (New-Object System.Drawing.RectangleF($st[2], 320, 276, 54)), $sfC)
}
$g.DrawString("→", (Font 38 $true), $bGoldLt, (New-Object System.Drawing.RectangleF(336, 286, 42, 54)), $sfC)
$g.DrawString("→", (Font 38 $true), $bGoldLt, (New-Object System.Drawing.RectangleF(646, 286, 42, 54)), $sfC)
$g.DrawString("市政欢庆局 · 东岸全天候零负担服务点", (Font 24 $true), $bMintBg, (New-Object System.Drawing.RectangleF(40, 412, 944, 54)), $sfC)

# =========================================================================
# PANEL 2 (1024..2048, 0..512): Worry Deposit Slip (Readable on Counter!)
# =========================================================================
$g.FillRectangle($bPaper, 1024, 0, 1024, 512)
$g.DrawRectangle($pTeal6, 1044, 18, 984, 476)
$g.FillRectangle($bTeal, 1044, 18, 984, 86)
$g.DrawString("烦恼自助托管单  ·  DEPOSIT SLIP", (Font 32 $true), $bCream, (New-Object System.Drawing.RectangleF(1068, 22, 740, 78)), $sfL)
RoundRect $g $bCoral $null 1830 34 174 54 14
$g.DrawString("免费寄存", (Font 28 $true), $bCream, (New-Object System.Drawing.RectangleF(1830, 34, 174, 54)), $sfC)

$items = @(
    @("☑  凌晨三点怎么也睡不着", "☑  没付完的账单与催缴信"),
    @("☑  昨晚和家人的那场争吵", "☐  想起不再回来的某个人"),
    @("☑  说不清，但胸口有点沉", "☐  怕明天还是和今天一样")
)
$ry = 136
foreach ($row in $items) {
    $g.DrawString($row[0], (Font 30 $true), $bInk, (New-Object System.Drawing.RectangleF(1078, $ry, 460, 56)), $sfL)
    $g.DrawString($row[1], (Font 30 $true), $bInk, (New-Object System.Drawing.RectangleF(1548, $ry, 460, 56)), $sfL)
    $g.DrawLine($pLine, 1074, ($ry + 68), 1994, ($ry + 68))
    $ry += 86
}
# Bottom warm circular stamp
RoundRect $g $bCreamDk $pCoral4 1078 402 580 68 12
$g.DrawString("寄存人勾选后投入格口，即视为同意由本馆全权处理", (Font 22 $false), $bMuted, (New-Object System.Drawing.RectangleF(1092, 404, 554, 64)), $sfL)
$stS = $g.Save()
$g.TranslateTransform(1845, 434)
$g.RotateTransform(-7)
RoundRect $g $null $pCoral4 -140 -34 280 68 10
$g.DrawString("已受理 · 轻装上阵", (Font 28 $true), $bCoral, (New-Object System.Drawing.RectangleF(-136, -32, 272, 64)), $sfC)
$g.Restore($stS)

# =========================================================================
# PANEL 3 (0..1024, 512..1024): Central Transparent Confetti Column Plaque
# =========================================================================
$g.FillRectangle($bCream, 0, 512, 1024, 512)
$g.DrawRectangle($pGold6, 20, 532, 984, 472)
$g.DrawRectangle($pTeal3, 36, 548, 952, 440)
$g.FillRectangle($bTealDk, 36, 548, 952, 118)
$g.DrawString("即时欢庆礼花柱  ·  NO.02", (Font 54 $true), $bGoldLt, (New-Object System.Drawing.RectangleF(44, 556, 936, 102)), $sfC)
DrawConfettiDots $g 54 676 160 190 47
DrawConfettiDots $g 810 676 160 190 59

$g.DrawString("每一份被妥善放下的沉重", (Font 46 $true), $bTealDk, (New-Object System.Drawing.RectangleF(120, 694, 784, 74)), $sfC)
$g.DrawString("都值得立刻变成漫天欢呼！", (Font 46 $true), $bCoral, (New-Object System.Drawing.RectangleF(120, 770, 784, 74)), $sfC)
RoundRect $g $bTeal $pGold3 112 874 800 82 22
$g.DrawString("前台按 [E] 投递烦恼  →  实时切分染色  →  即时喷花", (Font 26 $true), $bCream, (New-Object System.Drawing.RectangleF(112, 874, 800, 82)), $sfC)

# =========================================================================
# PANEL 4 (1024..2048, 512..1024): Claim Window Notice (top) + Receipt Card (bot)
# =========================================================================
# Top half (1024..2048, 512..768): Claim Counter Sign
$g.FillRectangle($bTealDk, 1024, 512, 1024, 256)
$g.DrawRectangle($pGold6, 1040, 528, 992, 224)
$g.DrawString("凭 票 取 回 处  ·  温 馨 提 醒", (Font 44 $true), $bGoldLt, (New-Object System.Drawing.RectangleF(1056, 540, 960, 68)), $sfC)
$g.DrawLine($pGold3, 1140, 616, 1932, 616)
$g.DrawString("为保护您的好心情，寄存满 3 秒的烦恼", (Font 30 $false), $bCream, (New-Object System.Drawing.RectangleF(1056, 628, 960, 50)), $sfC)
$g.DrawString("将自动升级为「永久免予归还」，请放心继续游玩。", (Font 32 $true), $bGoldLt, (New-Object System.Drawing.RectangleF(1056, 680, 960, 54)), $sfC)

# Bottom half (1024..2048, 768..1024): Printed Claim Receipt Stack
$g.FillRectangle($bCream, 1024, 768, 1024, 256)
$g.DrawRectangle($pTeal3, 1044, 788, 984, 216)
$g.DrawString("取件回执 · NO.4287", (Font 36 $true), $bTealDk, (New-Object System.Drawing.RectangleF(1070, 800, 480, 58)), $sfL)
RoundRect $g $bCoral $null 1680 806 318 52 14
$g.DrawString("已免予归还", (Font 28 $true), $bCream, (New-Object System.Drawing.RectangleF(1680, 806, 318, 52)), $sfC)
$g.DrawLine($pLine, 1070, 870, 1998, 870)
$g.DrawString("恭喜！您寄存的烦恼已转化为 180 克庆典彩纸，", (Font 30 $true), $bInk, (New-Object System.Drawing.RectangleF(1070, 886, 930, 50)), $sfL)
$g.DrawString("已自动免除取回手续。祝您今天依然笑口常开！", (Font 30 $false), $bMuted, (New-Object System.Drawing.RectangleF(1070, 938, 930, 50)), $sfL)

# =========================================================================
# PANEL 5 (0..2048, 1024..1408): 4 Workshop Station Signs (512x384 each)
# =========================================================================
$stations = @(
    @(0,    "工位 ①", "烦恼拆封与切分", "静音慢速滚刀", "彻底切成 15mm 轻盈片", $bTeal),
    @(512,  "工位 ②", "盛夏三色增色",   "珊瑚红 · 葵黄 · 松石青", "雾化上色告别灰暗", $bCoral),
    @(1024, "工位 ③", "礼花装筒出库",   "气动分装双通道", "直供大厅与全城花车", $bTealDk)
)
foreach ($s in $stations) {
    $sx = $s[0]
    $g.FillRectangle($bCream, $sx, 1024, 512, 384)
    $g.DrawRectangle($pGold6, ($sx + 14), 1038, 484, 356)
    $g.FillRectangle($s[5], ($sx + 14), 1038, 484, 84)
    $g.DrawString($s[1], (Font 40 $true), $bGoldLt, (New-Object System.Drawing.RectangleF($sx, 1044, 512, 72)), $sfC)
    $g.DrawString($s[2], (Font 42 $true), $bInk, (New-Object System.Drawing.RectangleF(($sx + 20), 1142, 472, 68)), $sfC)
    $g.DrawLine($pGold3, ($sx + 60), 1226, ($sx + 452), 1226)
    $g.DrawString($s[3], (Font 30 $true), $bTeal, (New-Object System.Drawing.RectangleF(($sx + 20), 1244, 472, 56)), $sfC)
    $g.DrawString($s[4], (Font 26 $false), $bMuted, (New-Object System.Drawing.RectangleF(($sx + 20), 1308, 472, 54)), $sfC)
}

# 5D (1536..2048, 1024..1408): City-Wide Confetti Dispatch Schedule Board!
$g.FillRectangle($bNavy, 1536, 1024, 512, 384)
$g.DrawRectangle($pGold6, 1550, 1038, 484, 356)
$g.DrawString("全城彩纸补给时刻表", (Font 36 $true), $bGoldLt, (New-Object System.Drawing.RectangleF(1552, 1052, 480, 62)), $sfC)
$g.DrawLine($pGold3, 1574, 1122, 2010, 1122)
$sched = @(
    @("空中庆典花车", "240 筒", "已装车", $bCoral),
    @("礼让公交总站", "60 筒",  "已发车", $bTealLt),
    @("东岸糖果铺",   "45 箱",  "补货中", $bGold),
    @("大厅礼花柱",   "直供",   "运行中", $bTealLt)
)
$sy = 1140
foreach ($sc in $sched) {
    $g.DrawString($sc[0], (Font 24 $true), $bCream, (New-Object System.Drawing.RectangleF(1568, $sy, 200, 48)), $sfL)
    $g.DrawString($sc[1], (Font 22 $false), $bGoldLt, (New-Object System.Drawing.RectangleF(1772, $sy, 104, 48)), $sfC)
    RoundRect $g $sc[3] $null 1884 ($sy + 6) 128 36 10
    $g.DrawString($sc[2], (Font 21 $true), $bInk, (New-Object System.Drawing.RectangleF(1884, ($sy + 6), 128, 36)), $sfC)
    $sy += 60
}

# =========================================================================
# PANEL 6 (0..2048, 1408..1792): Crate Stencils + Unshredded Worry Envelopes
# =========================================================================
# 6A (0..640): Sky Festa Float Confetti Crate
$g.FillRectangle($bCrate, 0, 1408, 640, 384)
$g.DrawRectangle($pStencil, 22, 1430, 596, 340)
$g.FillRectangle($bCoralDk, 22, 1430, 596, 78)
$g.DrawString("庆典专供  ·  PRIORITY FESTA", (Font 30 $true), $bCream, (New-Object System.Drawing.RectangleF(22, 1434, 596, 70)), $sfC)
$g.DrawString("空中庆典花车", (Font 54 $true), $bInk, (New-Object System.Drawing.RectangleF(32, 1528, 576, 82)), $sfC)
$g.DrawString("专用彩纸礼花弹", (Font 46 $true), $bCoralDk, (New-Object System.Drawing.RectangleF(32, 1612, 576, 72)), $sfC)
$g.DrawString("轻装工坊直供 · 批次 09-盛夏", (Font 26 $true), $bInk, (New-Object System.Drawing.RectangleF(32, 1698, 576, 52)), $sfC)

# 6B (640..1280): Courtesy Bus Terminal Streamer Supply Crate
$g.FillRectangle($bCrate, 640, 1408, 640, 384)
$g.DrawRectangle($pStencil, 662, 1430, 596, 340)
$g.FillRectangle($bTealDk, 662, 1430, 596, 78)
$g.DrawString("东岸直发  ·  TERMINAL SUPPLY", (Font 30 $true), $bGoldLt, (New-Object System.Drawing.RectangleF(662, 1434, 596, 70)), $sfC)
$g.DrawString("礼让公交总站", (Font 54 $true), $bInk, (New-Object System.Drawing.RectangleF(672, 1528, 576, 82)), $sfC)
$g.DrawString("夺冠彩纸条补给", (Font 46 $true), $bTealDk, (New-Object System.Drawing.RectangleF(672, 1612, 576, 72)), $sfC)
$g.DrawString("严禁受潮 · 每次过街即放", (Font 26 $true), $bInk, (New-Object System.Drawing.RectangleF(672, 1698, 576, 52)), $sfC)

# 6C (1280..1760): Candy Shop Packaging Confetti Crate
$g.FillRectangle($bCrate, 1280, 1408, 480, 384)
$g.DrawRectangle($pStencil, 1300, 1430, 440, 340)
$g.FillRectangle($bGold, 1300, 1430, 440, 74)
$g.DrawString("邻街补货 · 糖果铺", (Font 30 $true), $bInk, (New-Object System.Drawing.RectangleF(1300, 1434, 440, 66)), $sfC)
$g.DrawString("东岸糖果铺", (Font 46 $true), $bInk, (New-Object System.Drawing.RectangleF(1308, 1532, 424, 72)), $sfC)
$g.DrawString("彩纸糖花与礼袋", (Font 38 $true), $bCoralDk, (New-Object System.Drawing.RectangleF(1308, 1616, 424, 68)), $sfC)
$g.DrawString("转角直达 · 轻装工坊", (Font 24 $true), $bInk, (New-Object System.Drawing.RectangleF(1308, 1700, 424, 48)), $sfC)

# 6D (1760..2048): Unshredded Worry Envelopes Pile Texture
$g.FillRectangle($bKraft, 1760, 1408, 288, 384)
$envLabels = @(
    @(1776, 1424, "关于失眠", $bBlueP),
    @(1776, 1516, "逾期账单", $bCream),
    @(1776, 1608, "别再吵了", $bBlueP),
    @(1776, 1700, "想念某人", $bCream)
)
foreach ($el in $envLabels) {
    $g.FillRectangle($el[3], $el[0], $el[1], 256, 78)
    $g.DrawRectangle($pInk2, $el[0], $el[1], 256, 78)
    $g.DrawLine($pLine, $el[0], $el[1], ($el[0] + 128), ($el[1] + 28))
    $g.DrawLine($pLine, ($el[0] + 256), $el[1], ($el[0] + 128), ($el[1] + 28))
    $g.DrawString($el[2], (Font 28 $true), $bInk, (New-Object System.Drawing.RectangleF($el[0], ($el[1] + 18), 256, 56)), $sfC)
}

# =========================================================================
# PANEL 7 (0..2048, 1792..2048): East Bay Sign + Counter Placard + Counter Plate
# =========================================================================
# 7A (0..1024, 1792..2048): East Loading Bay Facade Banner
$g.FillRectangle($bTeal, 0, 1792, 1024, 256)
$g.DrawRectangle($pGold6, 16, 1808, 992, 224)
$g.DrawString("轻装工坊 · 庆典彩纸装卸廊", (Font 54 $true), $bCream, (New-Object System.Drawing.RectangleF(32, 1824, 960, 96)), $sfC)
$g.DrawLine($pGold3, 140, 1930, 884, 1930)
$g.DrawString("欢迎参观彩纸转化车间  ·  前厅免费寄存烦恼", (Font 32 $true), $bGoldLt, (New-Object System.Drawing.RectangleF(32, 1948, 960, 68)), $sfC)

# 7B (1024..1536, 1792..2048): Counter Interact Standee
$g.FillRectangle($bCream, 1024, 1792, 512, 256)
$g.DrawRectangle($pCoral4, 1040, 1808, 480, 224)
RoundRect $g $bCoral $null 1094 1826 372 64 18
$g.DrawString("在此寄存今日烦恼", (Font 34 $true), $bCream, (New-Object System.Drawing.RectangleF(1094, 1826, 372, 64)), $sfC)
$g.DrawString("按下绿色雏菊键  [E]", (Font 34 $true), $bTealDk, (New-Object System.Drawing.RectangleF(1044, 1906, 472, 54)), $sfC)
$g.DrawString("轻装出发 · 烦恼秒变欢庆纸花", (Font 24 $false), $bMuted, (New-Object System.Drawing.RectangleF(1044, 1966, 472, 48)), $sfC)

# 7C (1536..2048, 1792..2048): Live Flip-Counter Header Plate
$g.FillRectangle($bNavy, 1536, 1792, 512, 256)
$g.DrawRectangle($pGold6, 1552, 1808, 480, 224)
$g.DrawString("累计已轻装转化（份）", (Font 30 $true), $bGoldLt, (New-Object System.Drawing.RectangleF(1552, 1822, 480, 56)), $sfC)
RoundRect $g $bInk $pGold3 1602 1892 380 112 14

$bmp.Save($OutPath, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
Write-Output "SAVED: $OutPath"
'''
    with tempfile.NamedTemporaryFile("w", suffix=".ps1", delete=False, encoding="utf-8-sig") as tf:
        tf.write(ps_code)
        ps_path = tf.name
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_path, "-OutPath", OUT_PATH],
            capture_output=True, text=True, check=True
        )
        print(res.stdout.strip())
    finally:
        if os.path.exists(ps_path):
            os.remove(ps_path)


if __name__ == "__main__":
    build_atlas()
