#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C2 - Ukur FPS kamera baseline TANPA pipeline (hanya baca frame dari webcam).

Cara pakai:
    python3 tes_fps_kamera.py

Jalan ~10 detik, lalu cetak FPS rata-rata, min, maks. Tidak menampilkan
jendela (aman via SSH), tidak menyimpan apa pun.
"""
import time

import cv2

DURASI = 10  # detik
RES_W, RES_H = 640, 480  # samakan dengan resolusi pipeline


def main():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, RES_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, RES_H)
    if not cap.isOpened():
        print("[ERROR] Kamera tidak bisa dibuka.")
        return

    # buang beberapa frame awal (warm-up auto-exposure)
    for _ in range(10):
        cap.read()

    print(f"[INFO] Mengukur FPS kamera selama {DURASI} detik "
          f"({RES_W}x{RES_H}, tanpa pemrosesan)...")
    t0 = time.time()
    n = 0
    fps_list = []
    t_prev = time.time()
    while time.time() - t0 < DURASI:
        ok, _ = cap.read()
        if not ok:
            continue
        n += 1
        t_now = time.time()
        dt = t_now - t_prev
        if dt > 0:
            fps_list.append(1.0 / dt)
        t_prev = t_now

    cap.release()
    total = time.time() - t0
    fps_avg = n / total
    fps_list.sort()
    print("\n===== FPS KAMERA BASELINE (tanpa pipeline) =====")
    print(f"Frame terbaca : {n} dalam {total:.1f} detik")
    print(f"FPS rata-rata : {fps_avg:.1f}")
    if fps_list:
        print(f"FPS minimum   : {fps_list[0]:.1f}")
        print(f"FPS maksimum  : {fps_list[-1]:.1f}")


if __name__ == "__main__":
    main()
