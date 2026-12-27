Add-Type -AssemblyName System.Drawing
$ErrorActionPreference='Stop'
$colors=@{w='FFFFFF';b='74CAFF';g='FFC145';o='FF802A';r='FF4535';y='9AF152';p='FA79DB';k='202028'}
foreach($group in (Get-Content labels04.txt -Encoding UTF8 | Group-Object {($_ -split ' ')[0]})){
$n=[int]$group.Name
$im=[Drawing.Bitmap]::new("$pwd/a$n.png")
$b=[Drawing.Bitmap]::new($im.Width,$im.Height)
$g=[Drawing.Graphics]::FromImage($b)
$g.SmoothingMode='AntiAlias'
foreach($row in $group.Group){
$id,$x,$y,$r,$d,$c,$t=$row -split ' ',7
$x=[math]::Round([double]$x*$im.Width/398)
$y=[math]::Round([double]$y*$im.Height/230)
$w=[math]::Round([double]$r*$im.Width/398)-$x
$h=[math]::Round([double]$d*$im.Height/230)-$y
if($n -in 219,226,228){
 $circle=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(245,215,44,31))
 if($n -eq 228){$circle.Color=[Drawing.Color]::OrangeRed}
 $g.FillEllipse($circle,[float]($x+$w*.12),[float]($y+$h*.04),[float]($w*.76),[float]($h*.92))
}
$p=[Drawing.Drawing2D.GraphicsPath]::new()
$serif=$n -in 6,7,8,117,179,183,184,254,255,256,407
$family=if($serif){'Georgia'}else{'Arial'}
$style=if($n -in 117,213,220,221,223,529,530){3}else{1}
$p.AddString($t,[Drawing.FontFamily]::new($family),$style,100,[Drawing.Point]::Empty,[Drawing.StringFormat]::GenericTypographic)
$q=$p.GetBounds()
$s=[math]::Min(0.90*$w/$q.Width,1.35*$h/$q.Height)
$v=[math]::Min(0.76*$h/$q.Height,1.7*$s)

$m=[Drawing.Drawing2D.Matrix]::new($s,0,0,$v,($x+$w/2-($q.X+$q.Width/2)*$s),($y+$h/2-($q.Y+$q.Height/2)*$v))
$p.Transform($m)
$pen=[Drawing.Pen]::new([Drawing.Color]::FromArgb(220,20,13,22),[math]::Max(1.0,$v*5))
$pen.LineJoin='Round'
$g.DrawPath($pen,$p)
$col=[Drawing.ColorTranslator]::FromHtml('#'+$colors[$c])
$brush=[Drawing.Drawing2D.LinearGradientBrush]::new($p.GetBounds(),$(if($c -eq 'k'){$col}else{[Drawing.Color]::White}),$col,90.0)
$g.FillPath($brush,$p)
}
$b.Save("$pwd/ru$n.png",[Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$b.Dispose()
$im.Dispose()
}
