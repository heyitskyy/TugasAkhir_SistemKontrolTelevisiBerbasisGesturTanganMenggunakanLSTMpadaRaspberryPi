"""Diagram alur sistem deteksi hand gesture dinamis (versi baru).

Menggambarkan pipeline final:
Kamera -> MediaPipe -> Ekstraksi Fitur & Sekuens -> LSTM (TFLite)
-> Filter & Stabilisasi -> Mapping Command -> IR Transmitter -> Televisi

Output: BUKUTA/template-buku-ta-its-main/gambar/DiagramSistemBaru.png
File lama DiagramSistem.PNG TIDAK diubah.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "Nimbus Roman", "DejaVu Serif"]

OUT = r"BUKUTA/template-buku-ta-its-main/gambar/DiagramSistemBaru.png"

fig, ax = plt.subplots(figsize=(12.4, 4.4), dpi=300)
ax.set_xlim(0, 12.4)
ax.set_ylim(0, 4.4)
ax.axis("off")

BOX_W, BOX_H = 2.5, 1.25
TOP_Y, BOT_Y = 3.05, 0.85
XS = [1.55, 4.55, 7.55, 10.55]

BOX_STYLE = dict(boxstyle="round,pad=0.02,rounding_size=0.08",
                 fc="white", ec="black", lw=1.4)


def box(x, y, title, sub=None):
    ax.add_patch(mpatches.FancyBboxPatch(
        (x - BOX_W / 2, y - BOX_H / 2), BOX_W, BOX_H, **BOX_STYLE))
    if sub:
        ax.text(x, y + 0.16, title, ha="center", va="center", fontsize=11.5)
        ax.text(x, y - 0.30, sub, ha="center", va="center", fontsize=8.2,
                color="#333333")
    else:
        ax.text(x, y, title, ha="center", va="center", fontsize=11.5)


def harrow(x1, x2, y, direction=1):
    ax.annotate("", xy=(x2, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle="-|>", lw=1.4, color="black"))


# ---- Baris atas: kiri -> kanan ----
box(XS[0], TOP_Y, "Kamera", "frame 30 FPS")
box(XS[1], TOP_Y, "MediaPipe", "deteksi 21 landmark")
box(XS[2], TOP_Y, "Ekstraksi Fitur\n& Sekuens", "31 fitur/frame,\n30 frame")
box(XS[3], TOP_Y, "LSTM", "TensorFlow Lite")

for i in range(3):
    harrow(XS[i] + BOX_W / 2, XS[i + 1] - BOX_W / 2, TOP_Y)

# ---- Panah turun dari LSTM ke Filter & Stabilisasi ----
ax.annotate("", xy=(XS[3], BOT_Y + BOX_H / 2), xytext=(XS[3], TOP_Y - BOX_H / 2),
            arrowprops=dict(arrowstyle="-|>", lw=1.4, color="black"))

# ---- Baris bawah: kanan -> kiri ----
box(XS[3], BOT_Y, "Filter &\nStabilisasi", "threshold, voting,\nenabler, cooldown")
box(XS[2], BOT_Y, "Mapping\nCommand", "5 kelas -> perintah TV")
box(XS[1], BOT_Y, "IR Transmitter", "GPIO 17,\ncarrier 38 kHz")
box(XS[0], BOT_Y, "Televisi")

for i in range(3, 0, -1):
    harrow(XS[i] - BOX_W / 2, XS[i - 1] + BOX_W / 2, BOT_Y)

plt.tight_layout(pad=0.3)
plt.savefig(OUT, dpi=300, bbox_inches="tight", facecolor="white")
print("saved:", OUT)
