# Evaluasi Subject-Wise Split — sesuai arahan dosen

Train subjects: Gilang, Panji, Zaky (650 sekuens)
Test subjects : Devanka, Yoga (100 sekuens, tidak pernah dilihat model)

**Akurasi test (subject-wise): 79.00%**

## Per Kelas

| Kelas | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| no_gesture | 0.846 | 0.550 | 0.667 | 20 |
| rotate_left | 0.857 | 0.900 | 0.878 | 20 |
| rotate_right | 0.875 | 0.700 | 0.778 | 20 |
| swipe_left | 0.741 | 1.000 | 0.851 | 20 |
| swipe_right | 0.696 | 0.800 | 0.744 | 20 |

## Confusion Matrix (baris = asli, kolom = prediksi)

| | no_gesture | rotate_left | rotate_right | swipe_left | swipe_right |
|---|---|---|---|---|---|
| **no_gesture** | 11 | 2 | 1 | 3 | 3 |
| **rotate_left** | 0 | 18 | 0 | 1 | 1 |
| **rotate_right** | 1 | 1 | 14 | 1 | 3 |
| **swipe_left** | 0 | 0 | 0 | 20 | 0 |
| **swipe_right** | 1 | 0 | 1 | 2 | 16 |

## Per Subjek Test

| Subjek | n | Akurasi |
|---|---|---|
| Devanka | 50 | 92.0% |
| Yoga | 50 | 66.0% |
