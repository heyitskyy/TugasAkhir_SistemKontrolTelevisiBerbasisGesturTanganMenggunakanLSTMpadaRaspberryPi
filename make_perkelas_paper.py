# -*- coding: utf-8 -*-
"""
Regenerasi gambar per-class (Precision/Recall/F1) untuk PAPER_ENGLISH:
- Bahasa Inggris
- Tanpa jargon internal "AugMid"
- Angka = Tabel 4.4 BUKUTA (sumber kebenaran), yang juga sudah disalin ke
  Tabel III paper.
Output: PAPER_ENGLISH/gambar/per-kelas-augmid.png (ditimpa)
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "PAPER_ENGLISH", "gambar", "per-kelas-augmid.png")

KELAS = ["no_gesture", "rotate_left", "rotate_right", "swipe_left", "swipe_right"]

# Sumber kebenaran: Tabel 4.4 BUKUTA
PRECISION = [0.52, 0.86, 0.88, 0.89, 0.71]
RECALL    = [0.80, 0.90, 0.70, 0.80, 0.50]
F1        = [0.63, 0.88, 0.78, 0.84, 0.59]

x = np.arange(len(KELAS))
w = 0.26

fig, ax = plt.subplots(figsize=(7.6, 4.1), dpi=200)

b1 = ax.bar(x - w, PRECISION, w, label="Precision", color="#4C78A8")
b2 = ax.bar(x,      RECALL,    w, label="Recall",    color="#F58518")
b3 = ax.bar(x + w, F1,         w, label="F1-Score",  color="#54A24B")

for bars in (b1, b2, b3):
    for r in bars:
        ax.annotate(f"{r.get_height():.2f}",
                    (r.get_x() + r.get_width() / 2, r.get_height()),
                    ha="center", va="bottom", fontsize=8)

ax.set_ylabel("Score", fontsize=10)
ax.set_ylim(0, 1.1)
ax.set_xticks(x)
ax.set_xticklabels(KELAS, rotation=15, ha="right", fontsize=9)
ax.set_title("Per-class Precision / Recall / F1-Score\n"
             "(subject-wise test set: unseen Subjects D, E)",
             fontsize=10.5, pad=8)
ax.legend(loc="lower left", fontsize=8.5, ncol=3, framealpha=0.9)
ax.grid(axis="y", linestyle="--", linewidth=0.5, alpha=0.6)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", facecolor="white")
print("Tersimpan:", OUT)
