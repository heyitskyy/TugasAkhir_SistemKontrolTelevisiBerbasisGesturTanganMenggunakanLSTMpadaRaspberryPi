"""Hitung akurasi per gestur dari performance_log sesi uji (episode-based).

Episode = rantai trigger berurutan dengan label yang sama. Satu percobaan
gestur (dengan hold-to-repeat) menghasilkan satu episode.
"""
import csv
import sys

rows = [r for r in csv.reader(open("diag_capture/perf_akurasi.csv")) if len(r) >= 8 and r[0].isdigit()]
new = rows[920:]

episodes = []
cur = None
for r in new:
    ts, label = int(r[0]), r[1]
    if cur is None or label != cur["label"]:
        if cur:
            episodes.append(cur)
        cur = {"label": label, "start": ts, "end": ts, "n": 0, "confs": []}
    cur["end"] = ts
    cur["n"] += 1
    cur["confs"].append(float(r[4]))
if cur:
    episodes.append(cur)

print(f"total episode: {len(episodes)}\n")
for i, ep in enumerate(episodes):
    dur = ep["end"] - ep["start"]
    conf = sum(ep["confs"]) / len(ep["confs"])
    print(f"  ep {i+1:2d}: {ep['label']:14s} durasi={dur:3d}s  trigger={ep['n']:2d}  conf={conf:.2f}")

# Gabungkan episode pendek (<=1 trigger) yang diapit episode dengan label sama
# sebagai bagian dari percobaan yang sama (flicker stabilisasi), jika ada.
