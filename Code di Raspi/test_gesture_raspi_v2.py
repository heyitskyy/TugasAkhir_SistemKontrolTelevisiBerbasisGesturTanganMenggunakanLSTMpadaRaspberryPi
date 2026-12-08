import os
import csv
import cv2
import time
import math
import pickle
import subprocess
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor

import mediapipe as mp
import numpy as np

try:
    from tflite_runtime.interpreter import Interpreter
except ImportError:
    from tensorflow.lite import Interpreter


MODEL_PATH = "model/gesture_lstm.tflite"
SCALER_PATH = "model/scaler.pkl"
LABELS_PATH = "model/labels.txt"
CALIBRATION_LOG_PATH = "result/calibration_log.csv"
PERF_LOG_PATH = "result/performance_log.csv"

# --- Konfigurasi IR (lihat laporan_ir_remote.md) ---
IR_TX_DEVICE = os.environ.get("IR_TX_DEVICE", "/dev/lirc0")
IR_CODES_DIR = os.environ.get("IR_CODES_DIR", "result/ir_codes")
ENABLE_IR_SEND = os.environ.get("ENABLE_IR_SEND", "1") == "1"
IR_CARRIER_HZ = int(os.environ.get("IR_CARRIER_HZ", "38000"))  # standar NEC
IR_DUTY_CYCLE = int(os.environ.get("IR_DUTY_CYCLE", "50"))

# Worker IR: pengiriman jalan di background (max 1 antrean) supaya loop kamera
# tidak nge-freeze menunggu ir-ctl selesai (~50-70ms) -> FPS tetap stabil.
IR_EXECUTOR = ThreadPoolExecutor(max_workers=1, thread_name_prefix="ir-send")
IR_PENDING = set()  # action yang masih dikerjakan/diantre


def _send_ir_task(action):
    try:
        send_ir_action_blocking(action)
    finally:
        IR_PENDING.discard(action)


def send_ir_action(action):
    """Antre pengiriman IR di background (non-blocking).

    Kalau aksi yang sama masih menggantung di antrean, lewati (tidak menumpuk).
    """
    if action in IR_PENDING:
        return True
    IR_PENDING.add(action)
    IR_EXECUTOR.submit(_send_ir_task, action)
    return True


def send_ir_action_blocking(action):
    """Kirim kode IR NEC lewat ir-ctl (gpio-ir-tx, /dev/lirc0). BLOCKING.

    action: nama aksi tanpa ekstensi, mis. "volume_up" -> result/ir_codes/volume_up.ir
    Return True jika perintah terkirim.
    """
    ir_file = os.path.join(IR_CODES_DIR, f"{action}.ir")
    if not os.path.exists(ir_file):
        print(f"[IR] File kode tidak ditemukan: {ir_file}")
        return False

    if not ENABLE_IR_SEND:
        print(f"[IR] (dry-run) aksi {action} tidak dikirim, ENABLE_IR_SEND=0")
        return True

    try:
        result = subprocess.run(
            [
                "ir-ctl",
                "-d", IR_TX_DEVICE,
                "-c", str(IR_CARRIER_HZ),
                "-D", str(IR_DUTY_CYCLE),
                "--send", ir_file,
            ],
            capture_output=True,
            text=True,
            timeout=2.0,
        )
        if result.returncode != 0:
            print(f"[IR] ir-ctl gagal: {result.stderr.strip()}")
            return False
        return True
    except FileNotFoundError:
        print("[IR] Perintah ir-ctl tidak ditemukan (install ir-keytable / v4l-utils)")
        return False
    except subprocess.TimeoutExpired:
        print("[IR] Pengiriman IR timeout")
        return False

# Mapping gestur -> aksi TV (sesuai ir_actions.json di Raspi)
GESTURE_TO_ACTION = {
    "swipe_right": "channel_up",
    "swipe_left": "channel_down",
    "rotate_right": "volume_up",
    "rotate_left": "volume_down",
    # no_gesture: tidak ada aksi
}

SEQUENCE_LENGTH = 30
CONFIDENCE_THRESHOLD = 0.75
TOP2_MARGIN_THRESHOLD = 0.12
STABLE_WINDOW = 7
MIN_STABLE_MATCH = 4
SWITCH_WINDOW = 5
SWITCH_MIN_MATCH = 4
SWITCH_CONFIDENCE_MARGIN = 0.12
COOLDOWN_SECONDS = 0.8

# --- Penguncian per-gestur (v2) ---
# Setelah enabler (thumbs-up) mengaktifkan mode kontrol, gestur stabil pertama
# yang terdeteksi menjadi "locked_gesture". Selama tangan ditahan (label stabil
# tidak berubah ke gestur lain yang valid), perintah locked_gesture dikirim
# berulang setiap REPEAT_SECONDS. Mengganti gestur memerlukan enabler ulang.
# Tangan hilang selama HOLD_GRACE_S detik me-reset mode kontrol.
REPEAT_SECONDS = 0.8
HOLD_GRACE_S = 1.5
ENABLER_HOLD_FRAMES = 25
ACTIVE_TIMEOUT_S = 10.0
CALIBRATION_MODE = False

CLASS_MIN_CONFIDENCE = {
    "no_gesture": 0.70,
    "rotate_left": 0.78,
    "rotate_right": 0.78,
    "swipe_left": 0.85,
    "swipe_right": 0.78,
}


TIP_IDS = [4, 8, 12, 16, 20]


def load_labels(path):
    with open(path, "r", encoding="utf-8") as file_handle:
        return [line.strip() for line in file_handle if line.strip()]


def open_calibration_log(path):
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)

    file_exists = os.path.exists(path)
    file_handle = open(path, "a", newline="", encoding="utf-8")

    if not file_exists:
        import csv

        writer = csv.writer(file_handle)
        writer.writerow([
            "timestamp",
            "raw_label",
            "raw_confidence",
            "top2_label",
            "top2_confidence",
            "margin",
            "stable_label",
            "stable_confidence",
        ])

    return file_handle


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


def is_thumbs_up(hand_landmarks):
    lm = hand_landmarks.landmark
    wrist = lm[0]

    for tip_id, pip_id in [(8, 6), (12, 10), (16, 14), (20, 18)]:
        tip = lm[tip_id]
        pip = lm[pip_id]

        tip_dist = math.sqrt((tip.x - wrist.x) ** 2 + (tip.y - wrist.y) ** 2)
        pip_dist = math.sqrt((pip.x - wrist.x) ** 2 + (pip.y - wrist.y) ** 2)

        if tip_dist > pip_dist:
            return False

    thumb_tip = lm[4]
    thumb_ip = lm[3]
    index_mcp = lm[5]

    tip_to_mcp = math.sqrt((thumb_tip.x - index_mcp.x) ** 2 + (thumb_tip.y - index_mcp.y) ** 2)
    ip_to_mcp = math.sqrt((thumb_ip.x - index_mcp.x) ** 2 + (thumb_ip.y - index_mcp.y) ** 2)
    tip_to_wrist = math.sqrt((thumb_tip.x - wrist.x) ** 2 + (thumb_tip.y - wrist.y) ** 2)
    ip_to_wrist = math.sqrt((thumb_ip.x - wrist.x) ** 2 + (thumb_ip.y - wrist.y) ** 2)

    if tip_to_mcp <= ip_to_mcp:
        return False
    if tip_to_wrist <= ip_to_wrist:
        return False

    return True


def stabilize_prediction(predictions):
    if not predictions:
        return None, 0.0

    label_counter = Counter(label for label, _ in predictions)
    best_label, best_count = label_counter.most_common(1)[0]

    if best_count < MIN_STABLE_MATCH:
        return None, 0.0

    matched_confidences = [conf for label, conf in predictions if label == best_label]
    average_confidence = float(np.mean(matched_confidences)) if matched_confidences else 0.0

    return best_label, average_confidence


def is_confident_enough(label, confidence, top2_confidence):
    min_confidence = CLASS_MIN_CONFIDENCE.get(label, CONFIDENCE_THRESHOLD)
    return confidence >= min_confidence and (confidence - top2_confidence) >= TOP2_MARGIN_THRESHOLD


def should_switch_label(current_label, current_confidence, candidate_label, candidate_confidence, recent_predictions):
    if candidate_label is None:
        return False

    if current_label == "-":
        return True

    if candidate_label == current_label:
        return True

    if candidate_confidence < CLASS_MIN_CONFIDENCE.get(candidate_label, CONFIDENCE_THRESHOLD):
        return False

    candidate_hits = sum(1 for label, _ in recent_predictions if label == candidate_label)
    if candidate_hits < SWITCH_MIN_MATCH:
        return False

    if candidate_confidence < (current_confidence + SWITCH_CONFIDENCE_MARGIN):
        return False

    return True


def open_performance_log(path):
    """Buka CSV log performa: setiap trigger gestur tercatat (bahan Bab 4)."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)

    file_exists = os.path.exists(path) and os.path.getsize(path) > 0
    file_handle = open(path, "a", newline="", encoding="utf-8")

    if not file_exists:
        writer = csv.writer(file_handle)
        writer.writerow([
            "timestamp",
            "gesture",
            "action",
            "ir_sent",
            "confidence",
            "inference_ms",
            "fps",
            "trigger_latency_ms",
        ])

    return file_handle


def trigger_action(stable_label, stable_confidence, inference_ms, fps,
                   trigger_latency_ms, perf_writer, perf_log):
    """Dispatch gestur stabil -> aksi TV + logging performa.

    Return nama aksi yang dikirim (None jika tidak ada aksi).
    """
    action = GESTURE_TO_ACTION.get(stable_label)
    ir_sent = False

    if action:
        print(f"  >> AKSI TV: {action.replace('_', ' ').upper()}")
        # non-blocking: status "yes" = antrean kirim berhasil dibuat
        ir_sent = send_ir_action(action)
    elif stable_label == "no_gesture":
        action = "idle"

    perf_writer.writerow([
        int(time.time()),
        stable_label,
        action or "-",
        "yes" if ir_sent else "no",
        f"{stable_confidence:.2f}",
        f"{inference_ms:.2f}",
        fps,
        f"{trigger_latency_ms:.1f}",
    ])
    perf_log.flush()

    return action


def run_calibration_mode():
    labels = load_labels(LABELS_PATH)

    with open(SCALER_PATH, "rb") as file_handle:
        scaler = pickle.load(file_handle)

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

    if not cap.isOpened():
        print("Kamera gagal dibuka")
        return

    calibration_log = open_calibration_log(CALIBRATION_LOG_PATH)
    import csv
    log_writer = csv.writer(calibration_log)

    sequence_buffer = deque(maxlen=SEQUENCE_LENGTH)
    last_trigger_time = 0.0
    fps_time = time.time()
    frame_count = 0
    fps = 0

    print("=== CALIBRATION MODE STARTED ===")
    print("Tekan q untuk keluar.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            stable_label = "-"
            stable_confidence = 0.0

            if results.multi_hand_landmarks:
                hand_landmarks = results.multi_hand_landmarks[0]
                mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                )

                feature_list = extract_selected_features(hand_landmarks)
                sequence_buffer.append(feature_list)

                if len(sequence_buffer) == SEQUENCE_LENGTH:
                    seq_array = np.array(sequence_buffer, dtype=np.float32)
                    seq_2d = seq_array.reshape(-1, seq_array.shape[-1])
                    seq_scaled = scaler.transform(seq_2d)
                    seq_scaled = seq_scaled.reshape(1, SEQUENCE_LENGTH, seq_array.shape[-1])

                    interpreter.set_tensor(input_details[0]["index"], seq_scaled.astype(np.float32))
                    interpreter.invoke()
                    output_data = interpreter.get_tensor(output_details[0]["index"])[0]

                    sorted_indices = np.argsort(output_data)
                    pred_idx = int(sorted_indices[-1])
                    second_idx = int(sorted_indices[-2]) if len(sorted_indices) > 1 else pred_idx
                    pred_label = labels[pred_idx]
                    top2_label = labels[second_idx]
                    pred_confidence = float(output_data[pred_idx])
                    top2_confidence = float(output_data[second_idx])
                    margin = pred_confidence - top2_confidence

                    if not is_confident_enough(pred_label, pred_confidence, top2_confidence):
                        pred_label = "unknown"

                    if pred_label != "unknown":
                        stable_label = pred_label
                        stable_confidence = pred_confidence * 100.0

                    if pred_label != "unknown":
                        log_writer.writerow([
                            int(time.time()),
                            pred_label,
                            f"{pred_confidence:.6f}",
                            top2_label,
                            f"{top2_confidence:.6f}",
                            f"{margin:.6f}",
                            stable_label,
                            f"{stable_confidence:.2f}",
                        ])
                        calibration_log.flush()

                    cv2.putText(
                        frame,
                        f"Raw: {pred_label} {pred_confidence * 100.0:.2f}%",
                        (10, 55),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.55,
                        (0, 255, 0) if pred_label != "unknown" else (0, 0, 255),
                        2,
                    )
                    cv2.putText(
                        frame,
                        f"Top2: {top2_label} {top2_confidence * 100.0:.2f}%",
                        (10, 80),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.55,
                        (255, 255, 0),
                        2,
                    )

                    if (time.time() - last_trigger_time) >= COOLDOWN_SECONDS:
                        print(
                            f"raw={pred_label} conf={pred_confidence * 100.0:.2f}% | "
                            f"top2={top2_label} conf2={top2_confidence * 100.0:.2f}% | margin={(margin * 100.0):.2f}%"
                        )
                        last_trigger_time = time.time()
            else:
                sequence_buffer.clear()
                cv2.putText(
                    frame,
                    "Hand: NO",
                    (10, 55),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 0, 255),
                    2,
                )

            frame_count += 1
            if (time.time() - fps_time) >= 1.0:
                fps = frame_count
                frame_count = 0
                fps_time = time.time()

            cv2.putText(frame, f"FPS: {fps}", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.putText(
                frame,
                f"Buffer: {len(sequence_buffer)}/{SEQUENCE_LENGTH}",
                (10, 105),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1,
            )
            cv2.imshow("Gesture Calibration", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break

    except KeyboardInterrupt:
        print("Dihentikan.")
    finally:
        calibration_log.close()
        cap.release()
        cv2.destroyAllWindows()
        hands.close()
        print("Program selesai.")


def main():
    labels = load_labels(LABELS_PATH)

    with open(SCALER_PATH, "rb") as file_handle:
        scaler = pickle.load(file_handle)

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

    if not cap.isOpened():
        print("Kamera gagal dibuka")
        return

    perf_log = open_performance_log(PERF_LOG_PATH)
    perf_writer = csv.writer(perf_log)

    sequence_buffer = deque(maxlen=SEQUENCE_LENGTH)
    prediction_buffer = deque(maxlen=STABLE_WINDOW)
    switch_buffer = deque(maxlen=SWITCH_WINDOW)
    last_trigger_time = 0.0
    fps_time = time.time()
    frame_count = 0
    fps = 0
    last_inference_ms = 0.0
    last_frame_ts = None

    current_label = "-"
    current_confidence = 0.0
    stable_label = "-"
    stable_confidence = 0.0

    control_active = False
    enabler_frames = 0
    active_until = 0.0
    locked_gesture = None        # gestur yang sedang terkunci (v2)
    hand_lost_since = None       # timestamp mulai tangan hilang (v2)

    print("=== GESTURE TEST STARTED (v2: per-gesture lock) ===")
    print("Tekan q untuk keluar.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            hand_detected = False

            if results.multi_hand_landmarks:
                hand_detected = True
                hand_landmarks = results.multi_hand_landmarks[0]

                hand_lost_since = None  # tangan terlihat lagi (v2)

                enabler_pose = is_thumbs_up(hand_landmarks)

                if enabler_pose:
                    enabler_frames += 1
                else:
                    enabler_frames = 0

                if not control_active:
                    if enabler_frames >= ENABLER_HOLD_FRAMES:
                        control_active = True
                        locked_gesture = None  # menunggu gestur pertama (v2)
                        print(">> ENABLER: mode kontrol gestur AKTIF")
                else:
                    if enabler_pose and enabler_frames >= ENABLER_HOLD_FRAMES:
                        # thumbs-up ulang = buka kunci untuk gestur baru (v2)
                        if locked_gesture is not None:
                            locked_gesture = None
                            print(">> ENABLER: kunci gestur dilepas, siap gestur baru")
                        active_until = time.time() + ACTIVE_TIMEOUT_S

                mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                )

                feature_list = extract_selected_features(hand_landmarks)
                sequence_buffer.append(feature_list)
                last_frame_ts = time.perf_counter()

                if len(sequence_buffer) == SEQUENCE_LENGTH:
                    seq_array = np.array(sequence_buffer, dtype=np.float32)
                    seq_2d = seq_array.reshape(-1, seq_array.shape[-1])
                    seq_scaled = scaler.transform(seq_2d)
                    seq_scaled = seq_scaled.reshape(1, SEQUENCE_LENGTH, seq_array.shape[-1])

                    interpreter.set_tensor(input_details[0]["index"], seq_scaled.astype(np.float32))
                    inference_start = time.perf_counter()
                    interpreter.invoke()
                    last_inference_ms = (time.perf_counter() - inference_start) * 1000.0
                    output_data = interpreter.get_tensor(output_details[0]["index"])[0]

                    top2_indices = np.argsort(output_data)[-2:]
                    pred_idx = int(top2_indices[-1])
                    confidence = float(output_data[pred_idx])
                    top2_confidence = float(output_data[top2_indices[-2]]) if len(top2_indices) > 1 else 0.0
                    pred_label = labels[pred_idx]

                    if not is_confident_enough(pred_label, confidence, top2_confidence):
                        pred_label = "unknown"

                    current_label = pred_label
                    current_confidence = confidence * 100.0

                    if pred_label != "unknown":
                        prediction_buffer.append((pred_label, confidence))
                        switch_buffer.append((pred_label, confidence))

                    stable_candidate, stable_conf = stabilize_prediction(list(prediction_buffer))

                    # Saat terkunci, label hanya boleh kembali ke no_gesture
                    # (kondisi "menahan"), tidak boleh melompat ke gestur lain (v2)
                    if (
                        locked_gesture is not None
                        and stable_candidate not in (None, locked_gesture, "no_gesture")
                    ):
                        stable_candidate = None

                    if stable_candidate is not None and should_switch_label(
                        stable_label,
                        stable_confidence / 100.0,
                        stable_candidate,
                        stable_confidence,
                        list(switch_buffer),
                    ):
                        stable_label = stable_candidate
                        stable_confidence = stable_conf * 100.0

                    now = time.time()
                    # --- Logika penguncian per-gestur (v2) ---
                    if control_active and locked_gesture is None:
                        # Belum terkunci: gestur stabil pertama menjadi kunci
                        if stable_label not in ("-", "no_gesture"):
                            min_conf = CLASS_MIN_CONFIDENCE.get(stable_label, CONFIDENCE_THRESHOLD)
                            if stable_conf >= min_conf and (now - last_trigger_time) >= COOLDOWN_SECONDS:
                                locked_gesture = stable_label
                                print(f">> LOCK: gestur '{locked_gesture}' terkunci (tahan untuk ulangi, thumbs-up untuk ganti)")
                                trigger_latency_ms = (
                                    (time.perf_counter() - last_frame_ts) * 1000.0
                                    if last_frame_ts is not None
                                    else 0.0
                                )
                                trigger_action(
                                    stable_label,
                                    stable_conf,
                                    last_inference_ms,
                                    fps,
                                    trigger_latency_ms,
                                    perf_writer,
                                    perf_log,
                                )
                                last_trigger_time = now
                    elif control_active and locked_gesture is not None:
                        # Terkunci: jika gestur terkunci masih terdeteksi ATAU
                        # tangan ditahan (label no_gesture), ulangi perintah
                        if (now - last_trigger_time) >= REPEAT_SECONDS:
                            still_valid = stable_label in (locked_gesture, "no_gesture")
                            if still_valid:
                                print(f"Hold-to-repeat: {locked_gesture}")
                                trigger_action(
                                    locked_gesture,
                                    1.0,
                                    last_inference_ms,
                                    fps,
                                    0.0,
                                    perf_writer,
                                    perf_log,
                                )
                                last_trigger_time = now

                    overlay_color = (0, 255, 0) if pred_label != "unknown" else (0, 0, 255)
                    cv2.putText(
                        frame,
                        f"Raw: {current_label} {current_confidence:.2f}%",
                        (10, 55),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.55,
                        overlay_color,
                        2,
                    )
                    cv2.putText(
                        frame,
                        f"Stable: {stable_label} {stable_confidence:.2f}%",
                        (10, 80),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.55,
                        (255, 255, 0),
                        2,
                    )

                    if control_active:
                        if locked_gesture is not None:
                            status = f"LOCK: {locked_gesture} (tahan=ulangi)"
                        else:
                            status = "AKTIF - lakukan gestur"
                        cv2.putText(
                            frame,
                            status,
                            (10, 155),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.55,
                            (0, 255, 0),
                            2,
                        )
                    else:
                        pct = min(1.0, enabler_frames / ENABLER_HOLD_FRAMES)
                        bar = "#" * int(pct * 20)
                        cv2.putText(
                            frame,
                            "MODE: IDLE - tahan JEMPOL ATAS utk aktif",
                            (10, 155),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.5,
                            (0, 0, 255),
                            1,
                        )
                        cv2.putText(
                            frame,
                            f"[{bar:<20}]",
                            (10, 180),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.5,
                            (0, 0, 255),
                            1,
                        )
            else:
                sequence_buffer.clear()
                prediction_buffer.clear()
                switch_buffer.clear()
                enabler_frames = 0
                current_label = "-"
                current_confidence = 0.0
                stable_label = "-"
                stable_confidence = 0.0

                # Grace period saat tangan hilang (v2): lepas kunci jika
                # tangan hilang lebih dari HOLD_GRACE_S detik
                if control_active or locked_gesture is not None:
                    if hand_lost_since is None:
                        hand_lost_since = time.time()
                    elif (time.time() - hand_lost_since) >= HOLD_GRACE_S:
                        if control_active or locked_gesture is not None:
                            control_active = False
                            locked_gesture = None
                            hand_lost_since = None
                            print(">> LOCK: tangan hilang, mode kontrol NONAKTIF")

                cv2.putText(
                    frame,
                    "Hand: NO",
                    (10, 55),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 0, 255),
                    2,
                )

            frame_count += 1
            if (time.time() - fps_time) >= 1.0:
                fps = frame_count
                frame_count = 0
                fps_time = time.time()

            cv2.putText(
                frame,
                f"FPS: {fps}",
                (10, 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                1,
            )
            cv2.putText(
                frame,
                f"Buffer: {len(sequence_buffer)}/{SEQUENCE_LENGTH}",
                (10, 105),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1,
            )
            cv2.putText(
                frame,
                f"Cooldown: {max(0.0, COOLDOWN_SECONDS - (time.time() - last_trigger_time)):.2f}s",
                (10, 130),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1,
            )

            cv2.imshow("Gesture Testing", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break

    except KeyboardInterrupt:
        print("Dihentikan.")
    finally:
        IR_EXECUTOR.shutdown(wait=True, cancel_futures=False)
        perf_log.close()
        cap.release()
        cv2.destroyAllWindows()
        hands.close()
        print("Program selesai.")


if __name__ == "__main__":
    if CALIBRATION_MODE:
        run_calibration_mode()
    else:
        main()