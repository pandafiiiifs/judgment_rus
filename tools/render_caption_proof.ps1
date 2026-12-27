param(
    [ValidateSet('hamura','street_thugs')][string]$Asset,
    [string]$Source,
    [string]$Output
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$src = [System.Drawing.Bitmap]::new($Source)
$dst = [System.Drawing.Bitmap]::new($src.Width, $src.Height, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$g = [System.Drawing.Graphics]::FromImage($dst)
$g.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceCopy
$g.Clear([System.Drawing.Color]::Transparent)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAlias

function Draw-Label([string]$Value, [float]$Y, [float]$MaxWidth, [float]$FontSize, [bool]$Center) {
    $family = [System.Drawing.FontFamily]::new('Times New Roman')
    $format = [System.Drawing.StringFormat]::GenericTypographic
    $format.FormatFlags = [System.Drawing.StringFormatFlags]::MeasureTrailingSpaces
    do {
        $font = [System.Drawing.Font]::new($family, $FontSize, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
        $size = $g.MeasureString($Value, $font, 2000, $format)
        if ($size.Width -le $MaxWidth) { break }
        $font.Dispose()
        $FontSize -= 1
    } while ($FontSize -ge 20)
    $x = if ($Center) { [float](($dst.Width - $size.Width) / 2) } else { [float]15 }
    $g.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceOver
    $shadow = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(130, 15, 8, 4))
    $white = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(255, 248, 246, 238))
    $g.DrawString($Value, $font, $shadow, [System.Drawing.PointF]::new($x + 2, $Y + 2), $format)
    $g.DrawString($Value, $font, $white, [System.Drawing.PointF]::new($x, $Y), $format)
    $white.Dispose(); $shadow.Dispose(); $font.Dispose(); $family.Dispose()
}

if ($Asset -eq 'hamura') {
    Draw-Label 'КЁХЕЙ ХАМУРА' 12 920 76 $false
    Draw-Label 'КАПИТАН СЕМЬИ МАЦУГАНЭ КЛАНА ТОДЗЁ' 249 970 41 $false
} else {
    Draw-Label 'УЛИЧНЫЕ БАНДИТЫ' 54 850 80 $true
}
$g.Dispose(); $src.Dispose()
New-Item -ItemType Directory -Path (Split-Path -Parent $Output) -Force | Out-Null
$dst.Save($Output, [System.Drawing.Imaging.ImageFormat]::Png)
$dst.Dispose()
Write-Output $Output
