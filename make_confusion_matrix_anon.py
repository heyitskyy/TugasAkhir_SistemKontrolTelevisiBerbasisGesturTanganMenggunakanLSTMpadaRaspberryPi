# -*- coding: utf-8 -*-
"""
Regenerasi Gambar 4.2 confusion matrix dengan judul teranonimkan:
- "AugMid" dihapus (jargon internal)
- Nama subjek "Devanka, Yoga" -> "Subjek D, E"
Angka matriks TIDAK diubah (data asli: 16 2 1 0 1 / 0 18 0 1 1 / 5 1 14 0 0 /
2 0 0 16 2 / 8 0 1 1 10, akurasi 74%).
Output: gambar/confusion-matrix-augmid.png (ditimpa)
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "BUKUTA", "template-buku-ta-its-main",
                   "gambar", "confusion-matrix-augmid.png")

KELAS = ["no_gesture", "rotate_left", "rotate_right", "swipe_left", "swipe_right"]

CM = np.array([
    [16, 2, 1, 0, 1],
    [0, 18, 0, 1, 1],
    [5, 1, 14, 0, 0],
    [2, 0, 0, 16, 2],
    [8, 0, 1, 1, 10],
])

fig, ax = plt.subplots(figsize=(6.4, 5.6), dpi=200)
im = ax.imshow(CM, cmap="Blues", vmin=0, vmax=CM.max())

ax.set_title("Confusion matrix model final\n"
             "(data uji subject-wise: Subjek D, E; akurasi 74%)",
             fontsize=11, pad=10)

ax.set_xticks(range(5))
ax.set_yticks(range(5))
ax.set_xticklabels(KELAS, rotation=30, ha="right", fontsize=9)
ax.set_yticklabels(KELAS, fontsize=9)
ax.set_xlabel("Prediksi", fontsize=10)
ax.set_ylabel("Kelas sebenarnya", fontsize=10)

# angka di tiap sel
for i in range(5):
    for j in range(5):
        nilai = CM[i, j]
        warna = "white" if nilai > CM.max() * 0.55 else "black"
        ax.text(j, i, str(nilai), ha="center", va="center",
                fontsize=11, fontweight="bold", color=warna)

cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
cbar.set_label("Jumlah sekuens", fontsize=9)
cbar.ax.tick_params(labelsize=8)

fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", facecolor="white")
print("Tersimpan:", OUT)
