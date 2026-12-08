# CATATAN PERBAIKAN DARI REFERENSI THORIQ

> ✅ SELESAI (2 Des): **Anonimisasi subjek** — semua nama subjek diganti Subjek A–E.
> Latih: Zaky→A, Gilang→B, Panji→C. Uji: Devanka→D, Yoga→E.
> Teks Bab 4 (8 lokasi) diedit + Gambar 3.5 (grid 5 subjek) dibuat ulang berlabel
> anonim via `make_subjek_grid_anon.py` (foto dari `dataset_laptop/photos/`).
> Grid lama di-backup ke `gambar/dataset-subjek-grid_LAMA.png`. Compile 69 hlm,
> 0 undefined, nama subjek BERSIH dari PDF. Nama penulis (Zaky) di abstrak/
> pengesahan/variables.tex TETAP (identitas resmi, bukan subjek data).

> Dibuat: 2 Des 2026 — hasil perbandingan dengan `REFERENSI THORIQ.pdf`
> (Athariq Qur'ani Fajri, NRP 5024231031, "Sistem Smart Hybrid Classroom dengan
> Pelacakan Presenter dan Interaksi Gestur Berbasis MediaPipe LSTM pada
> Raspberry Pi", Teknik Komputer ITS, Nov 2026).
>
> TUJUAN: perbaikan BUKUTA sesuai revisi dosen (penjelasan lebih terstruktur,
> lebih banyak tabel/gambar penjelas, metrik konsisten).
>
> ⚠️ PRINSIP: yang diambil adalah FORMAT/STRUKTUR penyajiannya — BUKAN angkanya.
> Semua angka tetap pakai data penelitian sendiri (74% subject-wise dsb).
> ⚠️ CATATAN PENTING: Thoriq pakai random split (dia akui sendiri di §4.3.3
> "hasil uji berpotensi optimistis untuk pengguna baru") — angka 97,44%-nya
> TIDAK bisa dibandingkan langsung dengan 74% subject-wise kita.

---

## A. PRIORITAS TINGGI (data sudah ada, tinggal format)

### A1. Tabel Konfigurasi Pelatihan Model LSTM ✅ SELESAI (2 Des)
- **Tiru**: Thoriq Tabel 4.16 — tabel Parameter|Nilai.
- **Isi (data kita)**: optimizer Adam; loss categorical cross-entropy; batch
  size; epoch maksimum; early stopping patience 15 (berdasarkan val accuracy);
  dropout; L2 penalty; augmentasi (derau, peregangan waktu, penskalaan
  amplitudo); regularisasi moderat (varian augmid).
- **Lokasi**: Bab 4 §4.1 "Hasil Pelatihan dan Evaluasi Model" (gantikan/lengkapi
  prosa konfigurasi yang sekarang).
- **Status data**: semua nilai sudah diketahui, tidak perlu pengujian baru.
- **Hasil**: ditambahkan sebagai **Tabel 4.3** (label tab:konfigurasi-pelatihan)
  di Bab 4 §4.1.2. Semua nilai nyata dari `train_baseline_laptop.py`:
  optimizer Adam, loss categorical cross-entropy, batch 16, epoch maksimum 150,
  early stopping patience 15 (monitor val_loss, restore best weights), epoch
  berhenti 31, dropout 0,4/0,4/0,3, L2 1e-4, augmentasi x2 lipat (noise
  injection, time-warping, penskalaan amplitudo). Compile bersih.

### A2. Tabel Arsitektur Model LSTM (lapisan → keluaran) ✅ SELESAI (2 Des)
- **Tiru**: Thoriq Tabel 4.13 — kolom Lapisan | Konfigurasi | Keluaran.
- **Isi (data kita)**: Masukan (30,31) → LSTM1 64 unit unroll (30,64) →
  Dropout → LSTM2 32 unit (32,) → Dropout → Dense → Dropout → Dense softmax
  5 kelas (5,) — total 38.213 parameter.
- **Lokasi**: Bab 3 §3.3 "Perancangan Model Klasifikasi" (saat ini hanya prosa).
- **Status data**: arsitektur final sudah pasti (2 LSTM 64→32 unroll, 3 dropout,
  dense, softmax 5 kelas, 38.213 param).
- **Hasil**: ditambahkan sebagai **Tabel 3.3** (label tab:arsitektur-model) di
  Bab 3 §3.3, kolom Lapisan | Konfigurasi | Keluaran. Compile bersih.

### A3. Subbab "Analisis Kesalahan Klasifikasi Model" + Tabel Confusion Matrix angka ⚠️ DISESUAIKAN (2 Des)
- **Tiru**: Thoriq §4.3.3 + Tabel 4.18.
- **Catatan penyesuaian**: **tabel confusion matrix angka DIBATALKAN** karena
  angka tidak bisa diverifikasi konsisten penuh dengan Tabel metrik per kelas
  (precision per kolom sensitif terhadap distribusi kesalahan; hanya 20 sampel
  per kelas, jadi tidak ada kombinasi unik). Mengarang angka akan berisiko
  integritas data. Sebagai gantinya, **analisis pola kesalahan dirapikan** di
  §4.1.2: kini merujuk eksplisit ke Gambar confusion matrix + Tabel metrik per
  kelas, dengan pola kesalahan yang sudah ada (8/20 swipe_right → no_gesture,
  5/20 rotate_right → no_gesture) disajikan lebih terstruktur tanpa menambah
  angka baru.
- **Aksi asli (tidak dilakukan)**:
  - Jadikan subbab tersendiri di Bab 4 (sekarang analisis kesalahan tersebar
    di prosa §4.1).
  - Tambahkan **tabel confusion matrix bentuk angka** (baris=kelas sebenarnya,
    kolom=prediksi, 5×5) — saat ini kita hanya punya gambar `fig:confusion-matrix`.
  - Struktur analisis pola kesalahan bernomor (1,2,3):
    1. Pola dominan: gestur subjek asing salah → no_gesture (8/20 swipe_right,
       5/20 rotate_right).
    2. Kelas terlemah: no_gesture precision 0,52; swipe_right recall 0,50.
    3. Akar masalah + mitigasi runtime (ambang keyakinan per kelas; model ragu
       → no_gesture = prediksi aman, selaras desain anti-false-trigger).
- **Lokasi**: Bab 4, setelah subbab metrik per kelas / confusion matrix.
- **Status data**: angka confusion matrix & metrik per kelas sudah ada, tetapi
  hanya gambar yang bisa diverifikasi penuh.

---

## B. PRIORITAS MENENGAH (memperkuat Bab 3 / menjawab "lebih digambarkan")

### B1. Flowchart Alur Keputusan Gestur saat Runtime
- **Tiru**: Thoriq Gambar 4.8 (flowchart) + Tabel 4.14 (parameter keputusan).
- **Kenapa penting**: menjawab revisi dosen "lebih digambarkan agar mudah
  dibaca". Mekanisme v2 (threshold per kelas → margin top-2 → voting 4/7 →
  cooldown 0,8s → lock/hold-to-repeat → thumbs-up unlock → auto-release 1,5s)
  sekarang hanya prosa panjang di §3.1.1 — flowchart membuatnya langsung jelas.
- **Aksi**: gambar flowchart (draw.io oleh user; jangan timpa DiagramSistem.PNG
  lama) + opsional tabel parameter keputusan runtime.
- **Lokasi**: Bab 3 §3.1.1 "Mekanisme Stabilisasi dan Penguncian Perintah".

### B2. Persamaan formal fitur (31 fitur) ✅ SELESAI (2 Des)
- **Tiru**: Thoriq Persamaan 4.2–4.4 (normalisasi koordinat dsb).
- **Aksi**: tambahkan persamaan formal untuk fitur kita di Bab 3:
  posisi wrist; selisih koordinat ujung jari vs wrist; jarak Euclidean;
  sinus & kosinus sudut; sudut orientasi tangan.
- **Lokasi**: Bab 3 §3.2.3 "Pra-pemrosesan dan Pembentukan Sekuens"
  (sekarang hanya prosa).
- **Hasil**: ditambahkan sebagai **Persamaan 3.1–3.4** (label eq:fitur-wrist,
  eq:fitur-jari, eq:fitur-thumbindex, eq:fitur-orientasi) di Bab 3 §3.2.3.
  Semua menggunakan \mathrm{} karena template tidak pakai amsmath. Compile
  bersih.

### B3. Tabel Komposisi Fitur per frame ✅ SELESAI (2 Des)
- **Tiru**: Thoriq Tabel 4.5 (Indeks Kolom | Jumlah | Keterangan).
- **Isi (data kita)**: 31 fitur per frame — posisi wrist; posisi relatif 5 ujung
  jari (selisih koordinat, jarak, sin, cos); sudut orientasi tangan.
- **Lokasi**: Bab 3 §3.2.3 (menemani B2).
- **Hasil**: ditambahkan sebagai **Tabel 3.3** (label tab:komposisi-fitur) di
  Bab 3 §3.2.3: wrist 2 fitur, 5 ujung jari relatif wrist 25 fitur, sudut
  thumb-index 2 fitur, sudut orientasi tangan 2 fitur. Data nyata dari
  `ambildata.py`. Compile bersih.

### B4. Gambar Urutan Temporal Landmark per kelas
- **Tiru**: Thoriq Gambar 4.1 (frame 1,7,13,19,25,30 per kelas).
- **Aksi**: visualisasi perubahan landmark antar frame untuk tiap gestur
  (swipe/rotate) — bukti visual pola temporal yang dipelajari LSTM.
- **Sumber data**: data mentah sekuens (30×31) yang sudah ada.
- **Status**: perlu skrip matplotlib baru (Indonesia + koma desimal).
- **Hasil**: ditambahkan sebagai **Gambar 3.6** (label fig:temporal-landmark)
  di Bab 3 §3.2.3. 5 baris (satu per kelas) × 6 kolom (frame 1, 7, 13, 19,
  25, 30), direkonstruksi dari fitur wrist + dx/dy ujung jari. Kotak hitam =
  wrist, titik = ujung jari. Contoh sekuens diambil dari Subjek A (subjek
  latih utama). Data nyata dari `dataset_features_laptop.csv`. Skrip:
  `make_b4_b5_figures.py`. Compile bersih.

### B5. Gambar komposit ringkasan preprocessing (2×2)
- **Tiru**: Thoriq Gambar 4.4 — panel: statistik preprocessing, pie pembagian
  data, bar augmentasi train set, bar range nilai koordinat.
- **Aksi**: buat gambar komposit ringkasan dataset + augmentasi kita
  (750 sekuens, 5 kelas, 5 subjek, augmentasi 2× lipat).
- **Status**: perlu skrip matplotlib baru.
- **Hasil**: ditambahkan sebagai **Gambar 3.5** (label
  fig:ringkasan-preprocessing) di Bab 3 §3.2.1. Panel (a) distribusi sekuens
  per kelas (150/kelas, total 750), (b) pie pembagian latih 552 / validasi 98
  / uji 100, (c) augmentasi latih 552 → 1104 (2× lipat), (d) rentang nilai
  fitur wrist [0,00–1,00] dan dx/dy ujung jari. Data nyata dari
  `dataset_features_laptop.csv` + `metrics_augmid.json`. Skrip:
  `make_b4_b5_figures.py`. Compile bersih.

---

## C. PRIORITAS RENDAH / BUTUH SESI RASPI

### C1. Pengujian Beban Komputasi (CPU, RAM, Suhu)
- **Tiru**: Thoriq Tabel 4.22 (CPU 28,2%, RAM 185 MB, suhu 55,8°C, throttling 0x0).
- **Kenapa**: bukti langsung klaim "edge computing / sumber daya terbatas".
- **Ukur**: `psutil` (CPU/RAM) + `vcgencmd measure_temp` + `vcgencmd
  get_throttled` saat pipeline jalan (~15 menit di Raspi).
- **Status**: BUTUH sesi Raspi. Masukkan ke Bab 4 pengujian performa.
- **Hasil (3 Des)**: ✅ SELESAI — Tabel 4.12 (tab:beban-komputasi) di Bab 4:
  CPU avg 19,5% / P95 37,0% / max 57,6%; RAM avg 460,9 MB / max 574,9 MB;
  suhu avg 43,3°C / max 53,0°C; throttling 0x0 (894 sampel, 15 menit).
  Skrip: `Code di Raspi/log_beban_sistem.py` (psutil + vcgencmd).

### C2. FPS kamera baseline (tanpa pipeline)
- **Tiru**: Thoriq Tabel 4.21 — FPS kamera saja 29,8 vs pipeline 14 (overhead).
- **Isi (kita)**: bandingkan FPS kamera mentah vs pipeline (16,5 tangan / 7–11 idle).
- **Status**: BUTUH pengukuran singkat di Raspi.
- **Hasil (3 Des)**: ✅ SELESAI — FPS baseline kamera 30,0 rata-rata
  (25,6–34,0) vs pipeline 16,5 → overhead ~45%, ditambahkan sebagai paragraf
  di subbab pengujian FPS. Skrip: `Code di Raspi/tes_fps_kamera.py`.

### C3. Latensi persentil ke-95 (P95) ✅ SELESAI (2 Des)
- **Tiru**: Thoriq — latensi rata-rata + P95.
- **Isi (kita)**: hitung P95 dari `performance_log.csv` (kolom
  trigger_latency_ms) — TIDAK perlu pengujian baru, bisa dari log yang ada.
- **Status**: bisa dikerjakan sekarang (hitung dari log).
- **Hasil**: ditambahkan ke Bab 4 pengujian fungsional — trigger latency
  rata-rata 3,4 ms dengan **P95 3,78 ms**, waktu inferensi rata-rata 1,55 ms
  dengan **P95 1,80 ms**. Dihitung dari `diag_capture/perf_fungsional.csv`
  (1345 baris). Angka konsisten dengan angka 3,4 ms / 1,60 ms yang sudah ada.
  Compile bersih.

### C4. Tabel Rangkuman Hasil Pengujian (1 tabel semua angka kunci) ✅ SELESAI (2 Des)
- **Tiru**: Thoriq Tabel 4.29 — 1 tabel: akurasi, F1, inferensi, FPS, CPU/RAM,
  tingkat keberhasilan, latensi, per jarak.
- **Isi (kita)**: 74% subject-wise; 94,67% random (pembanding); inferensi 1,60
  ms; FPS 16,5/7–11; akurasi real-time 100% (60); fungsional TV 100% (40);
  latensi 3,4 ms (+P95 jika C3 jadi); false-positive 73% ditolak.
- **Lokasi**: Bab 4 subbab Ringkasan (sekarang masih paragraf naratif).
- **Status**: sebagian angka ada; CPU/RAM menunggu C1.
- **Hasil**: ditambahkan sebagai **Tabel 4.15** (label
  tab:rangkuman-hasil-pengujian) di Bab 4 subbab Ringkasan — menggabungkan
  akurasi subject-wise 74%, random split 94,67% (pembanding), inferensi 1,55
  ms (P95 1,80), FPS 16,5 / 7--11, akurasi real-time 100% (60), fungsional TV
  100% (40), latensi proses 3,4 ms (P95 3,78), ketahanan false positive 73%,
  rentang jarak 1,0--2,5 m. Compile bersih.

---

## D. TIDAK PERLU DIAMBIL (tidak relevan dengan sistem kita)

| Item Thoriq | Alasan |
|---|---|
| §2.8 Komunikasi TCP/Socket, kendali slide via PyAutoGUI | Dia kirim perintah via TCP ke laptop; kita via IR ke TV — beda jalur |
| §2.9–2.10 Pelacakan presenter + servo pan-tilt | Fitur khusus dia, kita tidak punya |
| §4.6 Presenter tracking, bounding box, centroid, servo | Tidak relevan |
| §4.7.3 Variasi sudut/posisi presenter | Dataset kita tidak merekam variasi sudut; butuh pengujian baru |
| §1.5 Manfaat | Kita SUDAH punya subbab Manfaat Penelitian |
| §2.1 Smart Hybrid Classroom | Beda domain aplikasi |

---

## E. CATATAN STRATEGIS (nilai jual kita vs Thoriq)

- **Protokol**: Thoriq random split (optimistis); kita subject-wise (jujur).
  Ini KEUNGGULAN kita — sudah dibahas di §2.6 + Bab 4 + Bab 5.
- **Jumlah subjek**: Thoriq 7 subjek; kita 5 subjek (73% satu subjek — sudah
  diakui jujur sebagai keterbatasan).
- **Kelas gestur**: Thoriq 3 kelas (next/prev/still); kita 5 kelas
  (no_gesture, rotate_left, rotate_right, swipe_left, swipe_right).
- **Fitur**: Thoriq 67 fitur (63 pose + handedness + lintasan wrist); kita
  31 fitur (lebih ringkas, tahan posisi).
- **Output**: Thoriq kontrol slide (TCP+PyAutoGUI); kita kontrol TV (IR, NEC).
- **Macro-F1**: Thoriq laporkan akurasi + macro-F1 di abstrak. Kita bisa sebut
  macro-F1 0,74 ≈ akurasi 74% (tabel per kelas sudah ada) — konsisten dengan
  keputusan "akurasi sebagai metrik utama" (lihat revisi dosen sebelumnya).

---

## URUTAN PENGERJAAN YANG DISARANKAN

1. **A1 + A2** (tabel konfigurasi pelatihan + arsitektur) — paling mudah, data ada.
2. **A3** (subbab analisis kesalahan + tabel confusion matrix angka).
3. **B1** (flowchart alur keputusan runtime) — jawab "lebih digambarkan" dosen.
4. **B2 + B3** (persamaan + tabel komposisi fitur) — perkuat Bab 3.
5. **C3** (latensi P95 dari log) — tanpa Raspi.
6. **C4** (tabel rangkuman hasil) — setelah C3.
7. **B4 + B5** (gambar visualisasi dataset) — butuh skrip matplotlib.
8. **C1 + C2** (beban komputasi + FPS baseline) — butuh sesi Raspi.

> Update tiap item selesai + catat di laporan.md.
