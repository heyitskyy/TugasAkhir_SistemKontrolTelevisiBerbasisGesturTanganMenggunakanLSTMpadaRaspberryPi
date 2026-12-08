# Anti-Overfitting Moderat (LSTM 64->32, dropout 0.4, L2, aug x2) — Subject-Wise Split

Model: `mid` | augmentasi copies: 1 | early stopping patience: 15. Validation diambil dari subjek train; test subjects tidak tersentuh.

Train subjects: Gilang, Panji, Zaky (552 seq raw -> 1104 augmented)
Test subjects : Devanka, Yoga (100 seq, unseen)

**Train acc: 98.37% | Val acc: 100.00% | Test acc (subject-wise): 74.00%**

## Per Kelas (test)

| Kelas | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| no_gesture | 0.516 | 0.800 | 0.627 | 20 |
| rotate_left | 0.857 | 0.900 | 0.878 | 20 |
| rotate_right | 0.875 | 0.700 | 0.778 | 20 |
| swipe_left | 0.889 | 0.800 | 0.842 | 20 |
| swipe_right | 0.714 | 0.500 | 0.588 | 20 |

## Confusion Matrix (baris = asli, kolom = prediksi)

| | no_gesture | rotate_left | rotate_right | swipe_left | swipe_right |
|---|---|---|---|---|---|
| **no_gesture** | 16 | 2 | 1 | 0 | 1 |
| **rotate_left** | 0 | 18 | 0 | 1 | 1 |
| **rotate_right** | 5 | 1 | 14 | 0 | 0 |
| **swipe_left** | 2 | 0 | 0 | 16 | 2 |
| **swipe_right** | 8 | 0 | 1 | 1 | 10 |

## Per Subjek Test

| Subjek | n | Akurasi |
|---|---|---|
| Devanka | 50 | 88.0% |
| Yoga | 50 | 60.0% |
