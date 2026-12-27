param(
    [string]$Manifest = 'review/ui_caption/translation_manifest.tsv',
    [string]$SourceDir = 'review/ui_caption/source',
    [string]$OutDir = 'review/ui_caption/rendered'
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$rows = Import-Csv $Manifest -Delimiter "`t" -Encoding UTF8
New-Item -ItemType Directory -Path $OutDir -Force | Out-Null

foreach ($row in $rows) {
    $name = [System.IO.Path]::GetFileNameWithoutExtension($row.entry)
    $source = Join-Path $SourceDir "$name.png"
    $output = Join-Path $OutDir "$name.png"
    if ($name -eq 'caption_character_hamura' -or $name -eq 'bc_sb_chinpira') {
        Copy-Item "review/ui_caption/proof/$name-v3.png" $output
        continue
    }
    $src = [System.Drawing.Bitmap]::new($source)
    $dst = [System.Drawing.Bitmap]::new($src.Width, $src.Height, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($dst)
    $g.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceCopy
    $g.Clear([System.Drawing.Color]::Transparent)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAlias

    function Draw-Label([string]$Value, [float]$Y, [float]$MaxWidth, [float]$FontSize, [string]$Align) {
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
        if ($size.Width -gt $MaxWidth) { throw "$name text too wide: $Value" }
        $x = switch ($Align) {
            'center' { [float](($dst.Width - $size.Width) / 2) }
            'right' { [float]($dst.Width - 15 - $size.Width) }
            default { [float]15 }
        }
        $g.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceOver
        $shadow = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(130, 15, 8, 4))
        $white = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(255, 248, 246, 238))
        $g.DrawString($Value, $font, $shadow, [System.Drawing.PointF]::new($x + 2, $Y + 2), $format)
        $g.DrawString($Value, $font, $white, [System.Drawing.PointF]::new($x, $Y), $format)
        $white.Dispose(); $shadow.Dispose(); $font.Dispose(); $family.Dispose()
    }

    switch ($row.group) {
        'character' {
            Draw-Label $row.line1 12 ($dst.Width - 30) 76 'left'
            Draw-Label $row.line2 249 ($dst.Width - 30) 41 'left'
        }
        'battle_start' {
            if ($row.line2) {
                Draw-Label $row.line1 20 940 40 'center'
                Draw-Label $row.line2 81 900 75 'center'
            } else {
                Draw-Label $row.line1 54 850 80 'center'
            }
        }
        'battle_end' { Draw-Label $row.line1 6 760 68 'right' }
        default { throw "Unknown group: $($row.group)" }
    }
    $g.Dispose(); $src.Dispose()
    $dst.Save($output, [System.Drawing.Imaging.ImageFormat]::Png)
    $dst.Dispose()
    Write-Output $output
}
