"""
DATA COLLECTOR TUGAS AKHIR (VERSI RASPBERRY PI)
================================================
Dioptimalkan untuk Raspberry Pi (Multi-threaded VideoStream, resolusi 320x240 / 640x480).
Mendukung input metadata lengkap: Subjek, Jarak (m), Pencahayaan, Tangan, Posisi Tubuh, Kecepatan.

4 Gestur Utama:
  1. swipe_right  -> Next Channel
  2. swipe_left   -> Prev Channel
  3. rotate_right -> Volume Up
  4. rotate_left  -> Volume Down
  5. no_gesture   -> Idle / Negatif
"""

import os
import sys
import time
import math
import csv
from datetime import datetime
from collections import deque, Counter
from threading import Thread
import cv2
import mediapipe as mp

os.environ["OPENCV_LOG_LEVEL"] = "ERROR"

# ==============================================================================
# KONFIGURASI DAN PATH
# ==============================================================================
SEQUENCE_LENGTH = 30
FRAME_WIDTH = 320   # 320x240 optimal untuk performa Raspberry Pi
FRAME_HEIGHT = 240
TARGET_FPS = 30

# Direktori dataset di Raspberry Pi
DATASET_DIR = "/home/kyy/TA/dataset"
if not os.path.exists(DATASET_DIR):
    try:
        os.makedirs(DATASET_DIR, exist_ok=True)
    except Exception:
        DATASET_DIR = "."

DATASET_PURE_CSV = os.path.join(DATASET_DIR, "dataset_features_v2.csv")
DATASET_META_CSV = os.path.join(DATASET_DIR, "dataset_features_metadata.csv")
DATASET_MANIFEST_CSV = os.path.join(DATASET_DIR, "dataset_manifest.csv")

GESTURE_CONFIG = {
    "1": {"label": "swipe_right", "action": "Next CH (CH+)"},
    "2": {"label": "swipe_left", "action": "Prev CH (CH-)"},
    "3": {"label": "rotate_right", "action": "Volume UP (VOL+)"},
    "4": {"label": "rotate_left", "action": "Volume DOWN (VOL-)"},
    "5": {"label": "no_gesture", "action": "Idle / Negatif"}
}

DISTANCE_OPTIONS = [1.0, 1.5, 2.0, 2.5, 3.0]
LIGHTING_OPTIONS = ["Normal", "Terang", "Redup"]
HAND_OPTIONS = ["Right", "Left"]
POSTURE_OPTIONS = ["Duduk", "Berdiri"]
SPEED_OPTIONS = ["Normal", "Cepat", "Lambat"]

TIP_IDS = [4, 8, 12, 16, 20]
TIP_NAMES = ["thumb", "index", "middle", "ring", "pinky"]


class VideoStream:
    """Threaded VideoStream untuk memastikan frame rate tinggi di Raspberry Pi."""
    def __init__(self, src=0):
        self.cap = cv2.VideoCapture(src)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, TARGET_FPS)
        if not self.cap.isOpened():
            print("[ERROR] Kamera gagal dibuka")
            sys.exit(1)
        self.frame = None
        self.stopped = False

    def start(self):
        Thread(target=self.update, daemon=True).start()
        return self

    def update(self):
        while not self.stopped:
            ret, frame = self.cap.read()
            if ret:
                self.frame = frame

    def read(self):
        return self.frame

    def stop(self):
        self.stopped = True
        self.cap.release()


def extract_features(hand_landmarks):
    lm = hand_landmarks.landmark
    wrist = lm[0]
    features = [wrist.x, wrist.y]

    for tip_id in TIP_IDS:
        tip = lm[tip_id]
        dx = tip.x - wrist.x
        dy = tip.y - wrist.y
        dist = math.sqrt(dx * dx + dy * dy)
        angle = math.atan2(dy, dx)
        features.extend([dx, dy, dist, math.sin(angle), math.cos(angle)])

    thumb_tip = lm[4]
    index_tip = lm[8]
    ti_angle = math.atan2(index_tip.y - thumb_tip.y, index_tip.x - thumb_tip.x)
    features.extend([math.sin(ti_angle), math.cos(ti_angle)])

    pinky_tip = lm[20]
    hand_angle = math.atan2(pinky_tip.y - index_tip.y, pinky_tip.x - index_tip.x)
    features.extend([math.sin(hand_angle), math.cos(hand_angle)])

    return features


def init_csv_files():
    feat_names = ["wrist_x", "wrist_y"]
    for name in TIP_NAMES:
        feat_names.extend([f"{name}_dx", f"{name}_dy", f"{name}_distance", f"{name}_angle_sin", f"{name}_angle_cos"])
    feat_names.extend(["thumb_index_angle_sin", "thumb_index_angle_cos", "hand_angle_sin", "hand_angle_cos"])

    if not os.path.exists(DATASET_PURE_CSV):
        with open(DATASET_PURE_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(["sequence_id", "frame_id"] + feat_names + ["label"])

    if not os.path.exists(DATASET_META_CSV):
        with open(DATASET_META_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([
                "sequence_id", "frame_id", "timestamp", "subject",
                "distance_m", "lighting", "hand", "posture", "speed"
            ] + feat_names + ["label"])

    if not os.path.exists(DATASET_MANIFEST_CSV):
        with open(DATASET_MANIFEST_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([
                "sequence_id", "timestamp", "subject", "distance_m",
                "lighting", "hand", "posture", "speed", "label",
                "num_frames", "avg_fps"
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


def save_sequence_data(seq_id, frames, meta, fps):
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
            meta["label"], len(frames), round(fps, 1)
        ])


def main():
    init_csv_files()
    seq_id = get_last_seq_id() + 1

    vs = VideoStream().start()
    time.sleep(1.0)

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils
    hands = mp_hands.Hands(
        max_num_hands=1,
        model_complexity=0,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )

    current_key = "1"
    subject = "S01"
    dist_idx = 0
    light_idx = 0
    hand_idx = 0
    posture_idx = 0
    speed_idx = 0

    is_counting_down = False
    cd_start = 0
    recording = False
    sequence = []
    wrist_trail = deque(maxlen=20)

    fps_time = time.time()
    frame_count = 0
    fps = 0

    print("=== DATA COLLECTOR RASPI READY ===")
    print(f"Sequence ID: {seq_id}")
    print("Tombol: [1-5] Gestur, [SPASI/s] Rekam, [d] Jarak, [l] Cahaya, [h] Tangan, [q] Keluar")

    try:
        while True:
            frame = vs.read()
            if frame is None:
                continue

            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            hand_detected = False
            hand_landmarks = None

            if results.multi_hand_landmarks:
                hand_detected = True
                hand_landmarks = results.multi_hand_landmarks[0]
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                wrist_pt = hand_landmarks.landmark[0]
                wrist_trail.append((int(wrist_pt.x * w), int(wrist_pt.y * h)))

            if len(wrist_trail) > 1:
                pts = list(wrist_trail)
                for i in range(1, len(pts)):
                    cv2.line(frame, pts[i - 1], pts[i], (0, 255, 255), 2)

            # Countdown
            if is_counting_down:
                elapsed = time.time() - cd_start
                remain = 3.0 - elapsed
                if remain > 0:
                    cv2.putText(frame, f"SIAP: {int(remain) + 1}", (w // 2 - 40, h // 2),
                                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)
                else:
                    is_counting_down = False
                    recording = True
                    sequence = []
                    wrist_trail.clear()

            # Recording
            if recording:
                if hand_detected:
                    sequence.append(extract_features(hand_landmarks))
                    cv2.putText(frame, f"REC: {len(sequence)}/{SEQUENCE_LENGTH}", (10, 40),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    if len(sequence) == SEQUENCE_LENGTH:
                        meta = {
                            "label": GESTURE_CONFIG[current_key]["label"],
                            "subject": subject,
                            "distance_m": DISTANCE_OPTIONS[dist_idx],
                            "lighting": LIGHTING_OPTIONS[light_idx],
                            "hand": HAND_OPTIONS[hand_idx],
                            "posture": POSTURE_OPTIONS[posture_idx],
                            "speed": SPEED_OPTIONS[speed_idx]
                        }
                        save_sequence_data(seq_id, sequence, meta, fps)
                        print(f"Saved Seq #{seq_id}: {meta['label']} | {meta['distance_m']}m | {meta['lighting']}")
                        seq_id += 1
                        recording = False
                        sequence = []
                else:
                    cv2.putText(frame, "HAND LOST!", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

            # FPS
            frame_count += 1
            if time.time() - fps_time >= 1.0:
                fps = frame_count
                frame_count = 0
                fps_time = time.time()

            # OSD
            cfg = GESTURE_CONFIG[current_key]
            cv2.putText(frame, f"FPS:{fps} | Seq:{seq_id}", (10, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
            cv2.putText(frame, f"Gest:{cfg['label']} ({cfg['action']})", (10, h - 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)
            cv2.putText(frame, f"Sub:{subject} | {DISTANCE_OPTIONS[dist_idx]}m | {LIGHTING_OPTIONS[light_idx]} | {HAND_OPTIONS[hand_idx]}",
                        (10, h - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

            cv2.imshow("Data Collector Raspi", frame)
            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break
            elif key in [ord("s"), 32]:
                if not recording and not is_counting_down:
                    is_counting_down = True
                    cd_start = time.time()
            elif key == ord("e"):
                recording = False
                is_counting_down = False
                sequence = []
            elif key in [ord("1"), ord("2"), ord("3"), ord("4"), ord("5")]:
                current_key = chr(key)
                print(f"Gestur: {GESTURE_CONFIG[current_key]['label']}")
            elif key == ord("d"):
                dist_idx = (dist_idx + 1) % len(DISTANCE_OPTIONS)
                print(f"Jarak: {DISTANCE_OPTIONS[dist_idx]}m")
            elif key == ord("l"):
                light_idx = (light_idx + 1) % len(LIGHTING_OPTIONS)
                print(f"Pencahayaan: {LIGHTING_OPTIONS[light_idx]}")
            elif key == ord("h"):
                hand_idx = (hand_idx + 1) % len(HAND_OPTIONS)
                print(f"Tangan: {HAND_OPTIONS[hand_idx]}")

    finally:
        vs.stop()
        cv2.destroyAllWindows()
        hands.close()
        print("Selesai.")


if __name__ == "__main__":
    main()
