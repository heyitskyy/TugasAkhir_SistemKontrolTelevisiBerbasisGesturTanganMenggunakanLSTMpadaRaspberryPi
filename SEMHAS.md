# SEMHAS.md — Persiapan Sidang Tugas Akhir

Disusun: 4 Desember 2026 (H-1 sidang)
Peran: simulasi seolah-olah aku adalah dosen pengujimu besok.

Isi dokumen:
1. Perbaikan menit-menit akhir yang sudah dilakukan hari ini
2. Kritik jujur terhadap buku (titik lemah yang paling mungkin diserang)
3. Penjelasan istilah/subbab yang berpotensi ditanyakan "ini maksudnya apa?"
4. Simulasi tanya-jawab lengkap dengan jawaban siap pakai
5. Cheat sheet angka final

---

## BAGIAN 0 — Perbaikan Hari Ini (4 Des, sudah masuk PDF)

Saat menyiapkan dokumen ini, ditemukan 3 inkonsistensi angka di buku
(semua berasal dari sumber yang sama: 60% salah ketik menjadi 62%).
**Sudah diperbaiki dan PDF sudah dikompilasi ulang (79 halaman, 0 error):**

| Lokasi | Sebelum | Sesudah |
|---|---|---|
| Tabel 4.6 (Akurasi per Subjek/Jarak) | Subjek E 31/50 = 62,0%; total 75/100 = 75,0% | Subjek E **30/50 = 60,0%**; total **74/100 = 74,0%** |
| Paragraf §4.1.4 | "88% versus 62%" | "88% versus **60%**" |
| §4.1.5 (validasi konversi TFLite) | "akurasi 75% pada kedua format" | "akurasi **74%**" |
| Bab 5 kesimpulan butir 3 | "62% pada subjek lainnya" | "**60%**" |
| Bab 5 saran butir 1 | "bervariasi lebar (62–88%)" | "(**60–88%**)" |

Angka yang benar sesuai `metrics_augmid.json`: Subjek D = 88% (44/50),
Subjek E = 60% (30/50), keseluruhan = 74% (74/100).

---

## BAGIAN 1 — Kritik Jujur (Kelemahan yang Paling Mungkin Diserang Penguji)

### K1. Dataset kecil dan timpang
Hanya 5 subjek, dan 73% sekuens data latih berasal dari satu subjek
(Subjek A). Data uji hanya 2 subjek × 50 sekuens = 100 sampel.
**Ini kelemahan paling besar dan paling mudah diserang.**

*Pembelaanmu:* Kelemahan ini tidak disembunyikan — justru diukur,
dilaporkan apa adanya (74%), dianalisis penyebabnya (keragaman subjek,
bukan arsitektur), dan dijadikan saran utama. Protokol subject-wise
adalah kontribusi metodologis: kebanyakan penelitian sejenis melaporkan
random split yang menggelembung. Fokus TA ini adalah sistem end-to-end
yang berjalan real-time di edge device, bukan klaim rekor akurasi.

### K2. Akurasi uji 74% — "kok rendah?"
Penguji mungkin membandingkan dengan paper lain yang klaim >95%.

*Pembelaanmu:* Angka >95% di literatur hampir selalu memakai random
split (data orang yang sama bocor ke latih dan uji). Pada dataset yang
sama, modelmu juga mencapai 94,67% dengan random split — dan kamu justru
yang membongkar bahwa angka itu tidak valid. 74% adalah angka jujur
terhadap pengguna yang benar-benar baru, dan itu justru temuan penting:
generalization gap antar-subjek itu nyata dan besar (20 poin).

### K3. Akurasi validasi 100% — "tidak masuk akal, ada yang salah?"
*Pembelaanmu:* Sudah dijelaskan eksplisit di §4.1.2: data validasi
memang diambil dari sekuens milik subjek latih (satu-satunya data yang
boleh disentuh selain data latih), sehingga 100% wajar. Justru selisih
validasi (100%) vs uji (74%) adalah ukuran langsung kesulitan
generalisasi antar-subjek — itulah yang memang hendak diukur protokol.

### K4. Data uji terkonfondi (subjek × jarak)
Subjek D direkam pada 1,0 m, Subjek E pada 2,5 m. Perbedaan 88% vs 60%
tidak bisa dipisahkan: karena orangnya beda, atau karena jaraknya beda?

*Pembelaanmu:* Ini diakui terang-terangan di §4.1.4 dengan istilah
"terkonfondi" dan sudah dijadikan rencana perluasan dataset di Bab 5.
Bukti tambahan bahwa faktor jarak berpengaruh: Tabel 4.9 (skala fitur
vs jarak) menunjukkan fitur berubah drastis dengan jarak.

### K5. Masih ada false positive (3× perintah salah dalam 15 menit)
*Pembelaanmu:* Sudah dianalisis sampai akar masalahnya di §4.2.5: bukan
klasifikasi gestur yang salah, melainkan pose thumbs-up (enabler) yang
teraktivasi tidak sengaja saat memegang ponsel. Arah perbaikannya sudah
disebutkan (perketat verifikasi pose enabler). 73% gerakan bebas
berhasil ditolak, dan seluruh kegagalan bersifat tercatat dan
teranalisis — bukan dibiarkan.

### K6. "Pengujian fungsional diuji oleh siapa? Objektif tidak?"
Penguji fungsional adalah Subjek A (kontributor data latih = dirimu
sendiri) plus satu pengguna tambahan.

*Pembelaanmu:* Diakui di §4.2.0 (Metodologi). Pengujian fungsional
mengukur rantai end-to-end (gestur → IR → respons TV), bukan akurasi
generalisasi — generalisasi sudah diukur terpisah dan jujur lewat
protokol subject-wise (74%). Untuk menguji rantai sistem, pengguna yang
sudah terbiasa memang yang paling efisien.

### K7. Inkonsistensi kecil yang tersisa (siapkan jawaban, jangan panik)
- **§4.2.5 menyebut "channel up"** padahal §4.2.4 menyebut pemetaan
  uji memakai tombol arah kanan. Jawaban: pengujian false positive
  menggunakan pemetaan rancangan umum (channel up/down sesuai Bab 3),
  sedangkan pengujian fungsional pada TV uji menggunakan kode tombol
  arah karena TV uji (LG 50UR751C0SC) tidak memiliki layanan kanal —
  siaran hanya via aplikasi streaming. Sistem agnostik terhadap fungsi
  tombol: kode IR apa pun bisa direkam dan dipetakan.
- **Waktu inferensi 1,60 ms (Tabel FPS) vs 1,55 ms (fungsional).**
  Jawaban: dua angka dari dua sesi pengukuran berbeda; keduanya dicatat
  apa adanya dari log. Orde besarnya sama (~1,6 ms).

---

## BAGIAN 2 — Penjelasan Istilah/Subbab yang Berpotensi Ditanyakan

### 2.1 "Analisis Akurasi per Kondisi Metadata" (§4.1.4) — INI APA?

**Penjelasan sederhana:** setiap sekuens yang direkam saat pengambilan
data tidak hanya menyimpan angka fitur dan label gestur, tetapi juga
**metadata** = catatan kondisi saat perekaman: siapa subjeknya, jarak
tangan ke kamera, pencahayaan, tangan kiri/kanan, posisi tubuh, dan
kecepatan gerakan. (Metadata ini tercatat otomatis oleh aplikasi web
data collector.)

Subbab ini isinya: **memilah ulang 100 sekuens data uji berdasarkan
metadata tersebut, lalu menghitung akurasi per kelompok** — untuk
melihat apakah ada kondisi tertentu di mana model lebih lemah.

**Temuan yang dilaporkan:** ternyata data uji hanya berisi satu
kombinasi kondisi (pencahayaan normal, tangan kanan, kecepatan normal),
jadi yang bisa dianalisis hanya dua dimensi: subjek dan jarak. Hasilnya
Tabel 4.6: Subjek D (1,0 m) = 88%, Subjek E (2,5 m) = 60%.

**Poin ilmiah pentingnya:** subjek dan jarak **terkonfondi** (lihat
2.2), sehingga kesimpulan tidak dibuat berlebihan — buku dengan jujur
menyatakan penyebabnya tidak bisa dipisahkan dan ini menjadi rencana
perluasan dataset.

**Kalau penguji bertanya "kenapa tidak dipilah per pencahayaan?"**
Jawaban: karena seluruh data uji memang direkam pada pencahayaan normal
— tidak ada variasi untuk dipilah. Ketahanan terhadap pencahayaan
dievaluasi lewat jalur lain, yaitu pengujian langsung di Raspberry Pi
(§4.2.3, Tabel 4.14: terang 88%, normal 100%, gelap 100%).

### 2.2 "Terkonfondi" (confounded)
Dua faktor berubah bersamaan sehingga efeknya tidak bisa dipisahkan
secara statistik. Di sini: subjek dan jarak selalu berpasangan tetap
(D↔1,0 m, E↔2,5 m), jadi kalau akurasi beda, kita tidak tahu itu karena
orangnya atau jaraknya. Solusinya: data uji dengan kombinasi silang
(misal Subjek D direkam di 1,0 m DAN 2,5 m).

### 2.3 Subject-wise split vs random split
- **Random split:** semua sekuens diacak, lalu dibagi 80% latih / 20%
  uji. Masalah: sekuens milik orang yang sama muncul di latih dan uji →
  model "sudah kenal" orangnya → akurasi menggelembung (94,67%).
- **Subject-wise split:** pembagian berdasarkan orang. Subjek A, B, C
  untuk latih; Subjek D, E murni untuk uji. Model belum pernah melihat
  kedua orang itu sama sekali → akurasi 74% adalah ukuran jujur
  performa terhadap pengguna baru.

### 2.4 "Out-of-distribution" (OOD)
Data uji yang karakteristiknya berada di luar pola yang pernah dipelajari
model saat pelatihan. Contoh di buku: gaya gerakan Subjek E berbeda dari
ketiga subjek latih, sehingga banyak gesturnya tidak dikenali (60%).
BUKAN berarti sistem rusak — berarti data latih belum cukup beragam.

### 2.5 "Margin top-2" (0,12)
Selisih antara probabilitas kelas tertinggi dan kelas kedua. Kalau model
ragu (misal swipe_right 0,60 vs swipe_left 0,55 → selisih 0,05), prediksi
ditolak menjadi "unknown". Syaratnya: selisih harus ≥ 0,12. Fungsinya:
menolak prediksi yang "setengah hati".

### 2.6 "Voting 4 dari 7" (jendela stabilisasi)
Sistem menyimpan 7 prediksi frame terakhir. Sebuah label baru dinyatakan
**stabil** dan boleh memicu perintah hanya jika muncul minimal 4 kali
dalam jendela itu. Fungsinya: menekan *flicker* (prediksi yang
berubah-ubah antar frame) agar TV tidak menerima perintah yang
berubah-ubah.

### 2.7 "Cooldown" (0,8 detik)
Jeda minimum antar perintah. Setelah satu perintah terkirim, sistem
mengabaikan pemicuan baru selama 0,8 detik, supaya satu gerakan tidak
memicu perintah berkali-kali. (Catatan: ini sekaligus interval
hold-to-repeat — lihat 2.9.)

### 2.8 "Enabler thumbs-up" + tiga status sistem
Mekanisme pengaman dua tahap:
- **IDLE:** sistem tidak memicu perintah apa pun.
- **AKTIF:** pengguna menahan thumbs-up ±1 detik → mode kontrol menyala.
- **LOCKED:** gestur pertama yang stabil langsung terkunci sebagai
  perintah aktif; selama gestur ditahan, perintah diulang tiap 0,8 s.
Buka kunci: thumbs-up lagi. Otomatis nonaktif jika tangan hilang >1,5 s.
Tujuan: gerakan tangan sehari-hari (garuk kepala, angkat gelas) tidak
mengubah channel/volume TV.

### 2.9 "Hold-to-repeat"
Selama gestur ditahan di depan kamera (status LOCKED), perintah yang
sama dikirim berulang setiap 0,8 detik — misalnya menaikkan volume 5
tingkat tanpa mengulang gerakan 5 kali. *Temuan jujur:* kadang 2–3
perintah terkirim padahal maksudnya satu, karena 0,8 s lebih cepat dari
reaksi pengguna menurunkan tangan → sudah masuk saran Bab 5 (tambah
jeda grace 1,5–2,0 s sebelum pengulangan pertama).

### 2.10 "P95" (persentil ke-95)
95% pengukuran nilainya di bawah angka ini. Contoh: trigger latency
rata-rata 3,4 ms, P95 3,78 ms → 95% perintah dieksekusi < 3,78 ms.
Lebih informatif daripada rata-rata saja karena menunjukkan batas
"kejadian buruk yang masih umum".

### 2.11 "Z-score" (dipakai di §4.2.4 sensitivitas jarak)
Ukuran seberapa jauh sebuah nilai dari rata-rata distribusi, dalam satuan
standar deviasi. Z-score 3–14 pada fitur jarak dekat artinya nilai fitur
3 sampai 14 standar deviasi di atas rata-rata data latih — jauh di luar
kewajaran, bukti kuat bahwa tangan terlalu dekat ke kamera.

### 2.12 "Kuantisasi" / kenapa TFLite?
Model dilatih di laptop (format .keras, 491 KB), lalu dikonversi ke
TensorFlow Lite (313 KB) agar ringan dimuat dan dijalankan di Raspberry
Pi. Validasi: selisih probabilitas maksimum kedua format hanya
2,98×10⁻⁷ dan prediksi kelas identik pada 100 sampel uji (akurasi sama
74%) → konversi tidak merusak model. (Catatan: buku memakai TFLite
float biasa tanpa kuantisasi int8 — kalau ditanya "sudah dikuantisasi?"
jawab jujur: konversi ke TFLite float32; kuantisasi lebih lanjut adalah
pengembangan lanjutan.)

### 2.13 "Thermal throttling 0x0"
Status dari perintah `vcgencmd get_throttled` di Raspberry Pi.
`0x0` = tidak ada penurunan kecepatan CPU karena panas maupun
tegangan rendah. Selama pengujian 15 menit, suhu rata-rata 43,3°C
(maks 53,0°C) dan status selalu 0x0 → sistem stabil tanpa pendingin
aktif.

### 2.14 "Penolakan pasif" (passive rejection)
Pola kegagalan yang AMAN: gestur tidak dikenali → jatuh ke kelas
no_gesture → tidak ada perintah terkirim. Lawannya: kesalahan aktif
(gestur A dikenali sebagai gestur B → perintah salah terkirim). Seluruh
kegagalan pada pengujian variasi kondisi dan fungsional bersifat
penolakan pasif — pengguna tinggal mengulang gerakan, bukan membatalkan
perintah yang salah.

### 2.15 "Early stopping: patience 15 vs epoch 31 vs epoch terbaik 16"
- patience 15 = aturan: berhenti jika val_loss tidak membaik selama 15
  epoch berturut-turut.
- Epoch terbaik = 16 (val_loss terendah 0,0393).
- Epoch berhenti = 31 (= 16 + 15 epoch tanpa perbaikan).
- Karena `restore best weights`, bobot model final = bobot epoch 16.

### 2.16 Macro vs weighted average (Tabel 4.4)
- **Macro:** rata-rata metrik per kelas tanpa mempedulikan jumlah
  sampel per kelas (tiap kelas berbobot sama).
- **Weighted:** rata-rata berbobot jumlah sampel per kelas.
- Di tabelmu keduanya sama (0,77/0,74/0,74) karena tiap kelas kebetulan
  punya jumlah sampel sama (20 per kelas) — kalau ditanya, itu jawabannya.

---

## BAGIAN 3 — Simulasi Tanya-Jawab

### A. Konsep dan Teori

**Q1. Kenapa pakai LSTM, bukan CNN atau Transformer?**
Gestur yang dikenali adalah gestur **dinamis** — maknanya ada pada urutan
perubahan posisi tangan antar waktu, bukan pada satu gambar. CNN kuat di
fitur spasial (satu frame) tetapi lemah memodelkan urutan temporal.
LSTM memang dirancang untuk data sekuensial: tiga gate (forget, input,
output) mengatur informasi mana yang disimpan/dibuang dari langkah
waktu sebelumnya. Transformer berpotensi lebih akurat tetapi jauh lebih
berat secara komputasi dan haus data — tidak cocok untuk target Raspberry
Pi dengan dataset ratusan sekuens. LSTM 2 lapis (38.213 parameter)
terbukti inferensinya hanya 1,60 ms di Raspberry Pi.

**Q2. Apa itu 31 fitur? Kenapa bukan koordinat mentah landmark?**
MediaPipe menghasilkan 21 landmark (x, y, z) per tangan = 63 angka mentah
per frame. Dari situ diekstraksi 31 fitur yang lebih bermakna dan lebih
ringkas: jarak antar-titik kunci (misal ujung jari ke pergelangan),
sudut antar-segmen jari, dan fitur turunan lain yang dirancang agar
robust terhadap posisi. Fitur rekayasa ini lebih informatif daripada
koordinat mentah dan mengurangi beban model. (Detail per fitur ada di
Tabel 3.x komposisi fitur.)

**Q3. Kenapa panjang sekuens 30 frame?**
Gestur dinamis butuh konteks waktu. Pada ~30 FPS kamera, 30 frame ≈
1 detik — cukup untuk menangkap satu gerakan swipe/rotate dari awal
sampai akhir. Terlalu pendek → gerakan terpotong; terlalu panjang →
latensi pengisian buffer bertambah dan memori bertambah. 30 frame adalah
titik seimbang; di lapangan (~16,5 FPS) buffer penuh dalam ±1,8 detik.

**Q4. Apa fungsi tiga gate LSTM?**
- **Forget gate:** memutuskan informasi lama mana yang dibuang
  (sigmoid 0–1 per elemen cell state).
- **Input gate:** memutuskan informasi baru mana yang disimpan.
- **Output gate:** memutuskan bagian cell state mana yang dikeluarkan
  sebagai hidden state.
Persamaannya ada di §2.4 (2.1–2.6).

### B. Dataset

**Q5. Lima subjek cukup?**
Untuk membangun dan memvalidasi sistem end-to-end: cukup (tujuan utama
tercapai). Untuk klaim generalisasi luas: belum — dan buku mengakui ini
secara eksplisit: 73% data latih dari satu subjek, akurasi antar-subjek
uji bervariasi 60–88%, dan perluasan keragaman subjek adalah saran
prioritas pertama di Bab 5. Yang penting: keterbatasan ini **diukur,
dilaporkan jujur, dan dianalisis penyebabnya**, bukan ditutupi angka
menggelembung.

**Q6. Augmentasi itu apa dan kenapa perlu?**
Membuat variasi sintetis dari sekuens asli: noise injection (menambah
derau kecil pada fitur), time-warping (mempercepat/memperlambat gerakan),
penskalaan amplitudo (memperbesar/memperkecil rentang gerakan). Data
latih efektif menjadi 2× lipat (552 → 1.104 sekuens). Tujuannya: model
terbiasa dengan variasi gerakan yang tidak persis sama dengan rekaman,
sehingga tidak sekadar menghafal. Terbukti menaikkan akurasi uji dari
69% (tanpa apa-apa) menjadi 74% (dengan augmentasi + regularisasi
sedang).

**Q7. Bagaimana etika pengambilan data subjek?**
Seluruh subjek adalah relawan yang mengetahui tujuan dan menyetujui.
Sistem hanya menyimpan fitur numerik landmark + metadata, bukan video
mentah. Satu foto contoh per sesi disimpan hanya sebagai dokumentasi
dengan sepengetahuan subjek. (§3.2.1)

### C. Model dan Pelatihan

**Q8. Kenapa arsitekturnya LSTM 64→32? Kenapa tidak lebih besar?**
Sudah diuji empiris (Tabel 4.5): varian "regularisasi kuat" memakai
arsitektur lebih kecil (32→16) dan hasilnya justru underfit (uji tetap
69%). Varian 64→32 dengan regularisasi sedang memberi akurasi uji
tertinggi (74%). Model yang lebih besar tidak dicoba karena bottleneck
sistem bukan di kapasitas model — inferensi sudah 1,60 ms, masalahnya di
keragaman data. Kesimpulan Bab 4: plafon performa di sisi arsitektur
sudah tercapai.

**Q9. Apa beda dropout dan L2?**
Keduanya regularisasi, cara kerjanya beda. Dropout mematikan sebagian
neuron secara acak saat pelatihan (dipakai 0,4; 0,4; 0,3 di tiga titik)
sehingga model tidak bergantung pada neuron tertentu. L2 penalty
menambahkan hukuman sebanding kuadrat bobot ke fungsi loss
(1×10⁻⁴), sehingga bobot tetap kecil dan model lebih "halus".

**Q10. Apa itu categorical cross-entropy?**
Fungsi loss standar untuk klasifikasi multi-kelas: mengukur selisih
antara distribusi probabilitas prediksi (softmax) dan label sebenarnya
(one-hot). Semakin yakin model pada kelas yang benar, semakin kecil
loss-nya.

### D. Evaluasi dan Angka

**Q11. Di seminar proposal katanya 94,67%, sekarang 74%. Mana yang benar?**
Keduanya angka asli, tapi dari protokol berbeda. 94,67% diperoleh dengan
random split — yang kemudian dibuktikan menggelembung karena kebocoran
antar-subjek. Setelah proposal, evaluasi diperbaiki ke subject-wise dan
hasil jujurnya 74%. Perubahan ini justru inti kontribusi metodologis TA
ini, dan dibahas tuntas di §4.1.3 (Tabel 4.5).

**Q12. Kenapa akurasi real-time bisa 100% padahal uji subject-wise 74%?**
Karena subjeknya beda. Pengujian real-time 100% (60 percobaan) dilakukan
oleh pengguna yang sudah dikenal model (Subjek A) pada jarak valid —
mengukur keandalan sistem pada kondisi ideal. Angka 74% mengukur
generalisasi ke orang baru. Keduanya menjawab pertanyaan berbeda dan
buku menegaskan ini eksplisit (§4.2.1: "angka ini tidak dapat
digeneralisasi ke pengguna baru").

**Q13. swipe_right recall cuma 0,50 — kenapa?**
Dari confusion matrix: 8 dari 20 sekuens swipe_right subjek uji
terbaca sebagai no_gesture. swipe_right adalah gestur paling rentan —
konsisten di tiga pengujian berbeda (offline: recall 0,50; variasi
kondisi: satu-satunya gestur yang gagal; fungsional: 9/10). Penyebab:
pola gerakannya paling mirip "diam" bagi model saat keyakinan turun
(silau, jarak dekat). Sifat gagalnya penolakan pasif → aman.

**Q14. no_gesture precision cuma 0,52 — artinya apa?**
Dari semua yang diprediksi no_gesture, hanya 52% yang benar no_gesture —
banyak gestur asli subjek asing ikut tertampung ke kelas ini. Ini
konsekuensi desain yang disengaja: kelas no_gesture menjadi "tempat
aman" untuk prediksi ragu. Trade-off: false positive perintah ditekan,
tapi sebagian gestur valid tertolak.

**Q15. FPS 16,5 — padahal kamera 30 FPS, ke mana sisanya?**
Kamera memang menyuplai 30,0 FPS (terukur baseline). Pipeline mengolah
tiap frame: MediaPipe Hands (paling berat), ekstraksi fitur, inferensi
TFLite (1,60 ms), overlay visual. Hasilnya throughput bersih 16,5 FPS
saat tangan terdeteksi — overhead pipeline ±45%. Bottleneck sudah
teridentifikasi: deteksi landmark MediaPipe, BUKAN model LSTM.

**Q16. "Real-time" itu definisimu apa?**
Target yang ditetapkan: minimum 15 FPS agar gestur dinamis tetap
tertangkap utuh dalam buffer 30 frame dan respons terasa langsung.
Sistem mencapai 16,5 FPS → memenuhi target. Latensi proses per perintah
hanya 3,4 ms (P95 3,78 ms); latensi yang terasa pengguna (1–2 detik)
berasal dari pengisian buffer + voting, dan itu konsekuensi rancangan
yang memprioritaskan anti-salah-picu.

### E. Sistem dan Implementasi

**Q17. Kenapa pakai infrared, bukan Bluetooth/WiFi/MQTT?**
Targetnya televisi apa adanya: TV yang sudah ada di rumah menerima
perintah lewat IR — tidak perlu pairing, tidak perlu TV pintar, tidak
perlu aplikasi. Sistem merekam kode IR dari remote asli (LG AKB76043507)
lalu memancarkannya ulang via modul IR transmitter di GPIO 17. Ini
membuat solusi bersifat universal: kode tombol apa pun dari remote apa
pun bisa direkam dan dipetakan.

**Q18. Kenapa Raspberry Pi? Kenapa tidak cloud?**
Edge computing: seluruh pemrosesan lokal di perangkat → (1) tidak butuh
internet, (2) tidak ada latensi jaringan, (3) privasi terjaga karena
video tidak pernah meninggalkan perangkat, (4) murah dan daya rendah.
Terbukti layak: CPU rata-rata baru 19,5%, RAM 460,9 MB, suhu 43,3°C,
tanpa throttling — masih banyak ruang.

**Q19. Kenapa swipe pakai tombol arah, bukan channel up/down?**
Di rancangan (Bab 3), pemetaan generiknya memang channel up/down.
Saat pengujian, TV uji (LG 50UR751C0SC, webOS) tidak punya layanan
kanal — siaran hanya via aplikasi streaming — sehingga kode yang
dipetakan adalah tombol arah kanan/kiri, yang terbukti berfungsi
(navigasi fokus antarmuka). Ini sekaligus mendemonstrasikan sifat
agnostik sistem: fungsi tombol apa pun bisa dipetakan tanpa mengubah
perangkat lunak.

**Q20. Apa yang terjadi kalau tangan hilang di tengah gestur?**
Seluruh buffer sekuens dan prediksi direset; klasifikasi baru mulai
lagi setelah tangan terdeteksi konsisten. Jika tangan hilang >1,5 detik
saat mode kontrol aktif, kunci otomatis terlepas dan sistem kembali
IDLE. Ini mencegah perintah "nyangkut".

### F. Kejujuran dan Keterbatasan

**Q21. Apa kelemahan terbesar sistemmu?**
(1) Generalisasi antar-subjek (74%) yang berakar pada keragaman data
latih; (2) ketergantungan pada rentang jarak 1,0–2,5 m — di luar itu
fitur berubah skala dan model bisa salah dengan keyakinan tinggi (ini
bahaya karena confidence threshold tidak bisa menolaknya); (3) pose
enabler thumbs-up masih permisif terhadap tangan yang menggenggam objek
(3 false positive per 15 menit). Ketiganya punya arah solusi yang jelas
di Bab 5.

**Q22. Kalau kamu punya waktu 6 bulan lagi, apa yang dikerjakan duluan?**
Perluasan dataset multi-subjek dengan kombinasi kondisi silang
(subjek × jarak × pencahayaan), karena semua analisis menunjuk itu
bottleneck utama — bukan arsitektur, bukan optimasi model.

**Q23. Apa kontribusi penelitianmu?**
(1) Sistem kontrol TV gestur dinamis end-to-end yang berjalan real-time
di Raspberry Pi (16,5 FPS, inferensi 1,60 ms) dengan mekanisme pengaman
berlapis (enabler thumbs-up, voting, cooldown); (2) bukti empiris
generalization gap antar-subjek pada HGR (94,67% random vs 74%
subject-wise pada model dan data yang sama); (3) analisis penyebab
kegagalan yang terlacak (skala fitur vs jarak, pola penolakan pasif).

---

## BAGIAN 4 — Cheat Sheet Angka Final (hafalkan)

| Angka | Nilai | Konteks |
|---|---|---|
| Akurasi uji subject-wise | **74%** (74/100) | D: 88% (44/50), E: 60% (30/50) |
| Akurasi random split | 94,67% | Menggelembung — pembanding saja |
| Akurasi latih / validasi | 98,37% / 100% | Validasi 100% wajar (dari subjek latih) |
| Epoch | terbaik **16**, berhenti **31**, patience **15** | monitor val_loss |
| Parameter model | **38.213** | LSTM 64→32 + dropout 3 titik |
| Ukuran model | .keras 491 KB → .tflite 313 KB | Selisih probabilitas ≤ 2,98×10⁻⁷ |
| Inferensi TFLite | **1,60 ms** (P95 1,80) | Di fungsional tercatat 1,55 ms |
| Trigger latency | **3,4 ms** (P95 3,78 ms) | Internal, tanpa IR |
| Pengiriman IR | ±60 ms | Per perintah |
| FPS pipeline | **16,5** aktif; 7–11 idle; kamera 30,0 | Bottleneck: MediaPipe |
| Beban | CPU 19,5% / RAM 460,9 MB / suhu 43,3°C | Throttled selalu 0x0 |
| Real-time (pengguna dikenal) | 100% (60 percobaan) | Jangan digeneralisasi |
| Fungsional end-to-end | **97,5% (39/40)** | Gagal 1×: swipe_right → no_gesture |
| Variasi kondisi | terang 88, normal 100, gelap 100, dekat 96, sedang 100, jauh 100 | Semua %, 25 percobaan/kondisi |
| False positive | 11 pemicuan/15 mnt: 8 ditolak (73%), 3 lolos (27%) | Akar: enabler permisif saat genggam objek |
| Rentang jarak valid | **1,0–2,5 m** | Batasan masalah |
| Dataset | 5 subjek; latih 552→1.104 sekuens; uji 100 | 73% dari Subjek A |
| Ambang keyakinan | 0,70 (no_gesture) s.d. 0,85 (swipe_left) | + margin top-2 0,12 |
| Voting | 4 dari 7 frame | Cooldown 0,8 s |
| TV uji | LG 50UR751C0SC (webOS 23) | Remote AKB76043507 |

---

## Tips Terakhir

1. **Jangan pernah mengutip 94,67% sebagai hasil** kecuali untuk
   menjelaskan kenapa ia tidak valid.
2. Kalau tidak tahu jawaban, jangan mengarang — katakan "itu di luar
   cakupan penelitian ini, dan menjadi arah pengembangan" lalu arahkan
   ke saran Bab 5 yang relevan.
3. Semua angka di buku sudah bisa ditelusuri ke data mentah
   (`result/baseline_laptop/metrics_augmid.json`, log CSV pengujian) —
   kalau ditanya "ini datanya dari mana?", jawab dengan percaya diri.
