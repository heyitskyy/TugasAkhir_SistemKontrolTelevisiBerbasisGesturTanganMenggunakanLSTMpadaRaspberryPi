# ✅ DAFTAR DATA DUMMY — SEMUA SUDAH DIGANTI DATA NYATA

> File ini sebelumnya melacak angka DUMMY/PLACEHOLDER yang diisi pada 22 Nov
> 2026. **Per 3 Des 2026, seluruh data dummy sudah diganti hasil uji nyata.**
> File disimpan sebagai arsip riwayat.

## 1. Tabel Variasi Kondisi (Bab 4) — ✅ SELESAI (3 Des)

- **File:** `BUKUTA/template-buku-ta-its-main/bab/4-pengujian-analisis.tex`
- **Tabel:** `tab:akurasi-variasi-kondisi` (subbab 4.4.4) — kini **Tabel 4.13**
- **Angka NYATA hasil uji 3 Des 2026 (5 gestur × 5 percobaan per kondisi):**
  - Pencahayaan terang: 22/25 (88%) — swipe_right 3× jatuh ke no_gesture
  - Pencahayaan normal: 25/25 (100%)
  - Pencahayaan gelap: 25/25 (100%)
  - Jarak dekat (±0,5 m): 24/25 (96%) — swipe_right 1× jatuh ke no_gesture
  - Jarak sedang (1,0–1,5 m): 25/25 (100%)
  - Jarak jauh (±2,5 m): 25/25 (100%) — gestur OK; enabler thumbs-up beberapa
    kali perlu pengulangan (tangan kecil di frame)
- Temuan tambahan: 1 pemicuan tidak disengaja saat tangan bergerak bebas
  (konsisten dengan hasil uji false positive).
- Bukti foto pengujian: `gambar/UJI_TERANG1M.jpeg`, `UJI_NORMAL1M.jpeg`,
  `UJI_GELAP1M.jpeg`, `UJI_JARAK0.5M.jpeg`, `UJI_JARAK2.5M.jpeg`.

## 2. Ringkasan Hasil Penelitian (Bab 4) — ✅ SUDAH DITINJAU

- Tabel rangkuman (tab:rangkuman-hasil-pengujian) sudah memuat data C1/C2
  terbaru (FPS baseline 30,0; CPU 19,5%; RAM 460,9 MB; suhu 43,3°C).

## Data uji Raspi 3 Des 2026 (baru, FINAL)

- **C1 beban komputasi**: CPU avg 19,5% / P95 37,0% / max 57,6%; RAM avg
  460,9 MB / max 574,9 MB; suhu avg 43,3°C / max 53,0°C; throttling 0x0
  (894 sampel, 15 menit, `result/beban_sistem_log.csv` di Raspi).
- **C2 FPS baseline kamera**: 30,0 FPS rata-rata (25,6–34,0) tanpa pipeline.
- Skrip: `Code di Raspi/log_beban_sistem.py`, `Code di Raspi/tes_fps_kamera.py`.

## Sudah FINAL (bukan dummy) — jangan diubah tanpa data baru

- Akurasi offline subject-wise 74%, random split 94,67%, per-kelas, per-varian,
  per-kondisi metadata, validasi konversi TFLite
- FPS: 16,5 aktif (15–18), 7–11 idle; inferensi 1,60 ms
- False positive: 11 trigger/15 mnt, 3 salah (27%), akar = enabler permisif
- Akurasi real-time: 100% (60 percobaan, penguji = subjek latih, jarak 1,0–1,5 m)
- Fungsional TV: 100% (40 percobaan), latensi proses 3,4 ms
- Sensitivitas jarak: tabel skala fitur (0,48 dekat vs 0,08–0,29 latih)
- Kesimpulan & saran Bab 5 (butir 1–5)
