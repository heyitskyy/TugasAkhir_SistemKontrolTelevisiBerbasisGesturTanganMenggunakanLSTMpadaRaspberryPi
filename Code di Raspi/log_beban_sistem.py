#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C1 - Logger beban komputasi (CPU, RAM, suhu, throttling) selama pipeline
deteksi gestur berjalan di Raspberry Pi.

Cara pakai (dijalankan BERSAMAAN dengan test_gesture_raspi_v2.py):
    python3 log_beban_sistem.py

Berhenti: Ctrl+C. Hasil: result/beban_sistem_log.csv + ringkasan di terminal.
"""
import csv
import os
import subprocess
import time

import psutil

DURASI_DETIK = 900  # 15 menit default; berhenti lebih awal dengan Ctrl+C
INTERVAL = 1.0      # sampling tiap 1 detik
OUT = os.path.join("result", "beban_sistem_log.csv")


def baca_suhu():
    try:
        out = subprocess.check_output(
            ["vcgencmd", "measure_temp"], text=True).strip()
        return float(out.replace("temp=", "").replace("'C", ""))
    except Exception:
        return None


def baca_throttled():
    try:
        out = subprocess.check_output(
            ["vcgencmd", "get_throttled"], text=True).strip()
        return out.split("=")[-1]
    except Exception:
        return None


def persentil(data, p):
    if not data:
        return 0.0
    d = sorted(data)
    k = (len(d) - 1) * p / 100.0
    f = int(k)
    c = min(f + 1, len(d) - 1)
    return d[f] + (d[c] - d[f]) * (k - f)


def main():
    os.makedirs("result", exist_ok=True)
    psutil.cpu_percent(interval=None)  # panggilan pertama hanya inisialisasi

    rows = []
    t0 = time.time()
    print(f"[INFO] Logging beban sistem tiap {INTERVAL} detik "
          f"(target {DURASI_DETIK} detik). Ctrl+C untuk berhenti.")
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "cpu_percent", "ram_mb", "ram_percent",
                    "suhu_c", "throttled"])
        try:
            while time.time() - t0 < DURASI_DETIK:
                cpu = psutil.cpu_percent(interval=None)
                mem = psutil.virtual_memory()
                suhu = baca_suhu()
                thr = baca_throttled()
                ts = int(time.time())
                w.writerow([ts, f"{cpu:.1f}", f"{mem.used/1024/1024:.1f}",
                            f"{mem.percent:.1f}",
                            f"{suhu:.1f}" if suhu is not None else "",
                            thr or ""])
                f.flush()
                rows.append((cpu, mem.used / 1024 / 1024, suhu))
                time.sleep(INTERVAL)
        except KeyboardInterrupt:
            print("\n[INFO] Dihentikan pengguna.")

    n = len(rows)
    if n == 0:
        print("[WARN] Tidak ada data terekam.")
        return

    cpus = [r[0] for r in rows]
    rams = [r[1] for r in rows]
    suhus = [r[2] for r in rows if r[2] is not None]

    print("\n===== RINGKASAN BEBAN SISTEM =====")
    print(f"Sampel        : {n} titik (interval {INTERVAL} detik)")
    print(f"CPU (%)       : rata-rata {sum(cpus)/n:.1f} | "
          f"P95 {persentil(cpus, 95):.1f} | maks {max(cpus):.1f}")
    print(f"RAM (MB)      : rata-rata {sum(rams)/n:.1f} | maks {max(rams):.1f}")
    if suhus:
        print(f"Suhu (C)      : rata-rata {sum(suhus)/len(suhus):.1f} | "
              f"maks {max(suhus):.1f}")
    print(f"Log lengkap   : {OUT}")


if __name__ == "__main__":
    main()
