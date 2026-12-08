# STEP — Panduan Cepat Tugas Akhir

> Bahasa simple, langsung praktek. Semua perintah laptop dijalankan di **PowerShell** (Windows).

---

## BAGIAN 1 — Ambil Data di Laptop (Web Collector)

### 1. Buka PowerShell, masuk ke folder project

```powershell
cd D:\TA_Gesture
```

### 2. Aktifkan environment (sekali per sesi)

```powershell
ta_lstm_env\Scripts\activate
```

> Kalau error, cek foldernya ada: `ls ta_lstm_env`

### 3. Pastikan webcam tidak dipakai aplikasi lain

Tutup Zoom / Teams / OBS / aplikasi kamera Windows dulu.

### 4. Jalankan web collector

```powershell
cd web_collector
python app.py
```

### 5. Buka browser

```
http://localhost:5000
```

### 6. Isi metadata dulu (jangan asal)

| Kolom | Isi apa |
|---|---|
| Subjek | Nama orang yang gerakkan tangan |
| Jarak | 1.0 / 1.5 / 2.0 m dst — jarak tangan ke webcam |
| Cahaya | Normal / Terang / Redup |
| Tangan | Right / Left |
| Posture | Duduk / Berdiri |
| Kecepatan | Normal (0.5–0.6s) / Cepat (0.3s) / Lambat (0.9–1.2s) |

### 7. Ambil data

1. Pilih **1 gestur** (contoh: `swipe_right`)
2. Tegakkan tangan, tunggu landmark (titik-titik) muncul di tangan
3. Tekan tombol **record**, lakukan gerakan **satu kali saja** dengan lancar
4. Berhenti diam setelah gerakan selesai (biar window keisi penuh 30 frame)
5. Kalau muncul **auto-reject** → gerakanmu terlalu cepat / landmark hilang → ulangi
6. Ganti kondisi/gestur, ulangi

> **Tips:** 30 sekuens per kombinasi kondisi itu cukup. Jangan ambil semua data sekali duduk dengan kondisi sama semua.

### 8. Data tersimpan otomatis di

```
D:\TA_Gesture\web_collector\dataset_laptop\
```

### 9. Selesai ambil data → cek manifestnya

```powershell
cd D:\TA_Gesture
python -c "import pandas as pd; print(pd.read_csv('dataset_laptop/dataset_manifest_laptop.csv')['subject'].value_counts())"
```

> Pastikan tidak satu orang doang yang dominan.

### 10. Matikan collector

`Ctrl + C` di PowerShell.

---

## BAGIAN 2 — Training di Laptop

### 1. Aktifkan environment

```powershell
cd D:\TA_Gesture
ta_lstm_env\Scripts\activate
```

### 2. Train (konfigurasi resmi `augmid`)

```powershell
python train_baseline_laptop.py augmid
```

### 3. Hasilnya ada di

```
model\baseline_laptop\best_augmid_subject_split.keras
model\baseline_laptop\scaler_augmid_subject_split.pkl
result\baseline_laptop\   (laporan)
```

### 4. Export ke TFLite + validasi

```powershell
python export_tflite_augmid.py
python validate_tflite_augmid.py
```

---

## BAGIAN 3 — Kirim Model ke Raspberry Pi

IP Raspi: **10.156.167.30** | user: `kyy` | password: *(password SSH kamu)*

### 1. Kirim file (di PowerShell laptop)

```powershell
cd D:\TA_Gesture

scp model\deploy_augmid\gesture_lstm.tflite kyy@10.156.167.30:/home/kyy/TA/model/
scp model\deploy_augmid\scaler.pkl kyy@10.156.167.30:/home/kyy/TA/model/
scp model\deploy_augmid\labels.txt kyy@10.156.167.30:/home/kyy/TA/model/
```

> Hasil export ada di `model\deploy_augmid\` (3 file: tflite + scaler + labels). Wajib kirim **tiga-tiganya** sekaligus biar sinkron.

### 2. Kirim kode program kalau ada perubahan

```powershell
scp "Code di Raspi\test_gesture_raspi.py" kyy@10.156.167.30:/home/kyy/TA/test_gesture_raspi.py
```

> **Backup dulu versi lama di Raspi** kalau takut hilang:
> ```bash
> cp ~/TA/test_gesture_raspi.py ~/TA/test_gesture_raspi.py.bak-$(date +%Y%m%d)
> ```

---

## BAGIAN 4 — Jalanin di Raspberry Pi

### Cara masuk ke Raspi

**Pilihan A — langsung:** colok monitor + keyboard, buka terminal.

**Pilihan B — dari laptop (SSH):**

```powershell
ssh kyy@10.156.167.30
```

**Pilihan C — RealVNC:** buka RealVNC Viewer → connect ke `10.156.167.30` → keliatan desktop Raspi.

### Cara jalanin programnya (WAJIB pakai env mp_env)

```bash
cd ~/TA
ENABLE_IR_SEND=0 /home/kyy/Desktop/projects/mp_env/bin/python test_gesture_raspi.py
```

| Env var | Arti |
|---|---|
| `ENABLE_IR_SEND=0` | **Dry-run** — TV tidak kena apa-apa, cuma lihat deteksi |
| `ENABLE_IR_SEND=1` | **Full** — TV beneran kena CH/VOL |

### Urutan pakai

1. Program jalan → jendela kamera muncul
2. **Tahan jempol atas (thumbs-up)** ±1 detik → muncul `MODE: AKTIF`
3. Lakukan gestur → muncul `>> AKSI TV: ...` → TV bereaksi
4. Gerakan terdeteksi lagi setelah **cooldown 0.8 detik**
5. Mode mati sendiri setelah **10 detik** tidak ada gestur
6. Tekan `q` untuk keluar

### Mapping gestur → TV

| Gestur | TV |
|---|---|
| `swipe_right` | CH+ |
| `swipe_left` | CH− |
| `rotate_right` | VOL+ |
| `rotate_left` | VOL− |
| `no_gesture` | (idle) |

### Cek hasil performa (bahan Bab 4)

```bash
cat ~/TA/result/performance_log.csv
```

Isinya: waktu, gestur, aksi, IR terkirim?, confidence, inference (ms), FPS, latency (ms).

### Tes kirim IR manual (kalau TV tidak merespons)

```bash
ir-ctl -d /dev/lirc0 --send ~/TA/result/ir_codes/volume_up.ir
```

Kalau volume TV naik → hardware IR oke, masalahnya di program. Kalau tidak → cek arah LED IR / baterai / posisi.

---

## MASALAH UMUM

| Masalah | Solusi |
|---|---|
| `Kamera gagal dibuka` di Raspi | Ada proses lain pegang kamera. Matikan program python lain, jalanin ulang |
| Webcam laptop tidak muncul di collector | Tutup Zoom/Teams/dll dulu (kamera cuma bisa dipakai satu aplikasi) |
| `ModuleNotFoundError: sklearn` | Kamu pakai python yang salah. WAJIB `/home/kyy/Desktop/projects/mp_env/bin/python` (Raspi) atau `ta_lstm_env` (laptop) |
| `ir-ctl` error `Permission denied` | Cek user masuk grup: `groups kyy` — harus ada `video` |
| SSH minta password terus | Pakai key: lihat `~/.ssh/authorized_keys` sudah berisi key laptop |
| Angka akurasi anjlok di subjek baru | Itu normal — datanya masih 73% Zaky. Solusinya rekrut subjek baru (FASE 2) |

---

## RINGKASAN ALUR

```
Ambil data (web collector) → Train (augmid) → Export TFLite
→ scp ke Raspi → ENABLE_IR_SEND=1 → Tes depan TV
→ Cek performance_log.csv → Masukin ke Bab 4
```
