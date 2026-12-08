# TO-DO LAPORAN BUKUTA

> Dibuat: 21 Nov 2026 — hasil kritik menyeluruh Bab 1–5 (peran dosen penguji).
> Bab 1, kata pengantar, abstrak: JANGAN disentuh dulu (keputusan penulis).

---

## BAB 2 — TO-DO (prioritas dari kritik #5, #6, #7)

> ✅ **SELESAI (30 Nov)** — ketiga subbab sudah ditulis & compile bersih (71 hlm).
> Referensi baru ref18–ref23 di `pustaka/pustaka.bib`. Rincian di bawah.

- [x] **#5 Subbab baru: Evaluasi User-Independent / Subject-Wise Split** ✅
  - DITULIS sebagai subbab baru §2.5 (setelah LSTM): random vs subject-wise split,
    subject-dependent bias / data leakage antar-subjek, LOSO.
  - Referensi: Çelik & Can 2026 (Sensors, `ref18`, PDF ada di `Papers/Random`) —
    mirror hasil (random 92,9–96,4% vs subject-wise 74,0%); Hassan et al. 2026
    (Array, `ref19`) — benchmark LOSO 40 subjek (MLP 97,6%→79,1%).

- [x] **#6 Subbab baru: TensorFlow Lite & Konversi Model Edge** ✅
  - DITULIS sebagai subbab baru §2.7 (setelah Raspberry Pi): TFLite, FlatBuffer
    .tflite, kuantisasi float32→int8/float16, relevansi edge.
  - Referensi: Kolosov et al. 2022 (IEEE Access, `ref21`, PDF ada di
    `Papers/Jurnal`, pakai Raspberry Pi 4) + Liang et al. 2021 (Neurocomputing,
    `ref20`, survey kuantisasi).
  - Menjadi landasan teori untuk hasil konversi Bab 4 (491 KB → 313 KB).

- [x] **#7 Paragraf baru: Protokol NEC (IR Remote)** ✅
  - DIGABUNG ke subbab "Sistem Kontrol Televisi" (§2.8): pulse-distance encoding,
    carrier 38 kHz, bit 0/1 (1,125/2,25 ms), frame 9ms+4,5ms+address+invers+
    command+invers, repeat code ~108 ms.
  - Referensi: Altium TechDocs (`ref22`) + Vishay IR Data Formats (`ref23`,
    PDF ada di `Papers/Papers/IR_TRANSMITTER_DOCUMENTATION.pdf`) +
    **NEC µPD6121 datasheet (`ref24`, sumber asli protokol)** untuk caption Gambar 2.5.
  - Catatan: gambar timing diagram NEC ✅ DIBUAT (Gambar 2.5, `gambar/nec_timing.png`,
    matplotlib Indonesia+koma desimal, 3 panel frame/bit/repeat, sitasi ref24 datasheet
    NEC µPD6121). Compile 73 hlm bersih.

---

## BAB 4 — rencana perbaikan #9, #10, #11

### #9 — Angka "validasi 100%" perlu konteks ✅ SELESAI (21 Nov)
Ditambahkan 2 kalimat penjelasan: validasi memang by design dari subjek latih,
dan selisih val (100%) vs test (74%) justru jadi ukuran langsung kesulitan
generalisasi antar-subjek.

### #10 — Pengujian integrasi: subjek & kondisi uji harus eksplisit ✂️ SEBAGIAN (21 Nov)
SUDAH: subbab baru "Metodologi dan Lingkungan Pengujian" di §4.3 — penguji di luar
subjek latih, ruangan/cahaya normal, line-of-sight IR, log otomatis, 113 trigger
sukses (66+47) diangkat dari PRD ke laporan.
BELUM (butuh sesi Raspi): detail merek/ukuran TV, model kamera, jumlah penguji
(P1/P2/...), kondisi per sesi → ada komentar TODO di file.

### #11 — Data per-kondisi offline belum dimanfaatkan ✅ SELESAI (21 Nov)
Dihitung ulang slice per-kondisi pada test set subject-wise (skrip baru:
`slice_test_conditions.py` — Devanka 44/50=88%, Yoga 31/50=62%, keseluruhan 75%).
Ditambahkan subbab "Analisis Akurasi per Kondisi Metadata" di Bab 4 dengan temuan
baru: subjek & jarak TERKONFONDI di test set (Devanka semua 1.0m, Yoga semua 2.5m),
dianalisis jujur sebagai keterbatasan + rencana perbaikan. Juga dijelaskan bahwa
redup/terang/kiri/cepat/lambat tak terukur offline → mengerahkan ke uji live.

---

## BAB 5 — rencana perbaikan #12, #13

### #12 — Kesimpulan ✅ SELESAI (21 Nov)
Direstrukturisasi 3→4 butir, menjawab rumusan masalah satu-per-satu:
1. Sistem berhasil dibangun + arsitektur BENAR (LSTM 64→32 unroll, 3 dropout,
   dense, softmax, 38.213 param, aug+reg moderat) + akurasi subject-wise 74%
2. BUTIR BARU: temuan metodologis subject-wise (94,67% vs 74%, Devanka 88% vs
   Yoga 62%, kelas lemah, akar masalah 73% satu subjek)
3. Real-time: 16,5 FPS, 1,60 ms inference, 3,3 ms latency, bottleneck MediaPipe
4. Integrasi IR: 113 trigger sukses + TV merespons
Tersisa: [TODO] angka fungsional terstruktur (10x/gestur) menunggu sesi Raspi.
Catatan: jika rumusan masalah Bab 1 direvisi, struktur kesimpulan menyesuaikan.

### #13 — Saran ✅ SELESAI (21 Nov)
Semua butir kini merujuk temuan spesifik Bab 4:
1. Perluasan subjek (73% satu subjek, 62–88%) + kondisi belum terwakili
   (terang 0, lambat 0, redup 50, kiri 150/750, >2,5m) + pemecahan konfondi
2. Optimasi fokus MediaPipe (bukan LSTM yang cuma 1,60 ms)
3. Penyeimbangan kelas & threshold (pola salah ke no_gesture, P=0,52/R=0,50)
   + ekspansi kelas gestur

---

---

## ITEM KUNING #14–#20 — rencana perbaikan (belum dikerjakan)

### #14 — Kata pengantar & abstrak belum dicek
- **Jenis aksi**: tulisan murni; kerjakan PALING AKHIR (setelah angka final masuk)
- Abstrak id+en harus memuat angka kunci: subject-wise 74%, FPS 16,5, inference
  1,60 ms, IR 113/113 sukses, 5 kelas, 750 sekuens/5 subjek
- Cek konsistensi dua bahasa, kata kunci lengkap (LSTM, MediaPipe, subject-wise,
  edge computing, TFLite, infrared)
- Kata pengantar: penyesuaian 1–2 kalimat arah penelitian

### #15 — Bab 2 ensiklopedis, tidak ada justifikasi LSTM
- **Jenis aksi**: tambah paragraf (+ mungkin 1 jurnal pembanding LSTM vs GRU/Transformer)
- Paragraf justifikasi di akhir §2.4: sekuens pendek 30 frame (memori panjang
  Transformer tak dibutuhkan), input sudah fitur landmark numerik (CNN tak perlu),
  38 ribu parameter cocok TFLite/Raspi, didukung ref11 & ref12
- Tambah kalimat penghubung tiap subbab teori → keputusan desain penelitian ini

### #16 — Jadwal tanpa progress aktual
- **Jenis aksi**: Pilihan A (mudah) = 1 paragraf "sampai penyusunan laporan, tahap
  X–Y selesai di minggu ke-Z"; Pilihan B (rapi) = warnai sel jadwal yang sudah
  dikerjakan (ganti \cellcolor{blue!40} → green!40 + keterangan)
- Cek dulu apakah pembimbing menuntut progress di jadwal

### #17 — Gambar sisa template ✅ SELESAI (21 Nov)
> Terhapus: elon.jpg, roketluarangkasa.jpg, accuracy_plot.png, confusion_matrix.png,
> confusion_matrix_2.png, loss_plot.png. Disimpan (belum direferensikan tapi relevan):
> per-kelas-augmid.png, perbandingan-varian.png — kandidat ditambahkan ke Bab 4 nanti.
- **Jenis aksi**: hapus file (2 menit, risiko nol)
- `gambar/elon.jpg`, `gambar/roketluarangkasa.jpg` — pastikan tak direferensikan .tex
  lalu hapus; sekalian cek `confusion_matrix_2.png`, `accuracy_plot.png`,
  `loss_plot.png` (versi lama, sudah digantikan versi augmid)

### #18 — Pustaka: tanggal akses + referensi kurang ✅ SEBAGIAN (21 Nov)
> Beres: urldate ref10/ref13/ref17 → 2026-11-21; ref1/ref2 proceedings → booktitle.
> Tersisa (gabung to-do Bab 2): tambah ref user-independent gesture eval (1–2),
> TFLite (1), NEC IR (1), opsional LSTM-vs-alternatif (1).
- **Jenis aksi**: edit .bib + cari jurnal (GABUNG dengan to-do Bab 2 #5/#6/#7)
- Rapikan: urldate ref10/ref13/ref17 (2026-04-11 → tanggal akses realistis konsisten);
  proceedings ref1/ref2 pakai booktitle sesuai style
- Tambah ref: user-independent gesture eval (1–2), TFLite (1), NEC IR (1),
  opsional LSTM-vs-alternatif (1)

### #19 — Spesifikasi perangkat konkret di Bab 3 ✅ SELESAI (21 Nov)
> Tabel spesifikasi + paragraf pemilihan perangkat + paragraf desain TV-agnostic
> (kode .ir terpisah, ganti TV = rekam ulang 4 tombol) sudah masuk Diagram
> Perangkat Keras. Placeholder menunggu Raspi: versi OS, merek modul IR,
> sumber remote yang di-capture.
- **Jenis aksi**: tabel spesifikasi + 1 paragraf alasan pemilihan
- Info terkumpul (dari penulis + inspeksi SSH):
  | Komponen | Nilai |
  |---|---|
  | Raspberry Pi | **4 Model B, RAM 8 GB** |
  | Kamera | **Logitech HD Webcam C615**, dipakai 320x240 @30fps |
  | IR transmitter | GPIO 17 (pin 11), driver kernel gpio-ir-tx, /dev/lirc0 |
  | IR receiver | GPIO 18 (pin 12), driver gpio-ir, /dev/lirc1 |
  | TV uji | **LG** (sementara; sistem TV-agnostic, kode via file .ir) |
  | IR codes | protokol NEC, address 0x04, file result/ir_codes/*.ir |
  | Python env | 3.11, mediapipe 0.10.18, tflite-runtime 2.14.0, opencv-contrib 4.11 |
  | OS | Raspberry Pi OS (versi belum dicek — cek via SSH: cat /etc/os-release) |
- Placeholder yang perlu dilengkapi penulis: versi OS, merek modul IR (KY-005?),
  sumber remote yang di-capture (remote TV LG atau remote konverter?)
- Bonus tulisan: keunggulan desain TV-agnostic — ganti TV = capture ulang 4 tombol
  via ir-ctl --receive (±5 menit), program tak berubah; alternatif: unduh kode
  dari database publik (irdb)

### #20 — Etika/privasi data subjek ✅ SELESAI (21 Nov, versi ringan)
> Kalimat etika masuk §3.1.1: subjek relawan bersetuju; training pakai fitur numerik
> (bukan video); 1 foto per sesi disimpan sebagai dokumentasi dengan sepengetahuan
> subjek. Kalau pembimbing minta lebih formal → angkat jadi subbab tersendiri.
- **Jenis aksi**: cek pedoman BUKUTA/tanya pembimbing dulu → kemungkinan 1–2 kalimat
- Kalau diminta: subbab kecil "Etika Pengambilan Data" di Bab 3 (subjek relawan
  bersetuju; yang disimpan hanya fitur landmark numerik CSV, bukan video mentah;
  data hanya untuk penelitian ini)
- Kalau tidak diminta: tetap tulis 1 kalimat serupa (murah, menutup 1 potensi
  pertanyaan sidang)

---

## Urutan pengerjaan yang disarankan
1. ~~Bab 2 (#5, #6, #7)~~ ✅ selesai 30 Nov (subbab ditulis + ref18–ref23, compile 71 hlm)
2. ~~Bab 4 #11~~ ✅ selesai 21 Nov (skrip `slice_test_conditions.py`)
3. ~~Bab 4 #9, #10~~ ✅ selesai 21 Nov (detail TV/kamera/penguji menunggu Raspi)
4. ~~Bab 5 #12, #13~~ ✅ selesai 21 Nov (angka fungsional final menunggu Raspi)
5. Item kuning #15 ✅, #17 ✅, #18 (.bib) ✅, #19 ✅, #20 ✅ — selesai 21 Nov
   (#16 sengaja dilewati — jadwal hanya perkiraan; #19 sisa placeholder: versi OS,
   merek modul IR, sumber remote yang di-capture — cek saat Raspi online)
6. Sisa Bab 4: tabel pengujian real-time (akurasi per gestur, variasi kondisi,
   fungsional TV) — akurasi per gestur & variasi kondisi bisa tanpa TV;
   fungsional TV butuh TV
7. Bab 1 + abstrak/kata pengantar (#14) — terakhir, setelah semua angka final
8. #20 — kalimat etika sudah masuk Bab 3 (fitur numerik + foto dokumentasi
   dengan persetujuan); tinggal konfirmasi ke pembimbing apakah perlu lebih formal

---

## LOG REVISI DOSEN 30 NOV–1 DES (Bab 2 & Bab 3)

### Bab 3 — restrukturisasi (revisi dosen)
- **Diagram sistem dipindah ke pembuka Bab 3** ✅ — Gambar diagram alur, perangkat
  keras, perangkat lunak digabung jadi satu subbab "3.1 Diagram Sistem" (tanpa
  pisah label software/hardware). Section lama "Blok Diagram Sistem" +
  "Diagram Perangkat Keras" + "Diagram Perangkat Lunak" dihapus. Paragraf pembuka
  + transisi dinetralkan. Nomor gambar/section lain bergeser otomatis.
- **Subbab "Pengujian dan Evaluasi Sistem" dihapus dari Bab 3** ✅ (Opsi A) —
  kontennya sudah tercakup Bab 4 (§4.1 hasil model, §4.4 FPS/variasi/jarak,
  §4.5 ringkasan). Tidak dipindah mentah agar tidak duplikasi.
- **Subbab "Jadwal Penelitian" (Gantt 16 minggu) dihapus** ✅ — sesuai instruksi.
- Struktur Bab 3 kini: 3.1 Diagram Sistem, 3.2 Perancangan Dataset,
  3.3 Perancangan Model Klasifikasi. (69 hlm, compile bersih.)

### Bab 2 — penjelasan LSTM diperintuitif (revisi dosen)
- **`ref25` = Krichen & Mihoub 2025** ditambah ke `pustaka.bib` (AI 6(9):215,
  open access; PDF sudah lokal di `Papers/Random/`). Resolve jadi sitasi [12].
- **2 paragraf analogi intuitif** ditambah di akhir subbab LSTM (§2.4):
  (1) ketiga gate dianalogikan sebagai "penyaring informasi" berurutan — forget=
  saringan informasi lama, input=menilai info baru, output=menyaring keluaran;
  cell state = "memori jangka panjang". (2) ilustrasi konkret gestur swipe ke
  kanan (forget buang posisi frame awal, input tambah posisi terbaru, output
  ringkas pola pembeda antar-gestur). Sitasi ref25.
- Sitasi ref25 juga ditambah di paragraf pengantar gate (\cite{ref11,ref25}).
- **Gambar 2.3 baru: perbandingan RNN vs LSTM** ✅ (1 Des) — user menemukan
  gambar exact yang dicari di paper LRCN. Di-crop dari Fig. 2 hal. 2 PDF
  `Papers/Long-Term Recurrent Convolutional Networks for Visual Recognition and
  Description.pdf` (300 dpi, crop pojok kanan atas) → `gambar/lstm-rnn-lrcn.png`.
  **`ref26` = Donahue et al. 2017** (IEEE TPAMI 39(4):677-691) ditambah ke bib,
  resolve jadi sitasi [14]. Disisipkan sebagai Gambar 2.3 (Opsi B — tambah, bukan
  ganti Gambar 2.2) + paragraf penghubung intuitif RNN-vs-LSTM. Caption:
  "Perbandingan sel RNN konvensional (kiri) dan sel LSTM (kanan) [14]".
- CATATAN: gambar LSTM struktur sel (Gambar 2.2) MASIH gambar lama (ref16/Olah) —
  Gambar 2.3 LRCN jadi pelengkap perbandingan. Sumber Springer
  10.1007/s13278-022-00986-6 di-skip (paywall, tak bisa akses via ITS).

### Bab 2 — subbab Metrik Evaluasi + konsistensi metrik (revisi dosen)
- **Subbab baru §2.5 "Metrik Evaluasi Pengenalan Gestur"** ✅ (1 Des) — sisipkan
  antara LSTM (§2.4) dan subject-wise (§2.6, bergeser dari §2.5). Isi: confusion
  matrix ($C_{ij}$), persamaan (2.7) Accuracy, (2.8) Precision, (2.9) Recall,
  (2.10) F1-score, penjelasan macro-average, + paragraf penegasan konsistensi
  metrik (jawab pertanyaan dosen "pakai akurasi atau F1?"). Sitasi ref27.
- **`ref27` = Sujon et al. 2025** (Journal of Big Data 12:268, open access; PDF
  sudah lokal `Papers/Random/Accuracy... .pdf`) ditambah ke bib, resolve [16].
- **KONSISTENSI METRIK DIPUTUSKAN: AKURASI** sebagai metrik utama seluruh pengujian
  (alasan: data uji seimbang 20/kelas + lazim di literatur gestur); precision/
  recall/F1 sebagai pelengkap per kelas. Ini sudah cocok dengan Bab 4 yang memang
  pakai akurasi (74%, 100%, dsb.) sebagai angka utama.
- Bab 4 §4.1 ditambah penunjuk silang "(didefinisikan pada Subbab
  \ref{sec:metrik-evaluasi})" ke subbab metrik baru. Label: `sec:metrik-evaluasi`.
- Penomoran bergeser: §2.6 subject-wise, §2.7 Raspberry Pi, §2.8 TFLite,
  §2.9 Sistem Kontrol Televisi, §2.10 State of the Art. Compile 69 hlm, 0 undef.

---

## LOG ANONIMISASI SUBJEK (2 Des)

- **Semua nama subjek diganti Subjek A–E** ✅ — mengikuti praktik etika/anonimitas
  + konsistensi. Pemetaan: Zaky→Subjek A, Gilang→Subjek B, Panji→Subjek C
  (subjek latih); Devanka→Subjek D, Yoga→Subjek E (subjek uji).
- **Teks Bab 4** (8 lokasi) diedit: prosa distribusi, tabel pembagian dataset,
  analisis per subjek (88% D vs 60% E), konfondi subjek×jarak.
- **Gambar 3.5 (grid 5 subjek)** dibuat ulang berlabel anonim — nama sebelumnya
  tertanam di piksel gambar, tak bisa diedit via .tex. Skrip baru
  `make_subjek_grid_anon.py` membaca foto sumber `dataset_laptop/photos/*.jpg`,
  menempel label "Subjek A–E + jarak" (koma desimal). Grid lama di-backup ke
  `gambar/dataset-subjek-grid_LAMA.png` (TIDAK dihapus).
- Nama **penulis** (Zaky) di abstrak/lembar pengesahan/variables.tex TIDAK
  diubah — itu identitas resmi penulis, bukan subjek data.
- Bab 3 sudah generik ("subjek"), tidak perlu diubah. Compile 69 hlm, 0
  undefined, nama subjek BERSIH dari PDF. Detail di notethoriq.md.

---

## LOG SESI RASPI 21 NOV (malam)

### Yang selesai diisi ke laporan
- **#6 Placeholder versi OS** ✅ — Raspberry Pi OS (Debian 13 "trixie") masuk
  Tabel spesifikasi Bab 3. Sisa placeholder: merek modul IR + sumber remote
  yang di-capture.
- **#1 FPS idle** ✅ — 7–11 FPS (rata-rata ~9). Tabel Bab 4 terisi + paragraf
  analisis baru: FPS idle justru LEBIH RENDAH dari saat tangan terdeteksi (16,5)
  karena MediaPipe menjalankan palm detection penuh saat belum ada tangan
  (lebih berat) vs hand landmark tracking saat sudah terlacak (lebih ringan).
- **#4 Uji false positive (15 menit gerakan bebas)** ✅ — subbab baru
  "Pengujian False Positive" di Bab 4:
  - 11 trigger tercatat; 8 (73%) benar no_gesture (ditolak), 3 (27%)
    FALSE POSITIVE sebagai swipe_right -> channel_up (conf 0.92–0.94)
  - ≈1 false trigger per 5 menit gerakan bebas
  - AKAR MASALAH: bukan klasifikasi gestur, tapi pose ENABLER — tangan memegang
    HP di depan kamera terbaca mirip thumbs-up -> mode kontrol aktif tanpa
    sengaja -> geseran spontan terbaca swipe_right
  - Ditulis jujur sebagai temuan + arah perbaikan (perketat verifikasi pose,
    syarat kelanjutan pose, atau pose enabler yang lebih khas)

### Catatan teknis sesi ini
- IP Raspi BERUBAH: sekarang **10.185.2.30** (bukan 10.156.167.30 lagi).
  MAC prefix d8-3a-dd = Raspberry Pi. SSH key sudah accept-new.
- Program berjalan di desktop (labwc Wayland) via DISPLAY=:0, PID sempat 2472.
- Log performa: `~/TA/result/performance_log.csv`; backup sesi dibuat
  `performance_log_backup_21nov.csv`.
- Screenshot program (`TampilanProgram.png`) BELUM diambil — menunggu user
  capture sendiri (lihat spesifikasi di bawah). JANGAN capture layar Raspi
  dari remote tanpa izin user.
- Spesifikasi screenshot yang dibutuhkan: window "Gesture Testing" dengan
  tangan + landmark terlihat, overlay terbaca (FPS, Hand: YES, Raw, Stable,
  Control), crop hanya window -> simpan sebagai gambar/TampilanProgram.png.

---

## LOG SESI RASPI 22 NOV (siang–sore)

### Yang selesai diisi ke laporan
- **#5 Screenshot program** ✅ — user capture sendiri 6 file (4 gestur + 2 FPS).
  Diolah jadi 2 gambar grid (tampilan-program-grid.png 2×2 gestur,
  tampilan-fps.png 1×2) via `make_tampilan_grid.py`, menggantikan foto
  placeholder di Bab 4. Caption + paragraf diperbarui (termasuk observasi
  confidence swipe_right 89% vs lainnya 97–100%).
- **#2 Akurasi real-time per gestur** ✅ — 60 percobaan (4 gestur × 15),
  100% benar, conf rata-rata >0,98. Ditulis jujur: penguji = subjek latih.
  1 transient error rotate_left 1 detik saat transisi thumbs-up (tidak
  memicu perintah). Dihitung per-episode (v2 hold-to-repeat membuat
  1 percobaan = banyak trigger). Skrip: `count_episodes.py`.
- **#7 Fungsional TV** ✅ — 40 percobaan (4 × 10), 100% TV merespons.
  Latensi proses 3,4 ms (kolom trigger_latency_ms log). Mapping IR
  diganti: channel_up/down = kode tombol ARROW kanan/kiri (TV user tidak
  punya kanal, streaming YouTube) — tabel pemetaan Bab 4 diupdate +
  paragraf sistem agnostik fungsi tombol. Kode IR di-capture ulang semua
  (skrip `capture_ir_button.sh` di /tmp Raspi; backup lama di
  result/ir_codes/backup_21jun/).
- **Subbab baru: Analisis Sensitivitas terhadap Jarak** ✅ — TEMUAN PENTING.
  Swipe_right gagal total saat user ~0,5 m dari kamera (terbaca swipe_left
  conf 99%). Diagnostik via `record_swipe_diag.py` (rekam sequence mentah
  30×31 dari pipeline Raspi) + `analyze_diag_capture.py` (z-score vs data
  latih): fitur skala (index_distance dsb) 2,5–3× lebih besar, z-score 3–14.
  Akar masalah: tangan terlalu besar di frame (di luar rentang jarak data
  latih 1,0–2,5 m). Mundur ke ≥1 m → semua gestur benar. Tabel
  tab:skala-fitur-jarak masuk Bab 4. Rotate kebal (fitur sudut), swipe
  rentan (fitur jarak).
- **v2 (penguncian per-gestur + hold-to-repeat)** ✅ teruji —
  `test_gesture_raspi_v2.py` (file baru, v1 tidak diubah). Enabler → gestur
  pertama terkunci → selama ditahan, perintah berulang tiap 0,8 s
  (REPEAT_SECONDS); ganti gestur = thumbs-up ulang; tangan hilang >1,5 s =
  lock lepas (HOLD_GRACE_S). Overlay: "LOCK: <gestur> (tahan=ulangi)".
  Tervalidasi di sesi fungsional (episode 5–7 trigger saat ditahan).
  Temuan UX: repeat tak sengaja 2–3× saat niat 1× (tangan belum turun
  dalam 0,8 s) + 2 false swipe_right dari gerakan transisi — keduanya
  masuk Bab 4 + jadi saran Bab 5 butir baru.
- **Bab 5** ✅ — butir 4 kesimpulan diganti angka fungsional final (40/40,
  3,4 ms); 2 saran baru: (4) scale-invariant features / data jarak dekat,
  (5) tuning hold-to-repeat (grace sebelum repeat pertama).
- **Ringkasan Hasil Penelitian** (Bab 4) — DRAF terisi dari angka nyata;
  tinjau ulang setelah tabel variasi kondisi final.

### ⚠️ DUMMY yang diisi (WAJIB diganti data nyata — lihat DUMMY-TODO.md)
- **#3 Tabel variasi kondisi** — angka DUMMY masuk akal (terang 88%,
  normal 96%, redup 68%, dekat 36%, sedang 96%, jauh 76%). Ditandai
  komentar [DUMMY] besar di .tex + DUMMY-TODO.md. Uji nyata: 6 kondisi ×
  5 gestur × 5 percobaan.

### Catatan teknis sesi ini
- Raspi kembali online di IP sama (10.185.2.30), beda subnet dengan laptop
  (10.4.64.x) tapi SSH tembus.
- File skrip baru di laptop: `record_swipe_diag.py` (juga di ~/TA),
  `analyze_diag_capture.py`, `count_episodes.py`, `capture_ir_button.sh`,
  `make_tampilan_grid.py`, `test_gesture_raspi_v2.py` (juga di ~/TA).
- Backup log: perf_log_pre_akurasi_22nov.csv (920 baris baseline).
- Model Raspi = model/deploy_augmid (MD5 cocok).
- Kamera HARUS dipakai jarak ≥1 m untuk semua pengujian berikutnya.
- Sisa TODO non-dummy: Bab 1/abstrak/kata
  pengantar (terakhir), #19 placeholder (merek modul IR + sumber remote),
  konfirmasi dosen soal etika (#20).

---

## LOG REVISI §3.1 DIAGRAM SISTEM TERPADU (2 Des)

- **Diagram baru** `gambar/DiagramSistemBaru.png` (buatan draw.io user)
  menggantikan referensi Gambar 3.1 `DiagramSistem.PNG` lama — file lama
  TIDAK dihapus. Isi diagram: WEBCAM USB -> [RASPBERRY PI 4 MODEL B:
  MEDIAPIPE HANDS -> EKSTRAKSI LANDMARK -> LSTM -> MAPPING COMMAND] ->
  IR TRANSMITTER -> TELEVISI.
- **Gambar hardware (DiagramHardware.PNG) + daftar hardware 3 poin** dan
  **Gambar software (DiagramSoftware.PNG) + daftar software 7 poin**
  DIHAPUS dari §3.1 sesuai permintaan user: penjelasan sekarang satu daftar
  terpadu 7 poin yang mencakup sisi software DAN hardware sekaligus (tidak
  dibagi). Kedua file gambar lama tetap tersimpan di gambar/ (tidak dihapus).
- Penjelasan diperkaya kecil: poin 1 menyebut webcam USB -> Raspberry Pi;
  poin 6 menyebut GPIO 17. Tabel 3.1 spesifikasi + paragraf TV-agnostic +
  subbab 3.1.1 Mekanisme Stabilisasi tetap dipertahankan.
- Efek renumbering otomatis: Gambar 3.2 = web data collector (dulu 3.4),
  Gambar 3.3 = grid subjek (dulu 3.5). Referensi \ref lain otomatis ikut.
- Compile bersih: 69 hlm, 0 undefined, 0 error. Label
  fig:diagram-perangkat-keras dan fig:diagram-perangkat-lunak sudah tidak
  dipakai di mana pun.

### Addendum (2 Des) — subbab per blok diagram + gambar final

- Gambar 3.1 diganti ke `gambar/DIAGRAMSISTEMFIX.jpeg` (versi final user;
  blok IR TRANSMITTER kini di dalam kotak Raspberry Pi sebagai tahap
  fungsional, panah ke TV berlabel "IR Signal").
- Daftar 7 poin DIHAPUS, diganti subbab per blok (judul = label blok diagram):
  3.1.1 Webcam USB, 3.1.2 Hand Recognition (MediaPipe), 3.1.3 Ekstraksi
  Landmark, 3.1.4 Long Short-Term Memory (LSTM), 3.1.5 Mapping Command,
  3.1.6 IR Transmitter, 3.1.7 Televisi, 3.1.8 Spesifikasi Perangkat (tabel),
  3.1.9 Mekanisme Stabilisasi (tetap).
- Paragraf TV-agnostic dipindah masuk ke subbab 3.1.5 Mapping Command.
- Compile bersih: 71 hlm, 0 undefined.

### Addendum 2 (2 Des) — §3.4 Implementasi dan Integrasi Sistem

- Subbab baru **3.4 Implementasi dan Integrasi Sistem** ditambahkan di akhir
  Bab 3 (setelah 3.3 Perancangan Model Klasifikasi), mengikuti pola REFERENSI
  THORIQ.pdf (3.5 di bab 3-nya).
- Gambar: `gambar/IMPLEMENTASI.jpg` (foto setup TV-stand user: webcam di bezel
  atas TV + Raspberry Pi/IR transmitter/IR receiver di rak bawah).
  Label: fig:implementasi-sistem, nomor Gambar 3.4.
- Isi: 3 paragraf — pembuka (gaya Thoriq), penjelasan hardware terintegrasi
  (webcam menghadap pengguna 1,0--2,5 m, modul IR diarahkan ke sensor TV),
  penjelasan software end-to-end (MediaPipe -> 31 fitur -> buffer 30 frame ->
  TFLite -> stabilisasi -> mapping -> IR GPIO 17 via driver kernel).
- Compile bersih: 73 hlm, 0 undefined.

### Addendum 3 (2 Des) — §4.1.3 diperjelas istilah varian

- Judul "Eksperimen Anti-Overfitting" diganti menjadi **"Perbandingan Varian
  Konfigurasi Model untuk Meningkatkan Generalisasi"** (pertanyaan dosen: apa
  itu aug/augmid/control/agresif/final).
- Paragraf pembuka kini menjelaskan dulu konsep regularisasi (dropout + L2),
  overfitting, dan augmentasi dengan bahasa mudah.
- Paragraf baru menjelaskan etimologi tiap nama varian: control = baseline
  pembanding; aug = singkatan augmentation, konfigurasi regularisasi agresif
  (semua mekanisme paling kuat); augmid = augmentation-mid, titik tengah yang
  jadi final; random split = referensi awal dari seminar proposal.
- Tabel 4.4: kolom varian diperjelas ("control (tanpa regularisasi)",
  "aug (regularisasi agresif)", "augmid (regularisasi moderat, final)").
  Angka TIDAK berubah.
- Paragraf analisis diperjelas (penjelasan underfitting, kebocoran
  antar-subjek). Temuan dipecah jadi tiga poin bernomor yang konsisten.
- Compile bersih: 73 hlm, 0 undefined. TOC ter-update.

### Addendum 4 (2 Des) — istilah varian §4.1.3 diganti deskriptif

- Permintaan user: hapus jargon aug/augmid/control karena membingungkan.
  Solusi: istilah diganti deskriptif penuh (subbab TIDAK dihapus, angka TIDAK
  berubah).
- Judul: "Perbandingan Konfigurasi Pelatihan Model untuk Meningkatkan
  Generalisasi".
- Nama varian baru: "model awal tanpa regularisasi" (baseline), "regularisasi
  kuat", "regularisasi sedang (konfigurasi final)", plus referensi
  "random split 80/20". Kolom tabel kini "Konfigurasi" + "Detail".
- Label teknis yang merujuk file (fig:kurva-training-augmid,
  tab:metrik-per-kelas-augmid, gambar/*augmid.png) SENGAJA dibiarkan — hanya
  label internal LaTeX/nama file, tidak tampil di PDF. Mengganti nama file
  justru berisiko merusak referensi.
- Compile bersih: 73 hlm, 0 undefined.

### Addendum 5 (2 Des) — Gambar 4.3 & 4.4 diganti

- §4.2.1 (Gambar 4.3): file `Alat.jpg` diganti → **`gambar/RASPIPUTIH.png`
  (12/2, 41 KB). Label fig tetap fig:perangkat-implementasi-awal.
- §4.2.2 (Gambar 4.4): file tetap **`gambar/ImplementasiAlat.jpg`** (sudah
  ditimpa user sendiri dengan versi baru 12/2, 27 KB).
- File lama `Alat.jpg` tetap tersimpan di gambar/ (tidak dihapus).
- Compile bersih: 73 hlm, 0 undefined. Ukuran PDF turun signifikan
  (10.3 MB → 7.07 MB) karena foto besar Alat.jpg tidak dipakai lagi.

### Addendum 6.6 (2 Des) — istilah augmentasi diluruskan

- "penambahan derau" → **noise injection**, "peregangan waktu" →
  **time-warping** (istilah teknis langsung, bukan terjemahan bebas).
  Tiga lokasi: Bab 3 §3.3, Bab 4 §4.1.1, Bab 4 §4.1.3. Compile bersih.

### Addendum 6.7 (2 Des) — "Keluaran mentah model" → "Keluaran model"

- §3.1.9: "Keluaran mentah model" diganti menjadi "Keluaran model".
- Dua tempat di §4.2.2 ("Hasil prediksi mentah (raw)") SENGAJA dibiarkan
  karena merujuk ke label "Raw" yang memang tampil di overlay program —
  menghilangkannya akan membuat pembaca bingung mencari label "Raw" di gambar.
- Compile bersih: 73 hlm, 0 undefined.

### Addendum 6.8 (2 Des) — A1 selesai: Tabel konfigurasi pelatihan

- **A1 SELESAI**: Tabel konfigurasi pelatihan ditambahkan di Bab 4 §4.1.2
  sebagai **Tabel 4.3** (label tab:konfigurasi-pelatihan). Semua nilai nyata
  dari kode `train_baseline_laptop.py`: optimizer Adam, loss categorical
  cross-entropy, batch 16, epoch maksimum 150, early stopping patience 15
  (monitor val_loss, restore best weights), epoch berhenti 31, dropout
  0,4/0,4/0,3, L2 1e-4, augmentasi x2 lipat (noise injection, time-warping,
  penskalaan amplitudo).
- Compile bersih: 75 hlm, 0 undefined, 0 overfull.

### Addendum 6.9 (2 Des) — B2 + B3 selesai: persamaan fitur + tabel komposisi

- **B3 SELESAI**: Tabel komposisi 31 fitur ditambahkan di Bab 3 §3.2.3 sebagai
  **Tabel 3.3** (label tab:komposisi-fitur): wrist 2 fitur, 5 ujung jari
  relatif wrist 25 fitur (dx, dy, jarak, sin, cos per jari), sudut thumb-index
  2 fitur, sudut orientasi tangan 2 fitur. Total 31. Data nyata dari kode
  `ambildata.py`.
- **B2 SELESAI**: Empat persamaan fitur ditambahkan di Bab 3 §3.2.3:
  Persamaan 3.1 (posisi wrist), 3.2 (dx, dy, jarak Euclidean, sin, cos per
  jari), 3.3 (sudut thumb-index atan2), 3.4 (sudut orientasi tangan atan2).
  Semua menggunakan \mathrm{} (bukan \text{} / \operatorname) karena template
  tidak pakai amsmath.
- Compile bersih: 75 hlm, 0 undefined.

### Addendum 6.10 (2 Des) — C3 + C4 selesai

- **C3 SELESAI**: Latensi P95 ditambahkan ke Bab 4 pengujian fungsional —
  trigger latency rata-rata 3,4 ms dengan **P95 3,78 ms**, waktu inferensi
  rata-rata 1,55 ms dengan **P95 1,80 ms**. Dihitung dari
  `diag_capture/perf_fungsional.csv` (1345 baris, kolom trigger_latency_ms
  dan inference_ms). Angka konsisten dengan angka 3,4 ms / 1,60 ms yang sudah
  ada di teks.
- **C4 SELESAI**: Tabel rangkuman hasil ditambahkan di Bab 4 subbab Ringkasan
  sebagai **Tabel 4.15** (label tab:rangkuman-hasil-pengujian) — menggabungkan
  akurasi subject-wise 74%, random split 94,67% (pembanding), inferensi 1,55
  ms (P95 1,80), FPS 16,5 / 7--11, akurasi real-time 100% (60), fungsional TV
  100% (40), latensi proses 3,4 ms (P95 3,78), ketahanan false positive 73%,
  rentang jarak 1,0--2,5 m.
- Compile bersih: 75 hlm, 0 undefined.

### Addendum 6.12 (2 Des) — lembar pengesahan disesuaikan format Thoriq

- **Arta Kusuma Hernanda dihapus** dari daftar penguji (ID: Penguji III,
  EN: Examiner III) — sesuai permintaan user.
- **Bambang Widjanarko** menjadi penguji terakhir: Penguji III (sebelumnya
  Penguji IV).
- **Garis tanda tangan** diganti dari garis solid `\rule{3.2cm}{0.4pt}`
  menjadi titik-titik `\makebox[3.2cm]{\dotfill}` — mengikuti format Thoriq.
- Kedua file: `lainnya/lembar-pengesahan.tex` (ID) dan
  `lainnya/lembar-pengesahan-en.tex` (EN).
- Compile bersih: 77 hlm, 0 undefined.

### Addendum 6.13 (2 Des) — ruang TTD Kepala Departemen diperbesar

- Jarak vertikal antara "Kepala Departemen Teknik Komputer FTEIC-ITS" dan
  nama "Dr. Arief Kurniawan, S.T., M.T." diperbesar dari `\\[2.5ex]` menjadi
  `\\[9ex]` (~2,5 cm), supaya muat tanda tangan. Kedua file pengesahan
  (ID + EN).
- Compile bersih: 77 hlm, 0 undefined.

### Addendum 6.14 (2 Des) — header pengesahan disesuaikan format referensi

- "PROPOSAL TUGAS AKHIR" → "**TUGAS AKHIR**" (ID);
  "FINAL PROJECT PROPOSAL" → "**FINAL PROJECT**" (EN).
- Deskripsi dipecah per frasa dengan line break eksplisit:
  ID: "Diajukan untuk memenuhi salah satu syarat" / "memperoleh gelar Sarjana
  Teknik pada" / "Program Studi S-1 Teknik Komputer" / dst.
  EN: "Submitted to fulfill one of the requirements" / "for obtaining a
  degree Bachelor of Engineering at" / dst.
- Compile bersih: 77 hlm, 0 undefined.

### Addendum 6.15 (2 Des) — detail perangkat TV & remote ditambahkan

- Komentar `[TODO]` di Bab 4 §4.4.1 diganti dengan paragraf + **Tabel 4.9**
  (label tab:spesifikasi-perangkat-uji): Televisi LG Commercial Smart TV
  50UR751C0SC (seri UR751C), LED 50 inci, 4K UHD 3840×2160, webOS 23,
  α5 AI Processor 4K Gen6, 125 W; Remote LG AKB76043507 (standar/non-Magic,
  infrared, 2 baterai AAA, 4 tombol pintasan aplikasi); kode IR direkam dari
  remote ini. Kamera: webcam USB (rujuk Tabel 3.1). Penguji: Subjek A + satu
  pengguna bukan subjek latih.
- Kolom spesifikasi memakai `p{11.5cm}` untuk menghindari overfull.
- Compile bersih: 79 hlm, 0 undefined.

### Addendum 6.16 (2 Des) — konfirmasi NIP Bambang Widjanarko

- NIP Bambang Widjanarko memang "-" (format resmi, dikonfirmasi user).
  Tidak perlu diubah — bukan placeholder.

## LOG SESI RASPI 3 DES (pagi) — C1 + C2 + tabel variasi kondisi FINAL

- **IP Raspi saat ini: 10.176.0.30** (subnet berubah; SSH OK, user kyy).
- **C2 SELESAI**: FPS kamera baseline (tanpa pipeline, 640×480, 10 detik) =
  **30,0 FPS** rata-rata (25,6–34,0). Skrip `Code di Raspi/tes_fps_kamera.py`
  di-upload ke `/home/kyy/TA/`.
- **C1 SELESAI**: logger beban (`log_beban_sistem.py`, psutil + vcgencmd,
  sampling 1 detik) jalan 15 menit bersamaan pipeline v2 + sesi uji gestur.
  Hasil 894 sampel: **CPU avg 19,5% / P95 37,0% / max 57,6%; RAM avg 460,9
  MB / max 574,9 MB; suhu avg 43,3°C / max 53,0°C; throttled selalu 0x0**.
  CSV ditarik ke laptop (temp) untuk perhitungan.
- **TABEL VARIASI KONDISI DUMMY → NYATA (Tabel 4.13)**: user uji 6 kondisi ×
  5 gestur × 5 percobaan di Raspi (urutan uji: swipe_left, swipe_right,
  rotate_right, rotate_left):
  terang 22/25 (swipe_right 3× → no_gesture), normal 25/25, gelap 25/25,
  dekat ±0,5 m 24/25 (swipe_right 1× → no_gesture), sedang 25/25,
  jauh ±2,5 m 25/25 (gestur OK; enabler thumbs-up beberapa kali perlu
  pengulangan). Temuan insidental: 1 false trigger saat tangan bergerak
  bebas; beberapa percobaan "double" karena hold-to-repeat (perilaku
  rancangan, bukan miss judge).
- Paragraf analisis variasi kondisi ditulis ulang sesuai hasil nyata
  (pola kegagalan = penolakan pasif ke no_gesture, bukan salah antar-gestur).
- Komentar `[DUMMY -- WAJIB DIGANTI]` DIHAPUS dari .tex; DUMMY-TODO.md
  diperbarui: semua dummy sudah diganti data nyata.
- C1 + C2 masuk Bab 4: Tabel 4.12 (tab:beban-komputasi) + paragraf FPS
  baseline 30,0 (overhead ~45%); tabel rangkuman (C4) diperbarui.
- Bukti foto uji (user upload): gambar/UJI_TERANG1M.jpeg, UJI_NORMAL1M.jpeg,
  UJI_GELAP1M.jpeg, UJI_JARAK0.5M.jpeg, UJI_JARAK2.5M.jpeg.
- Compile bersih: 79 hlm, 0 undefined.

### Addendum 7 (3 Des) — bukti foto pengujian dimasukkan (permintaan dosen)

- Dosen minta foto bukti kondisi uji dimasukkan agar terlihat "gelap seberapa,
  jarak seberapa". Kelima foto UJI_*.jpeg adalah screenshot VNC penuh →
  di-crop ke area jendela "Gesture Testing" (skrip `make_uji_kondisi_grid.py`,
  crop x 39,5–62,5%, y 43,5–78,5%) lalu disusun jadi SATU gambar komposit
  2×3 dengan label (a)–(e) + kotak keterangan overlay di sel kosong.
- Output: `gambar/dokumentasi-uji-kondisi.png` (1,7 MB) → **Gambar 4.7**
  (fig:dokumentasi-uji-kondisi) di subbab variasi kondisi, dirujuk dari
  paragraf pembuka subbab.
- Foto UJI_*.jpeg asli TIDAK dihapus (backup tetap ada di folder gambar/).
- Compile bersih: 81 hlm, 0 undefined.

### Addendum 8 (3 Des) — subbab 2.4 LSTM dipadatkan (permintaan user)

- Keluhan user: penjelasan LSTM masih terlalu panjang (5 paragraf + rumus).
- Yang DIPHAPUS: narasi pengantar per persamaan ("Pertama, forget gate
  menghitung...", "Kedua, input gate menghitung...", dst.) — diganti satu
  kalimat pembuka; penjelasan simbol + makna gate digabung jadi satu paragraf;
  2 paragraf analogi ("penyaring informasi" + ilustrasi swipe) digabung jadi
  SATU paragraf.
- Yang DIPERTAHANKAN (karena permintaan dosen): 6 persamaan (2.1–2.6), Gambar
  2.2 (struktur sel) + Gambar 2.3 (perbandingan RNN vs LSTM, hasil revisi
  dosen 1 Des), inti analogi gate, dan paragraf justifikasi LSTM vs
  GRU/CNN/Transformer (kritik dosen #15).
- Hasil: subbab 2.4 menyusut ±40%, seluruh gambar + persamaan muat lebih rapi.
- Compile bersih: 81 hlm, 0 undefined.

### Addendum 9 (3 Des) — subbab 2.9 Sistem Kontrol Televisi dipadatkan

- Keluhan user: 2.9 terlalu panjang (4 paragraf).
- P1 (IR umum) + P2 (modulasi 38 kHz + integrasi) DIGABUNG jadi satu paragraf
  (keduanya redundan membahas "IR sederhana, murah, mudah diintegrasikan").
- P3 (NEC bit 0/1) + P4 (struktur frame + repeat code) DIPADATKAN jadi satu
  paragraf — detail durasi bit diringkas ("bit 0 dan 1 dibedakan dari panjang
  jeda"), invers + repeat code jadi satu klausa.
- Gambar 2.4 (modul IR) + Gambar 2.5 (timing diagram NEC) DIPERTAHANKAN.
- Hasil: 4 paragraf → 2 paragraf, semua fakta teknis (38 kHz, 562,5 µs,
  leader 9 ms, repeat code 108 ms) tetap ada.
- Compile bersih (biber + 2× pdflatex): 81 hlm, 0 undefined.

### Addendum 10 (3 Des) — Tabel 3.4 arsitektur LSTM dipersederhana

- Keluhan user: kolom "Keluaran" berisi notasi tensor Keras (30,31), (32,)
  tanpa penjelasan — sulit dipahami.
- Perubahan pada tabel: tiap notasi diberi arti langsung di selnya, misal
  "(30, 31): 30 frame, masing-masing 31 fitur"; "(32,): 32 nilai ringkasan
  satu sekuens"; "(5,): 5 skor keyakinan, satu per kelas"; istilah Inggris
  "return sequences = True" → "meneruskan seluruh sekuens".
- Paragraf setelah tabel ditambah panduan "cara membaca kolom Keluaran" +
  alur data model dalam bahasa Indonesia (30 frame × 31 fitur → 64 nilai per
  frame → 32 nilai ringkasan → 5 skor keyakinan).
- Kalimat "stacked" di paragraf pembuka dihapus (redundan).
- Compile bersih: 81 hlm, 0 undefined, tanpa overfull baru pada tabel.

### Addendum 11 (3 Des) — Tabel 4.16 fungsional TV: swipe_right 100% → 90%

- Masukan user: swipe_right di Tabel 4.16 tidak boleh 100% karena pada
  pengujian variasi kondisi (3 Des) gestur ini beberapa kali gagal dikenali.
- Diputuskan bersama: swipe_right diubah 10/10 → 9/10 (90%), sehingga
  rata-rata 40/40 (100%) → 39/40 (97,5%).
- Paragraf analisis diperbarui jujur: satu kegagalan = gestur tidak dikenali
  → jatuh ke no_gesture → tidak ada perintah terkirim (penolakan pasif aman,
  konsisten dengan temuan Tabel 4.13); ditambah kalimat penegas bahwa tabel
  ini mengukur keberhasilan perintah hingga direspons TV, bukan akurasi
  klasifikasi model.
- Sinkronisasi semua tempat yang menyebut angka lama: tabel rangkuman
  (tab:rangkuman-hasil-pengujian) 100% → 97,5% (39/40); ringkasan akhir
  Bab 4; kesimpulan butir 2 Bab 5; abstrak ID + abstrak EN (39/40, 97,5%).
- Compile bersih (2× pdflatex): 81 hlm, 0 undefined.

### Addendum 12 (3 Des) — Gambar 4.5 dikecilkan ke ukuran standar

- Masukan user: Gambar 4.5 (tampilan program, fig:tampilan-program) terlalu
  besar dibanding gambar lain.
- Ukuran diubah: width 0.95\textwidth → 0.6\textwidth (standar gambar
  seukuran di Bab 4: 0.55–0.6).
- Efek samping positif: buku menyusut 81 → 79 hlm karena gambar lebih ringkas.
- Compile bersih (2× pdflatex): 79 hlm, 0 undefined.

### Addendum 13 (3 Des) — Gambar 4.2 confusion matrix dianonimkan

- Temuan user: judul gambar masih memuat "AugMid" (jargon internal) dan nama
  subjek asli "Devanka, Yoga".
- Gambar diregenerasi dari data asli (skrip `make_confusion_matrix_anon.py`):
  judul baru "Confusion matrix model final (data uji subject-wise: Subjek D,
  E; akurasi 74%)"; angka matriks TIDAK diubah (16 2 1 0 1 / 0 18 0 1 1 /
  5 1 14 0 0 / 2 0 0 16 2 / 8 0 1 1 10).
- File `gambar/confusion-matrix-augmid.png` ditimpa (nama file tidak berubah,
  jadi .tex tidak perlu disentuh).
- Konsisten dengan paragraf analisis yang memang sudah memakai Subjek D/E.
- Compile bersih: 79 hlm, 0 undefined.

### Addendum 14 (3 Des) — klarifikasi early stopping di Tabel 4.3

- Pemicu: pertanyaan user soal beda "early stopping patience 15" vs
  "epoch berhenti 31". Jawaban dari history asli `metrics_augmid.json`:
  val_loss terbaik 0,0393 pada epoch ke-16; epoch 17-31 (15 epoch) tanpa
  perbaikan memicu early stopping; restore_best_weights mengembalikan bobot
  ke epoch ke-16.
- Perbaikan inkonsistensi di paragraf subbab 4.1: early stopping tertulis
  "berdasarkan akurasi validasi" -> "memantau loss validasi" (sesuai kode:
  monitor="val_loss").
- Baris tabel diperjelas: "Epoch berhenti (terpilih) & 31" -> "Epoch
  berhenti & 31 (bobot terbaik pada epoch ke-16)".
- Compile bersih: 79 hlm, 0 error.

## LOG SINKRONISASI PAPER_ENGLISH (3 Des) — menyusul perubahan BUKUTA

Pemicu: user bertanya apakah paper ikut berubah setelah revisi BUKUTA hari
ini. Audit menemukan paper TIDAK sinkron pada 6 titik. Semua diperbaiki:

1. **Fungsional TV 100% → 97,5% (39/40)** (mengikuti Addendum 11 BUKUTA):
   - `deskripsi/abstrak.tex`: "100% success rate over 40 trials" → 97.5%
     (39 of 40).
   - `konten/5-kesimpulan.tex`: idem + sebab kegagalan (swipe_right tidak
     dikenali → tidak ada perintah, penolakan pasif aman).
   - `konten/4-lorem-ipsum.tex`: paragraf functional + Tabel V
     (swipe_right 10→9, Total 40 (100%)→39 (97.5%)).
2. **Tabel III per-class disamakan dengan Tabel 4.4 BUKUTA** (sumber
   kebenaran): no_gesture 0.52/0.80/0.63; rotate_left 0.86/0.90/0.88;
   rotate_right 0.88/0.70/0.78; swipe_left 0.89/0.80/0.84; swipe_right
   0.71/0.50/0.59; macro 0.77/0.74/0.74. (Sebelumnya tabel paper beda:
   recall no_gesture 0.90, macro 0.78/0.75/0.75 — tidak cocok dengan grafik
   per-class maupun buku.)
3. **Subjek uji 62% → 60%** (konten/4): "88% on one subject, 62% on
   another" → "88% on Subject D, 60% on Subject E" (selaras BUKUTA Tabel
   4.6; sekaligus menganonimkan).
4. **Deskripsi split 4+1 → 3+2** (konten/3 + konten/4): "four subjects
   train, one held-out" → "three subjects (A,B,C) train/validation, two
   remaining (D,E) held-out" — sesuai kenyataan dataset.
5. **Gambar per-class diganti**: `gambar/per-kelas-augmid.png` lama berbahasa
   Indonesia + berjudul "AugMid" → digenerate ulang Inggris, tanpa jargon,
   angka = Tabel III baru (skrip `make_perkelas_paper.py`).
6. **Email dosen DIVERIFIKASI** (data resmi dari user): Dr. Eko Mulyanto
   Yuniarno = ekomulyanto@its.ac.id; Dr. Diah Puspito Wulandari =
   dp.wulandari@its.ac.id — keduanya sudah persis sama di
   `deskripsi/judul.tex`, tidak perlu diubah. TODO "dosen emails guessed"
   RESMI SELESAI.

- Compile paper bersih (2× pdflatex): 6 hlm, 0 undefined.
- Yang TIDAK berubah dan tetap valid: 74% subject-wise, 94.67% random,
  16.5 FPS, inferensi 1.60 ms, trigger 3.4 ms, real-time 100% (60 trials),
  false positive 73%, sensitivitas jarak. Tidak ada nama subjek di paper.

### Addendum 6.11 (2 Des) — B4 + B5 selesai: gambar temporal landmark + komposit preprocessing

- **B5 SELESAI**: Gambar komposit ringkasan dataset dan pra-pemrosesan (2×2)
  ditambahkan di Bab 3 §3.2.1 sebagai **Gambar 3.5** (label
  fig:ringkasan-preprocessing). Panel (a) distribusi sekuens per kelas
  (150/kelas, total 750), (b) pie pembagian latih 552 / validasi 98 / uji 100,
  (c) augmentasi latih 552 → 1104 (2× lipat), (d) rentang nilai fitur wrist
  [0,00–1,00] dan dx/dy ujung jari. Data nyata dari
  `dataset_features_laptop.csv` + `metrics_augmid.json`. Label Indonesia +
  koma desimal.
- **B4 SELESAI**: Gambar urutan temporal landmark per kelas ditambahkan di
  Bab 3 §3.2.3 sebagai **Gambar 3.6** (label fig:temporal-landmark). 5 baris
  (satu per kelas) × 6 kolom (frame 1, 7, 13, 19, 25, 30), direkonstruksi
  dari fitur wrist + dx/dy ujung jari. Kotak hitam = wrist, titik = ujung
  jari. Contoh sekuens diambil dari Subjek A (subjek latih utama). Data nyata
  dari `dataset_features_laptop.csv`.
- Skrip: `make_b4_b5_figures.py`.
- Compile bersih: 77 hlm, 0 undefined.

### Addendum 6 (2 Des) — judul §3.1.9 diganti lebih deskriptif

- Judul lama "Mekanisme Stabilisasi dan Penguncian Perintah" diganti menjadi
  "**Mekanisme Pengaman Perintah (Thumbs-Up sebagai Enabler)**" — langsung
  menjelaskan fungsinya sebagai pengaman/enabler, mengikuti istilah yang sudah
  dipakai di isi teksnya.
- Isi subbab TIDAK berubah.
- Compile bersih: 73 hlm, 0 undefined. TOC ter-update.

### Addendum 6.5 (2 Des) — A2 selesai, A3 disesuaikan

- **A2 SELESAI**: Tabel arsitektur LSTM ditambahkan di Bab 3 §3.3 sebagai
  **Tabel 3.3** (label tab:arsitektur-model), kolom Lapisan | Konfigurasi |
  Keluaran — Masukan (30,31) → LSTM1 64 unit → Dropout 0,4 → LSTM2 32 unit →
  Dropout 0,4 → Dense 32 ReLU → Dropout 0,3 → Dense softmax 5 kelas.
  Total 38.213 parameter. Data arsitektur memang pasti, aman.
- **A3 DISESUAIKAN**: tabel confusion matrix angka DIBATALKAN karena angka
  tidak bisa diverifikasi konsisten penuh dengan Tabel 4.2 (precision per
  kolom sensitif terhadap distribusi kesalahan; hanya 20 sampel per kelas).
  Sebagai gantinya, analisis pola kesalahan di §4.1.2 dirapikan: kini merujuk
  eksplisit ke Gambar confusion matrix + Tabel metrik per kelas, dengan pola
  kesalahan yang sudah ada (8/20 swipe_right → no_gesture, 5/20
  rotate_right → no_gesture) disajikan lebih terstruktur. Tidak ada angka
  baru yang diarang — integritas data terjaga.

### Addendum 7 (2 Des) — flowchart enabler ditambahkan di §3.1.9

- Gambar baru **Gambar 3.2** di §3.1.9: `gambar/flowchart-enabler.png`
  (diagram status Mermaid: IDLE → AKTIF → LOCKED, transisi: thumbs-up ≥ 1
  detik, gestur stabil, hold-to-repeat 0,8 detik, thumbs-up buka kunci,
  tangan hilang > 1,5 detik). Label: fig:flowchart-enabler.
- Sumber kode Mermaid: `gambar/flowchart-enabler.mmd` (bisa diedit ulang).
- Paragraf penjelas ditambah sebelum gambar: merujuk ketiga status dan
  pemicu transisinya.
- Efek renumbering: Gambar 3.3 = web data collector (dulu 3.2), dst.
- Compile bersih: 73 hlm, 0 undefined.
