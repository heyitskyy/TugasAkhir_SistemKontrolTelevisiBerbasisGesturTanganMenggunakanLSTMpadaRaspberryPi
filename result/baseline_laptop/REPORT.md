# Laporan Diagnostik — Baseline Laptop 750 Sekuens (FASE 1 PRD)

Total sekuens: 750 (train 600 / test 150), epoch berjalan: 52

**Akurasi test (80/20 stratified): 94.67%**

## Per Kelas (test set)

| Kelas | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| no_gesture | 0.960 | 0.800 | 0.873 | 30 |
| rotate_left | 0.938 | 1.000 | 0.968 | 30 |
| rotate_right | 1.000 | 1.000 | 1.000 | 30 |
| swipe_left | 0.909 | 1.000 | 0.952 | 30 |
| swipe_right | 0.933 | 0.933 | 0.933 | 30 |

## Confusion Matrix (baris = asli, kolom = prediksi)

| | no_gesture | rotate_left | rotate_right | swipe_left | swipe_right |
|---|---|---|---|---|---|
| **no_gesture** | 24 | 1 | 0 | 3 | 2 |
| **rotate_left** | 0 | 30 | 0 | 0 | 0 |
| **rotate_right** | 0 | 0 | 30 | 0 | 0 |
| **swipe_left** | 0 | 0 | 0 | 30 | 0 |
| **swipe_right** | 1 | 1 | 0 | 0 | 28 |

## Akurasi per Kondisi Metadata (test set)

### subject

| Nilai | n | Akurasi |
|---|---|---|
| Zaky | 108 | 94.4% |
| Panji | 15 | 100.0% |
| Yoga | 10 | 90.0% |
| Gilang | 9 | 88.9% |
| Devanka | 8 | 100.0% |

### distance_m

| Nilai | n | Akurasi |
|---|---|---|
| 1.0 | 51 | 100.0% |
| 2.0 | 45 | 88.9% |
| 1.5 | 27 | 92.6% |
| 2.5 | 27 | 96.3% |

### lighting

| Nilai | n | Akurasi |
|---|---|---|
| Normal | 142 | 94.4% |
| Redup | 8 | 100.0% |

### hand

| Nilai | n | Akurasi |
|---|---|---|
| Right | 125 | 94.4% |
| Left | 25 | 96.0% |

### posture

| Nilai | n | Akurasi |
|---|---|---|
| Duduk | 122 | 95.9% |
| Berdiri | 28 | 89.3% |

### speed

| Nilai | n | Akurasi |
|---|---|---|
| Normal | 143 | 95.8% |
| Cepat | 7 | 71.4% |

## Leave-One-Subject-Out (LOSO)

| Subjek di-holdout | n test | Akurasi |
|---|---|---|
| Devanka | 50 | 98.0% |
| Gilang | 50 | 84.0% |
| Panji | 50 | 92.0% |
| Yoga | 50 | 58.0% |
| Zaky | 550 | 53.3% |

Rata-rata LOSO: **77.05%** vs akurasi test 94.67% (gap = 17.62 pp)

## Temuan & Prioritas FASE 2

Tidak ada kondisi dengan akurasi < 85% di test set.

**Kelas dengan recall < 85%:**
- `no_gesture`: recall 0.800

**Subjek tersulit (LOSO):** Zaky (53.3%) -> prioritas tambah data subjek baru.
