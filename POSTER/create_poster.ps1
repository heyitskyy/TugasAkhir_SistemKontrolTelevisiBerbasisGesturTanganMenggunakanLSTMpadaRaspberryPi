$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$img = Join-Path $root 'BUKUTA\template-buku-ta-its-main\gambar'
$outPptx = Join-Path $PSScriptRoot 'Poster_TA_Zaky_Ahmad_Septyan_Pradana.pptx'
$outPdf = Join-Path $PSScriptRoot 'Poster_TA_Zaky_Ahmad_Septyan_Pradana.pdf'
$preview = Join-Path $PSScriptRoot 'preview'

function RGB([int]$r, [int]$g, [int]$b) { return $r + 256*$g + 65536*$b }

$navy = RGB 10 42 72
$blue = RGB 18 112 180
$cyan = RGB 0 174 199
$light = RGB 242 247 250
$line = RGB 210 222 230
$text = RGB 28 42 51
$muted = RGB 77 94 105
$white = RGB 255 255 255
$green = RGB 25 135 84
$orange = RGB 226 116 45

$ppt = New-Object -ComObject PowerPoint.Application
$ppt.Visible = -1
$pres = $ppt.Presentations.Add()
$pres.PageSetup.SlideWidth = 595.5
$pres.PageSetup.SlideHeight = 842.25
$slide = $pres.Slides.Add(1, 12)

function Add-Rect($x,$y,$w,$h,$fill,$radius=$false,$stroke=$null) {
    $type = if ($radius) { 5 } else { 1 }
    $s = $slide.Shapes.AddShape($type,$x,$y,$w,$h)
    $s.Fill.ForeColor.RGB = $fill
    $s.Fill.Solid()
    if ($null -eq $stroke) { $s.Line.Visible = 0 } else { $s.Line.ForeColor.RGB = $stroke; $s.Line.Weight = 0.75 }
    return $s
}

function Add-Text($txt,$x,$y,$w,$h,$size=9,$color=$text,$bold=$false,$align=1,$font='Aptos',$margin=2) {
    $s = $slide.Shapes.AddTextbox(1,$x,$y,$w,$h)
    $s.TextFrame.MarginLeft = $margin; $s.TextFrame.MarginRight = $margin
    $s.TextFrame.MarginTop = 1; $s.TextFrame.MarginBottom = 1
    $s.TextFrame.WordWrap = -1
    $s.TextFrame.TextRange.Text = $txt
    $s.TextFrame.TextRange.Font.Name = $font
    $s.TextFrame.TextRange.Font.Size = [single]$size
    $s.TextFrame.TextRange.Font.Color.RGB = $color
    $s.TextFrame.TextRange.Font.Bold = if ($bold) { -1 } else { 0 }
    $s.TextFrame.TextRange.ParagraphFormat.Alignment = $align
    return $s
}

function Add-SectionTitle($txt,$x,$y,$w) {
    Add-Rect $x $y 4 17 $cyan | Out-Null
    Add-Text $txt ($x+8) ($y-1) ($w-8) 19 11 $navy $true | Out-Null
}

function Add-PictureFit($path,$x,$y,$w,$h) {
    $s = $slide.Shapes.AddPicture($path,0,-1,$x,$y,-1,-1)
    $s.LockAspectRatio = -1
    if (($s.Width / $s.Height) -gt ($w / $h)) {
        $s.Width = $w
    } else {
        $s.Height = $h
    }
    $s.Left = $x + ($w-$s.Width)/2; $s.Top = $y + ($h-$s.Height)/2
    return $s
}

function Add-Metric($value,$label,$x,$y,$w,$accent=$blue) {
    Add-Rect $x $y $w 49 $white $true $line | Out-Null
    Add-Rect $x $y 5 49 $accent $true | Out-Null
    Add-Text $value ($x+8) ($y+5) ($w-12) 22 17 $accent $true 2 | Out-Null
    Add-Text $label ($x+8) ($y+28) ($w-12) 15 7.7 $muted $false 2 | Out-Null
}

# Background and header
Add-Rect 0 0 595.5 842.25 $white | Out-Null
Add-Rect 0 0 595.5 121 $navy | Out-Null
Add-Rect 0 117 595.5 4 $cyan | Out-Null
Add-PictureFit (Join-Path $PSScriptRoot 'logo-its.png') 22 15 115 68 | Out-Null
Add-Text 'TUGAS AKHIR' 151 14 420 15 9 $cyan $true 1 | Out-Null
Add-Text "SISTEM KONTROL TELEVISI BERBASIS GESTUR TANGAN`nMENGGUNAKAN LSTM PADA RASPBERRY PI" 149 31 422 43 14.5 $white $true 1 | Out-Null
Add-Text 'Zaky Ahmad Septyan Pradana  |  NRP 5024 23 1051' 151 78 420 14 9.5 $white $true 1 | Out-Null
Add-Text 'Teknik Komputer · Fakultas Teknologi Elektro dan Informatika Cerdas · Institut Teknologi Sepuluh Nopember' 151 95 420 15 7.5 (RGB 199 219 231) $false 1 | Out-Null

# Left column
$lx=22; $lw=267; $rx=307; $rw=267
Add-SectionTitle 'LATAR BELAKANG & TUJUAN' $lx 137 $lw
Add-Rect $lx 160 $lw 105 $light $true $line | Out-Null
Add-Text 'Remote konvensional memerlukan kontak fisik dan mudah terselip. Pengenalan gestur menawarkan kendali yang lebih natural dan tanpa sentuhan, tetapi pengenalan gestur dinamis membutuhkan pemodelan urutan gerak serta model yang ringan untuk perangkat edge.' ($lx+10) 169 ($lw-20) 50 8.5 $text | Out-Null
Add-Text 'Tujuan' ($lx+10) 220 ($lw-20) 13 9 $blue $true | Out-Null
Add-Text 'Merancang sistem MediaPipe–LSTM pada Raspberry Pi yang mengenali gestur dinamis secara real-time dan menerjemahkannya menjadi perintah inframerah untuk televisi.' ($lx+10) 234 ($lw-20) 27 8.5 $text | Out-Null

Add-SectionTitle 'ALUR SISTEM' $lx 279 $lw
Add-Rect $lx 301 $lw 145 $white $true $line | Out-Null
Add-PictureFit (Join-Path $img 'DIAGRAMSISTEMFIX.jpeg') ($lx+8) 309 ($lw-16) 111 | Out-Null
Add-Text 'Webcam → MediaPipe Hands → 31 fitur/frame → sekuens 30 frame → LSTM/TFLite → pemetaan perintah → IR → televisi' ($lx+9) 421 ($lw-18) 19 7.4 $muted $true 2 | Out-Null

Add-SectionTitle 'DATA & MODEL' $lx 460 $lw
Add-Rect $lx 482 $lw 154 $light $true $line | Out-Null
Add-Text '750' ($lx+13) 491 56 24 18 $blue $true 2 | Out-Null
Add-Text 'sekuens' ($lx+13) 515 56 12 7.5 $muted $false 2 | Out-Null
Add-Text '5' ($lx+83) 491 40 24 18 $cyan $true 2 | Out-Null
Add-Text 'kelas gestur' ($lx+72) 515 62 12 7.5 $muted $false 2 | Out-Null
Add-Text '5' ($lx+150) 491 40 24 18 $green $true 2 | Out-Null
Add-Text 'subjek' ($lx+139) 515 62 12 7.5 $muted $false 2 | Out-Null
Add-Text '38.213' ($lx+204) 491 52 24 15.5 $orange $true 2 | Out-Null
Add-Text 'parameter' ($lx+200) 515 61 12 7.5 $muted $false 2 | Out-Null
Add-PictureFit (Join-Path $img 'LSTM.jpeg') ($lx+9) 535 ($lw-18) 90 | Out-Null

Add-SectionTitle 'GESTUR & PERINTAH' $lx 650 $lw
Add-Rect $lx 672 $lw 127 $white $true $line | Out-Null
$gestures = @(
    @('SWIPEKANAN_V2.jpeg','Swipe kanan','Navigasi kanan'),
    @('SWIPEKIRI_V2.jpeg','Swipe kiri','Navigasi kiri'),
    @('ROTATEKANAN_V2.jpeg','Putar kanan','Volume naik'),
    @('ROTATEKIRI_V2.jpeg','Putar kiri','Volume turun')
)
$gx=$lx+8
for($i=0;$i -lt 4;$i++) {
    Add-PictureFit (Join-Path $img $gestures[$i][0]) ($gx+$i*64) 680 57 71 | Out-Null
    Add-Text $gestures[$i][1] ($gx+$i*64) 751 57 11 7.3 $navy $true 2 | Out-Null
    Add-Text $gestures[$i][2] ($gx+$i*64) 763 57 20 6.7 $muted $false 2 | Out-Null
}

# Right column
Add-SectionTitle 'IMPLEMENTASI' $rx 137 $rw
Add-Rect $rx 160 $rw 181 $white $true $line | Out-Null
Add-PictureFit (Join-Path $img 'IMPLEMENTASI.jpg') ($rx+8) 168 ($rw-16) 141 | Out-Null
Add-Text 'Raspberry Pi 4B · Webcam 320×240 @ 30 FPS · MediaPipe · TensorFlow Lite · IR GPIO 17 · TV LG 50UR751C0SC' ($rx+9) 313 ($rw-18) 22 7.4 $muted $true 2 | Out-Null

Add-SectionTitle 'HASIL UTAMA' $rx 355 $rw
Add-Metric '74,0%' 'akurasi subject-wise · pengguna baru' $rx 379 128 $blue
Add-Metric '97,5%' 'keberhasilan kontrol TV · 39/40' ($rx+139) 379 128 $green
Add-Metric '16,5 FPS' 'pipeline aktif pada Raspberry Pi' $rx 437 128 $cyan
Add-Metric '1,60 ms' 'rata-rata inferensi per sekuens' ($rx+139) 437 128 $orange
Add-Metric '100%' 'akurasi real-time · pengguna dikenal' $rx 495 128 $green
Add-Metric '3,4 ms' 'latensi pemicuan internal' ($rx+139) 495 128 $blue

Add-Rect $rx 558 $rw 105 $light $true $line | Out-Null
Add-Text 'GENERALISASI ANTAR-SUBJEK' ($rx+10) 566 ($rw-20) 14 9 $navy $true 2 | Out-Null
Add-Text '94,67%' ($rx+14) 588 78 22 16 $muted $true 2 | Out-Null
Add-Text 'random split' ($rx+14) 611 78 11 7 $muted $false 2 | Out-Null
Add-Text '→' ($rx+96) 592 28 20 16 $cyan $true 2 | Out-Null
Add-Text '74,0%' ($rx+126) 588 72 22 18 $blue $true 2 | Out-Null
Add-Text 'subject-wise' ($rx+124) 611 76 11 7 $blue $false 2 | Out-Null
Add-Text 'D: 88%  |  E: 60%' ($rx+203) 590 53 17 8 $text $true 2 | Out-Null
Add-Text 'Pembagian acak menggelembungkan akurasi karena subjek yang sama muncul pada data latih dan data uji. Evaluasi utama memakai subjek yang benar-benar belum pernah dilihat model.' ($rx+10) 628 ($rw-20) 29 7.5 $text | Out-Null

Add-SectionTitle 'KESIMPULAN' $rx 677 $rw
Add-Rect $rx 699 $rw 100 $navy $true $navy | Out-Null
Add-Text 'Sistem berhasil mengenali gestur dinamis dan mengontrol televisi secara real-time pada Raspberry Pi. Model ringan memberikan inferensi cepat, sedangkan tantangan utama berada pada generalisasi pengguna baru dan keragaman data latih. Rentang operasi yang tervalidasi adalah 1,0–2,5 m.' ($rx+12) 710 ($rw-24) 55 9 $white $false | Out-Null
Add-Text 'Kata kunci: MediaPipe · LSTM · TensorFlow Lite · Raspberry Pi · Inframerah' ($rx+12) 771 ($rw-24) 16 7.2 (RGB 191 222 234) $true 2 | Out-Null

# Footer
Add-Rect 0 816 595.5 26 $navy | Out-Null
Add-Text 'Pembimbing: Dr. Eko Mulyanto Yuniarno, S.T., M.T.  ·  Dr. Diah Puspito Wulandari, S.T., M.Sc.' 23 822 549 11 7.4 $white $false 2 | Out-Null

# Save and export
$pres.SaveAs($outPptx,24)
$pres.SaveAs($outPdf,32)
New-Item -ItemType Directory -Force $preview | Out-Null
$slide.Export((Join-Path $preview 'Poster_TA_Zaky.png'),'PNG',1191,1684)
$pres.Close()
$ppt.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($slide) | Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres) | Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
Write-Output "PPTX: $outPptx"
Write-Output "PDF : $outPdf"
