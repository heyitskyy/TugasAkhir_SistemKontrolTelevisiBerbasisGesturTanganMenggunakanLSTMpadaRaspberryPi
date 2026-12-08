# Control (model asli, tanpa aug, validasi bersih) — Subject-Wise Split

Model: `orig` | augmentasi copies: 0 | early stopping patience: 20. Validation diambil dari subjek train; test subjects tidak tersentuh.

Train subjects: Gilang, Panji, Zaky (552 seq raw -> 552 augmented)
Test subjects : Devanka, Yoga (100 seq, unseen)

**Train acc: 98.91% | Val acc: 95.92% | Test acc (subject-wise): 69.00%**

## Per Kelas (test)

| Kelas | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| no_gesture | 0.684 | 0.650 | 0.667 | 20 |
| rotate_left | 0.688 | 0.550 | 0.611 | 20 |
| rotate_right | 0.632 | 0.600 | 0.615 | 20 |
| swipe_left | 0.941 | 0.800 | 0.865 | 20 |
| swipe_right | 0.586 | 0.850 | 0.694 | 20 |

## Confusion Matrix (baris = asli, kolom = prediksi)

| | no_gesture | rotate_left | rotate_right | swipe_left | swipe_right |
|---|---|---|---|---|---|
| **no_gesture** | 13 | 3 | 0 | 0 | 4 |
| **rotate_left** | 0 | 11 | 7 | 1 | 1 |
| **rotate_right** | 3 | 2 | 12 | 0 | 3 |
| **swipe_left** | 0 | 0 | 0 | 16 | 4 |
| **swipe_right** | 3 | 0 | 0 | 0 | 17 |

## Per Subjek Test

| Subjek | n | Akurasi |
|---|---|---|
| Devanka | 50 | 74.0% |
| Yoga | 50 | 64.0% |
