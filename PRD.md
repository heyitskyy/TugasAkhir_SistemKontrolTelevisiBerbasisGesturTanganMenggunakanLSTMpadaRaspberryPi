# PRD — Sistem Deteksi Gestur Tangan Dinamis untuk Kontrol TV (Tugas Akhir ITS)

**Versi:** 1.2 | **Tanggal:** 2026-11-20
**Pipeline:** MediaPipe Hands (21 landmark) → 31 fitur (jarak & sudut jari) → 30 frame/sekuens → LSTM → TFLite → Raspberry Pi

**Protokol evaluasi (arahan dosen):** **subject-wise split** — subjek train & test dipisah
total (test = orang yang tak pernah dilihat model). Validation untuk pemilihan model diambil
dari subjek train, bukan subjek test, agar test set 100% tidak bocor. Random split 80/20 hanya
dipakai sebagai referensi (angkanya *inflated* karena kebocoran antar-subjek).

---

## 1. Latar Belakang & Tujuan

Membangun model klasifikasi gestur tangan dinamis real-time untuk kontrol televisi
(CH+/CH−/VOL+/VOL−/idle) yang berjalan di Raspberry Pi dengan latensi rendah,
serta membandingkan kualitas dataset antara pengambilan di Raspberry Pi vs laptop
(*comparative study* untuk Bab 4).

**Kelas gestur (5):** `swipe_right`, `swipe_left`, `rotate_right`, `rotate_left`, `no_gesture`

**Definisi "optimal" proyek ini:** bukan sekadar jumlah sekuens, melainkan
akurasi & generalisasi lintas subjek, dengan confusion matrix bersih di semua kondisi metadata.

---

## 2. Status Saat Ini (Per 20 Nov 2026)

### Sudah selesai
- [x] Web Data Collector (`web_collector/app.py`) — MJPEG stream, 31 fitur identik konfigurasi Raspi
- [x] Dataset Raspi utuh: 324 sekuens (`dataset_features_v2.csv`)
- [x] Dataset laptop: **750 sekuens (150/kelas, seimbang)** di `dataset_laptop/`
- [x] Model baseline dari data Raspi (`model/`), training pipeline (`train_lstm.ipynb`)
- [x] Kebiasaan backup dataset (`.backup.csv`, `.bak3` sudah ada)
- [x] **FASE 1 selesai** — baseline, LOSO, subject-wise split, eksperimen anti-overfitting
  (skrip: `train_baseline_laptop.py`, laporan: `result/baseline_laptop/`)
- [x] **Pilot deployment ke Raspi (19 Nov)** — export TFLite (321 KB, TFLITE_BUILTINS murni),
  validasi lokal identik dengan Keras (max diff 2.98e-07, 100/100 prediksi sama, akurasi 75%),
  live di Raspi: rotate terdeteksi benar dengan confidence 89–99.9% pada orang di luar subjek training.
  Model lama Raspi dibackup ke `~/TA/model/backup_raspi_lama/`.
- [x] **FASE 5 inti selesai (20 Nov)** — sistem end-to-end berfungsi penuh di Raspi:
  gestur → TFLite → IR (GPIO 17, NEC, carrier 38 kHz) → **TV merespons nyata**
  (volume & channel terkontrol, keempat gestur teruji). Detail di bawah.

### Progress 20 Nov 2026 — Sistem End-to-End (FASE 5)

**A. Integrasi IR dispatch (`Code di Raspi/test_gesture_raspi.py`)**
- Mapping gestur → aksi: `swipe_right`→CH+, `swipe_left`→CH−, `rotate_right`→VOL+, `rotate_left`→VOL−
- Kirim via `ir-ctl -d /dev/lirc0 -c 38000 -D 50 --send result/ir_codes/<aksi>.ir`
- Env var: `ENABLE_IR_SEND=0` (dry-run) / `=1` (full); `IR_CODES_DIR`, `IR_CARRIER_HZ`, `IR_DUTY_CYCLE`
- IR dikirim lewat **ThreadPoolExecutor 1 worker (background)** → loop kamera tidak menunggu
  `ir-ctl` (~50–70 ms) → FPS naik 14.8 → 16.5 (min 13 → min 15, lolos target)
- Dispatch hanya jalan saat mode kontrol AKTIF (enabler thumbs-up), melewati cooldown & threshold

**B. Instrumentasi performa (`result/performance_log.csv` di Raspi)**
- Kolom: timestamp, gesture, action, ir_sent, confidence, inference_ms, fps, trigger_latency_ms
- Fix header CSV: cek `getsize() > 0` (file kena-kill `timeout` dianggap sudah ber-header)

**C. Debugging IR — pelajaran penting**
- Kode remote TIDAK bermasalah (capture NEC valid, checksum oke). Penyebab TV diam:
  1. **Carrier belum diset 38 kHz** → fix: `-c 38000 -D 50` di tiap kirim
  2. **Arah LED** — IR butuh line-of-sight ±30° ke receiver TV (2/5 kirim gagal saat aim miring)
- Trik debug: lihat LED lewat kamera HP (kedip = hardware & GPIO oke)

**D. Hasil uji live di Raspi (run 150 dtk, mode FULL, pengguna di luar subjek train)**

| Metrik | Hasil | Target PRD | Status |
|---|---|---|---|
| FPS real-time | **16.5** (min 15, max 18) | ≥ 15 | ✅ |
| Inference per sekuens | **1.60 ms** | — | ✅ |
| Trigger latency | **3.3 ms** | — | ✅ |
| Trigger IR sukses | 66/66 & 47/47 (2 run) | — | ✅ |
| Gestur teruji live | keempatnya (swipe R/L, rotate R/L) → TV merespons | — | ✅ |
| False positive `no_gesture` | 0 selama sesi tes (uji jangka panjang belum) | rendah | ⏳ |

**Temuan untuk Bab 4:** inferensi LSTM-TFLite hanya ~1.6 ms → **bottleneck ada di MediaPipe
landmark detection**, bukan model. Confidence live umumnya 90–100%.

**Setup teknis yang harus diingat:**
- Python Raspi: **`/home/kyy/Desktop/projects/mp_env/bin/python`** (mediapipe+sklearn lengkap;
  pyenv 3.11.2 tidak punya sklearn, system 3.13.5 tidak punya mediapipe)
- Wajib `cd ~/TA` dulu (path relatif: `model/`, `result/ir_codes/`)
- IP Raspi `10.156.167.30`, user `kyy` (SSH key laptop sudah terpasang)
- GPIO: TX=17 (`/dev/lirc0`), RX=18 (`/dev/lirc1`); overlay aktif di `/boot/firmware/config.txt`
- Kode remote: NEC, address 0x04 — VOL+ 0x02, VOL− 0x03, CH+ 0x06, CH− 0x07 (laporan_ir_remote.md)
- Backup di Raspi: `~/TA/test_gesture_raspi.py.bak-20261120`
- Panduan lengkap cara pakai: **`STEP.md`** (laptop + Raspi + troubleshooting)

### Celah kualitas data laptop (hasil audit manifest)
| Masalah | Kondisi | Target |
|---|---|---|
| Bias subjek | 550/750 (73%) dari subjek Zaky | Tiap subjek non-Zaky minimal ~150/kelas gabungan |
| Jarak | 1.0m dominan (300), **3.0m = 0** | Tambah data 2.5–3.0m |
| Cahaya | Normal 700, Redup 50, **Terang 0** | Tambah Redup & Terang |
| Tangan | Right 600 vs Left 150 (4:1) | Tambah Left hand |
| Kecepatan | Normal 700, Cepat 50, **Lambat 0** | Isi Lambat secukupnya (~20–30/kelas) |

### Keputusan arah yang sudah diambil
- **Arahan dosen (20 Nov): selesaikan sistem dulu, baru robust-kan data** — FASE 2
  (pengambilan data tambahan) DITUNDA; fokus ke FASE 4–5 (deployment & pengujian).
  Justifikasi: model 74% sudah cukup untuk membuktikan sistem; angka final menyusul
  setelah dataset diperkuat.
- **Train baseline sekarang**, jangan tunggu data "selesai" — model pertama
  dipakai sebagai alat diagnostik untuk pengambilan data targeted.
- Kecepatan gestur didefinisikan **operasional berdasarkan durasi** (Bab 3):
  Cepat ≈ 0.3s, Normal ≈ 0.5–0.6s, Lambat ≈ 0.9–1.2s
  (Lambat harus tetap selesai dalam window 30 frame ≈ 1–1.7s).
- Data "terlalu cepat sampai landmark hilang" tidak masuk dataset:
  auto-reject saat miss > 5 frame (`MAX_MISS_FRAMES`, app.py:34).

### Hasil FASE 1 (eksperimen, protokol subject-wise bersih — test = Devanka + Yoga, unseen)
| Varian | Konfigurasi | Train | Val | **Test (unseen)** |
|---|---|---|---|---|
| Random split 80/20 (referensi, bocor) | model asli | 100% | — | 94.67% |
| `control` | model asli, tanpa aug | 98.9% | 95.9% | 69.0% |
| `aug` (agresif) | LSTM 32→16, dropout 0.5, L2, aug x4 | 96.2% | 98.0% | 69.0% |
| **`augmid` (TERPILIH)** | LSTM 64→32, dropout 0.4, L2, aug x2 | 98.4% | 100% | **74.0%** |

**Temuan kunci:**
- Angka generalisasi jujur saat ini **74%** (bukan 94.67% — itu inflated karena kebocoran antar-subjek).
- Regularisasi **agresif merugikan** (underfit, sama dengan tanpa aug). Titik optimal = regularisasi **moderat**.
- Plafon model-side tercapai ~74%; semua varian mentok pada pola **Devanka ~88% vs Yoga 50–60%**
  (Yoga *out-of-distribution*). Sisa gap ke 90% **hanya bisa ditutup keragaman subjek** (FASE 2).
- Error hotspot: `no_gesture` (precision ~0.52) & `swipe_right` (recall ~0.50) — banyak gestur
  subjek asing jatuh ke `no_gesture`.

### Konfigurasi model resmi (dipakai mulai sekarang)
> **`augmid`**: LSTM 64→32 (unroll) + L2(1e-4), Dropout 0.4/0.4/0.3, augmentasi train x2
> (noise + time-warp + amplitude scale), EarlyStopping patience 15, validation 15% dari subjek train.
> Jalankan: `python train_baseline_laptop.py augmid`
> Artifact: `model/baseline_laptop/best_augmid_subject_split.keras` + `scaler_augmid_subject_split.pkl`

---

## 3. Roadmap Fase Berikutnya

### FASE 1 — Baseline Training (data laptop 750 seq) ✅ **SELESAI**
**Tujuan:** mendapat gambaran kualitas data & titik lemah, bukan angka maksimal.

1. Snapshot dataset: copy `dataset_laptop/*.csv` ke `dataset_laptop/snapshot_750/` (reproducible).
2. Train LSTM dengan arsitektur & hyperparameter **identik model Raspi** (apple-to-apple).
3. Evaluasi:
   - Confusion matrix per kelas (rotasi vs swipe jangan sampai tertukar)
   - Akurasi di-slice per kondisi metadata (subjek, cahaya, tangan, jarak)
   - *Leave-one-subject-out*: holdout Zaky vs holdout subjek lain → ukur bias subjek
4. Catat temuan: kelas mana saling tertukar, kondisi mana akurasinya anjlok.

**Acceptance criteria:** baseline terlatih + laporan diagnostik (kondisi lemah teridentifikasi).
**Anti-pattern yang dihindari:** over-tuning hyperparameter di data yang 73% satu subjek.

### FASE 2 — Targeted Data Collection (menambal celah, bukan menambah total) ← **SEKARANG**
**Tujuan:** menutup celah FASE 1, urutan prioritas:

1. **Subjek tambahan (prioritas #1)** — rekrut ≥2–3 orang baru, ~30 sekuens/kelas/orang
2. Left hand, kondisi Redup & Terang
3. Kecepatan Lambat (sesuai definisi durasi di atas) & Cepat tambahan
4. Jarak 2.5m & 3.0m (uji batas deteksi MediaPipe)

**Target tambahan:** ~250–350 sekuens baru → total ~1000–1100, tetap seimbang antar kelas.

**Acceptance criteria:** distribusi manifest tidak lagi didominasi satu subjek (<50%);
tidak ada kombinasi kondisi utama dengan 0 data.

### FASE 3 — Retrain & Analisis Komparatif
1. Retrain dengan dataset yang diperbaiki memakai konfigurasi resmi `augmid`, protokol subject-wise.
2. Bandingkan tiga skenario (bahan Bab 4):
   - A: data Raspi murni (324 seq)
   - B: data laptop murni (~1000 seq)
   - C: kombinasi Raspi + laptop
3. Ukur dampak tiap tambahan data ("baseline 750 → +X → akurasi naik Y").

**Acceptance criteria:** skenario terbaik terpilih dengan justifikasi kuantitatif;
akurasi test **subject-wise** ≥ 90% *dan* LOSO tidak anjlok drastis.

### FASE 4 — Freeze Dataset & Export Model
1. Bekukan dataset final (final snapshot, tidak diubah lagi).
2. Train final dengan skenario terpilih → export `gesture_lstm.tflite` + `scaler.pkl` + `labels.txt`.
3. Uji file TFLite secara lokal (output identik dengan model Keras).

**Acceptance criteria:** artifact TFLite siap kirim ke Raspberry Pi; ukuran & latensi inferensi terukur.

### FASE 5 — Deployment & Pengujian Real-time di Raspberry Pi
1. Deploy TFLite + pipeline inferensi (`Code di Raspi/test_gesture_raspi.py` sebagai basis).
2. Ukur: FPS real-time, latensi per sekuens, akurasi live per gestur per kondisi.
3. Uji end-to-end: gestur → aksi TV (IR/MQTT sesuai arsitektur kontrol).
4. Uji false positive `no_gesture` dalam kehidupan sehari-hari (orang bergerak bebas di depan kamera).

**Acceptance criteria:** inferensi real-time di Raspi tanpa drop frame signifikan;
demonstrasi kontrol TV berfungsi; angka latensi & akurasi live terdokumentasi.

### FASE 6 — Pelaporan (Bab 4 & Lampiran)
- Tabel & grafik komparatif (fase 3), confusion matrix, foto bukti (`dataset_photos/`, `dataset_laptop/photos/`).
- Cara penulisan angka konsisten dengan metadata manifest.

---

## 4. Metrik Keberhasilan (ringkasan)

| Metrik | Target |
|---|---|
| Akurasi test **subject-wise** (metrik utama) | ≥ 90% (saat ini 74%) |
| Recall per kelas | tidak ada kelas < 80% |
| Gap akurasi LOSO (subjek tak dikenal) | < 15% dari akurasi normal |
| FPS inferensi di Raspberry Pi | ≥ 15 FPS |
| False positive `no_gesture` (live) | rendah — kuantifikasi saat FASE 5 |

---

## 5. Risiko & Mitigasi

| Risiko | Mitigasi |
|---|---|
| Subjek baru sulit direkrut → bias tetap | Augmentasi (noise, time-warp) + jujur laporkan keterbatasan generalisasi di skripsi |
| Gestur Lambat tidak muat di window 30 frame | Patuhi definisi durasi operasional; reject & retake bila tidak selesai |
| Kamera terkunci aplikasi lain saat koleksi | Cek panduan COLLECTDATA.md §6 (FAQ Q1/Q2) |
| MediaPipe gagal deteksi di 3.0m/redup | Data di-reject otomatis (miss > 5); kondisi ekstrem dilaporkan sebagai limitasi sistem |
| Overfit ke data lama saat menambah data baru | Selalu snapshot versi dataset + retrain penuh (bukan incremental training) |

---

## 6. Next Step Segera (action item)

- [x] Jalankan FASE 1: baseline training data laptop 750 seq (gunakan env `ta_lstm_env`)
- [x] Simpan laporan diagnostik baseline → tentukan urutan pengambilan data FASE 2
- [x] Terapkan subject-wise split (arahan dosen) + eksperimen anti-overfitting → `augmid` terpilih
- [x] **Pilot deployment ke Raspi berhasil (19 Nov)** — export TFLite (321 KB, TFLITE_BUILTINS murni),
  validasi lokal identik dengan Keras (max diff 2.98e-07, 100/100 prediksi sama, akurasi 75%),
  live di Raspi: rotate terdeteksi benar dengan confidence 89–99.9% pada orang di luar subjek training.
  Model lama Raspi dibackup ke `~/TA/model/backup_raspi_lama/`.
  *Catatan: ini uji integrasi; angka akurasi final menunggu dataset beku.*
- [x] **(20 Nov) Integrasi IR + end-to-end ke TV** — dispatch IR via ir-ctl (carrier 38 kHz fix),
  IR background thread (FPS 16.5, lolos target ≥15), performance_log.csv, TV merespons semua
  gestur (VOL & CH, 113 trigger sukses). Setup teknis & pelajaran debugging → lihat §2 "Progress 20 Nov".
- [x] **(21 Nov) Bab 4 BUKUTA di-rewrite ke data penelitian sebenarnya** — subbab 4.1 kini pakai
  dataset laptop 750 seq + protokol subject-wise + model augmid 74% (bukan lagi model Raspi 276 seq
  dengan akurasi 100% yang bocor). Subbab baru: "Eksperimen Anti-Overfitting" (control/aug/augmid).
  Tabel FPS (16.5 / 1.60 ms / 3.3 ms) & konversi model (.keras 491 KB → .tflite 313 KB) terisi dari
  data asli. 4 gambar baru di `BUKUTA/.../gambar/`. Kompilasi bersih (57 hal, 0 error).

### 🍓 TO-DO SAAT BUKA RASPI LAGI (butuh akses fisik ke Raspi + TV)
> Ini sisa pengujian yang **wajib dijalankan di Raspi** untuk melengkapi tabel TODO di Bab 4.
> Setelah tiap sesi: salin `~/TA/result/performance_log.csv` ke laptop → update Bab 4.

1. [ ] **FPS saat tangan TIDAK terdeteksi** — jalankan program tanpa tangan di depan kamera,
   catat nilai FPS yang tampil (isi baris kosong di Tabel 4.x "Kecepatan Pemrosesan", Bab 4)
2. [ ] **Uji akurasi real-time per gestur** — tiap gestur 15× (total 75), catat benar/salah
   → isi Tabel "Akurasi Deteksi Real-Time per Gestur" (Bab 4). Kunci: gestur paling sering salah
3. [ ] **Uji variasi kondisi live** — pencahayaan (terang/normal/redup) × jarak (dekat/sedang/jauh),
   5× per gestur per kondisi → isi Tabel "Akurasi pada Variasi Kondisi Lingkungan" (Bab 4)
4. [ ] **Uji fungsional kontrol TV terstruktur** — 10× per gestur (40 total), catat berhasil &
   latensi gestur-selesai → TV-respons → isi Tabel "Hasil Pengujian Fungsional" (Bab 4)
5. [ ] **Uji false positive `no_gesture`** — 10–15 menit orang gerak bebas tanpa gestur,
   hitung salah-trigger (sisa item FASE 5)
6. [ ] **Tangkapan layar program** (overlay landmark + Raw/Stable/FPS) → simpan sebagai
   `BUKUTA/.../gambar/TampilanProgram.png` (ganti placeholder di Bab 4)
7. [ ] Setelah semua: **freeze dataset** (`snapshot_750` = versi final v1-integrasi, FASE 4)

### TO-DO LAPORAN (tanpa Raspi, bisa dikerjakan kapan saja)
- [ ] **Bab 3 masih inkonsisten dengan Bab 4**: menyebut 63 fitur & split 70/15/15 —
  harus jadi 31 fitur & subject-wise (lihat komentar di akhir file Bab 4)
- [ ] Ringkasan hasil penelitian (akhir Bab 4) — isi setelah semua uji selesai
- [ ] FASE 6: foto bukti (`dataset_photos/`, `dataset_laptop/photos/`) ke BUKUTA
- [ ] (DITUNDA, arahan dosen — sistem dulu) FASE 2: rekam subjek baru + variasi `no_gesture`;
  cek ulang 50 sekuens Yoga (konsisten jadi subjek tersulit); setelah data baru masuk:
  `python train_baseline_laptop.py augmid` → bandingkan dengan 74%
