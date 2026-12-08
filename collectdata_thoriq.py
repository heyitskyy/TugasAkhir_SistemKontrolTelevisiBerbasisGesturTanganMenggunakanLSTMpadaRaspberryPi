"""
data_collector.py — Web-based Data Collection Dashboard untuk Tugas Akhir
Fitur Lengkap:
  - Live Webcam Feed dengan Visualisasi MediaPipe Hand Landmarks (21 titik 3D)
  - Pilihan ganti kamera (Index 0, 1, 2) langsung dari UI web tanpa restart
  - Rekam Sequence Gesture (NEXT, PREV, STILL):
      * Shape tepat (30 frame, 63 landmark) disimpan ke dataset_v3/data/<gesture>/
      * Dukung gesture STILL saat tangan di luar kamera (auto zero-fill)
  - Snap Foto Bukti Realistis (untuk dokumentasi & lampiran skripsi):
      * Naming terstruktur otomatis: [subjek]_[jarak]_[cahaya]_[sudut]_[timestamp].jpg
      * Disimpan ke dataset_v3/photos/
      * Galeri preview & tombol hapus foto blur
  - Audio Beep Cue (suara tanda mulai & selesai rekam via Web Audio API)
  - Keyboard Shortcuts (N = NEXT, P = PREV, S = STILL, Space = Snap Foto)
  - Auto-Record loop untuk pengambilan data repetitif otomatis
  - Analisis Coverage & Rekomendasi otomatis sesuai checklist 49 item skripsi
  - Log interaktif + Export CSV (Excel ready dengan UTF-8 BOM)
"""

import os
import json
import csv
import time
import threading
import datetime
from io import StringIO, BytesIO
from pathlib import Path

import cv2
import numpy as np

try:
    import mediapipe as mp
except ImportError:
    mp = None

from flask import (
    Flask, Response, render_template_string, request,
    jsonify, send_file
)

# ═══════════════════════════════════════════════
# KONFIGURASI GLOBAL
# ═══════════════════════════════════════════════

BASE_DIR       = Path(__file__).parent
DATA_DIR       = BASE_DIR / "dataset_v3" / "data"
PHOTO_DIR      = BASE_DIR / "dataset_v3" / "photos"
LAST_CAM_FILE  = BASE_DIR / ".last_camera"   # ingat kamera terakhir dipilih via UI
LOG_FILE       = BASE_DIR / "dataset_v3" / "collection_log.json"
SEQUENCE_LEN   = 30
GESTURES       = ["next", "prev", "still"]
PORT           = 5050

current_camera_index = 0

# ═══════════════════════════════════════════════
# STATE & GLOBALS
# ═══════════════════════════════════════════════

app = Flask(__name__)

cap = None
hands = None
mp_hands = mp.solutions.hands if mp is not None else None
mp_draw = mp.solutions.drawing_utils if mp is not None else None

frame_lock       = threading.Lock()
cam_lock         = threading.Lock()   # Cegah race: release vs read kamera dari thread berbeda
raw_frame        = None        # Frame bersih tanpa landmark (untuk snap skripsi)
annotated_frame  = None        # Frame dengan skeleton landmark
hand_detected    = False
recording        = False
rec_buffer       = []
rec_times        = []        # Timestamp per frame rekaman (untuk hitung FPS efektif)
rec_gesture      = None
rec_meta         = {}

collection_log   = []


# ═══════════════════════════════════════════════
# INISIALISASI DIREKTORI & LOG
# ═══════════════════════════════════════════════

def init_dirs():
    for g in GESTURES:
        (DATA_DIR / g).mkdir(parents=True, exist_ok=True)
    PHOTO_DIR.mkdir(parents=True, exist_ok=True)

def load_log():
    global collection_log
    if LOG_FILE.exists():
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                collection_log = json.load(f)
        except Exception:
            collection_log = []

def save_log():
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(collection_log, f, indent=2, ensure_ascii=False)


# ═══════════════════════════════════════════════
# KAMERA & MEDIAPIPE
# ═══════════════════════════════════════════════

def open_camera(index):
    global cap
    with cam_lock:
        if cap is not None:
            try:
                cap.release()
            except Exception:
                pass
            cap = None

        new_cap = cv2.VideoCapture(index)
        if new_cap and new_cap.isOpened():
            # MJPG dulu SEBELUM resolusi: kompresi di kamera hemat bandwidth USB,
            # tanpa ini banyak webcam USB kirim raw YUY2 & frame rate turun
            new_cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
            new_cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            new_cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            new_cap.set(cv2.CAP_PROP_FPS, 30)
            # Buffer 1 frame: selalu ambil frame terbaru, tidak menampilkan frame lama (fix delay)
            new_cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            cap = new_cap
            return True
        return False

def init_system():
    global hands, current_camera_index
    init_dirs()
    load_log()

    # Buka kamera terakhir yang dipakai (mis. webcam USB), bukan selalu index 0
    # (index 0 = webcam laptop yang tertutup shutter -> frame hitam & lambat)
    try:
        saved = int(LAST_CAM_FILE.read_text().strip())
    except Exception:
        saved = 0
    order = [saved] + [i for i in (0, 1, 2) if i != saved]
    for idx in order:
        if open_camera(idx):
            current_camera_index = idx
            print(f"[KAMERA] Berhasil membuka webcam index {idx}")
            break
    else:
        print("[KAMERA WARNING] Webcam tidak ditemukan! Menjalankan mode placeholder.")

    # Init MediaPipe Hands
    if mp_hands is not None:
        try:
            hands = mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=0.6,
                min_tracking_confidence=0.5,
                model_complexity=0
            )
            print("[MEDIAPIPE] MediaPipe Hands model loaded (model_complexity=0).")
        except Exception as e:
            print(f"[MEDIAPIPE ERROR] {e}")
            hands = None
    else:
        print("[MEDIAPIPE WARNING] Library mediapipe belum terpasang.")

def camera_loop():
    """Background worker untuk pembacaan frame & tracking landmark"""
    global raw_frame, annotated_frame, hand_detected, recording, rec_buffer

    while True:
        frame = None
        landmarks_63 = None
        has_hand = False

        if cap is not None and cap.isOpened():
            # Lock supaya open_camera (ganti kamera) tidak me-release cap
            # saat read() sedang berjalan di thread ini (race -> segfault)
            with cam_lock:
                if cap is not None and cap.isOpened():
                    ret, read_f = cap.read()
                else:
                    ret = False
            if ret and read_f is not None:
                frame = cv2.flip(read_f, 1)

        if frame is not None:
            clean_copy = frame.copy()
            ann_copy   = frame.copy()

            if hands is not None and mp_draw is not None:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                res = hands.process(rgb)

                if res.multi_hand_landmarks:
                    has_hand = True
                    hand = res.multi_hand_landmarks[0]
                    # Gambar skeleton di annotated frame
                    mp_draw.draw_landmarks(
                        ann_copy, hand, mp_hands.HAND_CONNECTIONS,
                        mp_draw.DrawingSpec(color=(0, 212, 255), thickness=2, circle_radius=3),
                        mp_draw.DrawingSpec(color=(0, 255, 128), thickness=2)
                    )
                    # 21 titik x (x, y, z) = 63 float
                    landmarks_63 = np.array(
                        [[lm.x, lm.y, lm.z] for lm in hand.landmark],
                        dtype=np.float32
                    ).flatten()
            else:
                # Mock landmark jika mediapipe tidak ada
                cv2.putText(ann_copy, "MediaPipe OFF", (20, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)
        else:
            # Placeholder jika tidak ada hardware kamera
            clean_copy = np.zeros((480, 640, 3), dtype=np.uint8)
            ann_copy   = clean_copy.copy()
            cv2.putText(ann_copy, "KAMERA TIDAK TERDETEKSI", (150, 230),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            cv2.putText(ann_copy, "Pastikan webcam terpasang & izin kamera aktif", (140, 265),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1)

        # Buffer rekaman
        with frame_lock:
            raw_frame       = clean_copy
            annotated_frame = ann_copy
            hand_detected   = has_hand

            if recording:
                if len(rec_buffer) < SEQUENCE_LEN:
                    if landmarks_63 is not None:
                        rec_buffer.append(landmarks_63)
                    elif rec_gesture == "still":
                        # Masukan vector nol jika still tanpa tangan di frame
                        rec_buffer.append(np.zeros(63, dtype=np.float32))
                    else:
                        # Untuk NEXT / PREV, jika tangan sempat hilang 1 frame, pertahankan titik terakhir atau isi nol
                        if len(rec_buffer) > 0:
                            rec_buffer.append(rec_buffer[-1].copy())
                        else:
                            rec_buffer.append(np.zeros(63, dtype=np.float32))
                    rec_times.append(time.time())

        time.sleep(0.005)  # cap.read() sudah blocking; sleep kecil hanya jaga CPU


# ═══════════════════════════════════════════════
# VIDEO FEED STREAM
# ═══════════════════════════════════════════════

def gen_frames():
    while True:
        with frame_lock:
            if annotated_frame is not None:
                display = annotated_frame.copy()
            else:
                display = np.zeros((480, 640, 3), dtype=np.uint8)

            is_rec = recording
            rec_len = len(rec_buffer)

        # Overlay status recording
        if is_rec:
            cv2.circle(display, (30, 30), 10, (0, 0, 255), -1)
            cv2.putText(display, f"REC: {rec_len}/{SEQUENCE_LEN}",
                        (50, 37), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        _, buf = cv2.imencode('.jpg', display, [cv2.IMWRITE_JPEG_QUALITY, 85])
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buf.tobytes() + b'\r\n')
        time.sleep(0.033)


# ═══════════════════════════════════════════════
# ANALISIS COVERAGE CHECKLIST SKRIPSI
# ═══════════════════════════════════════════════

REQUIRED_COVERAGE = {
    "subjek": {
        "label": "Subjek / Orang",
        "values": [],
        "min": 3,
        "desc": "Minimal 3 orang berbeda"
    },
    "jarak": {
        "label": "Variasi Jarak",
        "values": ["30cm", "50cm", "80cm", "120cm", "150cm"],
        "min": 3,
        "desc": "Minimal 3 variasi jarak"
    },
    "cahaya": {
        "label": "Kondisi Cahaya",
        "values": ["terang", "sedang", "remang", "backlight", "campuran", "ruang_presentasi"],
        "min": 3,
        "desc": "Minimal 3 kondisi pencahayaan"
    },
    "sudut": {
        "label": "Sudut / Posisi",
        "values": ["tengah", "kiri", "kanan", "atas", "bawah", "miring_15", "miring_30"],
        "min": 3,
        "desc": "Minimal 3 posisi/sudut tangan"
    },
    "tangan": {
        "label": "Tangan Kanan & Kiri",
        "values": ["kanan", "kiri"],
        "min": 2,
        "desc": "Keduanya wajib ada"
    },
    "background": {
        "label": "Latar Belakang",
        "values": ["polos", "ramai", "ada_orang", "proyektor", "outdoor"],
        "min": 2,
        "desc": "Minimal 2 jenis background"
    },
    "kamera": {
        "label": "Hardware Kamera",
        "values": ["webcam_laptop", "picam", "usb_webcam"],
        "min": 1,
        "desc": "Minimal 1 jenis kamera"
    },
}

def analyze_coverage():
    result = {}
    for key, cfg in REQUIRED_COVERAGE.items():
        found = set()
        for entry in collection_log:
            val = entry.get(key, "").strip()
            if val:
                found.add(val)

        needed = cfg["min"]
        missing = [v for v in cfg["values"] if v not in found] if cfg["values"] else []
        pct = min(100, int((len(found) / max(needed, 1)) * 100))

        result[key] = {
            "label": cfg["label"],
            "desc": cfg["desc"],
            "found": sorted(found),
            "count_found": len(found),
            "min_needed": needed,
            "missing": missing,
            "pct": pct,
            "ok": len(found) >= needed
        }

    # Hitung jumlah per gesture
    gesture_counts = {g: 0 for g in GESTURES}
    for entry in collection_log:
        g = entry.get("gesture", "")
        if g in gesture_counts:
            gesture_counts[g] += 1

    return result, gesture_counts


# ═══════════════════════════════════════════════
# FLASK ROUTES
# ═══════════════════════════════════════════════

@app.route("/")
def index():
    coverage, gcounts = analyze_coverage()
    return render_template_string(
        HTML_TEMPLATE,
        log=collection_log,
        coverage=coverage,
        gcounts=gcounts,
        gestures=GESTURES,
        total=len(collection_log),
        cam_index=current_camera_index,
        has_mediapipe=(mp is not None and hands is not None)
    )

@app.route("/video_feed")
def video_feed():
    return Response(gen_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/switch_camera", methods=["POST"])
def switch_camera():
    global current_camera_index
    data = request.json or {}
    idx = int(data.get("index", 0))
    success = open_camera(idx)
    if success:
        current_camera_index = idx
        # Simpan pilihan kamera supaya restart langsung buka kamera ini
        try:
            LAST_CAM_FILE.write_text(str(idx))
        except Exception:
            pass
        return jsonify({"status": "ok", "index": idx})
    return jsonify({"error": f"Gagal membuka kamera index {idx}"}), 400

@app.route("/start_record", methods=["POST"])
def start_record():
    global recording, rec_buffer, rec_times, rec_gesture, rec_meta
    if recording:
        return jsonify({"error": "Sedang dalam proses rekaman"}), 400

    data = request.json or {}
    g = data.get("gesture", "still").lower()
    if g not in GESTURES:
        return jsonify({"error": f"Gesture tidak valid: {g}"}), 400

    rec_gesture = g
    rec_meta = {
        "subjek":     data.get("subjek", "Anon").strip(),
        "tangan":     data.get("tangan", "kanan").strip(),
        "jarak":      data.get("jarak", "").strip(),
        "cahaya":     data.get("cahaya", "").strip(),
        "sudut":      data.get("sudut", "").strip(),
        "background": data.get("background", "").strip(),
        "kamera":     data.get("kamera", "").strip(),
        "catatan":    data.get("catatan", "").strip(),
    }
    rec_buffer = []
    rec_times = []
    recording = True
    return jsonify({"status": "recording", "gesture": rec_gesture})

@app.route("/record_status")
def record_status():
    with frame_lock:
        cnt = len(rec_buffer)
        is_rec = recording
        detected = hand_detected

    return jsonify({
        "recording": is_rec,
        "frames": cnt,
        "target": SEQUENCE_LEN,
        "hand_detected": detected,
        "done": cnt >= SEQUENCE_LEN
    })

@app.route("/stop_record", methods=["POST"])
def stop_record():
    global recording, rec_buffer, rec_times
    recording = False

    if len(rec_buffer) < SEQUENCE_LEN:
        return jsonify({"error": f"Frame belum lengkap ({len(rec_buffer)}/{SEQUENCE_LEN})"}), 400

    # Ambil tepat 30 frame
    seq = np.array(rec_buffer[:SEQUENCE_LEN], dtype=np.float32)

    ts_slug = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    fname = f"{rec_gesture}_{ts_slug}.npy"
    save_path = DATA_DIR / rec_gesture / fname
    np.save(str(save_path), seq)

    # FPS efektif = (jumlah interval) / durasi total; indikator resolusi temporal sequence
    fps = None
    if len(rec_times) > 1:
        dur = rec_times[-1] - rec_times[0]
        if dur > 0:
            fps = round((len(rec_times) - 1) / dur, 1)

    entry = {
        "id": len(collection_log) + 1,
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "gesture": rec_gesture,
        "filename": fname,
        "frames": SEQUENCE_LEN,
        "fps": fps,
        "shape": f"{seq.shape[0]}x{seq.shape[1]}",
        **rec_meta,
    }
    collection_log.append(entry)
    save_log()

    rec_buffer = []
    rec_times = []
    return jsonify({"status": "saved", "entry": entry})

@app.route("/snap_photo", methods=["POST"])
def snap_photo():
    """Mengambil foto untuk bukti pengujian skripsi."""
    data = request.json or {}
    # landmarks=True -> simpan frame dengan skeleton MediaPipe tergambar
    with_lm = bool(data.get("landmarks", True))

    with frame_lock:
        if raw_frame is None and annotated_frame is None:
            return jsonify({"error": "Frame kamera belum tersedia"}), 400
        if with_lm and annotated_frame is not None:
            f_to_save = annotated_frame.copy()
        else:
            f_to_save = raw_frame.copy() if raw_frame is not None else annotated_frame.copy()

    subjek  = (data.get("subjek") or "subjek").replace(" ", "_")
    jarak   = (data.get("jarak") or "jarak")
    cahaya  = (data.get("cahaya") or "cahaya")
    sudut   = (data.get("sudut") or "sudut")
    ts      = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    filename = f"{subjek}_{jarak}_{cahaya}_{sudut}_{ts}.jpg"
    path = PHOTO_DIR / filename
    cv2.imwrite(str(path), f_to_save)

    return jsonify({"status": "saved", "filename": filename})

@app.route("/photos")
def list_photos():
    photos = sorted(PHOTO_DIR.glob("*.jpg"), key=os.path.getmtime, reverse=True) if PHOTO_DIR.exists() else []
    return jsonify([p.name for p in photos])

@app.route("/photo/<filename>")
def get_photo(filename):
    p = PHOTO_DIR / filename
    if p.exists():
        return send_file(str(p), mimetype="image/jpeg")
    return "Foto tidak ditemukan", 404

@app.route("/delete_photo/<filename>", methods=["POST"])
def delete_photo(filename):
    p = PHOTO_DIR / filename
    if p.exists():
        p.unlink()
        return jsonify({"status": "deleted"})
    return jsonify({"error": "File tidak ditemukan"}), 404

@app.route("/delete_entry/<int:entry_id>", methods=["POST"])
def delete_entry(entry_id):
    global collection_log
    for i, e in enumerate(collection_log):
        if e["id"] == entry_id:
            # Hapus file .npy
            target_path = DATA_DIR / e["gesture"] / e["filename"]
            if target_path.exists():
                try:
                    target_path.unlink()
                except Exception:
                    pass

            collection_log.pop(i)
            # Re-index
            for idx, item in enumerate(collection_log):
                item["id"] = idx + 1
            save_log()
            return jsonify({"status": "deleted"})

    return jsonify({"error": "ID log tidak ditemukan"}), 404

@app.route("/delete_entries", methods=["POST"])
def delete_entries():
    """Hapus beberapa entry log sekaligus beserta file .npy-nya."""
    global collection_log
    ids = set((request.json or {}).get("ids", []))
    if not ids:
        return jsonify({"error": "Tidak ada ID yang dikirim"}), 400

    deleted = 0
    for e in list(collection_log):
        if e["id"] in ids:
            target_path = DATA_DIR / e["gesture"] / e["filename"]
            if target_path.exists():
                try:
                    target_path.unlink()
                except Exception:
                    pass
            collection_log.remove(e)
            deleted += 1

    # Re-index sisa entry
    for idx, item in enumerate(collection_log):
        item["id"] = idx + 1
    save_log()
    return jsonify({"status": "deleted", "count": deleted})


@app.route("/preview_entry/<int:entry_id>")
def preview_entry(entry_id):
    """Kirim isi file .npy (30 frame x 21 landmark) untuk preview di modal web."""
    for e in collection_log:
        if e["id"] == entry_id:
            p = DATA_DIR / e["gesture"] / e["filename"]
            if not p.exists():
                return jsonify({"error": "File .npy tidak ditemukan (sudah dihapus?)"}), 404
            seq = np.load(str(p))  # shape (SEQUENCE_LEN, 63)
            frames = [
                [[round(float(v), 4) for v in seq[i, j*3:j*3+3]] for j in range(21)]
                for i in range(len(seq))
            ]
            return jsonify({
                "id": e["id"], "gesture": e["gesture"], "filename": e["filename"],
                "fps": e.get("fps"), "frames": frames,
            })
    return jsonify({"error": "ID log tidak ditemukan"}), 404

@app.route("/export_csv")
def export_csv():
    if not collection_log:
        return "Belum ada data untuk di-export", 404

    si = StringIO()
    # Union semua key (entry lama belum punya kolom "fps")
    fieldnames = list(dict.fromkeys(k for e in collection_log for k in e))
    writer = csv.DictWriter(si, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(collection_log)

    # Tambahkan UTF-8 BOM agar Excel Windows langsung membaca format rapi
    excel_content = '﻿' + si.getvalue()
    output = BytesIO(excel_content.encode("utf-8"))

    return send_file(
        output,
        mimetype="text/csv; charset=utf-8",
        as_attachment=True,
        download_name=f"log_dataset_gesture_{datetime.datetime.now().strftime('%Y%m%d')}.csv"
    )


# ═══════════════════════════════════════════════
# TEMPLATE HTML INTERAKTIF DENGAN SHORTCUT & AUDIO
# ═══════════════════════════════════════════════

HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Dataset Collector — Hand Gesture TA</title>
<style>
:root {
  --bg: #0d1117; --bg2: #161b22; --bg3: #21262d; --border: #30363d;
  --fg: #c9d1d9; --fg2: #8b949e; --accent: #58a6ff; --green: #3fb950;
  --red: #f85149; --orange: #d29922; --purple: #bc8cff;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--fg); min-height: 100vh; }
header { background: var(--bg2); padding: 12px 24px; border-bottom: 1px solid var(--border); display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px; }
h1 { font-size: 1.25rem; color: var(--accent); display: flex; align-items: center; gap: 8px; }
.badge { font-size: 0.75rem; padding: 3px 8px; border-radius: 12px; font-weight: 600; }
.badge.ok { background: #0a3d1f; color: var(--green); border: 1px solid var(--green); }
.badge.warn { background: #3d2e0a; color: var(--orange); border: 1px solid var(--orange); }

.container { display: grid; grid-template-columns: 460px 1fr; gap: 16px; padding: 16px; max-width: 1700px; margin: 0 auto; }
@media (max-width: 1080px) { .container { grid-template-columns: 1fr; } }

.card { background: var(--bg2); border: 1px solid var(--border); border-radius: 8px; padding: 16px; }
.video-wrap { position: relative; background: #000; border-radius: 6px; overflow: hidden; aspect-ratio: 4/3; }
.video-wrap img { width: 100%; height: 100%; object-fit: cover; display: block; }
.rec-indicator { position: absolute; top: 12px; left: 12px; background: rgba(248, 81, 73, 0.9); color: #fff; padding: 4px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: bold; display: none; align-items: center; gap: 6px; animation: pulse 1s infinite alternate; }
.rec-indicator.active { display: flex; }
@keyframes pulse { from { opacity: 1; } to { opacity: 0.4; } }

.progress-track { height: 8px; background: var(--bg3); border-radius: 4px; margin: 10px 0; overflow: hidden; }
.progress-fill { height: 100%; width: 0%; background: var(--green); transition: width 0.1s linear; }

.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 10px; }
.form-grid label { display: block; font-size: 0.75rem; color: var(--fg2); margin-bottom: 3px; font-weight: 500; }
.form-grid input, .form-grid select { width: 100%; padding: 7px 10px; background: var(--bg3); border: 1px solid var(--border); border-radius: 5px; color: var(--fg); font-size: 0.85rem; }
.form-grid .full { grid-column: 1 / -1; }

.btn-group { display: flex; gap: 8px; margin-top: 12px; flex-wrap: wrap; }
.btn { border: none; padding: 9px 16px; border-radius: 6px; font-size: 0.85rem; font-weight: 600; cursor: pointer; transition: all 0.15s ease; display: inline-flex; align-items: center; justify-content: center; gap: 6px; }
.btn-next { background: #0a3d1f; color: var(--green); border: 1px solid #146c36; }
.btn-next:hover { background: #0d5a2d; }
.btn-prev { background: #3d2e0a; color: var(--orange); border: 1px solid #705313; }
.btn-prev:hover { background: #5a450d; }
.btn-still { background: #1a1a3d; color: var(--purple); border: 1px solid #3c3c78; }
.btn-still:hover { background: #2a2a5a; }
.btn-snap { background: var(--bg3); color: var(--fg); border: 1px solid var(--border); }
.btn-snap:hover { background: #30363d; }
.btn-auto { background: #092c42; color: var(--accent); border: 1px solid #185a85; }
.btn-auto:hover { background: #0e4366; }
.btn:disabled { opacity: 0.4; cursor: not-allowed; }

.status-box { margin-top: 12px; padding: 10px 12px; border-radius: 6px; font-size: 0.82rem; background: var(--bg3); border: 1px solid var(--border); min-height: 40px; display: flex; align-items: center; justify-content: space-between; }
.shortcut-hint { font-size: 0.72rem; color: var(--fg2); margin-top: 8px; text-align: center; }

/* Right Column */
.right-col { display: flex; flex-direction: column; gap: 16px; }

.pill-row { display: flex; gap: 10px; flex-wrap: wrap; }
.pill { padding: 6px 14px; border-radius: 16px; font-size: 0.82rem; font-weight: 600; display: inline-flex; align-items: center; gap: 6px; }
.pill.next { background: #0a3d1f; color: var(--green); }
.pill.prev { background: #3d2e0a; color: var(--orange); }
.pill.still { background: #1a1a3d; color: var(--purple); }
.pill.total { background: var(--bg3); color: var(--fg); }

.cov-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); gap: 10px; margin-top: 12px; }
.cov-card { background: var(--bg3); border: 1px solid var(--border); border-left: 4px solid var(--border); border-radius: 6px; padding: 12px; }
.cov-card.ok { border-left-color: var(--green); }
.cov-card.warn { border-left-color: var(--orange); }
.cov-card.bad { border-left-color: var(--red); }
.cov-name { font-size: 0.85rem; font-weight: 600; margin-bottom: 4px; display: flex; justify-content: space-between; }
.cov-bar { height: 5px; background: var(--bg); border-radius: 3px; margin: 6px 0; overflow: hidden; }
.cov-fill { height: 100%; border-radius: 3px; }
.cov-fill.ok { background: var(--green); }
.cov-fill.warn { background: var(--orange); }
.cov-fill.bad { background: var(--red); }
.cov-txt { font-size: 0.75rem; color: var(--fg2); }
.cov-missing { font-size: 0.73rem; color: var(--red); margin-top: 4px; line-height: 1.2; }

.table-wrap { overflow-x: auto; max-height: 380px; overflow-y: auto; margin-top: 12px; border: 1px solid var(--border); border-radius: 6px; }
table { width: 100%; border-collapse: collapse; font-size: 0.8rem; text-align: left; }
th { background: var(--bg3); color: var(--fg2); padding: 8px 10px; position: sticky; top: 0; z-index: 2; font-weight: 600; }
td { padding: 8px 10px; border-bottom: 1px solid var(--border); }
tr:hover td { background: rgba(255,255,255,0.02); }
.del-btn { background: none; border: none; color: var(--red); cursor: pointer; font-size: 0.9rem; }

.photo-gallery { display: flex; gap: 8px; overflow-x: auto; padding: 8px 0; min-height: 75px; align-items: center; }
.photo-item { position: relative; flex-shrink: 0; width: 90px; height: 68px; border-radius: 4px; overflow: hidden; border: 1px solid var(--border); }
.photo-item img { width: 100%; height: 100%; object-fit: cover; cursor: pointer; }
.photo-del { position: absolute; top: 2px; right: 2px; background: rgba(0,0,0,0.7); color: var(--red); border: none; border-radius: 3px; padding: 2px 4px; cursor: pointer; font-size: 0.7rem; }

/* Modal Auto Record */
.modal { position: fixed; inset: 0; background: rgba(0,0,0,0.7); display: none; align-items: center; justify-content: center; z-index: 100; }
.modal.show { display: flex; }
.modal-box { background: var(--bg2); border: 1px solid var(--border); border-radius: 8px; width: 90%; max-width: 380px; padding: 20px; }
.modal-box h3 { margin-bottom: 12px; color: var(--accent); }
</style>
</head>
<body>

<header>
  <h1>🖐️ Gesture Dataset Collector <span style="font-size:0.8rem;color:var(--fg2)">Tugas Akhir</span></h1>
  <div style="display:flex;align-items:center;gap:12px">
    <span>Kamera:</span>
    <select id="camSelect" onchange="switchCamera(this.value)" style="padding:4px 8px;background:var(--bg3);color:var(--fg);border:1px solid var(--border);border-radius:4px">
      <option value="0" {% if cam_index==0 %}selected{% endif %}>Webcam 0 (Laptop Default)</option>
      <option value="1" {% if cam_index==1 %}selected{% endif %}>Webcam 1 (USB / Secondary)</option>
      <option value="2" {% if cam_index==2 %}selected{% endif %}>Webcam 2 (External / RaspiCam)</option>
    </select>
    {% if has_mediapipe %}
    <span class="badge ok">MediaPipe AKTIF</span>
    {% else %}
    <span class="badge warn">MediaPipe Nonaktif (Mock)</span>
    {% endif %}
  </div>
</header>

<div class="container">

  <!-- KOLOM KIRI: KAMERA, KONTROL & METADATA -->
  <div class="card">
    <div class="video-wrap">
      <img id="camStream" src="/video_feed" alt="Camera Stream">
      <div class="rec-indicator" id="recDot"><span>●</span> MEREKAM SEQUENCE</div>
    </div>

    <div class="progress-track"><div class="progress-fill" id="progBar"></div></div>
    <div style="display:flex;justify-content:space-between;font-size:0.75rem;color:var(--fg2)">
      <span id="txtHand">Tangan: Belum Terdeteksi</span>
      <span id="txtFrames">0 / 30 frame</span>
    </div>

    <div class="form-grid">
      <div>
        <label>Subjek (Nama / ID)</label>
        <input type="text" id="fSubjek" placeholder="Contoh: Thoriq">
      </div>
      <div>
        <label>Tangan</label>
        <select id="fTangan">
          <option value="kanan">Kanan</option>
          <option value="kiri">Kiri</option>
        </select>
      </div>
      <div>
        <label>Jarak ke Kamera</label>
        <select id="fJarak">
          <option value="50cm">~50 cm (Dekat / Normal)</option>
          <option value="30cm">~30 cm (Sangat Dekat)</option>
          <option value="80cm">~80 cm (Sedang)</option>
          <option value="120cm">~120 cm (Jauh)</option>
          <option value="150cm">~150 cm (Batas Jauh)</option>
        </select>
      </div>
      <div>
        <label>Pencahayaan</label>
        <select id="fCahaya">
          <option value="terang">Terang (Lampu Penuh)</option>
          <option value="sedang">Sedang (Siang / Redup)</option>
          <option value="remang">Remang (Malam / Minim)</option>
          <option value="backlight">Backlight (Cahaya Belakang)</option>
          <option value="campuran">Campuran (Lampu + Jendela)</option>
          <option value="ruang_presentasi">Ruang Presentasi (Proyektor)</option>
        </select>
      </div>
      <div>
        <label>Sudut / Posisi</label>
        <select id="fSudut">
          <option value="tengah">Tengah Frame</option>
          <option value="kiri">Kiri Frame</option>
          <option value="kanan">Kanan Frame</option>
          <option value="atas">Atas Frame</option>
          <option value="bawah">Bawah Frame</option>
          <option value="miring_15">Miring ~15°</option>
          <option value="miring_30">Miring ~30°</option>
        </select>
      </div>
      <div>
        <label>Latar Belakang</label>
        <select id="fBackground">
          <option value="polos">Polos (Dinding)</option>
          <option value="ramai">Ramai (Rak / Poster)</option>
          <option value="ada_orang">Ada Orang Lain</option>
          <option value="proyektor">Layar Proyektor</option>
          <option value="outdoor">Outdoor / Terbuka</option>
        </select>
      </div>
      <div>
        <label>Perangkat Kamera</label>
        <select id="fKamera">
          <option value="webcam_laptop">Webcam Laptop</option>
          <option value="picam">Raspberry PiCam</option>
          <option value="usb_webcam">USB Webcam</option>
        </select>
      </div>
      <div>
        <label>Catatan Tambahan</label>
        <input type="text" id="fCatatan" placeholder="Contoh: pakai gelang / jam">
      </div>
    </div>

    <div class="btn-group">
      <button class="btn btn-next" onclick="triggerRecord('next')">▶ NEXT [N]</button>
      <button class="btn btn-prev" onclick="triggerRecord('prev')">◀ PREV [P]</button>
      <button class="btn btn-still" onclick="triggerRecord('still')">⏸ STILL [S]</button>
    </div>
    <div class="btn-group">
      <button class="btn btn-snap" onclick="snapPhoto()">📸 Snap Foto [Spasi]</button>
      <button class="btn btn-auto" onclick="openAutoModal()">🔄 Auto-Record Loop</button>
    </div>
    <label style="font-size:0.75rem;color:var(--fg2);display:flex;align-items:center;gap:6px;margin-top:8px;cursor:pointer">
      <input type="checkbox" id="fSkeleton" checked>
      Gambar skeleton MediaPipe di foto snap
    </label>

    <div class="status-box">
      <span id="statusTxt">Siap merekam. Lengkapi subjek lalu pilih gesture.</span>
      <span id="spinner" style="display:none">⏳</span>
    </div>

    <div class="shortcut-hint">
      Shortcut Keyboard: <strong>N</strong>=Next, <strong>P</strong>=Prev, <strong>S</strong>=Still, <strong>Spasi</strong>=Snap Foto
    </div>

    <hr style="border-color:var(--border);margin:16px 0 12px">
    <div style="font-size:0.85rem;font-weight:600;margin-bottom:6px">📸 Foto Bukti Pengujian (Skripsi)</div>
    <div class="photo-gallery" id="photoGallery">
      <span style="font-size:0.75rem;color:var(--fg2)">Memuat galeri foto...</span>
    </div>
  </div>


  <!-- KOLOM KANAN: COVERAGE & TABEL DATASET -->
  <div class="right-col">

    <!-- COVERAGE METRICS -->
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px">
        <h2 style="font-size:1.05rem">📊 Analisis Cakupan Dataset (Robustness)</h2>
        <a href="/export_csv" class="btn btn-snap" style="padding:5px 12px;font-size:0.78rem">📥 Export Log (.CSV)</a>
      </div>

      <div class="pill-row">
        <div class="pill next">NEXT: {{gcounts['next']}}</div>
        <div class="pill prev">PREV: {{gcounts['prev']}}</div>
        <div class="pill still">STILL: {{gcounts['still']}}</div>
        <div class="pill total">TOTAL SEQUENCE: {{total}}</div>
      </div>

      <div class="cov-grid">
        {% for key, c in coverage.items() %}
        <div class="cov-card {{ 'ok' if c.ok else ('warn' if c.pct >= 50 else 'bad') }}">
          <div class="cov-name">
            <span>{{c.label}}</span>
            <span>{{c.count_found}}/{{c.min_needed}}</span>
          </div>
          <div class="cov-bar">
            <div class="cov-fill {{ 'ok' if c.ok else ('warn' if c.pct >= 50 else 'bad') }}" style="width:{{c.pct}}%"></div>
          </div>
          <div class="cov-txt">{{c.desc}}</div>
          {% if c.found %}
          <div class="cov-txt" style="color:var(--fg);margin-top:3px">✔ {{c.found|join(', ')}}</div>
          {% endif %}
          {% if c.missing %}
          <div class="cov-missing">Kurang: {{c.missing|join(', ')}}</div>
          {% endif %}
        </div>
        {% endfor %}
      </div>
    </div>

    <!-- TABEL DATASET REAL-TIME -->
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;flex-wrap:wrap;gap:8px">
        <h2 style="font-size:1.05rem">📋 Log Rekaman Real-Time ({{total}} Sequence)</h2>
        <button class="btn" id="delSelBtn" onclick="deleteSelected()"
                style="background:#3d1a1a;color:var(--red);border:1px solid #6b2c2c"
                title="Hapus semua baris yang dicentang">🗑️ Hapus Terpilih (<span id="selCount">0</span>)</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th style="width:28px"><input type="checkbox" id="selAll" title="Pilih semua" onchange="toggleAll(this)"></th>
              <th>#</th>
              <th>Waktu</th>
              <th>Gesture</th>
              <th>Subjek</th>
              <th>Tangan</th>
              <th>Jarak</th>
              <th>Cahaya</th>
              <th>Sudut</th>
              <th>Background</th>
              <th>Kamera</th>
              <th>File</th>
              <th>FPS</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            {% for row in log|reverse %}
            <tr>
              <td><input type="checkbox" class="rowChk" value="{{row.id}}" onchange="updateSelCount()"></td>
              <td>{{row.id}}</td>
              <td style="font-size:0.75rem;color:var(--fg2)">{{row.timestamp[11:19]}}</td>
              <td><strong style="color:{% if row.gesture=='next' %}var(--green){% elif row.gesture=='prev' %}var(--orange){% else %}var(--purple){% endif %}">{{row.gesture|upper}}</strong></td>
              <td>{{row.subjek}}</td>
              <td>{{row.tangan}}</td>
              <td>{{row.jarak}}</td>
              <td>{{row.cahaya}}</td>
              <td>{{row.sudut}}</td>
              <td>{{row.background}}</td>
              <td>{{row.kamera}}</td>
              <td style="font-size:0.7rem;color:var(--fg2)">{{row.filename}}</td>
              <td>{{row.fps if row.fps else '—'}}</td>
              <td>
                <button class="del-btn" title="Preview sequence (putar per frame)" onclick="openPreview({{row.id}})">👁️</button>
                <button class="del-btn" title="Hapus rekaman ini" onclick="deleteEntry({{row.id}})">🗑️</button>
              </td>
            </tr>
            {% endfor %}
            {% if not log %}
            <tr>
              <td colspan="14" style="text-align:center;padding:24px;color:var(--fg2)">Belum ada sequence direkam. Mulai isi subjek dan klik gesture!</td>
            </tr>
            {% endif %}
          </tbody>
        </table>
      </div>
    </div>

  </div>

</div>

<!-- MODAL PREVIEW SEQUENCE .NPY -->
<div class="modal" id="prevModal">
  <div class="modal-box" style="max-width:480px">
    <h3>👁️ Preview Sequence <span id="pvTitle" style="font-size:0.75rem;color:var(--fg2)"></span></h3>
    <canvas id="pvCanvas" width="400" height="300" style="width:100%;border:1px solid var(--border);border-radius:6px;background:#000"></canvas>
    <div style="display:flex;align-items:center;gap:8px;margin-top:12px">
      <button class="btn btn-snap" style="padding:5px 10px;font-size:0.8rem" onclick="pvStep(-1)" title="Frame sebelumnya">⏮</button>
      <button class="btn btn-snap" style="padding:5px 10px;font-size:0.8rem" id="pvPlayBtn" onclick="pvToggle()" title="Putar / jeda">▶</button>
      <button class="btn btn-snap" style="padding:5px 10px;font-size:0.8rem" onclick="pvStep(1)" title="Frame berikutnya">⏭</button>
      <input type="range" id="pvSlider" min="0" max="29" value="0" style="flex:1" oninput="pvSeek(this.value)">
      <span id="pvLabel" style="font-size:0.75rem;color:var(--fg2);min-width:64px;text-align:right">1/30</span>
    </div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-top:10px">
      <span style="font-size:0.7rem;color:var(--fg2)">⚠️ Data .npy = landmark saja (bukan foto). Skeleton direkonstruksi dari koordinat.</span>
      <button class="btn btn-snap" style="padding:5px 12px;font-size:0.8rem" onclick="closePreview()">✕ Tutup</button>
    </div>
  </div>
</div>

<!-- MODAL AUTO-RECORD -->
<div class="modal" id="autoModal">
  <div class="modal-box">
    <h3>🔄 Auto-Record Loop</h3>
    <p style="font-size:0.8rem;color:var(--fg2);margin-bottom:12px">Merekam sejumlah sequence otomatis dengan interval jeda untuk persiapan gesture.</p>

    <label style="font-size:0.75rem;color:var(--fg2)">Gesture Target</label>
    <select id="mGesture" style="width:100%;padding:7px;background:var(--bg3);border:1px solid var(--border);border-radius:5px;color:var(--fg);margin-bottom:10px">
      <option value="next">NEXT</option>
      <option value="prev">PREV</option>
      <option value="still">STILL</option>
    </select>

    <label style="font-size:0.75rem;color:var(--fg2)">Jumlah Sequence</label>
    <input type="number" id="mCount" value="10" min="1" max="100" style="width:100%;padding:7px;background:var(--bg3);border:1px solid var(--border);border-radius:5px;color:var(--fg);margin-bottom:10px">

    <label style="font-size:0.75rem;color:var(--fg2)">Jeda Antar Rekaman (Detik)</label>
    <input type="number" id="mDelay" value="1.5" min="0.5" max="10" step="0.5" style="width:100%;padding:7px;background:var(--bg3);border:1px solid var(--border);border-radius:5px;color:var(--fg);margin-bottom:10px">

    <label style="font-size:0.75rem;color:var(--fg2)">Waktu Siap-Siap Sebelum Mulai (Detik)</label>
    <input type="number" id="mReady" value="3" min="0" max="15" step="1" style="width:100%;padding:7px;background:var(--bg3);border:1px solid var(--border);border-radius:5px;color:var(--fg);margin-bottom:16px">

    <div style="display:flex;gap:8px">
      <button class="btn btn-next" style="flex:1" onclick="startAutoLoop()">▶ Mulai</button>
      <button class="btn btn-snap" onclick="closeAutoModal()">Batal</button>
    </div>
    <div id="mProgress" style="font-size:0.85rem;color:var(--accent);margin-top:12px;font-weight:600"></div>
  </div>
</div>

<script>
// Web Audio Beep Generator
const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
function playBeep(freq=600, duration=0.15) {
  try {
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = "sine";
    osc.frequency.value = freq;
    gain.gain.setValueAtTime(0.1, audioCtx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start();
    osc.stop(audioCtx.currentTime + duration);
  } catch(e) {}
}

let isRecording = false;
let autoActive = false;
let checkTimer = null;

function getFormMeta() {
  return {
    subjek:     document.getElementById('fSubjek').value.trim(),
    tangan:     document.getElementById('fTangan').value,
    jarak:      document.getElementById('fJarak').value,
    cahaya:     document.getElementById('fCahaya').value,
    sudut:      document.getElementById('fSudut').value,
    background: document.getElementById('fBackground').value,
    kamera:     document.getElementById('fKamera').value,
    catatan:    document.getElementById('fCatatan').value.trim(),
  };
}

function setStatus(text, isErr=false) {
  const el = document.getElementById('statusTxt');
  el.textContent = text;
  el.style.color = isErr ? 'var(--red)' : 'var(--fg)';
}

function triggerRecord(gesture) {
  if (isRecording) return;
  const meta = getFormMeta();
  if (!meta.subjek) {
    setStatus("⚠️ Masukkan nama subjek terlebih dahulu!", true);
    document.getElementById('fSubjek').focus();
    return;
  }

  playBeep(880, 0.12); // Start beep
  isRecording = true;
  document.getElementById('recDot').classList.add('active');
  setStatus(`🔴 Merekam ${gesture.toUpperCase()}... Putar tangan secara konsisten!`);

  fetch('/start_record', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({gesture, ...meta})
  }).then(r => r.json()).then(res => {
    if (res.error) {
      isRecording = false;
      document.getElementById('recDot').classList.remove('active');
      setStatus("❌ " + res.error, true);
      return;
    }
    trackRecordingProgress();
  });
}

function trackRecordingProgress() {
  checkTimer = setInterval(() => {
    fetch('/record_status').then(r => r.json()).then(st => {
      const pct = Math.min(100, (st.frames / st.target) * 100);
      document.getElementById('progBar').style.width = pct + '%';
      document.getElementById('txtFrames').textContent = `${st.frames} / ${st.target} frame`;
      document.getElementById('txtHand').textContent = st.hand_detected ? "✔ Tangan Terdeteksi" : "❌ Tangan Tidak Terlihat";
      document.getElementById('txtHand').style.color = st.hand_detected ? "var(--green)" : "var(--orange)";

      if (st.done || st.frames >= st.target) {
        clearInterval(checkTimer);
        finishRecord();
      }
    });
  }, 80);
}

function finishRecord() {
  fetch('/stop_record', {method: 'POST'}).then(r => r.json()).then(res => {
    isRecording = false;
    document.getElementById('recDot').classList.remove('active');
    document.getElementById('progBar').style.width = '0%';

    if (res.error) {
      setStatus("❌ " + res.error, true);
      playBeep(300, 0.3);
    } else {
      playBeep(1200, 0.1);
      setTimeout(() => playBeep(1200, 0.1), 120); // Double beep done
      setStatus(`✅ Tersimpan: ${res.entry.filename}` + (res.entry.fps ? ` — ${res.entry.fps} fps` : ''));
      if (!autoActive) {
        setTimeout(() => location.reload(), 600);
      }
    }
  });
}

function snapPhoto() {
  const meta = getFormMeta();
  meta.landmarks = document.getElementById('fSkeleton').checked;
  fetch('/snap_photo', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(meta)
  }).then(r => r.json()).then(res => {
    if (res.error) {
      setStatus("❌ " + res.error, true);
    } else {
      playBeep(950, 0.08);
      setStatus(`📸 Foto tersimpan: ${res.filename}`);
      loadPhotos();
    }
  });
}

function loadPhotos() {
  fetch('/photos').then(r => r.json()).then(photos => {
    const wrap = document.getElementById('photoGallery');
    if (!photos.length) {
      wrap.innerHTML = '<span style="font-size:0.75rem;color:var(--fg2)">Belum ada foto snapshot. Klik Snap Foto untuk dokumentasi.</span>';
      return;
    }
    wrap.innerHTML = photos.slice(0, 15).map(p => `
      <div class="photo-item">
        <img src="/photo/${p}" title="${p}" onclick="window.open('/photo/${p}')">
        <button class="photo-del" onclick="deletePhoto('${p}')" title="Hapus foto">✕</button>
      </div>
    `).join('');
  });
}

function deletePhoto(filename) {
  if (!confirm(`Hapus foto ${filename}?`)) return;
  fetch('/delete_photo/' + filename, {method: 'POST'}).then(() => loadPhotos());
}

function deleteEntry(id) {
  if (!confirm(`Hapus rekaman #${id}? File .npy juga akan dihapus.`)) return;
  fetch('/delete_entry/' + id, {method: 'POST'}).then(() => location.reload());
}

// ── Multi-select delete baris log ──
function toggleAll(cb) {
  document.querySelectorAll('.rowChk').forEach(c => c.checked = cb.checked);
  updateSelCount();
}

function updateSelCount() {
  document.getElementById('selCount').textContent = document.querySelectorAll('.rowChk:checked').length;
}

function deleteSelected() {
  const ids = [...document.querySelectorAll('.rowChk:checked')].map(c => +c.value);
  if (!ids.length) {
    alert("Centang dulu baris yang mau dihapus.");
    return;
  }
  if (!confirm(`Hapus ${ids.length} rekaman terpilih? File .npy-nya juga akan dihapus.`)) return;
  fetch('/delete_entries', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({ids: ids})
  }).then(() => location.reload());
}

// ── Preview sequence .npy: skeleton 21 landmark digambar per frame ──
// Koneksi tulang tangan MediaPipe (pasangan index landmark)
const PV_CONN = [[0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],[5,9],[9,10],[10,11],[11,12],
                 [9,13],[13,14],[14,15],[15,16],[13,17],[17,18],[18,19],[19,20],[0,17]];
let pvFrames = null, pvIdx = 0, pvTimer = null;

function openPreview(id) {
  fetch('/preview_entry/' + id).then(r => r.json()).then(res => {
    if (res.error) { alert(res.error); return; }
    pvFrames = res.frames; pvIdx = 0;
    document.getElementById('pvTitle').textContent = `#${res.id} ${res.gesture.toUpperCase()}`;
    document.getElementById('pvSlider').max = res.frames.length - 1;
    document.getElementById('prevModal').classList.add('show');
    pvDraw();
  });
}

function closePreview() {
  pvPause();
  document.getElementById('prevModal').classList.remove('show');
}

function pvDraw() {
  const cv = document.getElementById('pvCanvas'), ctx = cv.getContext('2d');
  const W = cv.width, H = cv.height;
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  const lm = pvFrames[pvIdx];
  const noHand = lm.every(p => p[0] === 0 && p[1] === 0);
  if (noHand) {
    ctx.fillStyle = '#888'; ctx.font = '15px sans-serif'; ctx.textAlign = 'center';
    ctx.fillText('Frame tanpa tangan (landmark nol)', W / 2, H / 2);
  } else {
    ctx.strokeStyle = '#00d4ff'; ctx.lineWidth = 2;
    for (const [a, b] of PV_CONN) {
      ctx.beginPath();
      ctx.moveTo(lm[a][0] * W, lm[a][1] * H);
      ctx.lineTo(lm[b][0] * W, lm[b][1] * H);
      ctx.stroke();
    }
    ctx.fillStyle = '#00ff80';
    for (const p of lm) {
      ctx.beginPath(); ctx.arc(p[0] * W, p[1] * H, 4, 0, Math.PI * 2); ctx.fill();
    }
  }
  document.getElementById('pvSlider').value = pvIdx;
  document.getElementById('pvLabel').textContent = `${pvIdx + 1}/${pvFrames.length}`;
}

function pvStep(d) { pvPause(); pvIdx = Math.max(0, Math.min(pvFrames.length - 1, pvIdx + d)); pvDraw(); }
function pvSeek(v) { pvPause(); pvIdx = +v; pvDraw(); }

function pvToggle() {
  if (pvTimer) { pvPause(); return; }
  document.getElementById('pvPlayBtn').textContent = '⏸';
  pvTimer = setInterval(() => { pvIdx = (pvIdx + 1) % pvFrames.length; pvDraw(); }, 65);
}
function pvPause() {
  if (pvTimer) { clearInterval(pvTimer); pvTimer = null; }
  document.getElementById('pvPlayBtn').textContent = '▶';
}

function switchCamera(idx) {
  fetch('/switch_camera', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({index: idx})
  }).then(r => r.json()).then(res => {
    if (res.error) alert(res.error);
    else location.reload();
  });
}

// Modal Auto Record
function openAutoModal() { document.getElementById('autoModal').classList.add('show'); }
function closeAutoModal() {
  autoActive = false;
  document.getElementById('autoModal').classList.remove('show');
}

async function startAutoLoop() {
  const meta = getFormMeta();
  if (!meta.subjek) {
    alert("Isi nama subjek terlebih dahulu!");
    return;
  }
  const gesture = document.getElementById('mGesture').value;
  const count   = parseInt(document.getElementById('mCount').value);
  const delay   = parseFloat(document.getElementById('mDelay').value) * 1000;
  const readyMs = parseFloat(document.getElementById('mReady').value) * 1000;
  const pTxt    = document.getElementById('mProgress');

  autoActive = true;

  // Countdown siap-siap sebelum loop dimulai
  if (readyMs > 0) {
    const end = Date.now() + readyMs;
    while (Date.now() < end && autoActive) {
      const left = Math.ceil((end - Date.now()) / 1000);
      pTxt.textContent = `⏳ Siap-siap! Mulai merekam dalam ${left}s...`;
      playBeep(left <= 3 ? 880 : 600, 0.07);
      await new Promise(r => setTimeout(r, Math.min(1000, end - Date.now())));
    }
    if (autoActive) playBeep(1200, 0.15);
  }

  for (let i = 0; i < count && autoActive; i++) {
    pTxt.textContent = `🔴 Merekam sequence ${i+1} dari ${count}...`;
    playBeep(880, 0.1);

    await fetch('/start_record', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({gesture, ...meta})
    });

    document.getElementById('recDot').classList.add('active');

    // Tunggu sampai selesai 30 frame
    let completed = false;
    while (!completed && autoActive) {
      await new Promise(r => setTimeout(r, 80));
      const st = await fetch('/record_status').then(r => r.json());
      document.getElementById('progBar').style.width = Math.min(100, (st.frames / st.target) * 100) + '%';
      if (st.frames >= st.target) completed = true;
    }

    await fetch('/stop_record', {method: 'POST'});
    document.getElementById('recDot').classList.remove('active');
    document.getElementById('progBar').style.width = '0%';
    playBeep(1200, 0.1);

    if (i < count - 1 && autoActive) {
      // Countdown jeda antar sequence (dengan beep 3 detik terakhir)
      const end = Date.now() + delay;
      while (Date.now() < end && autoActive) {
        const left = Math.ceil((end - Date.now()) / 1000);
        pTxt.textContent = `✅ Sequence ${i+1} tersimpan. Siap-siap sequence berikutnya dalam ${left}s...`;
        if (left <= 3) playBeep(880, 0.07);
        await new Promise(r => setTimeout(r, Math.min(1000, end - Date.now())));
      }
    }
  }

  pTxt.textContent = autoActive ? "✅ Auto-Record selesai!" : "Dibatalkan.";
  autoActive = false;
  setTimeout(() => location.reload(), 800);
}

// Keyboard Shortcuts
window.addEventListener('keydown', (e) => {
  if (['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement.tagName)) return;
  const k = e.key.toLowerCase();
  if (k === 'n') triggerRecord('next');
  else if (k === 'p') triggerRecord('prev');
  else if (k === 's') triggerRecord('still');
  else if (e.code === 'Space') { e.preventDefault(); snapPhoto(); }
});

// Start
loadPhotos();
</script>

</body>
</html>
"""


# ═══════════════════════════════════════════════
# MAIN ENTRY POINT
# ═══════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("  🖐️  GESTURE DATA COLLECTOR — TUGAS AKHIR")
    print(f"  Buka browser di: http://localhost:{PORT}")
    print("=" * 60)

    init_system()

    cam_t = threading.Thread(target=camera_loop, daemon=True)
    cam_t.start()

    app.run(host="0.0.0.0", port=PORT, debug=False, threaded=True)

