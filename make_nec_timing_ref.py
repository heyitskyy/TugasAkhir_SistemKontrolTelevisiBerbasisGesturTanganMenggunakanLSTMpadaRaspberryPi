# ============================================================
# Referensi gambar: Timing Diagram Protokol NEC (untuk Bab 2)
# Digambar ulang sendiri di draw.io oleh user; file ini hanya
# referensi bentuk + angka timing yang akurat.
# Output: referensi_gambar/nec_timing.png
# ============================================================
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import os

# ---------- gaya ----------
BURST = "#444444"      # warna blok burst (pulsa termodulasi 38 kHz)
HATCH = "///"          # arsir blok data terkompresi
FS_LBL = 10            # ukuran font label
FS_SMALL = 9

fig, axes = plt.subplots(3, 1, figsize=(11, 9))
fig.subplots_adjust(hspace=0.75, left=0.06, right=0.97, top=0.93, bottom=0.05)

Y0, Y1 = 0.0, 1.0      # level low / high sinyal

def burst(ax, x, w, label=None, carrier=False, y0=Y0, y1=Y1):
    """Gambar satu blok burst (pulsa termodulasi)."""
    ax.add_patch(Rectangle((x, y0), w, y1 - y0, facecolor=BURST,
                           edgecolor="black", lw=0.8, zorder=3))
    if carrier:  # garis zig-zag kecil utk menandai carrier 38 kHz
        import numpy as np
        xs = [x + w * i / 20 for i in range(21)]
        ys = [y0 + 0.15 + (0.7 if i % 2 else 0.0) * (y1 - y0 - 0.3) for i in range(21)]
        ax.plot(xs, ys, color="white", lw=0.6, zorder=4)
    if label:
        ax.text(x + w / 2, y1 + 0.18, label, ha="center", va="bottom",
                fontsize=FS_SMALL)

def dim(ax, x0, x1, y, text, fs=FS_SMALL):
    """Garis dimensi horizontal dengan anak panah + label."""
    ax.annotate("", xy=(x0, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text((x0 + x1) / 2, y + 0.12, text, ha="center", va="bottom", fontsize=fs)

# ============================================================
# (a) Struktur satu frame NEC lengkap
# ============================================================
ax = axes[0]
ax.set_title("(a) Struktur satu frame protokol NEC", loc="left",
             fontsize=FS_LBL + 1, fontweight="bold")

# -- leader 9 ms + space 4,5 ms (digambar agak diskala) --
burst(ax, 0, 9)
ax.text(4.5, -0.45, "Leader: burst 9 ms", ha="center", va="top", fontsize=FS_SMALL)
dim(ax, 9, 13.5, -0.55, "space 4,5 ms")

# -- tanda potong (skala waktu dikompresi) --
for bx in (15.0, 15.8):
    ax.plot([bx - 0.25, bx + 0.25], [Y0 - 0.08, Y1 + 0.08], color="black", lw=1.2)

# -- empat blok data 8-bit (terkompresi) --
blocks = [
    (17.0, "Address\n8 bit"),
    (27.0, "~Address\n(invers, 8 bit)"),
    (37.0, "Command\n8 bit"),
    (47.0, "~Command\n(invers, 8 bit)"),
]
for x, lbl in blocks:
    ax.add_patch(Rectangle((x, Y0), 8.0, Y1 - Y0, facecolor="white",
                           hatch=HATCH, edgecolor="black", lw=0.8))
    ax.text(x + 4.0, -0.45, lbl, ha="center", va="top", fontsize=FS_SMALL)

# -- pulsa akhir --
burst(ax, 56.2, 0.9)
ax.text(56.65, -0.45, "Pulsa akhir\n562,5 \u00b5s", ha="center", va="top",
        fontsize=FS_SMALL)

ax.text(0, Y1 + 0.55, "Setiap bit data = burst 562,5 \u00b5s + space (lihat gambar b); "
                      "bit dikirim LSB lebih dulu", fontsize=FS_SMALL, style="italic")
ax.set_xlim(-1, 60)
ax.set_ylim(-1.6, 2.1)
ax.axis("off")

# ============================================================
# (b) Pengkodean bit: logika 0 vs logika 1 (skala waktu asli)
# ============================================================
ax = axes[1]
ax.set_title("(b) Pengkodean bit (pulse-distance encoding, carrier 38 kHz)",
             loc="left", fontsize=FS_LBL + 1, fontweight="bold")

# -- logika 0: burst 562,5us + space 562,5us (total 1,125 ms) --
burst(ax, 0, 0.5625, carrier=True)
ax.text(0.9, Y1 + 0.18, "Logika '0'", fontsize=FS_LBL, fontweight="bold")
dim(ax, 0, 0.5625, -0.55, "562,5 \u00b5s")
dim(ax, 0.5625, 1.125, -0.55, "562,5 \u00b5s")
ax.text(0.5625, -1.15, "total 1,125 ms", ha="center", va="top", fontsize=FS_SMALL)

# -- logika 1: burst 562,5us + space 1687,5us (total 2,25 ms) --
burst(ax, 2.6, 0.5625, carrier=True)
ax.text(3.5, Y1 + 0.18, "Logika '1'", fontsize=FS_LBL, fontweight="bold")
dim(ax, 2.6, 3.1625, -0.55, "562,5 \u00b5s")
dim(ax, 3.1625, 4.85, -0.55, "1687,5 \u00b5s")
ax.text(3.725, -1.15, "total 2,25 ms", ha="center", va="top", fontsize=FS_SMALL)

ax.text(2.55, Y1 + 0.55, "Pola zig-zag pada blok menandakan modulasi carrier 38 kHz",
        fontsize=FS_SMALL, style="italic", ha="center")
ax.set_xlim(-0.3, 5.4)
ax.set_ylim(-1.7, 2.1)
ax.axis("off")

# ============================================================
# (c) Repeat code (tombol ditahan)
# ============================================================
ax = axes[2]
ax.set_title("(c) Repeat code saat tombol remote ditahan", loc="left",
             fontsize=FS_LBL + 1, fontweight="bold")

burst(ax, 0, 9)
ax.text(4.5, -0.45, "Burst 9 ms", ha="center", va="top", fontsize=FS_SMALL)
dim(ax, 9, 11.25, -0.42, "space 2,25 ms")
burst(ax, 11.25, 0.9)
ax.text(12.15, -1.05, "Burst 562,5 \u00b5s", ha="center", va="top", fontsize=FS_SMALL)

ax.annotate("", xy=(20.5, 0.5), xytext=(14.0, 0.5),
            arrowprops=dict(arrowstyle="->", lw=1.0, linestyle="--"))
ax.text(17.2, 0.72, "diulang setiap \u00b1108 ms selama tombol ditahan",
        ha="center", fontsize=FS_SMALL, style="italic")

ax.set_xlim(-1, 21.5)
ax.set_ylim(-1.6, 2.1)
ax.axis("off")

# ---------- simpan ----------
os.makedirs("referensi_gambar", exist_ok=True)
out = os.path.join("referensi_gambar", "nec_timing.png")
fig.savefig(out, dpi=300)
print("saved:", out)
