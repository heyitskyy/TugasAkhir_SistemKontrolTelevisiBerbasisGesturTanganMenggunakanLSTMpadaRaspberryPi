# -*- coding: utf-8 -*-
"""
Generator: CHECKLIST DATASET TA (Lembar Kontrol & Monitoring Dataset)
Membaca CSV dataset secara otomatis (Raspi + Laptop) lalu menghasilkan PDF
checklist yang sudah terisi progres riil pengambilan data.

Jalankan ulang kapan saja untuk memperbarui angka progres:
    python CrosscheckCollectDATA/generate_checklist.py
Output: CrosscheckCollectDATA/CHECKLIST_DATASET_TA_KU.pdf
"""
import os
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle, Paragraph,
                                Spacer, PageBreak)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER

ROOT = r"D:\TA_Gesture"
OUT_PDF = os.path.join(ROOT, "CrosscheckCollectDATA", "CHECKLIST_DATASET_TA_KU.pdf")

GESTURES = {
    "swipe_right":  "Geser tangan ke kiri->kanan (CH+ / Next Channel)",
    "swipe_left":   "Geser tangan ke kanan->kiri (CH- / Prev Channel)",
    "rotate_right": "Tangan terbuka diputar searah jarum jam (VOL+)",
    "rotate_left":  "Tangan terbuka diputar berlawanan jarum jam (VOL-)",
    "no_gesture":   "Tangan diam / tanpa gerakan (Idle / Negatif)",
}
TARGET_PER_GESTURE = 30          # sequence minimal per gestur per device
DISTANCES = [1.0, 1.5, 2.0, 2.5, 3.0]
LIGHTING = ["Normal", "Terang", "Redup"]
HANDS = ["Right", "Left"]
POSTURES = ["Duduk", "Berdiri"]
SPEEDS = ["Normal", "Cepat", "Lambat"]

# ----------------------------------------------------------------------------
# 1. Baca progres riil dari dataset
# ----------------------------------------------------------------------------
def count_sequences(csv_path, has_metadata):
    """Kembalikan: dict label->jml sequence, dict (subject,dist)->jml sequence."""
    if not os.path.exists(csv_path):
        return {}, {}
    try:
        df = pd.read_csv(csv_path)
    except Exception:
        return {}, {}
    if df.empty:
        return {}, {}
    per_label = df.groupby("label")["sequence_id"].nunique().to_dict()
    per_key = {}
    if has_metadata and "subject" in df.columns:
        g = df.groupby(["subject", "distance_m"])["sequence_id"].nunique()
        per_key = {k: int(v) for k, v in g.items()}
    return per_label, per_key

raspi_label, _ = count_sequences(os.path.join(ROOT, "dataset_features_v2.csv"), False)
lap_label, lap_key = count_sequences(
    os.path.join(ROOT, "dataset_laptop", "dataset_features_metadata_laptop.csv"), True)
raspi_total = sum(raspi_label.values())
lap_total = sum(lap_label.values())

# Subjek & jarak yang sudah terisi di dataset laptop
try:
    mdf = pd.read_csv(os.path.join(ROOT, "dataset_laptop", "dataset_manifest_laptop.csv"))
    if mdf.empty:
        subjek_ada, jarak_ada = [], []
    else:
        subjek_ada = sorted(mdf["subject"].dropna().unique().tolist())
        jarak_ada = sorted(mdf["distance_m"].dropna().unique().tolist())
        light_ada = sorted(mdf["lighting"].dropna().unique().tolist())
        hand_ada = sorted(mdf["hand"].dropna().unique().tolist())
        pos_ada = sorted(mdf["posture"].dropna().unique().tolist())
        spd_ada = sorted(mdf["speed"].dropna().unique().tolist())
except Exception:
    subjek_ada, jarak_ada, light_ada, hand_ada, pos_ada, spd_ada = [], [], [], [], [], []

def per_meta_count(col, val):
    try:
        return int(mdf[mdf[col] == val]["sequence_id"].nunique())
    except Exception:
        return 0

def per_label_dist(dist):
    try:
        return {lb: int(mdf[(mdf["distance_m"] == dist) & (mdf["label"] == lb)]
                        ["sequence_id"].nunique()) for lb in GESTURES}
    except Exception:
        return {lb: 0 for lb in GESTURES}

# ----------------------------------------------------------------------------
# 2. Gaya PDF
# ----------------------------------------------------------------------------
HEAD = colors.HexColor("#1F4E79")
ACCENT = colors.HexColor("#DDEBF7")
GREEN = colors.HexColor("#C6EFCE")
YELLOW = colors.HexColor("#FFEB9C")
RED = colors.HexColor("#FFC7CE")
GRID = colors.HexColor("#8EAADB")

title = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=13,
                       alignment=TA_CENTER, textColor=HEAD, spaceAfter=2)
subtitle = ParagraphStyle("st", fontName="Helvetica", fontSize=9.5,
                          alignment=TA_CENTER, textColor=colors.black)
h = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=10.5,
                   textColor=HEAD, spaceBefore=8, spaceAfter=3)
cell = ParagraphStyle("c", fontName="Helvetica", fontSize=7.5, leading=9)
cellb = ParagraphStyle("cb", fontName="Helvetica-Bold", fontSize=7.5, leading=9)
cellc = ParagraphStyle("cc", fontName="Helvetica", fontSize=7.5, leading=9,
                       alignment=TA_CENTER)

def P(t, s=cell): return Paragraph(str(t), s)

def styled(data, widths, header_rows=1):
    t = Table(data, colWidths=widths, repeatRows=header_rows)
    style = [
        ("GRID", (0, 0), (-1, -1), 0.5, GRID),
        ("BACKGROUND", (0, 0), (-1, header_rows - 1), HEAD),
        ("TEXTCOLOR", (0, 0), (-1, header_rows - 1), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]
    t.setStyle(TableStyle(style))
    return t

def status_cell(target, actual):
    if actual >= target:
        bg, txt = GREEN, "OK"
    elif actual > 0:
        bg, txt = YELLOW, "%d%%" % round(100 * actual / max(target, 1))
    else:
        bg, txt = RED, "0"
    return bg, txt

def progress_table(rows, headers, widths, target_col=3, actual_col=4):
    data = [[P(x, cellb) for x in headers]]
    bg_map = []
    for i, r in enumerate(rows):
        tgt = r[target_col]
        act = r[actual_col]
        bg, txt = status_cell(tgt, act)
        bg_map.append(bg)
        row = [P(r[0]), P(r[1]), P(r[2]), P(tgt, cellc), P(act, cellc), P(txt, cellc), P("[  ]", cellc)]
        data.append(row)
    t = styled(data, widths)
    for i, bg in enumerate(bg_map, start=1):
        t.setStyle(TableStyle([("BACKGROUND", (4, i), (5, i), bg)]))
    return t

# ----------------------------------------------------------------------------
# 3. Isi dokumen
# ----------------------------------------------------------------------------
story = []
story.append(Paragraph("LEMBAR KONTROL & CHECKLIST PENGAMBILAN DATASET", title))
story.append(Paragraph("SISTEM KONTROL TV DENGAN GESTUR TANGAN BERBASIS MEDIAPIPE + LSTM (TUGAS AKHIR)", subtitle))
story.append(Spacer(1, 4))

ident = [
    [P("Nama Peneliti", cellb), P("___________"), P("Perangkat", cellb),
     P("Laptop (Webcam Internal + Logitech C615) & Raspberry Pi + PiCam")],
    [P("Format Sequence", cellb), P("30 frame x 31 fitur MediaPipe (CSV)"),
     P("Kelas Gestur", cellb), P("5 kelas (swipe/rotate/no_gesture)")],
    [P("Tanggal Pengambilan", cellb), P("____ / ____ / 2026"),
     P("Lokasi / Ruangan", cellb), P("________________________")],
]
it = Table(ident, colWidths=[30*mm, 55*mm, 30*mm, 73*mm])
it.setStyle(TableStyle([
    ("GRID", (0, 0), (-1, -1), 0.5, GRID),
    ("BACKGROUND", (0, 0), (0, -1), ACCENT),
    ("BACKGROUND", (2, 0), (2, -1), ACCENT),
    ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
]))
story.append(it)

# ---- Bagian 1: progres per gestur (Raspi & Laptop) ----
story.append(Paragraph("1. PROGRES SEQUENCE PER GESTUR (TERBACA OTOMATIS DARI CSV)", h))
hdr = ["Kelas Gestur", "Definisi Gerakan", "Perangkat", "Target", "Terambil", "%", "Cek"]
w = [24*mm, 62*mm, 22*mm, 16*mm, 16*mm, 12*mm, 14*mm]
rows = []
for lb, defn in GESTURES.items():
    rows.append([lb, defn, "Raspi", TARGET_PER_GESTURE, int(raspi_label.get(lb, 0))])
    rows.append([lb, defn, "Laptop", TARGET_PER_GESTURE, int(lap_label.get(lb, 0))])
rows.append(["TOTAL", "Kelima kelas seimbang (~1:1:1:1:1)", "Raspi",
             TARGET_PER_GESTURE * 5, raspi_total])
rows.append(["TOTAL", "Kelima kelas seimbang (~1:1:1:1:1)", "Laptop",
             TARGET_PER_GESTURE * 5, lap_total])
data = [[P(x, cellb) for x in hdr]]
bg_map = []
for r in rows:
    bg, txt = status_cell(r[3], r[4])
    bg_map.append(bg)
    bold = cellb if r[0] == "TOTAL" else cell
    data.append([P(r[0], bold), P(r[1], cell), P(r[2], bold), P(r[3], cellc),
                 P(r[4], cellc), P(txt, cellc), P("[  ]", cellc)])
t = styled(data, w)
for i, bg in enumerate(bg_map, start=1):
    t.setStyle(TableStyle([("BACKGROUND", (4, i), (5, i), bg)]))
story.append(t)
story.append(Paragraph(
    "Progres di atas dihitung otomatis dari <b>dataset_features_v2.csv</b> (Raspi) dan "
    "<b>dataset_features_metadata_laptop.csv</b> (Laptop). Jalankan ulang "
    "<b>generate_checklist.py</b> setelah sesi pengambilan data untuk memperbarui angka.",
    ParagraphStyle("note", fontName="Helvetica", fontSize=7.5, textColor=colors.HexColor("#555555"),
                   spaceBefore=3)))

# ---- Bagian 2: matriks variasi (dataset laptop) ----
story.append(Paragraph("2. CHECKLIST MATRIKS VARIASI (DATASET LAPTOP - WAJIB DIVERIFIKASI)", h))
hdr2 = ["No", "Kategori", "Variasi", "Minimal", "Terambil", "%", "Cek"]
w2 = [9*mm, 30*mm, 66*mm, 18*mm, 18*mm, 14*mm, 13*mm]
var_rows = []
var_rows.append(["Subjek", "Zaky (Peneliti - tangan utama)", "Wajib", per_meta_count("subject", "Zaky")])
for s in subjek_ada:
    if s != "Zaky":
        var_rows.append(["Subjek", f"Subjek {s} (kerabat/teman, ukuran tangan beda)", "Min 1 org", per_meta_count("subject", s)])
var_rows.append(["Subjek", "Subjek lain (Devanka/Panji dst.)", "Min 2 org", sum(per_meta_count("subject", s) for s in subjek_ada if s != "Zaky")])
var_rows.append(["Tangan", "Kanan (dominan)", ">=50% seq", per_meta_count("hand", "Right")])
var_rows.append(["Tangan", "Kiri (non-dominan)", ">=30% seq", per_meta_count("hand", "Left")])
for d in DISTANCES:
    act = sum(per_label_dist(d).values())
    tgt = 30
    label = {1.0: "Dekat", 3.0: "Jauh (maksimal jangkauan)"}.get(d, "Menengah")
    var_rows.append(["Jarak", f"{d:.1f} m ({label})", f"Min {tgt} seq", act])
for lg in LIGHTING:
    tgt = {"Normal": 40, "Terang": 20, "Redup": 15}[lg]
    var_rows.append(["Cahaya", f"{lg} (lampu ruangan sesuai kondisi)", f"Min {tgt} seq", per_meta_count("lighting", lg)])
for p_ in POSTURES:
    var_rows.append(["Posisi", f"{p_}", "Min 20 seq", per_meta_count("posture", p_)])
for sp in SPEEDS:
    tgt = {"Normal": 90, "Cepat": 20, "Lambat": 20}[sp]
    var_rows.append(["Kecepatan", f"Gerakan {sp}", f"Min {tgt} seq", per_meta_count("speed", sp)])
data2 = [[P(x, cellb) for x in hdr2]]
bg2 = []
for i, r in enumerate(var_rows, start=1):
    # target numerik khusus: >=50% -> 75, >=30% -> 45 (dari 150 target total)
    tgt = r[2]
    num = {"Wajib": 1, "Min 2 org": 2, ">=50% seq": 75, ">=30% seq": 45,
           "Min 30 seq": 30, "Min 40 seq": 40, "Min 20 seq": 20, "Min 15 seq": 15,
           "Min 90 seq": 90, "Min 1 org": 1}.get(tgt, 30)
    bg, txt = status_cell(num, r[3])
    bg2.append(bg)
    done = "v" if (r[3] >= num) else "-"
    data2.append([P(i, cellc), P(r[0], cell), P(r[1], cell), P(r[2], cellc),
                  P(r[3], cellc), P(txt, cellc), P(done, cellc)])
t2 = styled(data2, w2)
for i, bg in enumerate(bg2, start=1):
    t2.setStyle(TableStyle([("BACKGROUND", (4, i), (5, i), bg)]))
story.append(t2)

story.append(PageBreak())

# ---- Bagian 3: log sesi lapangan ----
story.append(Paragraph("3. TABEL LOG PENGAMBILAN DATASET (LEMBAR KERJA LAPANGAN)", h))
story.append(Paragraph("Isi / centang setiap kali 1 sesi batch selesai direkam. "
                       "Angka 'seq' = jumlah sequence valid yang tersimpan di CSV.", cell))
hdr3 = ["Sesi", "Subjek", "Tangan", "Jarak", "Cahaya", "Posisi", "Kecepatan"] + \
       [g.replace("_", " ") for g in GESTURES] + ["Snap", "Paraf"]
w3 = [10*mm, 14*mm, 13*mm, 12*mm, 13*mm, 12*mm, 14*mm] + [11.5*mm] * 5 + [11*mm, 14*mm]
data3 = [[P(x, cellb) for x in hdr3]]
sess = 1
for sub in ["Zaky", "Zaky", "Zaky", "Zaky", "Devanka", "Devanka", "Panji", "Panji", "Cad.", "Cad."]:
    hand = "Kiri" if sess in (2,) else "Kanan"
    dist = ["1.0m", "1.0m", "1.5m", "2.0m"][(sess - 1) % 4] if sub == "S01" else "1.0m"
    light = ["Normal", "Terang", "Redup", "Normal"][sess % 4]
    data3.append([P(f"S-{sess:02d}", cellc), P(sub, cellc), P(hand, cellc), P(dist, cellc),
                  P(light, cellc), P("Duduk", cellc), P("Normal", cellc)] +
                 [P("____", cellc)] * 5 + [P("[  ]", cellc), P("_____", cellc)])
    sess += 1
t3 = styled(data3, w3)
t3.setStyle(TableStyle([("BACKGROUND", (0, 1), (-1, -1), colors.white)]))
story.append(t3)

# ---- Bagian 4: rekap jarak per gestur (otomatis) ----
story.append(Paragraph("4. REKAP JARAK PER GESTUR - DATASET LAPTOP (OTOMATIS DARI CSV)", h))
hdr4 = ["Jarak"] + [g.replace("_", " ") for g in GESTURES] + ["Total", "Target/Baris"]
w4 = [18*mm] + [21*mm] * 5 + [16*mm, 20*mm]
data4 = [[P(x, cellb) for x in hdr4]]
for d in DISTANCES:
    cnt = per_label_dist(d)
    tot = sum(cnt.values())
    data4.append([P(f"{d:.1f} m", cellb)] +
                 [P(cnt[lb] if cnt[lb] else "-", cellc) for lb in GESTURES] +
                 [P(tot, cellc), P("30 seq", cellc)])
    if tot and tot >= 30:
        data4[-1] = data4[-1]
tot_all = [P("TOTAL", cellb)] + [P(int(lap_label.get(lb, 0)), cellb) for lb in GESTURES] + \
          [P(lap_total, cellb), P("150 seq", cellb)]
data4.append(tot_all)
t4 = styled(data4, w4)
for i, d in enumerate(DISTANCES, start=1):
    tot = sum(per_label_dist(d).values())
    bg = GREEN if tot >= 30 else (YELLOW if tot else RED)
    t4.setStyle(TableStyle([("BACKGROUND", (1, i), (-1, i), bg)]))
story.append(t4)

# ---- Bagian 5: checklist foto dokumentasi ----
story.append(Paragraph("5. CHECKLIST FOTO DOKUMENTASI (UNTUK LAMPIRAN BUKU TA)", h))
hdr5 = ["No", "Dokumentasi Foto", "Target Bukti", "Status", "Lokasi Simpan"]
w5 = [10*mm, 58*mm, 58*mm, 22*mm, 34*mm]
foto_rows = [
    ["F-1", "Foto bukti setiap subjek (Zaky, Devanka, Panji) saat melakukan gestur",
     "Minimal 3 orang berbeda", "[  ]", "dataset_laptop/photos/"],
    ["F-2", "Foto bukti perbedaan jarak (1.0m vs 2.0m vs 3.0m)",
     "Perbandingan ukuran tangan pada frame", "[  ]", "dataset_laptop/photos/"],
    ["F-3", "Foto bukti kondisi pencahayaan (Normal vs Terang vs Redup)",
     "Variasi intensitas cahaya pada kamera", "[  ]", "dataset_laptop/photos/"],
    ["F-4", "Foto setup hardware: Laptop + Logitech C615 dan Raspberry Pi + PiCam",
     "Foto fisik perangkat & posisi pengguna", "[  ]", "photos/ (Raspi)"],
    ["F-5", "Screenshot Web Collector & skeleton 21 landmark MediaPipe",
     "Tampilan dashboard, badge Hand OK, log CSV", "[  ]", "dataset_laptop/photos/"],
    ["F-6", "Foto variasi tangan kanan vs kiri, duduk vs berdiri, cepat vs lambat",
     "Bukti variasi metadata sesi", "[  ]", "dataset_laptop/photos/"],
]
data5 = [[P(x, cellb) for x in hdr5]]
for r in foto_rows:
    data5.append([P(r[0], cellc), P(r[1], cell), P(r[2], cell), P(r[3], cellc), P(r[4], cell)])
story.append(styled(data5, w5))

# ---- Bagian 6: evaluasi akhir ----
story.append(Paragraph("6. CATATAN & EVALUASI AKHIR PENGAMBILAN DATASET", h))
final_rows = [
    [P("[  ]", cellc), P(f"Total sequence dataset RASPI terkumpul: <b>{raspi_total}</b> / 150 minimal")],
    [P("[  ]", cellc), P(f"Total sequence dataset LAPTOP terkumpul: <b>{lap_total}</b> / 150 minimal")],
    [P("[  ]", cellc), P("Tidak ada kelas yang kosong / timpang (5 kelas seimbang ~1:1:1:1:1)")],
    [P("[  ]", cellc), P("Semua variasi jarak (1.0 / 1.5 / 2.0 / 2.5 / 3.0 m) sudah tersentuh")],
    [P("[  ]", cellc), P("File log CSV telah di-backup (dataset_features + metadata + manifest)")],
    [P("[  ]", cellc), P("Foto dokumentasi bukti skripsi lengkap & tersimpan di folder photos/")],
]
t6 = Table(final_rows, colWidths=[10*mm, 178*mm])
t6.setStyle(TableStyle([
    ("GRID", (0, 0), (-1, -1), 0.5, GRID),
    ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
]))
story.append(t6)
story.append(Spacer(1, 10))
ttd = Table([
    [P("Tanda Tangan Peneliti: ___________________________", cell),
     P("Tanggal Verifikasi: ____ / ____ / 2026", cell)],
], colWidths=[100*mm, 88*mm])
story.append(ttd)

# ----------------------------------------------------------------------------
# 4. Footer
# ----------------------------------------------------------------------------
def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.drawString(15 * mm, 10 * mm,
                      "Lembar Kontrol Dataset Tugas Akhir - Kontrol TV via Gestur Tangan (MediaPipe + LSTM)")
    canvas.drawRightString(A4[0] - 15 * mm, 10 * mm,
                           "Halaman %d - Dihasilkan otomatis oleh generate_checklist.py" % doc.page)
    canvas.restoreState()

doc = SimpleDocTemplate(OUT_PDF, pagesize=A4,
                        leftMargin=13 * mm, rightMargin=13 * mm,
                        topMargin=13 * mm, bottomMargin=16 * mm,
                        title="Checklist Dataset TA - Kontrol TV Gestur Tangan")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("PDF dibuat:", OUT_PDF)
print(f"  Raspi : {raspi_total} seq  {raspi_label}")
print(f"  Laptop: {lap_total} seq  {lap_label}")
