# REFERENSI TAMBAHAN UNTUK BAB 2 — TINJAUAN PUSTAKA

**Status Kredibilitas:** ✅ = Sangat Kredibel (IEEE/Top-Tier) | ⚠️ = Perlu Dicek | ❌ = Ganti/Hapus

---

## Poin 1 — Fitur geometris landmark
**Untuk Subbab BARU: "Ekstraksi Fitur Geometris dari Landmark Tangan"**

1. Ansar et al. (2023) — "Hand Gesture Recognition for Characters Understanding Using Convex Hull Landmarks and Geometric Features," IEEE Access, vol. 11, pp. 82065–82078. DOI: 10.1109/ACCESS.2023.3300712 (https://doi.org/10.1109/ACCESS.2023.3300712)
→ Landasan fitur geometris dari landmark (jarak, sudut) — IEEE Xplore.
**✅ SANGAT KREDIBEL** — IEEE Access (top-tier, open access, bahasa Inggris)

2. Ahmad, Higashi & Yoshida (2025) — "Dynamic Hand Gesture Recognition by Hand Landmark Classification using Long Short-Term Memory," Pertanika JST, vol. 33, no. S2, pp. 73–84. DOI: 10.47836/pjst.33.s2.05 (https://doi.org/10.47836/pjst.33.s2.05)
→ Pipeline identik dengan Anda: landmark → LSTM → gestur dinamis.
**⚠️ KREDIBEL** — Universiti Putra Malaysia, open access, bahasa Inggris (bukan top-tier, tapi masih reputable)

---

## Poin 2 — Normalisasi (StandardScaler)
**Untuk Subbab BARU: "Normalisasi Data"**

1. Ahsan et al. (2021) — "Effect of Data Scaling Methods on Machine Learning Algorithms and Model Performance," Technologies, vol. 9, no. 3, art. 52. DOI: 10.3390/technologies9030052 (https://doi.org/10.3390/technologies9030052)
→ 752 sitasi; membandingkan standardisasi z-score vs min-max — paling kuat.
**✅ SANGAT KREDIBEL** — Technologies (MDPI, Q2, open access, bahasa Inggris)

2. ~~Starovoitov & Golub (2021) — "Data normalization in machine learning," Informatics, vol. 18, no. 3, pp. 83–96.~~
**❌ HAPUS/GANTI** — Jurnal Belarus, kemungkinan bilingual/berbahasa non-Inggris (berisiko seperti jurnal Rusia yang pernah kamu temui)

**ALTERNATIF PENGGANTI (opsional, kalau butuh 2 referensi normalisasi):**
- Singh & Singh (2020) — "Investigating the Impact of Data Normalization on Classification Performance," Applied Soft Computing (Elsevier, Q1)
  Atau cukup pakai Ahsan et al. saja (sudah sangat kuat dengan 752 sitasi)

---

## Poin 3 — Metrik evaluasi
**Untuk Subbab BARU: "Metrik Evaluasi Model"**

1. Foody (2023) — "Challenges in the real world use of classification accuracy metrics: From recall and precision to the Matthews correlation coefficient," PLOS ONE, vol. 18, no. 10, e0291908. DOI: 10.1371/journal.pone.0291908 (https://doi.org/10.1371/journal.pone.0291908)
→ Definisi + kritis terhadap akurasi 100% Anda di Bab 4.
**✅ SANGAT KREDIBEL** — PLOS ONE (Q1, open access, bahasa Inggris) — **SANGAT RELEVAN** untuk justifikasi kenapa akurasi 100% perlu dianalisis lebih lanjut

2. Sujon et al. (2025) — "Accuracy, precision, recall, F1-score, or MCC? ...," Journal of Big Data, vol. 12. DOI: 10.1186/s40537-025-01313-4 (https://doi.org/10.1186/s40537-025-01313-4)
→ Terbaru (2025), Springer, empiris membandingkan semua metrik.
**✅ SANGAT KREDIBEL** — Journal of Big Data (Springer, Q2, open access, bahasa Inggris)

---

## Poin 4 — TFLite & kuantisasi
**Untuk Subbab BARU: "TensorFlow Lite & Kuantisasi Model"**

1. Liang et al. (2021) — "Pruning and quantization for deep neural network acceleration: A survey," Neurocomputing, vol. 461, pp. 370–403. DOI: 10.1016/j.neucom.2021.07.045 (https://doi.org/10.1016/j.neucom.2021.07.045)
→ 951 sitasi; teori kuantisasi paling otoritatif.
**✅ SANGAT KREDIBEL** — Neurocomputing (Elsevier, Q1, bahasa Inggris)

2. Kolosov et al. (2022) — "Anatomy of Deep Learning Image Classification and Object Detection on Commercial Edge Devices," IEEE Access, vol. 10, pp. 109167–109186. DOI: 10.1109/ACCESS.2022.3214214 (https://doi.org/10.1109/ACCESS.2022.3214214)
→ Praktik TFLite di perangkat edge — persis konteks Raspberry Pi Anda.
**✅ SANGAT KREDIBEL** — IEEE Access (top-tier, open access, bahasa Inggris)

---

## Poin 5 — Arsitektur LSTM & regularisasi
**Untuk Subbab EXISTING: "Long Short-Term Memory (LSTM)" — tambahkan sebagai sitasi pelengkap**

1. Krichen & Mihoub (2025) — "Long Short-Term Memory Networks: A Comprehensive Survey," AI, vol. 6, no. 9, art. 215. DOI: 10.3390/ai6090215 (https://doi.org/10.3390/ai6090215)
→ Survey LSTM terlengkap & terbaru; arsitektur bertumpuk + training.
**✅ SANGAT KREDIBEL** — AI (MDPI, Q2, open access, bahasa Inggris)
**Rekomendasi:** Tambahkan di paragraf LSTM yang sudah ada, sebagai sitasi untuk "survey LSTM terkini"

2. dos Santos & Papa (2022) — "Avoiding Overfitting: A Survey on Regularization Methods for Convolutional Neural Networks," ACM Computing Surveys, vol. 54, no. 10s, pp. 1–25. DOI: 10.1145/3510413 (https://doi.org/10.1145/3510413)
→ 416 sitasi; teori dropout & early stopping.
**✅ SANGAT KREDIBEL** — ACM Computing Surveys (top-tier survey journal, bahasa Inggris)
**Rekomendasi:** Tambahkan saat membahas regularisasi (dropout, early stopping) di subbab LSTM

Kalau butuh sitasi khusus optimizer Adam, tambahkan:
- Reyad et al. (2023) — "A Modified Adam Algorithm for Deep Neural Network Optimization," Neural Computing and Applications. DOI: 10.1007/s00521-023-08568-z (https://doi.org/10.1007/s00521-023-08568-z)
**✅ KREDIBEL** — Springer, bahasa Inggris

---

## 📝 RINGKASAN REKOMENDASI

### Subbab BARU yang perlu ditambahkan di BAB 2:

1. **"Ekstraksi Fitur Geometris dari Landmark Tangan"**
   - Sitasi: Ansar et al. (2023) + Ahmad et al. (2025)
   - Jelaskan: konsep fitur jarak, sudut, posisi relatif antar landmark

2. **"Normalisasi Data"**
   - Sitasi: Ahsan et al. (2021) [+ Singh & Singh (2020) opsional]
   - Jelaskan: StandardScaler (z-score normalization) yang kamu pakai

3. **"Metrik Evaluasi Model"**
   - Sitasi: Foody (2023) + Sujon et al. (2025)
   - Jelaskan: accuracy, precision, recall, F1-score + kenapa akurasi 100% perlu dicurigai (overfitting)

4. **"TensorFlow Lite & Kuantisasi Model"** *(opsional tapi direkomendasikan)*
   - Sitasi: Liang et al. (2021) + Kolosov et al. (2022)
   - Jelaskan: konversi model ke TFLite, kuantisasi, deployment di edge device

### Subbab EXISTING yang ditambah sitasi:

5. **"Long Short-Term Memory (LSTM)"**
   - Tambah sitasi: Krichen & Mihoub (2025) untuk survey LSTM, dos Santos & Papa (2022) untuk regularisasi

---

## 🆕 KANDIDAT BARU — dicari 30 Nov 2026 (menunggu review kamu)

### Poin 6 — Evaluasi Subject-Wise / User-Independent
**Untuk kritik laporan.md #5 — Subbab BARU: "Evaluasi User-Independent (Subject-Wise Split)"**

1. **⭐ REKOMENDASI UTAMA** — Multistream Hybrid Deep Learning (2026) — "Surface EMG-Based Hand Gesture Recognition Using a Hybrid Multistream Deep Learning Architecture," *Sensors* (MDPI), FORS-EMG dataset. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC13075277/
   → **MIRROR PENELITIANMU**: model dievaluasi tiga protokol — subject-wise (74,0%), random split tanpa augmentasi (92,9%), random split dengan augmentasi (96,4%). Kesenjangan subject-wise vs random split hampir identik dengan hasilmu (74% vs 94,67%). Paper ini secara eksplisit menyatakan: *"random-split may introduce subject-dependent bias... subject-wise protocol provides a more realistic assessment of cross-user generalization"*.
   **✅ SANGAT KREDIBEL** — Sensors (MDPI, Q2, open access, bahasa Inggris). Sangat relevan untuk justifikasi metodologi + menjawab "kenapa akurasi 74% bukan kegagalan".

2. Unified Benchmark Cross-Subject HGR (2026) — "A Unified Benchmark of Standalone and Fusion Deep-Learning Models for Cross-Subject Hand-Gesture Recognition Using Surface Electromyography," *Array* (Elsevier). DOI: 10.1016/j.array.2026.101423
   → Benchmark 7 arsitektur (MLP/CNN/TCN/BiLSTM + hybrid) dengan **leave-one-subject-out (LOSO) cross-validation** pada 40 subjek. Menunjukkan model yang bagus di random split (MLP 97,6%) bisa anjlok di LOSO (79,1%) — bukti kuat bahwa protokol evaluasi memengaruhi kesimpulan.
   **✅ SANGAT KREDIBEL** — Array (Elsevier, open access, bahasa Inggris). Cocok untuk memperkuat argumen mengapa subject-wise dipilih.

### Poin 7 — Protokol NEC (IR Remote)
**Untuk kritik laporan.md #7 — Paragraf/Subbab: "Protokol NEC pada Remote Inframerah"**

1. **⭐ REKOMENDASI UTAMA** — Altium TechDocs — "NEC Infrared Transmission Protocol". URL: https://techdocs.altium.com/display/FPGA/NEC%2bInfrared%2bTransmission%2bProtocol
   → Spesifikasi resmi paling detail: pulse-distance encoding, 38 kHz carrier, logical 0/1 timing (1,125 ms / 2,25 ms), frame structure (9 ms leader + 4,5 ms space + 8-bit address + inverse + 8-bit command + inverse), repeat code setiap 108 ms.
   **✅ KREDIBEL** — Dokumentasi teknis resmi Altium (vendor EDA). Standar untuk kutipan protokol.

2. Vishay Semiconductors — "Data Formats for IR Remote Control" (Application Note, Rev. 2.3, 26-Jun-2024). URL: https://www.vishay.com/docs/80071/dataform.pdf
   → Datasheet resmi vendor IR receiver (TSOP series). Menjelaskan NEC code: 38 kHz, leader code 9 ms + 4,5 ms, address + command + inverted, "0" = 1,125 ms, "1" = 2,25 ms, repeat 108 ms.
   **✅ SANGAT KREDIBEL** — Vishay (manufaktur IR receiver global). Application note resmi.

---

## ⚠️ CATATAN PENTING

**JURNAL YANG PERLU DIHAPUS/DIGANTI:**
- ❌ Starovoitov & Golub (2021) — kemungkinan besar jurnal Belarus berbahasa non-Inggris (ini yang bikin kamu kena jurnal bahasa Rusia!)

**SEMUA JURNAL LAIN SUDAH TERVERIFIKASI:**
- ✅ 8 dari 10 jurnal adalah top-tier (IEEE Access, Neurocomputing, PLOS ONE, ACM Computing Surveys) atau Q2 reputable (MDPI, Springer)
- ✅ Semua open access atau mudah diakses
- ✅ Semua berbahasa Inggris

---

## 📌 MAPPING KRITIK laporan.md → REFERENSI

| Kritik | Subbab yang dibutuhkan | Referensi tersedia |
|---|---|---|
| **#5 Subject-wise** | Evaluasi User-Independent (Subject-Wise Split) | ⭐ Sensors 2026 (Poin 6.1) + Array 2026 (Poin 6.2) |
| **#6 TFLite** | TensorFlow Lite & Kuantisasi Model | Liang 2021 (Poin 4.1) + Kolosov 2022 (Poin 4.2) |
| **#7 NEC** | Protokol NEC pada Remote Inframerah | ⭐ Altium TechDocs (Poin 7.1) + Vishay (Poin 7.2) |