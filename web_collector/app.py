"""
WEB DATA COLLECTOR - Gesture Dataset (TA ITS)
=============================================
Arsitektur: MJPEG streaming (kamera di server-side Python)
Tidak butuh WebSocket/Socket.IO/WebRTC.
Feature extraction IDENTIK dengan ambildata_v2.py Raspberry Pi.
Resolusi: 320x240, MediaPipe model_complexity=0, 21 nodes skeleton, 31 features
Inspirasi Thoriq: Switch Camera on-the-fly, Snap Foto Bukti Skripsi, Audio Cues & Auto-Record
Run: python app.py  |  Buka: http://localhost:5000
"""

import os
import csv
import math
import time
import threading
from datetime import datetime

import cv2
import numpy as np
import mediapipe as mp
from flask import Flask, Response, render_template, request, jsonify

# ---- Config ----
SEQUENCE_LENGTH = 30
FRAME_WIDTH     = 640
FRAME_HEIGHT    = 480
TARGET_FPS      = 30

# Quality control realtime: sequence ditolak (tidak disimpan & tidak dihitung)
# jika jumlah frame "miss" (MediaPipe gagal mendeteksi tangan) melebihi batas ini.
# Frame miss diisi ulang dengan nilai frame sebelumnya, sehingga terlalu banyak
# miss membuat gerakan terlihat "beku" di dataset.
MAX_MISS_FRAMES = 5

GESTURE_CONFIG = {
    "1": {"label": "swipe_right",  "action": "Next Channel (CH+)", "color": "#3b82f6"},
    "2": {"label": "swipe_left",   "action": "Prev Channel (CH-)", "color": "#8b5cf6"},
    "3": {"label": "rotate_right", "action": "Volume Up (VOL+)",   "color": "#10b981"},
    "4": {"label": "rotate_left",  "action": "Volume Down (VOL-)", "color": "#f59e0b"},
    "5": {"label": "no_gesture",   "action": "Idle / Negatif",     "color": "#6b7280"},
}
DISTANCE_OPTIONS = [1.0, 1.5, 2.0, 2.5, 3.0]
LIGHTING_OPTIONS = ["Normal", "Terang", "Redup"]
HAND_OPTIONS     = ["Right", "Left"]
POSTURE_OPTIONS  = ["Duduk", "Berdiri"]
SPEED_OPTIONS    = ["Normal", "Cepat", "Lambat"]
TIP_IDS          = [4, 8, 12, 16, 20]
TIP_NAMES        = ["thumb", "index", "middle", "ring", "pinky"]

DATASET_DIR          = os.path.join(os.path.dirname(__file__), "..", "dataset_laptop")
os.makedirs(DATASET_DIR, exist_ok=True)

DATASET_PURE_CSV     = os.path.join(DATASET_DIR, "dataset_features_laptop.csv")
DATASET_META_CSV     = os.path.join(DATASET_DIR, "dataset_features_metadata_laptop.csv")
DATASET_MANIFEST_CSV = os.path.join(DATASET_DIR, "dataset_manifest_laptop.csv")
PHOTOS_DIR           = os.path.join(DATASET_DIR, "photos")
os.makedirs(PHOTOS_DIR, exist_ok=True)

app = Flask(__name__)

# ---- MediaPipe (identik Raspi) ----
_mp_hands   = mp.solutions.hands
_mp_draw    = mp.solutions.drawing_utils
hands_model = _mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    model_complexity=0,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# ---- Global state ----
frame_lock        = threading.Lock()
latest_frame      = None
latest_raw_frame  = None
cam_lock          = threading.Lock()
cap               = None
current_cam_idx   = 0

state_lock   = threading.RLock()
state = {
    "gesture_key":   "1",
    "subject":       "S01",
    "dist_idx":      0,
    "light_idx":     0,
    "hand_idx":      0,
    "posture_idx":   0,
    "speed_idx":     0,
    "recording":     False,
    "counting_down": False,
    "countdown_val": 3,
    "sequence":      [],
    "sequence_id":   1,
    "last_saved_id": None,
    "last_label":    None,
    "miss_count":    0,       # jumlah frame miss pada sequence yang sedang direkam
    "reject_count":  0,       # total sequence ditolak sejak server start (penanda event)
    "last_reject":   None,    # info sequence terakhir yang ditolak
    "hand_detected": False,
    "fps":           0,
    "stats":         {},
    "camera_index":  0,
}


# ---- Feature extraction (identik ambildata_v2.py Raspi: 31 feats) ----
def extract_features(hand_landmarks):
    lm    = hand_landmarks.landmark
    wrist = lm[0]
    feats = [wrist.x, wrist.y]
    for tip_id in TIP_IDS:
        tip   = lm[tip_id]
        dx    = tip.x - wrist.x
        dy    = tip.y - wrist.y
        dist  = math.sqrt(dx * dx + dy * dy)
        angle = math.atan2(dy, dx)
        feats.extend([dx, dy, dist, math.sin(angle), math.cos(angle)])
    thumb_tip = lm[4]
    index_tip = lm[8]
    ti_ang    = math.atan2(index_tip.y - thumb_tip.y, index_tip.x - thumb_tip.x)
    feats.extend([math.sin(ti_ang), math.cos(ti_ang)])
    pinky_tip = lm[20]
    h_ang     = math.atan2(pinky_tip.y - index_tip.y, pinky_tip.x - index_tip.x)
    feats.extend([math.sin(h_ang), math.cos(h_ang)])
    return feats   # 2 + 5*5 + 2 + 2 = 31


# ---- CSV helpers ----
def init_csv():
    feat_names = ["wrist_x", "wrist_y"]
    for n in TIP_NAMES:
        feat_names.extend([
            f"{n}_dx", f"{n}_dy", f"{n}_distance",
            f"{n}_angle_sin", f"{n}_angle_cos"
        ])
    feat_names.extend(["thumb_index_angle_sin", "thumb_index_angle_cos",
                       "hand_angle_sin", "hand_angle_cos"])
    if not os.path.exists(DATASET_PURE_CSV):
        with open(DATASET_PURE_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(["sequence_id", "frame_id"] + feat_names + ["label"])
    if not os.path.exists(DATASET_META_CSV):
        with open(DATASET_META_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(
                ["sequence_id", "frame_id", "timestamp", "subject",
                 "distance_m", "lighting", "hand", "posture", "speed"]
                + feat_names + ["label"]
            )
    if not os.path.exists(DATASET_MANIFEST_CSV):
        with open(DATASET_MANIFEST_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([
                "sequence_id", "timestamp", "subject", "distance_m",
                "lighting", "hand", "posture", "speed", "label", "num_frames", "avg_fps"
            ])


def get_last_seq_id():
    last_id = 0
    if os.path.exists(DATASET_PURE_CSV):
        try:
            with open(DATASET_PURE_CSV, "r", newline="", encoding="utf-8") as f:
                reader = csv.reader(f)
                next(reader, None)
                for r in reader:
                    if r and r[0].isdigit():
                        last_id = max(last_id, int(r[0]))
        except Exception:
            pass
    return last_id


def get_stats():
    stats = {}
    if os.path.exists(DATASET_MANIFEST_CSV):
        try:
            with open(DATASET_MANIFEST_CSV, "r", newline="", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    lbl = row.get("label", "")
                    if lbl:
                        stats[lbl] = stats.get(lbl, 0) + 1
        except Exception:
            pass
    # Jika manifest kosong/belum sinkron, baca dari dataset_features_v2.csv
    if sum(stats.values()) == 0 and os.path.exists(DATASET_PURE_CSV):
        try:
            with open(DATASET_PURE_CSV, "r", newline="", encoding="utf-8") as f:
                reader = csv.reader(f)
                next(reader, None)
                cur_seq = None
                for row in reader:
                    if row and row[0].isdigit():
                        seq = int(row[0])
                        lbl = row[-1]
                        if seq != cur_seq:
                            cur_seq = seq
                            stats[lbl] = stats.get(lbl, 0) + 1
        except Exception:
            pass
    return stats


# Initialize CSV and initial state immediately
init_csv()
with state_lock:
    state["sequence_id"] = get_last_seq_id() + 1
    state["stats"]       = get_stats()


def save_sequence(seq_id, frames, meta):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(DATASET_PURE_CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for idx, feat in enumerate(frames):
            w.writerow([seq_id, idx] + feat + [meta["label"]])
    with open(DATASET_META_CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for idx, feat in enumerate(frames):
            w.writerow([
                seq_id, idx, ts, meta["subject"], meta["distance_m"],
                meta["lighting"], meta["hand"], meta["posture"], meta["speed"]
            ] + feat + [meta["label"]])
    with open(DATASET_MANIFEST_CSV, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([
            seq_id, ts, meta["subject"], meta["distance_m"],
            meta["lighting"], meta["hand"], meta["posture"], meta["speed"],
            meta["label"], len(frames), round(TARGET_FPS, 1)
        ])
    label_str = meta["label"]
    dist_str  = str(meta["distance_m"]) + "m"
    light_str = meta["lighting"]
    print(f"[SAVED] Seq#{seq_id}: {label_str} | {dist_str} | {light_str}")


def snap_photo():
    with frame_lock:
        rf = latest_raw_frame
    if rf is None:
        return False, "Kamera belum aktif"
    with state_lock:
        s   = state
        cfg = GESTURE_CONFIG[s["gesture_key"]]
        meta = {
            "subject":  s["subject"],
            "dist":     f"{DISTANCE_OPTIONS[s['dist_idx']]}m",
            "lighting": LIGHTING_OPTIONS[s["light_idx"]],
            "label":    cfg["label"]
        }
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"{meta['subject']}_{meta['dist']}_{meta['lighting']}_{meta['label']}_{ts}.jpg"
    fpath = os.path.join(PHOTOS_DIR, fname)
    try:
        cv2.imwrite(fpath, rf)
        print(f"[PHOTO SNAP] Disimpan: {fname}")
        return True, fname
    except Exception as e:
        return False, str(e)


# ---- Camera control (Inspirasi Thoriq: On-the-fly switch) ----
def open_camera(index):
    global cap, current_cam_idx
    with cam_lock:
        if cap is not None:
            try:
                cap.release()
            except Exception:
                pass
            cap = None

        # Prioritaskan CAP_DSHOW pada Windows untuk respon cepat & tanpa delay
        new_cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
        if not new_cap or not new_cap.isOpened():
            new_cap = cv2.VideoCapture(index)

        if new_cap and new_cap.isOpened():
            new_cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
            new_cap.set(cv2.CAP_PROP_FRAME_WIDTH,  FRAME_WIDTH)
            new_cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
            new_cap.set(cv2.CAP_PROP_FPS, TARGET_FPS)
            new_cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            try:
                new_cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.75)
            except Exception:
                pass
            cap = new_cap
            current_cam_idx = index
            with state_lock:
                state["camera_index"] = index
            print(f"[KAMERA] Berhasil membuka kamera index {index}")
            return True
        print(f"[KAMERA WARNING] Gagal membuka kamera index {index}")
        return False


def camera_loop():
    global latest_frame, latest_raw_frame

    # Buka kamera awal (coba index 0, lalu fallback 1 atau 2)
    if not open_camera(current_cam_idx):
        for alt_idx in [0, 1, 2]:
            if alt_idx != current_cam_idx and open_camera(alt_idx):
                break

    fps_time = time.time()
    frame_count = 0
    fps_val = 0

    while True:
        frame = None
        if cap is not None and cap.isOpened():
            with cam_lock:
                if cap is not None and cap.isOpened():
                    ret, raw = cap.read()
                else:
                    ret = False
            if ret and raw is not None:
                # Mirror horizontal (tanpa cv2.resize, langsung native 640x480 full speed)
                frame = cv2.flip(raw, 1)

        if frame is None:
            frame = np.zeros((FRAME_HEIGHT, FRAME_WIDTH, 3), dtype=np.uint8)
            cv2.putText(frame, "KAMERA TIDAK TERDETEKSI",
                        (30, FRAME_HEIGHT // 2),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        raw_frame = frame.copy()
        with frame_lock:
            latest_raw_frame = raw_frame

        rgb     = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands_model.process(rgb)

        ann      = frame.copy()
        has_hand = False
        features = None

        if results.multi_hand_landmarks:
            has_hand = True
            hand = results.multi_hand_landmarks[0]
            # Gambar 21 titik skeleton tangan (identik raspi)
            _mp_draw.draw_landmarks(
                ann, hand, _mp_hands.HAND_CONNECTIONS,
                _mp_draw.DrawingSpec(color=(0, 0, 255),    thickness=2, circle_radius=4),
                _mp_draw.DrawingSpec(color=(255, 255, 255), thickness=2)
            )
            features = extract_features(hand)

        frame_count += 1
        if time.time() - fps_time >= 1.0:
            fps_val = frame_count
            frame_count = 0
            fps_time = time.time()

        with state_lock:
            s = state
            s["fps"]           = fps_val
            s["hand_detected"] = has_hand

            # Countdown
            if s["counting_down"]:
                elapsed = time.time() - s.get("_cd_start", time.time())
                remain  = 3 - int(elapsed)
                s["countdown_val"] = max(1, remain + 1)
                if elapsed >= 3.0:
                    s["counting_down"] = False
                    s["recording"]     = True
                    s["sequence"]      = []
                    s["miss_count"]    = 0
                else:
                    cv2.putText(ann, str(s["countdown_val"]),
                                (ann.shape[1] // 2 - 25, ann.shape[0] // 2 + 30),
                                cv2.FONT_HERSHEY_SIMPLEX, 3.0, (0, 255, 255), 5)

            # Recording
            if s["recording"]:
                if features is not None:
                    s["sequence"].append(features)
                else:
                    prev = s["sequence"][-1][:] if s["sequence"] else [0.0] * 31
                    s["sequence"].append(prev)
                    s["miss_count"] += 1
                cnt = len(s["sequence"])
                cv2.circle(ann, (20, 24), 10, (0, 0, 255), -1)
                cv2.putText(ann, f"REC {cnt}/{SEQUENCE_LENGTH}  MISS {s['miss_count']}/{MAX_MISS_FRAMES}",
                            (38, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 255), 2)
                if s["miss_count"] > MAX_MISS_FRAMES:
                    # REJECT realtime: langsung hentikan, jangan simpan ke CSV,
                    # jangan naikkan stats/sequence_id -> bisa langsung retake.
                    label = GESTURE_CONFIG[s["gesture_key"]]["label"]
                    s["reject_count"] += 1
                    s["last_reject"] = {
                        "sequence_id": s["sequence_id"],
                        "label":       label,
                        "subject":     s["subject"],
                        "miss_count":  s["miss_count"],
                        "at_frame":    cnt,
                    }
                    print(f"[REJECT] Seq#{s['sequence_id']}: {label} | "
                          f"{s['miss_count']} frame miss (batas {MAX_MISS_FRAMES}) "
                          f"pada frame {cnt}/{SEQUENCE_LENGTH} -> tidak disimpan")
                    s["recording"]  = False
                    s["sequence"]   = []
                    s["miss_count"] = 0
                elif cnt >= SEQUENCE_LENGTH:
                    cfg  = GESTURE_CONFIG[s["gesture_key"]]
                    meta = {
                        "label":      cfg["label"],
                        "subject":    s["subject"],
                        "distance_m": DISTANCE_OPTIONS[s["dist_idx"]],
                        "lighting":   LIGHTING_OPTIONS[s["light_idx"]],
                        "hand":       HAND_OPTIONS[s["hand_idx"]],
                        "posture":    POSTURE_OPTIONS[s["posture_idx"]],
                        "speed":      SPEED_OPTIONS[s["speed_idx"]],
                    }
                    seq_id = s["sequence_id"]
                    save_sequence(seq_id, s["sequence"][:SEQUENCE_LENGTH], meta)
                    s["stats"][meta["label"]] = s["stats"].get(meta["label"], 0) + 1
                    s["last_saved_id"] = seq_id
                    s["last_label"]    = meta["label"]
                    s["sequence_id"]  += 1
                    s["recording"]     = False
                    s["sequence"]      = []
                    s["miss_count"]    = 0

        _, buf = cv2.imencode(".jpg", ann, [cv2.IMWRITE_JPEG_QUALITY, 75])
        with frame_lock:
            latest_frame = buf.tobytes()


def gen_frames():
    while True:
        with frame_lock:
            fb = latest_frame
        if fb is None:
            time.sleep(0.01)
            continue
        yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + fb + b"\r\n")
        time.sleep(0.01)


# ---- Routes ----
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/video_feed")
def video_feed():
    return Response(gen_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")


# Cache daftar kamera — di-refresh sekali startup, bukan tiap 250ms
_camera_list_cache = []

def get_camera_list(refresh=False):
    global _camera_list_cache
    if _camera_list_cache and not refresh:
        return _camera_list_cache
    try:
        from pygrabber.dshow_graph import FilterGraph
        graph = FilterGraph()
        devs = graph.get_input_devices()
        _camera_list_cache = [{"index": i, "name": d} for i, d in enumerate(devs)]
    except Exception:
        _camera_list_cache = [
            {"index": 0, "name": "Camera 0"},
            {"index": 1, "name": "Camera 1"},
            {"index": 2, "name": "Camera 2"},
        ]
    return _camera_list_cache


@app.route("/api/state")
def api_state():
    with state_lock:
        s   = state
        cfg = GESTURE_CONFIG[s["gesture_key"]]
        return jsonify({
            "gesture_key":    s["gesture_key"],
            "gesture_label":  cfg["label"],
            "gesture_action": cfg["action"],
            "gesture_color":  cfg["color"],
            "subject":        s["subject"],
            "distance_m":     DISTANCE_OPTIONS[s["dist_idx"]],
            "lighting":       LIGHTING_OPTIONS[s["light_idx"]],
            "hand":           HAND_OPTIONS[s["hand_idx"]],
            "posture":        POSTURE_OPTIONS[s["posture_idx"]],
            "speed":          SPEED_OPTIONS[s["speed_idx"]],
            "recording":      s["recording"],
            "counting_down":  s["counting_down"],
            "countdown_val":  s["countdown_val"],
            "seq_count":      len(s["sequence"]),
            "sequence_id":    s["sequence_id"],
            "stats":          dict(s["stats"]),
            "hand_detected":  s["hand_detected"],
            "fps":            s["fps"],
            "camera_index":   current_cam_idx,
            "cameras":        get_camera_list(),
            "last_saved_id":  s["last_saved_id"],
            "last_label":     s["last_label"],
            "miss_count":     s["miss_count"],
            "max_miss":       MAX_MISS_FRAMES,
            "reject_count":   s["reject_count"],
            "last_reject":    s["last_reject"],
        })


@app.route("/api/cmd", methods=["POST"])
def api_cmd():
    data = request.json or {}
    cmd  = data.get("cmd", "")

    if cmd == "switch_camera":
        idx = int(data.get("value", 0))
        success = open_camera(idx)
        get_camera_list(refresh=True)  # Refresh cache setelah switch
        return jsonify({"ok": success, "camera_index": idx})

    if cmd == "snap_photo":
        ok, fname_or_err = snap_photo()
        return jsonify({"ok": ok, "filename": fname_or_err})

    with state_lock:
        s = state
        if cmd == "start_record":
            if not s["recording"] and not s["counting_down"]:
                s["counting_down"] = True
                s["countdown_val"] = 3
                s["sequence"]      = []
                s["miss_count"]    = 0
                s["_cd_start"]     = time.time()
        elif cmd == "cancel":
            s["recording"]     = False
            s["counting_down"] = False
            s["sequence"]      = []
            s["miss_count"]    = 0
        elif cmd == "undo":
            if not s["recording"] and s["last_saved_id"] is not None:
                uid  = s["last_saved_id"]
                ulbl = s["last_label"]
                _undo_last(uid)
                if ulbl and ulbl in s["stats"] and s["stats"][ulbl] > 0:
                    s["stats"][ulbl] -= 1
                s["sequence_id"]  -= 1
                s["last_saved_id"] = None
                s["last_label"]    = None
        elif cmd == "set_gesture":
            key = str(data.get("value", "1"))
            if key in GESTURE_CONFIG:
                s["gesture_key"] = key
        elif cmd == "set_subject":
            s["subject"] = (data.get("value", "S01") or "S01").strip()
        elif cmd == "cycle_distance":
            s["dist_idx"] = (s["dist_idx"] + 1) % len(DISTANCE_OPTIONS)
        elif cmd == "cycle_lighting":
            s["light_idx"] = (s["light_idx"] + 1) % len(LIGHTING_OPTIONS)
        elif cmd == "cycle_hand":
            s["hand_idx"] = (s["hand_idx"] + 1) % len(HAND_OPTIONS)
        elif cmd == "cycle_posture":
            s["posture_idx"] = (s["posture_idx"] + 1) % len(POSTURE_OPTIONS)
        elif cmd == "cycle_speed":
            s["speed_idx"] = (s["speed_idx"] + 1) % len(SPEED_OPTIONS)
    return jsonify({"ok": True})


def _undo_last(seq_id):
    for path in [DATASET_PURE_CSV, DATASET_META_CSV]:
        if not os.path.exists(path):
            continue
        try:
            with open(path, "r", newline="", encoding="utf-8") as f:
                rows = list(csv.reader(f))
            header = rows[:1]
            body   = [r for r in rows[1:] if not (r and str(r[0]) == str(seq_id))]
            with open(path, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows(header + body)
        except Exception as e:
            print(f"[UNDO ERROR] {path}: {e}")
    if os.path.exists(DATASET_MANIFEST_CSV):
        try:
            with open(DATASET_MANIFEST_CSV, "r", newline="", encoding="utf-8") as f:
                rows = list(csv.reader(f))
            header = rows[:1]
            body   = [r for r in rows[1:] if not (r and str(r[0]) == str(seq_id))]
            with open(DATASET_MANIFEST_CSV, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows(header + body)
        except Exception as e:
            print(f"[UNDO ERROR] manifest: {e}")


# ---- Main ----
if __name__ == "__main__":
    init_csv()
    with state_lock:
        state["sequence_id"] = get_last_seq_id() + 1
        state["stats"]       = get_stats()
    cam_thread = threading.Thread(target=camera_loop, daemon=True)
    cam_thread.start()
    print("=" * 60)
    print("  WEB DATA COLLECTOR - Gesture TA ITS (Mode Laptop)")
    print(f"  Penyimpanan: {os.path.abspath(DATASET_DIR)}")
    print("  (Terpisah dari dataset Raspi - Fresh Start)")
    print("  Buka Browser: http://localhost:5000")
    print("  Arsitektur: MJPEG Stream (tanpa WebSocket)")
    print(f"  Sequence ID berikutnya: #{state['sequence_id']}")
    print(f"  Statistik dataset laptop: {state['stats']}")
    print("=" * 60)
    app.run(host="0.0.0.0", port=5000, threaded=True, debug=False)
