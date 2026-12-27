Add-Type -AssemblyName System.Drawing
$ErrorActionPreference='Stop'
$labels=@(
'2 555 11 774 101 Тёрн','2 193 176 688 269 Конец раунда','2 216 284 667 377 Вскрытие','2 222 383 659 493 Открыть карту',
'4 217 3 813 131 Роял-флеш','4 282 144 743 253 Две пары','4 277 276 748 385 Пара','4 243 408 781 517 Фулл-хаус','4 136 539 889 649 Тройка','4 169 671 854 781 Каре','4 157 793 868 923 Стрит-флеш',
'7 368 12 656 121 Флеш','7 311 133 714 263 Стрит','7 252 266 773 396 Старшая карта','7 136 398 376 507 Ривер','7 670 398 867 507 Флоп')
foreach($n in 2,4,7){
$b=[Drawing.Bitmap]::new(1024,$(if($n -eq 4){1024}else{512}))
$g=[Drawing.Graphics]::FromImage($b)
$g.SmoothingMode='AntiAlias'
foreach($line in $labels){
$id,$x,$y,$r,$d,$t=$line -split ' ',6
if([int]$id -ne $n){continue}
$w=[int]$r-[int]$x
$h=[int]$d-[int]$y
$p=[Drawing.Drawing2D.GraphicsPath]::new()
$p.AddString($t,[Drawing.FontFamily]::new('Georgia'),1,100,[Drawing.Point]::Empty,[Drawing.StringFormat]::GenericTypographic)
$q=$p.GetBounds()
$s=[math]::Min(($w-18)/$q.Width,1.35*($h-18)/$q.Height)
$v=[math]::Min(($h-18)/$q.Height,$s*1.35)
$m=[Drawing.Drawing2D.Matrix]::new([float]$s,0,0,[float]$v,([float]$x+$w/2-($q.X+$q.Width/2)*$s),([float]$y+$h/2-($q.Y+$q.Height/2)*$v))
$p.Transform($m)
$blue=($n -eq 2) -or ([int]$y -eq 398 -and $n -eq 7)
$c=if($blue){'MidnightBlue'}else{'#462805'}
foreach($a in 14,8){
$pen=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml($(if($a -eq 14){'White'}else{$c})),$a)
$pen.LineJoin='Round'
$g.DrawPath($pen,$p)
}
$brush=[Drawing.Drawing2D.LinearGradientBrush]::new($p.GetBounds(),[Drawing.Color]::White,$(if($blue){[Drawing.Color]::LightSteelBlue}else{[Drawing.Color]::Goldenrod}),90.0)
$g.FillPath($brush,$p)
}
$b.Save("$pwd/font$n.png",[Drawing.Imaging.ImageFormat]::Png)
}

