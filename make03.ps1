Add-Type -AssemblyName System.Drawing
$ErrorActionPreference='Stop'
foreach($n in 'common_font','drone_font','zombie_shooter_font'){
$w,$h,$step,$rh,$top,$bottom,$style=switch($n){
'common_font'{512,512,40,56,12,44,'Arial'}
'drone_font'{512,512,44,80,15,66,'Arial'}
'zombie_shooter_font'{256,256,22,40,5,35,'Arial'}
}
$b=[Drawing.Bitmap]::new($w,$h)
$g=[Drawing.Graphics]::FromImage($b)
$g.SmoothingMode='AntiAlias'
$i=0
$rows=foreach($c in 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ'.ToCharArray()){
$x=($i%11)*$step
$j=[math]::Floor($i/11)
$y=if($n -eq 'common_font'){32+$j*0; }else{$h/2+$j*$rh}
if($n -eq 'common_font'){$x+=32;$y=@(112,280,392)[$j]}
$p=[Drawing.Drawing2D.GraphicsPath]::new()
$p.AddString([string]$c,[Drawing.FontFamily]::new($style),1,60,[Drawing.Point]::Empty,[Drawing.StringFormat]::GenericTypographic)
$q=$p.GetBounds()
$ww=if('ЖШЩЮЫ'.Contains([string]$c)){0.88}elseif('ГЗЬЕЁ'.Contains([string]$c)){0.56}else{0.70}
if($n -eq 'drone_font'){$ww*=0.85}
$ww=[math]::Round($ww*$step)
$t=if('ЁЙ'.Contains([string]$c)){2}else{$top}
$e=if('ЦЩД'.Contains([string]$c)){$rh-2}else{$bottom}
$s=($ww-2)/$q.Width
$v=($e-$t)/$q.Height
$p.Transform([Drawing.Drawing2D.Matrix]::new($s,0,0,$v,($x+1-$s*$q.X),($y+$t-$v*$q.Y)))
$g.FillPath([Drawing.Brushes]::White,$p)
"$c $x $y $ww $rh"
$i++
}
$rows | Set-Content "$n.txt" -Encoding utf8
$b.Save("$pwd/$n-new.png",[Drawing.Imaging.ImageFormat]::Png)
}
