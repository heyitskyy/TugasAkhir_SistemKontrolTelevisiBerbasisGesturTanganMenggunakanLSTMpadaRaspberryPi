$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$img = Join-Path $root 'BUKUTA\template-buku-ta-its-main\gambar'
$logo = Join-Path $root 'POSTER\logo-its.png'
$outPptx = Join-Path $PSScriptRoot 'XBanner_TA_Zaky_Ahmad_Septyan_Pradana_30x80cm.pptx'
$outPdf = Join-Path $PSScriptRoot 'XBanner_TA_Zaky_Ahmad_Septyan_Pradana_30x80cm.pdf'
$previewDir = Join-Path $PSScriptRoot 'preview'

function RGB([int]$r,[int]$g,[int]$b) { $r + 256*$g + 65536*$b }
$navy=RGB 10 42 72; $blue=RGB 18 112 180; $cyan=RGB 0 174 199
$light=RGB 242 247 250; $line=RGB 210 222 230; $text=RGB 28 42 51
$muted=RGB 77 94 105; $white=RGB 255 255 255; $green=RGB 25 135 84
$orange=RGB 226 116 45

$ppt=New-Object -ComObject PowerPoint.Application
$ppt.Visible=-1
$pres=$ppt.Presentations.Add()
# Skala 50% dari ukuran cetak 60 x 160 cm.
$pres.PageSetup.SlideWidth=850.394
$pres.PageSetup.SlideHeight=2267.717
$slide=$pres.Slides.Add(1,12)

function Add-Rect($x,$y,$w,$h,$fill,$radius=$false,$stroke=$null) {
  $type=if($radius){5}else{1}; $s=$slide.Shapes.AddShape($type,$x,$y,$w,$h)
  $s.Fill.ForeColor.RGB=$fill; $s.Fill.Solid()
  if($null -eq $stroke){$s.Line.Visible=0}else{$s.Line.ForeColor.RGB=$stroke;$s.Line.Weight=1.4}
  $s
}
function Add-Text($txt,$x,$y,$w,$h,$size=12,$color=$text,$bold=$false,$align=1,$font='Aptos',$margin=4) {
  $s=$slide.Shapes.AddTextbox(1,$x,$y,$w,$h)
  $s.TextFrame.MarginLeft=$margin;$s.TextFrame.MarginRight=$margin
  $s.TextFrame.MarginTop=2;$s.TextFrame.MarginBottom=2;$s.TextFrame.WordWrap=-1
  $s.TextFrame.TextRange.Text=$txt;$s.TextFrame.TextRange.Font.Name=$font
  $s.TextFrame.TextRange.Font.Size=[single]$size;$s.TextFrame.TextRange.Font.Color.RGB=$color
  $s.TextFrame.TextRange.Font.Bold=if($bold){-1}else{0}
  $s.TextFrame.TextRange.ParagraphFormat.Alignment=$align
  $s
}
function Add-PictureFit($path,$x,$y,$w,$h) {
  $s=$slide.Shapes.AddPicture($path,0,-1,$x,$y,-1,-1);$s.LockAspectRatio=-1
  if(($s.Width/$s.Height)-gt($w/$h)){$s.Width=$w}else{$s.Height=$h}
  $s.Left=$x+($w-$s.Width)/2;$s.Top=$y+($h-$s.Height)/2;$s
}
function Add-Title($txt,$y) {
  Add-Rect 55 $y 8 36 $cyan | Out-Null
  Add-Text $txt 76 ($y-2) 720 40 23 $navy $true | Out-Null
}
function Add-Metric($value,$label,$x,$y,$w,$accent) {
  Add-Rect $x $y $w 112 $white $true $line | Out-Null
  Add-Rect $x $y 9 112 $accent $true | Out-Null
  Add-Text $value ($x+15) ($y+12) ($w-28) 48 31 $accent $true 2 | Out-Null
  Add-Text $label ($x+15) ($y+66) ($w-28) 29 13 $muted $false 2 | Out-Null
}

# Latar dan header
Add-Rect 0 0 850.394 2267.717 $white | Out-Null
Add-Rect 0 0 850.394 385 $navy | Out-Null
Add-Rect 0 373 850.394 12 $cyan | Out-Null
Add-PictureFit $logo 52 42 250 150 | Out-Null
Add-Text 'TUGAS AKHIR' 337 43 455 30 18 $cyan $true | Out-Null
Add-Text "SISTEM KONTROL TELEVISI`nBERBASIS GESTUR TANGAN`nMENGGUNAKAN LSTM PADA`nRASPBERRY PI" 333 84 468 178 31 $white $true | Out-Null
Add-Text 'Zaky Ahmad Septyan Pradana' 337 272 450 32 19 $white $true | Out-Null
Add-Text 'NRP 5024 23 1051  ·  Teknik Komputer ITS' 337 308 450 27 15 (RGB 199 219 231) $false | Out-Null
Add-Text 'Kontrol televisi tanpa sentuhan melalui pengenalan gestur dinamis secara real-time pada perangkat edge.' 52 335 748 28 14 $white $false 2 | Out-Null

# Hero implementasi
Add-Title 'GAMBARAN SISTEM' 420
Add-Rect 48 468 754 372 $white $true $line | Out-Null
Add-PictureFit (Join-Path $img 'IMPLEMENTASI.jpg') 68 486 714 295 | Out-Null
Add-Text 'Rentang operasi 1,0–2,5 m  ·  Webcam USB  ·  Raspberry Pi 4B  ·  IR transmitter  ·  Televisi LG' 70 790 710 30 14 $muted $true 2 | Out-Null

# Alur kerja
Add-Title 'ALUR KERJA' 875
Add-Rect 48 924 754 310 $light $true $line | Out-Null
Add-PictureFit (Join-Path $img 'DIAGRAMSISTEMFIX.jpeg') 70 944 710 213 | Out-Null
Add-Text 'MediaPipe mengekstraksi 21 landmark tangan menjadi 31 fitur per frame. Sebanyak 30 frame diproses oleh LSTM/TensorFlow Lite, lalu hasil gestur dipetakan menjadi sinyal inframerah untuk televisi.' 73 1163 704 54 15 $text $false 2 | Out-Null

# Gesture row
Add-Title 'GESTUR KONTROL' 1268
Add-Rect 48 1317 754 244 $white $true $line | Out-Null
$g=@(
 @('SWIPEKANAN_V2.jpeg','SWIPE KANAN','Navigasi kanan'),
 @('SWIPEKIRI_V2.jpeg','SWIPE KIRI','Navigasi kiri'),
 @('ROTATEKANAN_V2.jpeg','PUTAR KANAN','Volume naik'),
 @('ROTATEKIRI_V2.jpeg','PUTAR KIRI','Volume turun'))
for($i=0;$i -lt 4;$i++){
  $x=67+$i*184
  Add-PictureFit (Join-Path $img $g[$i][0]) $x 1337 164 145 | Out-Null
  Add-Text $g[$i][1] $x 1487 164 24 13 $navy $true 2 | Out-Null
  Add-Text $g[$i][2] $x 1514 164 22 12 $muted $false 2 | Out-Null
}

# Results
Add-Title 'HASIL UTAMA' 1595
Add-Metric '74,0%' 'akurasi subject-wise' 48 1644 231 $blue
Add-Metric '97,5%' 'kontrol TV · 39/40' 310 1644 231 $green
Add-Metric '16,5 FPS' 'pipeline aktif' 571 1644 231 $cyan
Add-Metric '1,60 ms' 'inferensi/sekuens' 48 1771 231 $orange
Add-Metric '100%' 'real-time · pengguna dikenal' 310 1771 231 $green
Add-Metric '3,4 ms' 'latensi pemicuan' 571 1771 231 $blue

# Conclusion
Add-Rect 48 1927 754 228 $navy $true $navy | Out-Null
Add-Text 'KESIMPULAN' 74 1950 700 35 23 $cyan $true 2 | Out-Null
Add-Text 'Sistem berhasil mengenali gestur dinamis dan mengontrol televisi secara real-time pada Raspberry Pi. Model LSTM ringan memberikan inferensi cepat. Evaluasi subject-wise mencapai 74,0% terhadap pengguna baru, sedangkan pengujian fungsional mencapai 97,5%. Tantangan utama berada pada keragaman subjek data latih.' 78 1993 694 100 17 $white $false 2 | Out-Null
Add-Text 'MediaPipe  ·  LSTM  ·  TensorFlow Lite  ·  Raspberry Pi  ·  Inframerah' 78 2103 694 28 14 (RGB 191 222 234) $true 2 | Out-Null

# Footer
Add-Rect 0 2188 850.394 80 $navy | Out-Null
Add-Text 'Pembimbing I: Dr. Eko Mulyanto Yuniarno, S.T., M.T.' 28 2202 392 25 13 $white $false 2 | Out-Null
Add-Text 'Pembimbing II: Dr. Diah Puspito Wulandari, S.T., M.Sc.' 430 2202 392 25 13 $white $false 2 | Out-Null
Add-Text 'Fakultas Teknologi Elektro dan Informatika Cerdas · Institut Teknologi Sepuluh Nopember' 50 2235 750 22 11 (RGB 199 219 231) $false 2 | Out-Null

$pres.SaveAs($outPptx,24)
$pres.SaveAs($outPdf,32)
New-Item -ItemType Directory -Force $previewDir | Out-Null
$slide.Export((Join-Path $previewDir 'XBanner_TA_Zaky.png'),'PNG',900,2400)
$pres.Close();$ppt.Quit()
[Runtime.Interopservices.Marshal]::ReleaseComObject($slide)|Out-Null
[Runtime.Interopservices.Marshal]::ReleaseComObject($pres)|Out-Null
[Runtime.Interopservices.Marshal]::ReleaseComObject($ppt)|Out-Null
Write-Output "PPTX: $outPptx"
Write-Output "PDF : $outPdf"
