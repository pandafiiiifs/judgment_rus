Add-Type -AssemblyName System.Drawing
$ErrorActionPreference='Stop'
$bg=@{a='F7D45D';w='FFF8E9';c='06536D';r='9C201B';g='063F37';v='462697';d='101522';y='20191A';t='000000'}
foreach($group in (Get-Content labels05.txt -Encoding UTF8 | Group-Object {($_ -split ' ')[0]})){
$n=[int]$group.Name
$im=[Drawing.Bitmap]::new("$pwd/refs05/$n.png")
$b=[Drawing.Bitmap]::new($im.Width,$im.Height)
$g=[Drawing.Graphics]::FromImage($b)
$g.DrawImageUnscaled($im,0,0)
if($n -eq 117){
$f=[Drawing.Bitmap]::new("$pwd/fantasy05.png")
$g.DrawImage($f,[Drawing.Rectangle]::new(45,43,390,229),[Drawing.Rectangle]::new(156,149,1354,795),[Drawing.GraphicsUnit]::Pixel)
}
if($n -eq 13){
foreach($x0 in 133,325){
$state=$g.Save()
$g.TranslateTransform($x0,91)
$g.RotateTransform(90)
$g.FillRectangle([Drawing.Brushes]::Purple,0,-8,92,16)
$g.DrawString('СТАРТ / ФИНИШ',[Drawing.Font]::new('Arial',9,[Drawing.FontStyle]::Bold,[Drawing.GraphicsUnit]::Pixel),[Drawing.Brushes]::Gold,3,-6)
$g.Restore($state)
}
}
$g.SmoothingMode='AntiAlias'
foreach($row in $group.Group){
$id,$x,$y,$r,$d,$c,$t=$row -split ' ',7
$x=[int]$x
$y=[int]$y
$w=[int]$r-$x
$h=[int]$d-$y
$g.CompositingMode='SourceCopy'
$brush=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml('#'+$bg[$c]))
if($c -eq 't'){$brush.Color=[Drawing.Color]::Transparent}
$g.FillRectangle($brush,$x,$y,$w,$h)
$g.CompositingMode='SourceOver'
$p=[Drawing.Drawing2D.GraphicsPath]::new()
$p.AddString($t,[Drawing.FontFamily]::new('Arial'),1,100,[Drawing.Point]::Empty,[Drawing.StringFormat]::GenericTypographic)
$q=$p.GetBounds()
$s=[math]::Min(($w-2)/$q.Width,0.84*$h/$q.Height)
$v=[math]::Min(($h-2)/$q.Height,1.30*$s)
$m=[Drawing.Drawing2D.Matrix]::new($s,0,0,$v,($x+$w/2-($q.X+$q.Width/2)*$s),($y+$h/2-($q.Y+$q.Height/2)*$v))
$p.Transform($m)
$col=switch($c){'w'{'24212C'}'a'{'332005'}'g'{'9BFFCE'}'y'{'FFE68A'}default{'FFFFFF'}}
if($n -eq 118){$g.DrawPath([Drawing.Pen]::new([Drawing.Color]::Black,3),$p);$col='FFC740'}
$g.FillPath([Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml('#'+$col)),$p)
}
$b.Save("$pwd/refs05/ru$n.png",[Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$b.Dispose()
$im.Dispose()
}
$cards=[Drawing.Bitmap]::new("$pwd/cards05.png")
foreach($i in 0..2){
$b=[Drawing.Bitmap]::new(448,252)
$g=[Drawing.Graphics]::FromImage($b)
$g.InterpolationMode='HighQualityBicubic'
$g.DrawImage($cards,[Drawing.Rectangle]::new(0,0,448,252),[Drawing.Rectangle]::new(0,(622*$i+3),843,616),[Drawing.GraphicsUnit]::Pixel)
$b.Save("$pwd/refs05/ru$($i+119).png",[Drawing.Imaging.ImageFormat]::Png)
}
