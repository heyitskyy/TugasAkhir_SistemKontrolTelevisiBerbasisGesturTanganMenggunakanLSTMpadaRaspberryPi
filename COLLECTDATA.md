# 📖 Panduan Penggunaan Web Data Collector (Tugas Akhir ITS)

Dokumen ini berisi panduan langkah demi langkah (*step-by-step*) untuk menjalankan dan menggunakan aplikasi **Web Data Collector** dataset gestur tangan.

Aplikasi ini menggunakan arsitektur **MJPEG streaming server-side** dengan MediaPipe Python, mengekstrak **31 fitur matematis** (jarak & sudut jari), dan merekam **30 frame per sequence** secara identik dengan konfigurasi pada **Raspberry Pi** (`ambildata_v2.py`).

---

## 📋 1. Prasyarat (*Prerequisites*)

Pastikan Python dan dependensi berikut sudah terinstal di sistem Anda:

```bash
pip install opencv-python mediapipe flask numpy pygrabber
```

> **Catatan:** `pygrabber` digunakan untuk mendeteksi nama asli perangkat kamera yang terhubung di Windows secara otomatis (misal: *Logi C615 HD WebCam* dan *USB2.0 HD UVC WebCam*).

---

## 🚀 2. Langkah-Langkah Menyalakan (*Step-by-Step*)

### Langkah 1: Pastikan Kamera Tidak Dipakai Aplikasi Lain
> ⚠️ **Sangat Penting:** Di sistem operasi Windows, sebuah webcam fisik hanya dapat diakses secara eksklusif oleh **1 aplikasi pada satu waktu**.
* Tutup jendela **Windows Settings > Cameras > Preview**.
* Tutup aplikasi **Camera bawaan Windows**, **OBS**, **Zoom**, **Google Meet**, atau script Python lain yang sedang mengakses kamera (misal `collectdata_thoriq.py`).

### Langkah 2: Buka Terminal
Buka PowerShell, Command Prompt, atau Terminal di root folder proyek:
```powershell
d:
cd d:\TA_Gesture
```

### Langkah 3: Jalankan Web Collector
Jalankan file `app.py` yang ada di dalam folder `web_collector`:
```bash
python web_collector/app.py
```
*Atau masuk ke direktori `web_collector`:*
```bash
cd web_collector
python app.py
```

Jika berhasil, di terminal akan muncul pesan:
```text
============================================================
  WEB DATA COLLECTOR - Gesture TA ITS (Mode Laptop)
  Penyimpanan: d:\TA_Gesture\dataset_laptop
  (Terpisah dari dataset Raspi - Fresh Start)
  Buka Browser: http://localhost:5000
  Arsitektur: MJPEG Stream (tanpa WebSocket)
  Sequence ID berikutnya: #1
  Statistik dataset laptop: {'swipe_right': 0, ...}
============================================================
 * Running on http://127.0.0.1:5000
```

### Langkah 4: Buka di Browser
Buka browser favorit Anda (Chrome / Edge / Firefox) dan buka tautan:
👉 **[http://localhost:5000](http://localhost:5000)**

---

## 🎮 3. Panduan Penggunaan Antarmuka (Web UI)

### A. Memilih Kamera (Webcam Laptop / Logitech C615)
* Pada navbar bagian kanan atas, terdapat dropdown **Kamera**.
* Pilih kamera yang ingin Anda gunakan:
  * `[0] USB2.0 HD UVC WebCam` (Kamera bawaan laptop)
  * `[1] Logi C615 HD WebCam` (Webcam eksternal Logitech)
* Kamera akan berganti seketika tanpa perlu me-restart server.

### B. Memilih Target Gestur
Pilih gestur yang akan direkam melalui chip di atas tampilan kamera atau tekan tombol angka di keyboard:
* **`1`** : `swipe_right` (Next Channel / CH+)
* **`2`** : `swipe_left` (Prev Channel / CH-)
* **`3`** : `rotate_right` (Volume Up / VOL+)
* **`4`** : `rotate_left` (Volume Down / VOL-)
* **`5`** : `no_gesture` (Idle / Negatif)

### C. Mengatur Metadata Sesi
Di panel sebelah kanan, sesuaikan kondisi pengambilan data:
* **Subjek**: Isi kode/nama responden (contoh: `S01`, `S02`) lalu klik **Set**.
* **Jarak**: Klik tombol cycle `↻` untuk mengubah jarak (1.0m, 1.5m, 2.0m, 2.5m, 3.0m).
* **Cahaya**: Normal / Terang / Redup.
* **Tangan**: Right / Left.
* **Posisi**: Duduk / Berdiri.
* **Kecepatan**: Normal / Cepat / Lambat.

### D. Mengambil Data (Rekam)
1. Posisikan tangan di depan kamera hingga skeleton 21 titik terdeteksi (muncul badge hijau `✋ Hand OK`).
2. Tekan tombol **`▶ Rekam`** atau tekan tombol **`[Spasi]`** di keyboard.
3. Sistem akan membunyikan audio cue dan menampilkan hitungan mundur 3 detik (**3... 2... 1...**).
4. Lakukan gestur secara alami selama proses perekaman (30 frame).
5. Saat selesai, terdengar nada konfirmasi ganda (*double-beep*) dan data otomatis tersimpan ke CSV.

### E. Fitur Tambahan
* **Auto-Record loop**: Centang opsi ini jika ingin merekam berulang kali secara otomatis dengan jeda 2.5 detik setiap kali sequence selesai.
* **📸 Snap Foto**: Tekan tombol ini (atau shortcut **`[C]`**) untuk mengambil foto frame bersih tanpa anotasi, tersimpan langsung di folder `dataset_laptop/photos/` untuk bukti & lampiran skripsi.
* **↺ Undo**: Tekan tombol ini (atau shortcut **`[Z]`**) jika gerakan terakhir salah dan ingin dihapus dari dataset.

---

## ⌨️ 4. Tabel Shortcut Keyboard

| Tombol Keyboard | Fungsi |
| :---: | :--- |
| **`Spasi`** / **`R`** | Mulai Rekam (Countdown 3 detik) |
| **`C`** / **`F`** | 📸 Snap Foto Bukti Skripsi |
| **`E`** / **`Esc`** | Batal Rekam saat countdown/proses rekam |
| **`Z`** | ↺ Undo sequence terakhir yang baru tersimpan |
| **`1` – `5`** | Ganti Target Gestur (1: swipe_right s/d 5: no_gesture) |
| **`D`** | Ganti Jarak Pengambilan Data (Cycle) |
| **`L`** | Ganti Kondisi Cahaya (Normal, Terang, Redup) |
| **`H`** | Ganti Tangan (Right / Left) |
| **`P`** | Ganti Posisi Subjek (Duduk / Berdiri) |
| **`V`** | Ganti Variasi Kecepatan (Normal, Cepat, Lambat) |
| **`A`** | Toggle Aktif/Nonaktif Auto-Record Loop |

---

## 📂 5. Struktur Penyimpanan Dataset (Pemisahan Laptop vs Raspi)

Untuk menjaga integritas data dan memungkinkan perbandingan (*comparative study*) antara pengujian di laptop dan Raspberry Pi, penyimpanan data dipisahkan secara tegas:

### A. Dataset Hasil Pengambilan Laptop (Web Collector)
Semua sequence baru yang diambil lewat Web Collector disimpan di dalam folder khusus **`d:/TA_Gesture/dataset_laptop/`** (fresh start mulai dari sequence **#1**):

| Berkas | Lokasi | Keterangan |
| :--- | :--- | :--- |
| **`dataset_features_laptop.csv`** | `dataset_laptop/` | Format murni 31 fitur: `sequence_id`, `frame_id`, 31 fitur, `label`. |
| **`dataset_features_metadata_laptop.csv`** | `dataset_laptop/` | Format lengkap dengan metadata: subject, distance, lighting, hand, posture, speed. |
| **`dataset_manifest_laptop.csv`** | `dataset_laptop/` | Ringkasan 1 baris per sequence (ID, subjek, kondisi, jumlah frame, rata-rata FPS). |
| **`photos/`** | `dataset_laptop/photos/` | Snapshot foto `.jpg` bukti skripsi dari webcam laptop/Logitech. |

### B. Dataset Asli Raspberry Pi (Tetap Utuh & Terlindungi)
Dataset asli dari Raspberry Pi (`ambildata_v2.py`) tetap aman di root folder tanpa tersentuh atau tertimpa:
* `d:/TA_Gesture/dataset_features_v2.csv` (Sequence #1 s/d #324)
* `d:/TA_Gesture/dataset_features_metadata.csv`
* `d:/TA_Gesture/dataset_manifest.csv`
* `d:/TA_Gesture/dataset_photos/`

Dengan pemisahan ini, Anda dapat:
1. Mengambil data baru di laptop secara bersih (*fresh start* mulai dari 0).
2. Membandingkan performa model jika dilatih dengan data Raspi murni vs data Laptop vs kombinasi keduanya.

---

## ❓ 6. Pertanyaan Umum & Troubleshooting (FAQ)

### Q1: Kamera Tidak Terdeteksi / Muncul Layar Hitam?
* **Penyebab**: Windows masih mengunci perangkat kamera di aplikasi lain.
* **Solusi**: Tutup jendela preview kamera di **Windows Settings** atau aplikasi **Camera**, lalu segarkan (*refresh*) halaman web di browser.

### Q2: Port 5000 Sudah Terpakai (*Address already in use*)?
* Jalankan perintah berikut di PowerShell untuk mematikan proses lama yang masih menahan port 5000:
  ```powershell
  Stop-Process -Id (Get-NetTCPConnection -LocalPort 5000).OwningProcess -Force
  ```
  Kemudian jalankan ulang `python web_collector/app.py`.

### Q3: Kenapa FPS Terbaca 15–20 FPS di Logitech C615?
* Kamera Logitech memiliki fitur hardware **RightLight™ (Auto-Exposure)**. Pada pencahayaan ruangan normal, sensor kamera otomatis memperlambat kecepatan shutter agar tangkapan gambar terang.
* **Solusi**: Tambahkan pencahayaan lampu ruangan atau hadapkan kamera ke arah sumber cahaya. Sensor Logitech otomatis menaikkan framerate ke **28–30 FPS penuh**.
* **Penting**: FPS 17–20 di dalam ruangan tetap **sangat valid dan aman** untuk dataset skripsi karena perhitungan MediaPipe dan koordinat 31 fiturnya tetap akurat.
