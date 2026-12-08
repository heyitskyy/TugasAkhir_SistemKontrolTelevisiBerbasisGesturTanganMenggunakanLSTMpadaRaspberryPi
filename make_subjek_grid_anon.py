# -*- coding: utf-8 -*-
"""Buat ulang grid dokumentasi 5 subjek dengan label ANONIM (Subjek A-E).

Menggantikan gambar/dataset-subjek-grid.png yang lama (berlabel nama asli:
Panji, Devanka, Zaky, Gilang, Yoga) agar sesuai anonimisasi subjek di laporan.

Pemetaan nama -> label anonim (konsisten dengan Bab 4):
  Zaky    -> Subjek A (latih)
  Gilang  -> Subjek B (latih)
  Panji   -> Subjek C (latih)
  Devanka -> Subjek D (uji)
  Yoga    -> Subjek E (uji)

Sumber foto: dataset_laptop/photos/*.jpg (640x480).
Output      : BUKUTA/.../gambar/dataset-subjek-grid.png (2 baris: 3 atas + 2 bawah).
File lama di-backup dulu ke dataset-subjek-grid_LAMA.png (tidak dihapus).
"""

import os
import shutil
import cv2
import numpy as np

PHOTOS = r"dataset_laptop/photos"
OUT = r"BUKUTA/template-buku-ta-its-main/gambar/dataset-subjek-grid.png"
BACKUP = r"BUKUTA/template-buku-ta-its-main/gambar/dataset-subjek-grid_LAMA.png"

# (file foto, label anonim, keterangan jarak)
ITEMS = [
    ("Panji_1.0m_Normal_no_gesture_20261021_205506.jpg",   "Subjek C", "1,0 m"),
    ("Devanka_1.0m_Normal_swipe_right_20261022_134806.jpg", "Subjek D", "1,0 m"),
    ("Zaky_1.5m_Normal_swipe_right_20261022_200613.jpg",   "Subjek A", "1,5 m"),
    ("Gilang_2.0m_Normal_no_gesture_20261026_153310.jpg",  "Subjek B", "2,0 m"),
    ("Yoga_2.5m_Normal_swipe_right_20261119_121055.jpg",   "Subjek E", "2,5 m"),
]

CELL_W, CELL_H = 320, 270   # foto 320x240 + strip label 30px
LABEL_H = 30
COLS = 3
PAD = 6
BG = (255, 255, 255)


def load_cell(fname, label, jarak):
    img = cv2.imread(os.path.join(PHOTOS, fname))
    img = cv2.resize(img, (CELL_W, CELL_H - LABEL_H))
    cell = np.full((CELL_H, CELL_W, 3), BG, np.uint8)
    cell[0:CELL_H - LABEL_H, :] = img
    text = f"{label} - {jarak}"
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
    x = (CELL_W - tw) // 2
    y = CELL_H - LABEL_H + (LABEL_H + th) // 2 - 2
    cv2.putText(cell, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    return cell


cells = [load_cell(f, l, j) for f, l, j in ITEMS]

rows = (len(cells) + COLS - 1) // COLS
W = COLS * CELL_W + (COLS + 1) * PAD
H = rows * CELL_H + (rows + 1) * PAD
canvas = np.full((H, W, 3), BG, np.uint8)

for i, cell in enumerate(cells):
    r, c = divmod(i, COLS)
    y = PAD + r * (CELL_H + PAD)
    x = PAD + c * (CELL_W + PAD)
    canvas[y:y + CELL_H, x:x + CELL_W] = cell

# Backup file lama SEKALI saja (jangan ditimpa berulang)
if os.path.exists(OUT) and not os.path.exists(BACKUP):
    shutil.copy(OUT, BACKUP)
    print("backup lama ->", BACKUP)

cv2.imwrite(OUT, canvas)
print("saved:", OUT, canvas.shape[1], "x", canvas.shape[0])
