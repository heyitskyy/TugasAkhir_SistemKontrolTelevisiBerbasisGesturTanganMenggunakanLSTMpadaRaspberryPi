# Anti-Overfitting (Augmentasi + Regularisasi) — Subject-Wise Split

Teknik: augmentasi (noise + time-warp + amplitude scale, x4) hanya pada data train, model lebih kecil (LSTM 32->16) + dropout 0.5 + L2, early stopping patience 12. Validation diambil dari subjek train; test subjects tidak tersentuh.

Train subjects: Gilang, Panji, Zaky (552 seq raw -> 2208 augmented)
Test subjects : Devanka, Yoga (100 seq, unseen)

**Train acc: 96.15% | Val acc: 97.96% | Test acc (subject-wise): 69.00%**

## Per Kelas (test)

| Kelas | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| no_gesture | 0.517 | 0.750 | 0.612 | 20 |
| rotate_left | 0.714 | 0.750 | 0.732 | 20 |
| rotate_right | 0.929 | 0.650 | 0.765 | 20 |
| swipe_left | 0.682 | 0.750 | 0.714 | 20 |
| swipe_right | 0.786 | 0.550 | 0.647 | 20 |

## Confusion Matrix (baris = asli, kolom = prediksi)

| | no_gesture | rotate_left | rotate_right | swipe_left | swipe_right |
|---|---|---|---|---|---|
| **no_gesture** | 15 | 3 | 1 | 1 | 0 |
| **rotate_left** | 0 | 15 | 0 | 5 | 0 |
| **rotate_right** | 4 | 2 | 13 | 0 | 1 |
| **swipe_left** | 3 | 0 | 0 | 15 | 2 |
| **swipe_right** | 7 | 1 | 0 | 1 | 11 |

## Per Subjek Test

| Subjek | n | Akurasi |
|---|---|---|
| Devanka | 50 | 88.0% |
| Yoga | 50 | 50.0% |
