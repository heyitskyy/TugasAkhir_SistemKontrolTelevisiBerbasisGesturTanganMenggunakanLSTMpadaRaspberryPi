"""Crop window program dari screenshot desktop + gabung jadi grid untuk BUKUTA.

Input: screenshot mentah di gambar/ (jpeg, full desktop 1600x900).
Output: gambar/tampilan-program-grid.png (2x2 gestur) dan gambar/tampilan-fps.png (1x2 FPS).
"""

from PIL import Image

SRC = r"BUKUTA/template-buku-ta-its-main/gambar"

# Koordinat crop window "Gesture Testing" pada screenshot 1600x900:
# window kira-kira di tengah: x 645..945, y 330..600 (termasuk title bar, tanpa toolbar matplotlib)
# Toolbar matplotlib ada di y ~355-378 -> crop mulai di bawah toolbar agar bersih,
# tapi title bar window ikut supaya terlihat konteksnya.
# Crop presisi: title bar (y330-355) + area video di bawah toolbar matplotlib (y383+)
TITLE_BAR = (645, 330, 945, 355)
VIDEO_AREA = (645, 383, 945, 600)

GESTUR = [
    ("SWIPE  KANAN.jpeg", "swipe kanan"),
    ("SWIPEKIRI.jpeg", "swipe kiri"),
    ("ROTATEKANAN.jpeg", "rotate kanan"),
    ("ROTATEKIRI.jpeg", "rotate kiri"),
]

FPS_PAIR = [
    ("FPS_ADATANGAN.jpeg", "tangan terdeteksi"),
    ("FPS_GAADATANGAN.jpeg", "tanpa tangan"),
]


def crop_window(path):
    img = Image.open(path).convert("RGB")
    title = img.crop(TITLE_BAR)
    video = img.crop(VIDEO_AREA)
    combined = Image.new("RGB", (title.width, title.height + video.height), (255, 255, 255))
    combined.paste(title, (0, 0))
    combined.paste(video, (0, title.height))
    return combined


def make_grid(images, cols, out_path, pad=8, bg=(255, 255, 255)):
    w, h = images[0].size
    rows = (len(images) + cols - 1) // cols
    W = cols * w + (cols + 1) * pad
    H = rows * h + (rows + 1) * pad
    canvas = Image.new("RGB", (W, H), bg)
    for i, im in enumerate(images):
        r, c = divmod(i, cols)
        canvas.paste(im, (pad + c * (w + pad), pad + r * (h + pad)))
    canvas.save(out_path, quality=95)
    print("saved:", out_path, canvas.size)


# Grid 2x2 gestur
gestur_imgs = [crop_window(f"{SRC}/{name}") for name, _ in GESTUR]
make_grid(gestur_imgs, 2, f"{SRC}/tampilan-program-grid.png")

# Grid 1x2 FPS
fps_imgs = [crop_window(f"{SRC}/{name}") for name, _ in FPS_PAIR]
make_grid(fps_imgs, 2, f"{SRC}/tampilan-fps.png")
