param(
    [string]$OutPath = "c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\textures\v4\old_trafford_signage_atlas_2k.png"
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing

$W = 2048
$H = 1024
$bmp = New-Object System.Drawing.Bitmap($W, $H, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$g.CompositingQuality = [System.Drawing.Drawing2D.CompositingQuality]::HighQuality
$g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality

$sfCenter = New-Object System.Drawing.StringFormat
$sfCenter.Alignment = [System.Drawing.StringAlignment]::Center
$sfCenter.LineAlignment = [System.Drawing.StringAlignment]::Center

function Fill-RectColor($x, $y, $w, $h, $r, $gr, $b) {
    $brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, $r, $gr, $b))
    $g.FillRectangle($brush, [float]$x, [float]$y, [float]$w, [float]$h)
    $brush.Dispose()
}

function Draw-ScaledText($text, $fontName, $sizePx, $style, $cx, $cy, $scaleX, $r, $gr, $b) {
    $font = New-Object System.Drawing.Font($fontName, [float]$sizePx, $style, [System.Drawing.GraphicsUnit]::Pixel)
    $brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, $r, $gr, $b))
    $state = $g.Save()
    $g.TranslateTransform([float]$cx, [float]$cy)
    $g.ScaleTransform([float]$scaleX, 1.0)
    $g.DrawString($text, $font, $brush, 0.0, 0.0, $sfCenter)
    $g.Restore($state)
    $brush.Dispose()
    $font.Dispose()
}

$fontCond = "Bahnschrift Condensed"
$fontSemi = "Bahnschrift SemiBold Condensed"
$fontReg  = "Bahnschrift"

# --- BAND 3L (x: 0..1024, y: 0..256): Concourse BLOCK Sign (physical ~2.05m x 0.27m) ---
Fill-RectColor 0 0 1024 256 244 246 250
Fill-RectColor 0 0 1024 56 186 16 22
Fill-RectColor 0 246 1024 10 26 30 36
Fill-RectColor 22 72 132 160 186 16 22
Fill-RectColor 886 72 116 160 186 16 22

# Crisp vector downward arrow inside left crimson badge
$arrowBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 250, 250, 252))
$arrowPts = [System.Drawing.PointF[]]@(
    (New-Object System.Drawing.PointF(76, 92)),
    (New-Object System.Drawing.PointF(100, 92)),
    (New-Object System.Drawing.PointF(100, 158)),
    (New-Object System.Drawing.PointF(126, 158)),
    (New-Object System.Drawing.PointF(88, 210)),
    (New-Object System.Drawing.PointF(50, 158)),
    (New-Object System.Drawing.PointF(76, 158))
)
$g.FillPolygon($arrowBrush, $arrowPts)
$arrowBrush.Dispose()

Draw-ScaledText "NORTH STAND  •  CONCOURSE" $fontSemi 40 ([System.Drawing.FontStyle]::Bold) 512 29 0.68 255 255 255
Draw-ScaledText "BLOCK N1402" $fontCond 112 ([System.Drawing.FontStyle]::Bold) 520 124 0.65 20 24 30
Draw-ScaledText "TO SEATS  •  ROWS 1-29" $fontSemi 50 ([System.Drawing.FontStyle]::Bold) 520 206 0.65 68 74 84
Draw-ScaledText "N4" $fontCond 106 ([System.Drawing.FontStyle]::Bold) 944 154 0.68 255 255 255

# --- BAND 3R (x: 1024..2048, y: 0..256): Green EXIT Sign ---
Fill-RectColor 1024 0 1024 256 16 144 60
Fill-RectColor 1024 0 1024 16 10 92 38
Fill-RectColor 1024 240 1024 16 10 92 38
Draw-ScaledText "EXIT" $fontCond 152 ([System.Drawing.FontStyle]::Bold) 1410 130 0.84 252 254 252

# Vector right chevron arrow >> on green EXIT panel
$exitArrow = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 252, 254, 252))
foreach ($ox in @(1690, 1810)) {
    $chev = [System.Drawing.PointF[]]@(
        (New-Object System.Drawing.PointF($ox, 74)),
        (New-Object System.Drawing.PointF(($ox + 44), 74)),
        (New-Object System.Drawing.PointF(($ox + 104), 128)),
        (New-Object System.Drawing.PointF(($ox + 44), 182)),
        (New-Object System.Drawing.PointF($ox, 182)),
        (New-Object System.Drawing.PointF(($ox + 58), 128))
    )
    $g.FillPolygon($exitArrow, $chev)
}
$exitArrow.Dispose()

# --- BAND 2 (x: 0..2048, y: 256..512): Perimeter Pitch LED Board ---
Fill-RectColor 0 256 2048 256 174 12 18
Fill-RectColor 0 256 2048 20 226 176 42
Fill-RectColor 0 492 2048 20 226 176 42
Draw-ScaledText "OLD TRAFFORD  •  THEATRE OF DREAMS  •  1910" $fontCond 136 ([System.Drawing.FontStyle]::Bold) 1024 388 0.72 255 255 255

# --- BAND 1 (x: 0..2048, y: 512..768): 1910 Tunnel Heritage Plaque ---
Fill-RectColor 0 512 2048 256 216 202 174
Fill-RectColor 0 512 2048 16 46 36 30
Fill-RectColor 0 752 2048 16 46 36 30
Fill-RectColor 0 512 24 256 46 36 30
Fill-RectColor 2024 512 24 256 46 36 30
Fill-RectColor 220 640 1608 5 96 74 56
Draw-ScaledText "MUNICH TUNNEL" $fontReg 84 ([System.Drawing.FontStyle]::Bold) 1024 584 1.00 36 28 22
Draw-ScaledText "PLAYERS TUNNEL 1910" $fontSemi 72 ([System.Drawing.FontStyle]::Bold) 1024 700 1.00 124 22 26

# --- BAND 0L (x: 0..1024, y: 768..1024): Exterior North Stand Fascia ---
Fill-RectColor 0 768 1024 256 168 14 20
Fill-RectColor 0 768 1024 14 26 28 34
Fill-RectColor 0 1010 1024 14 26 28 34
Draw-ScaledText "SIR ALEX FERGUSON STAND" $fontCond 112 ([System.Drawing.FontStyle]::Bold) 512 898 0.56 252 252 254

# --- BAND 0R (x: 1024..2048, y: 768..1024): Exterior East Plaza Fascia ---
Fill-RectColor 1024 768 1024 256 168 14 20
Fill-RectColor 1024 768 1024 14 26 28 34
Fill-RectColor 1024 1010 1024 14 26 28 34
Draw-ScaledText "MANCHESTER UNITED" $fontCond 124 ([System.Drawing.FontStyle]::Bold) 1536 898 0.78 252 252 254

$dir = [System.IO.Path]::GetDirectoryName($OutPath)
if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
$bmp.Save($OutPath, [System.Drawing.Imaging.ImageFormat]::Png)

$g.Dispose()
$bmp.Dispose()
$sfCenter.Dispose()

$szKB = [Math]::Round((Get-Item $OutPath).Length / 1024.0, 1)
Write-Output "GENERATED_V5_ATLAS: $OutPath ($szKB KB)"
