# Notes Bab 4 — Checklist Input Mandiri

Panduan hal-hal yang **harus kamu kerjakan/isikan sendiri** di `konten/4-lainnya.tex`.
Item tanpa tanda `[x]` belum dikerjakan. Hapus komentar `% [TODO]` di file `.tex`
setelah item selesai.

Kompilasi selalu dengan **pdflatex** (bukan xelatex) agar font konsisten:

```
pdflatex -interaction=nonstopmode main.tex   (jalankan 2x)
```

---

## 4.1 Hasil Pelatihan dan Evaluasi Model

### 4.1.1 Hasil Pembentukan Dataset — SUDAH TERISI
- [x] Tabel data mentah per kelas (276 sekuens)
- [x] Tabel pembagian latih/uji (220/56)
- [ ] Jika dataset final bertambah (pengambilan ulang/variasi), **perbarui angka kedua tabel**

### 4.1.2 Analisis Metrik Evaluasi Model — SUDAH TERISI
- [x] Grafik loss, akurasi, confusion matrix + analisis
- [ ] Jika model dilatih ulang dengan dataset final, ganti:
      `gambar/loss_plot.png`, `gambar/accuracy_plot.png`, `gambar/confusion_matrix.png`
      dan nilai test loss/accuracy di teks

### 4.1.3 Perbandingan Metrik per Variasi Kondisi — KOSONG (TODO besar)
Yang perlu dikerjakan:
- [ ] Ambil data tambahan dengan kondisi berbeda, pilih salah satu skema:
      - Pencahayaan: terang vs redup, atau
      - Jarak: dekat vs jauh, atau
      - Gabungan beberapa kondisi
- [ ] Latih/evaluasi model per kondisi (atau latih gabungan, evaluasi per kondisi)
- [ ] Buat tabel: kondisi vs akurasi/precision/recall/F1
- [ ] Tulis analisis: kondisi mana yang menurunkan performa & kenapa

### 4.1.4 Hasil Konversi dan Kuantisasi Model — SETENGAH TERISI
- [x] Narasi format model (.keras/.h5/.tflite) + artefak pendukung
- [ ] Isi tabel perbandingan (kerangka tabel sudah ada sebagai komentar di .tex):

  | Format | Ukuran File | Akurasi | Waktu Inferensi |
  |--------|-------------|---------|-----------------|
  | .keras | ±491 KB     | ...     | ...             |
  | .tflite| ±316 KB     | ...     | ...             |

  Cara ukur waktu inferensi: jalankan inferensi ~100x di Raspi,
  ambil rata-rata waktu per panggilan `interpreter.invoke()`.
- [ ] Tulis analisis dampak kuantisasi (akurasi turun? seberapa cepat?)

---

## 4.2 Hasil Implementasi Perangkat Keras — SUDAH TERISI
- [x] Foto alat (`gambar/Alat.jpg`) + implementasi di TV (`gambar/ImplementasiAlat.jpg`)
- [ ] Opsional: foto final jika penempatan alat berubah

---

## 4.3 Hasil Implementasi Perangkat Lunak — SUDAH TERISI
- [x] Tabel konfigurasi parameter (resolusi, ambang kelas, stabilisasi, cooldown)
- [x] Penjelasan pipeline & inferensi TFLite + mekanisme stabilisasi/anti-flicker
- [ ] **GANTI GAMBAR PLACEHOLDER**: screenshot program di Raspi
      (overlay landmark + teks Raw/Stable/FPS/Buffer) →
      simpan sebagai `gambar/TampilanProgram.png`, lalu ubah path
      `\includegraphics` di 4.3.1 dan hapus komentar `% [TODO]` di bawahnya.
      Saat ini masih memakai `ImplementasiAlat.jpg` sebagai placeholder.

---

## 4.4 Hasil Pengujian Sistem Terintegrasi — KERANGKA SUDAH ADA, TINGGAL ISI ANGKA

Kerangka narasi + tabel sudah ditulis di `.tex`. Yang perlu kamu lakukan
adalah menjalankan pengujian di Raspi lalu mengganti tanda `...` dan
`[TODO: ...]` dengan hasil nyata.

### 4.4.1 Pengujian Akurasi Deteksi Real-Time → Tabel `tab:akurasi-realtime`
- [ ] Jalankan `test_gesture_raspi.py` di Raspi
- [ ] Tiap gestur 15x; percobaan benar = label `Stable:` sesuai gestur
- [ ] Isi kolom **Benar** dan **Akurasi (%)** per gestur (5 baris + rata-rata)
- [ ] Isi `[TODO]` di paragraf analisis: gestur terbaik/terburuk, pola
      kesalahan (label apa yang muncul saat salah), dugaan penyebab,
      dan nilai akurasi rata-rata

### 4.4.2 Pengujian FPS → Tabel `tab:fps-raspi`
- [ ] Catat FPS dari overlay `FPS:` saat tangan terdeteksi vs tidak
- [ ] Ukur waktu inferensi per sekuens: ulang `interpreter.invoke()` ~100x,
      ambil rata-rata (bisa digabung dengan pengukuran 4.1.4)
- [ ] Isi `[TODO]` di paragraf analisis: nilai FPS aktual dan tahap
      yang jadi bottleneck (MediaPipe vs inferensi)

### 4.4.3 Pengujian Variasi Kondisi → Tabel `tab:akurasi-variasi-kondisi`
- [ ] Uji 3 kondisi pencahayaan (terang/normal/redup) dan 3 jarak
      (dekat/sedang/jauh) — 5x per gestur per kondisi
- [ ] Isi kolom **Benar** per kondisi + estimasi jarak dalam cm
      (total percobaan per baris = 25, sesuaikan jika beda)
- [ ] Isi `[TODO]` di paragraf analisis: kondisi terbaik/terburuk + penyebab

### 4.4.4 Pengujian Fungsional Kontrol Televisi → Tabel `tab:hasil-fungsional-tv`
PREREQUISIT: kode pengiriman sinyal IR belum ada di `test_gesture_raspi.py`
(program baru sampai prediksi stabil). Perlu:
- [ ] Tambahkan modul pengiriman IR (pigpio/irrp atau LIRC) yang dipicu saat
      `stable_label` terpicu setelah cooldown
- [ ] Cek & sesuaikan tabel pemetaan gestur → perintah
      (`tab:pemetaan-gestur-perintah`, default: swipe=channel, rotate=volume)
- [ ] Uji tiap perintah 10x end-to-end (gestur → IR → TV merespons)
- [ ] Isi kolom **Berhasil**, **Keberhasilan (%)**, **Latensi Rata-rata (s)**
      (latensi diukur manual: stopwatch/video dari gestur selesai → TV bereaksi)
- [ ] Isi `[TODO]` di paragraf analisis: tingkat keberhasilan keseluruhan,
      latensi rata-rata, dan penyebab kegagalan jika ada

---

## 4.5 Ringkasan Hasil Penelitian
- [ ] Tulis setelah semua 4.4 selesai: rangkum performa model,
      performa real-time di Raspi, tingkat keberhasilan kontrol TV,
      dan jawaban terhadap tujuan penelitian di Bab 1

---

## Catatan Konsistensi (CEK SEBELUM SIDANG)
1. Bab 3 menyebut **63 fitur** (koordinat x,y,z langsung) dan split **70/15/15**,
   sedangkan implementasi pakai **31 fitur** dan split **220/56** → samakan.
2. Folder `dataset_v3` memakai kelas `next/prev/still` (3 kelas) sedangkan
   Bab 4 memakai 5 kelas (`no_gesture`, `rotate_left/right`, `swipe_left/right`) →
   pastikan dataset final yang mana yang dilaporkan.
3. Pemetaan gestur → perintah TV di Bab 3 (channel/volume) harus sama dengan
   hasil pengujian 4.4.4.
4. Nilai ambang kelas di tabel 4.3 diambil dari `CLASS_MIN_CONFIDENCE` di
   `Code di Raspi/test_gesture_raspi.py` — jika nanti di-tune ulang saat
   kalibrasi, perbarui tabelnya.
5. Hapus seluruh komentar `% [TODO]` dan placeholder `[TODO: ...]` sebelum sidang.
