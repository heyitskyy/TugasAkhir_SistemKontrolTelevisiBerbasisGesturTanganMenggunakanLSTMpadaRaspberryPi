# -*- coding: utf-8 -*-
"""
Ganti background foto penulis menjadi putih bersih.

Background studio = abu terang (value tinggi, saturasi rendah).
Subjek = rambut/kemeja hitam (value rendah) dan kulit (saturasi tinggi),
sehingga aturan HSV sederhana cukup untuk memisahkannya.

Output menimpa gambar/foto-penulis.jpg
(backup asli: gambar/foto-penulis-original.jpg).
"""
import os

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "BUKUTA", "template-buku-ta-its-main",
                   "gambar", "foto-penulis.jpg")
BACKUP = os.path.join(ROOT, "BUKUTA", "template-buku-ta-its-main",
                      "gambar", "foto-penulis-original.jpg")

V_MIN = 185   # background minimal secerah ini
S_MAX = 45    # background maksimal sejenuh ini (abu mendekati netral)


def main():
    img = cv2.imread(SRC)
    if img is None:
        raise SystemExit("Gagal membaca: " + SRC)

    if not os.path.exists(BACKUP):
        cv2.imwrite(BACKUP, img)
        print("Backup disimpan:", BACKUP)

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h_chan, s_chan, v_chan = cv2.split(hsv)

    bg = ((v_chan >= V_MIN) & (s_chan <= S_MAX)).astype(np.uint8) * 255

    # Rapikan mask: tutup lubang kecil, buang bintik kecil
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    bg = cv2.morphologyEx(bg, cv2.MORPH_CLOSE, k, iterations=3)
    bg = cv2.morphologyEx(bg, cv2.MORPH_OPEN, k, iterations=2)

    # Hanya pertahankan komponen yang tersambung ke tepi gambar,
    # supaya area putih di dalam subjek (logo, pantulan kacamata)
    # tidak ikut diputihkan.
    n, labels = cv2.connectedComponents(bg)
    border_labels = set(np.unique(np.concatenate([
        labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]
    ])))
    border_labels.discard(0)
    keep = np.zeros_like(bg)
    for lbl in border_labels:
        keep[labels == lbl] = 255
    bg = keep

    # Feather tepi agar transisi halus (tidak ada garis keras)
    bg_soft = cv2.GaussianBlur(bg.astype(np.float32) / 255.0, (0, 0), 2.0)
    bg3 = np.dstack([bg_soft] * 3)

    white = np.full_like(img, 255)
    out = (img * (1 - bg3) + white * bg3).astype(np.uint8)

    cv2.imwrite(SRC, out, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print("Selesai ->", SRC)
    print("Proporsi piksel background: {:.1f}%".format(100 * (bg > 0).mean()))


if __name__ == "__main__":
    main()
