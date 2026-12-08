# -*- coding: utf-8 -*-
"""
Membuat gambar B4 (urutan temporal landmark per kelas) dan
B5 (komposit ringkasan pra-pemrosesan 2x2) untuk BUKUTA.
Label Bahasa Indonesia, koma desimal.
"""
import os, csv

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "dataset_laptop", "dataset_features_laptop.csv")
META = os.path.join(ROOT, "dataset_laptop", "snapshot_750",
                    "dataset_features_metadata_laptop.csv")
OUT = os.path.join(ROOT, "BUKUTA", "template-buku-ta-its-main", "gambar")

os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"figure.dpi": 200, "font.size": 9,
                     "axes.titlesize": 10,
                     "axes.spines.top": False, "axes.spines.right": False})

FINGERS = ["thumb", "index", "middle", "ring", "pinky"]
FINGER_ID = {"thumb": "Ibu jari", "index": "Telunjuk", "middle": "Tengah",
             "ring": "Manis", "pinky": "Kelingking"}
BLUE = "#4C72B0"
RED = "#C44E52"
GREEN = "#55A868"
ORANGE = "#DD8452"
GRAY = "#8C8C8C"


def koma(x, nd=2):
    """Format angka dengan koma desimal."""
    return f"{x:.{nd}f}".replace(".", ",")


def load_rows(path):
    with open(path, encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def build_sequences(rows):
    seqs = {}
    for r in rows:
        seqs.setdefault(int(r["sequence_id"]), []).append(r)
    for sid in seqs:
        seqs[sid].sort(key=lambda r: int(r["frame_id"]))
    return seqs


def hand_points(frame):
    """Rekonstruksi titik wrist + 5 ujung jari dari fitur."""
    wx = float(frame["wrist_x"]); wy = float(frame["wrist_y"])
    pts = {"wrist": (wx, wy)}
    for f in FINGERS:
        dx = float(frame[f + "_dx"]); dy = float(frame[f + "_dy"])
        pts[f] = (wx + dx, wy + dy)
    return pts


def draw_hand(ax, pts, color):
    wx, wy = pts["wrist"]
    for f in FINGERS:
        x, y = pts[f]
        ax.plot([wx, x], [wy, y], "-", color=color, lw=1.2, zorder=1)
        ax.scatter([x], [y], s=18, color=color, zorder=2)
    ax.scatter([wx], [wy], s=30, color="black", zorder=3,
               marker="s")


# =============================================================
# B4: urutan temporal landmark per kelas (5 kelas x 6 frame)
# =============================================================
def fig_temporal():
    rows = load_rows(DATA)
    meta = load_rows(META)
    sid_subject = {}
    for r in meta:
        sid_subject[int(r["sequence_id"])] = r["subject"]
    seqs = build_sequences(rows)

    kelas = ["swipe_right", "swipe_left", "rotate_right", "rotate_left",
             "no_gesture"]
    frame_idx = [0, 6, 12, 18, 24, 29]
    frame_lbl = ["frame 1", "frame 7", "frame 13", "frame 19", "frame 25",
                 "frame 30"]

    # pilih sekuens pertama per kelas milik Subjek A (Zaky, subjek latih utama)
    contoh = {}
    for sid, frs in seqs.items():
        lbl = frs[0]["label"]
        if lbl in kelas and sid_subject.get(sid) == "Zaky" and lbl not in contoh:
            contoh[lbl] = sid

    colors = {"swipe_right": BLUE, "swipe_left": RED,
              "rotate_right": GREEN, "rotate_left": ORANGE,
              "no_gesture": GRAY}

    fig, axes = plt.subplots(len(kelas), len(frame_idx),
                             figsize=(11.5, 8.2))
    for i, lbl in enumerate(kelas):
        frs = seqs[contoh[lbl]]
        for j, fi in enumerate(frame_idx):
            ax = axes[i][j]
            pts = hand_points(frs[fi])
            draw_hand(ax, pts, colors[lbl])
            ax.invert_yaxis()
            ax.set_aspect("equal")
            ax.set_xticks([]); ax.set_yticks([])
            if i == 0:
                ax.set_title(frame_lbl[j], fontsize=9)
            for sp in ax.spines.values():
                sp.set_visible(True)
                sp.set_linewidth(0.6)
                sp.set_color("#BBBBBB")
        axes[i][0].set_ylabel(lbl, fontsize=9, rotation=90,
                              labelpad=18, va="center", style="italic")

    fig.suptitle("Perubahan posisi landmark tangan antar frame "
                 "(kotak hitam = wrist, titik = ujung jari)",
                 fontsize=11, y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.985))
    fig.savefig(os.path.join(OUT, "temporal-landmark-per-kelas.png"),
                bbox_inches="tight")
    plt.close(fig)
    print("B4 contoh sekuens:", contoh)


# =============================================================
# B5: komposit ringkasan pra-pemrosesan 2x2
# =============================================================
def fig_komposit():
    rows = load_rows(DATA)
    seqs = build_sequences(rows)

    per_label = {}
    for sid, frs in seqs.items():
        lbl = frs[0]["label"]
        per_label[lbl] = per_label.get(lbl, 0) + 1

    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.6))

    # (a) distribusi sekuens per kelas
    ax = axes[0][0]
    kelas = sorted(per_label.keys())
    vals = [per_label[k] for k in kelas]
    bars = ax.bar(range(len(kelas)), vals, color=BLUE, width=0.6)
    ax.set_xticks(range(len(kelas)))
    ax.set_xticklabels(kelas, rotation=20, ha="right", fontsize=8)
    ax.set_ylabel("Jumlah sekuens")
    ax.set_title("(a) Distribusi sekuens per kelas gestur "
                 f"(total {sum(vals)})", fontsize=9)
    ax.set_ylim(0, max(vals) * 1.18)
    ax.grid(axis="y", alpha=0.3)
    for b in bars:
        ax.annotate(f"{b.get_height():.0f}",
                    (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", xytext=(0, 2),
                    textcoords="offset points", fontsize=8)

    # (b) pie pembagian data latih/validasi/uji
    ax = axes[0][1]
    bagian = ["Latih\n(552 sekuens)", "Validasi\n(98 sekuens)",
              "Uji subject-wise\n(100 sekuens)"]
    n = [552, 98, 100]
    total = sum(n)
    labels = [f"{b}\n{koma(v/total*100, 1)}%" for b, v in zip(bagian, n)]
    ax.pie(n, labels=labels, colors=[BLUE, GREEN, ORANGE],
           startangle=90, wedgeprops=dict(edgecolor="white"),
           textprops=dict(fontsize=8))
    ax.set_title("(b) Pembagian data latih, validasi, dan uji",
                 fontsize=9)

    # (c) augmentasi data latih
    ax = axes[1][0]
    lbls = ["Sebelum\naugmentasi", "Sesudah\naugmentasi"]
    vals = [552, 1104]
    bars = ax.bar(lbls, vals, color=[GRAY, GREEN], width=0.55)
    ax.set_ylabel("Jumlah sekuens latih")
    ax.set_title("(c) Augmentasi data latih (2$\\times$ lipat)",
                 fontsize=9)
    ax.set_ylim(0, max(vals) * 1.18)
    ax.grid(axis="y", alpha=0.3)
    for b in bars:
        ax.annotate(f"{b.get_height():.0f}",
                    (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", xytext=(0, 2),
                    textcoords="offset points", fontsize=8)

    # (d) rentang nilai fitur (min-maks)
    ax = axes[1][1]
    feats = ["wrist_x", "wrist_y",
             "thumb_dx", "index_dx", "middle_dx", "ring_dx", "pinky_dx",
             "thumb_dy", "index_dy", "middle_dy", "ring_dy", "pinky_dy"]
    mins, maks = [], []
    for f in feats:
        v = np.array([float(r[f]) for r in rows])
        mins.append(v.min()); maks.append(v.max())
    y = np.arange(len(feats))[::-1]
    for yi, mn, mx in zip(y, mins, maks):
        ax.plot([mn, mx], [yi, yi], "-", color=BLUE, lw=2, zorder=1)
        ax.scatter([mn, mx], [yi, yi], s=22, color=BLUE, zorder=2)
    ax.set_yticks(y)
    ax.set_yticklabels(feats, fontsize=8)
    ax.set_xlabel("Nilai fitur (koordinat ternormalisasi)")
    ax.set_title("(d) Rentang nilai fitur (minimum$-$maksimum)",
                 fontsize=9)
    ax.grid(axis="x", alpha=0.3)
    # anotasi min dan maks pada fitur wrist saja agar tidak penuh
    for yi, mn, mx, f in zip(y, mins, maks, feats):
        if f in ("wrist_x", "wrist_y"):
            ax.annotate(koma(mn), (mn, yi), ha="right", va="center",
                        xytext=(-4, 0), textcoords="offset points",
                        fontsize=7)
            ax.annotate(koma(mx), (mx, yi), ha="left", va="center",
                        xytext=(4, 0), textcoords="offset points",
                        fontsize=7)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "ringkasan-preprocessing.png"),
                bbox_inches="tight")
    plt.close(fig)

    # cetak rentang untuk verifikasi teks
    for f, mn, mx in zip(feats, mins, maks):
        print(f"  rentang {f}: {koma(mn)} s.d. {koma(mx)}")


if __name__ == "__main__":
    fig_temporal()
    fig_komposit()
    print("Selesai.")
