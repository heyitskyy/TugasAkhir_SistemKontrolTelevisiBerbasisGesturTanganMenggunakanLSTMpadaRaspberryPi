# -*- coding: utf-8 -*-
"""
Membuat gambar komposit dokumentasi pengujian variasi kondisi (Bab 4).
Crop area jendela 'Gesture Testing' dari screenshot VNC, susun grid 3+2
dengan label kondisi. Output: gambar/dokumentasi-uji-kondisi.png
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
GAMBAR = os.path.join(ROOT, "BUKUTA", "template-buku-ta-its-main", "gambar")
OUT = os.path.join(GAMBAR, "dokumentasi-uji-kondisi.png")

# (file, label kondisi) — urutan: pencahayaan dulu, lalu jarak
ITEMS = [
    ("UJI_TERANG1M.jpeg", "(a) Pencahayaan terang (1 m)"),
    ("UJI_NORMAL1M.jpeg", "(b) Pencahayaan normal (1 m)"),
    ("UJI_GELAP1M.jpeg", "(c) Pencahayaan gelap (1 m)"),
    ("UJI_JARAK0.5M.jpeg", "(d) Jarak dekat (0,5 m)"),
    ("UJI_JARAK2.5M.jpeg", "(e) Jarak jauh (2,5 m)"),
]

plt.rcParams.update({"figure.dpi": 200, "font.size": 10})


def crop_window(path):
    """Crop ke area jendela Gesture Testing (tengah-kanan screenshot VNC)."""
    img = Image.open(path).convert("RGB")
    w, h = img.size
    # Area jendela Gesture Testing: kira-kira x 40-62%, y 44-78% dari ukuran
    left = int(w * 0.395)
    right = int(w * 0.625)
    top = int(h * 0.435)
    bottom = int(h * 0.785)
    return img.crop((left, top, right, bottom))


fig, axes = plt.subplots(2, 3, figsize=(12.5, 7.2))

for idx, (fname, label) in enumerate(ITEMS):
    r, c = divmod(idx, 3)
    ax = axes[r][c]
    img = crop_window(os.path.join(GAMBAR, fname))
    ax.imshow(img)
    ax.set_title(label, fontsize=10, pad=6)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_linewidth(0.8)
        sp.set_color("#888888")

# sel kosong (baris 2 kolom 3): dibiarkan kosong
axes[1][2].axis("off")

fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", facecolor="white")
print("Tersimpan:", OUT)
