Add-Type -AssemblyName System.Drawing
$b=[Drawing.Bitmap]::new(512,512)
$g=[Drawing.Graphics]::FromImage($b)
$g.SmoothingMode='AntiAlias'
$i=0
foreach($c in 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ'.ToCharArray()){
$x=32+40*($i%11)
$y=@(112,280,392)[[math]::Floor($i/11)]
$p=[Drawing.Drawing2D.GraphicsPath]::new()
$p.AddString([string]$c,[Drawing.FontFamily]::new('Georgia'),1,36,[Drawing.Point]::Empty,[Drawing.StringFormat]::GenericTypographic)
$q=$p.GetBounds()
$w=if('ЖШЩЮЫ'.Contains([string]$c)){28}elseif('ГЗЬЕЁ'.Contains([string]$c)){18}else{22}
$top=if('ЁЙ'.Contains([string]$c)){13}else{20}
$bot=if('ЦЩД'.Contains([string]$c)){49}else{44}
$s=($w-2)/$q.Width
$v=($bot-$top)/$q.Height
$p.Transform([Drawing.Drawing2D.Matrix]::new($s,0,0,$v,($x+1-$s*$q.X),($y+$top-$v*$q.Y)))
$brush=[Drawing.Drawing2D.LinearGradientBrush]::new([Drawing.Point]::new(0,($y+18)),[Drawing.Point]::new(0,($y+46)),[Drawing.Color]::FromArgb(255,255,248,207),[Drawing.Color]::FromArgb(255,230,182,60))
$g.FillPath($brush,$p)
"$c $x $y $w"
$i++
}
$b.Save("$pwd/glyphs.png",[Drawing.Imaging.ImageFormat]::Png)
