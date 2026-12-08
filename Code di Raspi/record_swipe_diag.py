"""Perekam sequence diagnostik (untuk investigasi swipe_right gagal terdeteksi).

Pipeline IDENTIK dengan test_gesture_raspi.py (kamera 320x240, flip horizontal,
MediaPipe Hands config sama, extract_selected_features sama), tetapi TIDAK ada
enabler/stabilisasi/threshold: setiap 30-frame buffer yang menunjukkan gerakan
horizontal tangan yang cukup otomatis disimpan mentah (.npy) beserta prediksi
model saat itu juga.

Cara pakai:
  python record_swipe_diag.py
  - Lakukan gestur yang mau didiagnosis berkali-kali secara natural.
  - Tekan 's' untuk simpan manual buffer saat ini.
  - Tekan 'q' untuk keluar.

Output: ~/TA/diag_capture/seq_<ts>.npy (30 x 31 fitur mentah) + captures.csv
"""

import csv
import math
import os
import pickle
import time
from collections import deque

import cv2
import mediapipe as mp
import numpy as np

try:
    from tflite_runtime.interpreter import Interpreter
except ImportError:
    from tensorflow.lite import Interpreter

MODEL_PATH = "model/gesture_lstm.tflite"
SCALER_PATH = "model/scaler.pkl"
LABELS_PATH = "model/labels.txt"
OUT_DIR = "diag_capture"

SEQUENCE_LENGTH = 30
MOTION_X_THRESHOLD = 0.08   # rentang wrist_x (max-min) dalam buffer untuk auto-capture
CAPTURE_COOLDOWN_S = 1.5

TIP_IDS = [4, 8, 12, 16, 20]


def extract_selected_features(hand_landmarks):
    lm = hand_landmarks.landmark
    wrist = lm[0]
    features = []

    features.append(wrist.x)
    features.append(wrist.y)

    for tip_id in TIP_IDS:
        tip = lm[tip_id]
        dx = tip.x - wrist.x
        dy = tip.y - wrist.y
        distance = math.sqrt((dx * dx) + (dy * dy))
        angle = math.atan2(dy, dx)

        features.append(dx)
        features.append(dy)
        features.append(distance)
        features.append(math.sin(angle))
        features.append(math.cos(angle))

    thumb_tip = lm[4]
    index_tip = lm[8]
    thumb_index_angle = math.atan2(
        index_tip.y - thumb_tip.y,
        index_tip.x - thumb_tip.x,
    )
    features.append(math.sin(thumb_index_angle))
    features.append(math.cos(thumb_index_angle))

    pinky_tip = lm[20]
    hand_angle = math.atan2(
        pinky_tip.y - index_tip.y,
        pinky_tip.x - index_tip.x,
    )
    features.append(math.sin(hand_angle))
    features.append(math.cos(hand_angle))

    return features


def load_labels(path):
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    labels = load_labels(LABELS_PATH)
    with open(SCALER_PATH, "rb") as f:
        scaler = pickle.load(f)

    interpreter = Interpreter(model_path=MODEL_PATH)
    interpreter.allocate_tensors()
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils
    hands = mp_hands.Hands(
        max_num_hands=1,
        model_complexity=0,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    )

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
    cap.set(cv2.CAP_PROP_FPS, 30)

    sequence_buffer = deque(maxlen=SEQUENCE_LENGTH)
    last_capture = 0.0
    capture_count = 0

    csv_path = os.path.join(OUT_DIR, "captures.csv")
    csv_new = not os.path.exists(csv_path)
    csv_file = open(csv_path, "a", newline="", encoding="utf-8")
    csv_writer = csv.writer(csv_file)
    if csv_new:
        csv_writer.writerow([
            "timestamp", "file", "pred_label", "pred_conf",
            "top2_label", "top2_conf", "wrist_x_range", "trigger",
        ])

    print("=== DIAG CAPTURE STARTED ===")
    print("Lakukan gestur natural. s=simpan manual, q=keluar.")

    def save_capture(trigger_kind):
        nonlocal capture_count, last_capture
        seq_array = np.array(sequence_buffer, dtype=np.float32)
        wrist_x = seq_array[:, 0]
        x_range = float(wrist_x.max() - wrist_x.min())

        ts = int(time.time())
        fname = f"seq_{ts}_{capture_count:03d}.npy"
        fpath = os.path.join(OUT_DIR, fname)
        np.save(fpath, seq_array)

        seq_2d = seq_array.reshape(-1, seq_array.shape[-1])
        seq_scaled = scaler.transform(seq_2d).reshape(
            1, SEQUENCE_LENGTH, seq_array.shape[-1]
        )
        interpreter.set_tensor(input_details[0]["index"], seq_scaled.astype(np.float32))
        interpreter.invoke()
        output = interpreter.get_tensor(output_details[0]["index"])[0]

        order = np.argsort(output)
        pred_idx = int(order[-1])
        top2_idx = int(order[-2])
        pred_label = labels[pred_idx]
        pred_conf = float(output[pred_idx])
        top2_label = labels[top2_idx]
        top2_conf = float(output[top2_idx])

        csv_writer.writerow([
            ts, fname, pred_label, f"{pred_conf:.4f}",
            top2_label, f"{top2_conf:.4f}", f"{x_range:.4f}", trigger_kind,
        ])
        csv_file.flush()
        capture_count += 1
        last_capture = time.time()
        print(
            f"[CAPTURE #{capture_count}] {fname} | pred={pred_label} ({pred_conf:.2f}) "
            f"| top2={top2_label} ({top2_conf:.2f}) | x_range={x_range:.3f} | {trigger_kind}"
        )
        return pred_label, pred_conf

    last_pred_text = "-"
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            if results.multi_hand_landmarks:
                hand_landmarks = results.multi_hand_landmarks[0]
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                feature_list = extract_selected_features(hand_landmarks)
                sequence_buffer.append(feature_list)

                if len(sequence_buffer) == SEQUENCE_LENGTH:
                    wrist_x = np.array([f[0] for f in sequence_buffer], dtype=np.float32)
                    x_range = float(wrist_x.max() - wrist_x.min())
                    if (
                        x_range >= MOTION_X_THRESHOLD
                        and (time.time() - last_capture) >= CAPTURE_COOLDOWN_S
                    ):
                        lbl, conf = save_capture("auto")
                        last_pred_text = f"{lbl} {conf * 100:.1f}%"
            else:
                sequence_buffer.clear()

            cv2.putText(frame, f"Captures: {capture_count}", (10, 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.putText(frame, f"Last: {last_pred_text}", (10, 45),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
            cv2.putText(frame, f"Buffer: {len(sequence_buffer)}/{SEQUENCE_LENGTH}",
                        (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(frame, "s=save manual  q=quit", (10, 95),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)

            cv2.imshow("Diag Capture", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("s") and len(sequence_buffer) == SEQUENCE_LENGTH:
                lbl, conf = save_capture("manual")
                last_pred_text = f"{lbl} {conf * 100:.1f}%"
    finally:
        csv_file.close()
        cap.release()
        cv2.destroyAllWindows()
        hands.close()
        print(f"=== SELESAI: {capture_count} capture di {OUT_DIR}/ ===")


if __name__ == "__main__":
    main()
