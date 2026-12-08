"""
DATA COLLECTOR TUGAS AKHIR: DETEKSI HAND GESTURE DINAMIS (LSTM)
================================================================
Modul pengumpulan dataset gestur dinamis untuk kontrol televisi.
Mendukung logging metadata lengkap (Subjek, Jarak, Pencahayaan, Tangan, Posisi, Kecepatan)
serta kompatibilitas langsung dengan dataset LSTM eksisting (31 fitur MediaPipe).

Gestur yang didukung:
  1. swipe_right  -> Next Channel
  2. swipe_left   -> Prev Channel
  3. rotate_right -> Volume Up
  4. rotate_left  -> Volume Down
  5. no_gesture   -> Idle / Negative Class
"""

import os
import sys
import time
import math
import csv
from datetime import datetime
from collections import deque, Counter
import cv2
import mediapipe as mp

# ==============================================================================
# 1. KONFIGURASI DAN PATH DATASET
# ==============================================================================
SEQUENCE_LENGTH = 30  # 30 frame per sekuens (1 detik pada 30 FPS)
FRAME_WIDTH = 320     # 320x240 persis Raspberry Pi
FRAME_HEIGHT = 240
TARGET_FPS = 30

# File output
# 1. dataset_features_v2.csv : Format murni 34 kolom (kompatibel langsung dengan train_lstm.ipynb)
# 2. dataset_features_metadata.csv : Dataset lengkap dengan kolom metadata
# 3. dataset_manifest.csv : Ringkasan 1 baris per sekuens untuk analisis Bab 4 Tugas Akhir
DATASET_PURE_CSV = "dataset_features_v2.csv"
DATASET_META_CSV = "dataset_features_metadata.csv"
DATASET_MANIFEST_CSV = "dataset_manifest.csv"

# ==============================================================================
# 2. DEFINISI KELAS GESTUR & METADATA PENELITIAN
# ==============================================================================
GESTURE_CONFIG = {
    "1": {
        "label": "swipe_right",
        "action": "Next Channel (CH+)",
        "desc": "Gerakan tangan menggeser horizontal ke arah kanan"
    },
    "2": {
        "label": "swipe_left",
        "action": "Prev Channel (CH-)",
        "desc": "Gerakan tangan menggeser horizontal ke arah kiri"
    },
    "3": {
        "label": "rotate_right",
        "action": "Volume Up (VOL+)",
        "desc": "Rotasi pergelangan tangan searah jarum jam (CW)"
    },
    "4": {
        "label": "rotate_left",
        "action": "Volume Down (VOL-)",
        "desc": "Rotasi pergelangan tangan berlawanan jarum jam (CCW)"
    },
    "5": {
        "label": "no_gesture",
        "action": "Idle / Negatif",
        "desc": "Gerakan tangan acak/diam/garuk untuk mencegah false positive"
    }
}

# Pilihan Parameter Lingkungan & Subjek Sesuai Metodologi Bab 3
DISTANCE_OPTIONS = [1.0, 1.5, 2.0, 2.5, 3.0]  # Jarak pengambilan dalam meter
LIGHTING_OPTIONS = ["Normal", "Terang", "Redup"]
HAND_OPTIONS = ["Right", "Left"]
POSTURE_OPTIONS = ["Duduk", "Berdiri"]
SPEED_OPTIONS = ["Normal", "Cepat", "Lambat"]

TIP_IDS = [4, 8, 12, 16, 20]
TIP_NAMES = ["thumb", "index", "middle", "ring", "pinky"]


# ==============================================================================
# 3. FUNGSI EKSTRAKSI FITUR (31 FITUR MEDIAPIPE)
# ==============================================================================
def get_feature_names():
    """Mengembalikan 31 nama kolom fitur yang digunakan pada model LSTM."""
    names = ["wrist_x", "wrist_y"]
    for name in TIP_NAMES:
        names.extend([
            f"{name}_dx",
            f"{name}_dy",
            f"{name}_distance",
            f"{name}_angle_sin",
            f"{name}_angle_cos"
        ])
    names.extend([
        "thumb_index_angle_sin",
        "thumb_index_angle_cos",
        "hand_angle_sin",
        "hand_angle_cos"
    ])
    return names


def extract_features(hand_landmarks):
    """
    Mengekstrak 31 fitur geometrik & angular dari 21 landmark tangan MediaPipe.
    Konsisten dengan arsitektur fitur v2 TA.
    """
    lm = hand_landmarks.landmark
    wrist = lm[0]
    features = [wrist.x, wrist.y]

    # 5 ujung jari relatif terhadap wrist
    for tip_id in TIP_IDS:
        tip = lm[tip_id]
        dx = tip.x - wrist.x
        dy = tip.y - wrist.y
        dist = math.sqrt(dx * dx + dy * dy)
        angle = math.atan2(dy, dx)
        features.extend([dx, dy, dist, math.sin(angle), math.cos(angle)])

    # Sudut jempol ke telunjuk
    thumb_tip = lm[4]
    index_tip = lm[8]
    ti_angle = math.atan2(index_tip.y - thumb_tip.y, index_tip.x - thumb_tip.x)
    features.extend([math.sin(ti_angle), math.cos(ti_angle)])

    # Sudut orientasi tangan (telunjuk ke kelingking) untuk fitur rotasi
    pinky_tip = lm[20]
    hand_angle = math.atan2(pinky_tip.y - index_tip.y, pinky_tip.x - index_tip.x)
    features.extend([math.sin(hand_angle), math.cos(hand_angle)])

    return features


# ==============================================================================
# 4. MANAJER DATASET & FILE CSV
# ==============================================================================
class DatasetManager:
    def __init__(self, pure_path=DATASET_PURE_CSV, meta_path=DATASET_META_CSV, manifest_path=DATASET_MANIFEST_CSV):
        self.pure_path = pure_path
        self.meta_path = meta_path
        self.manifest_path = manifest_path
        self.feature_names = get_feature_names()
        self._init_files()

    def _init_files(self):
        # 1. Dataset Murni (34 Kolom)
        if not os.path.exists(self.pure_path):
            with open(self.pure_path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                header = ["sequence_id", "frame_id"] + self.feature_names + ["label"]
                writer.writerow(header)

        # 2. Dataset Metadata Lengkap
        if not os.path.exists(self.meta_path):
            with open(self.meta_path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                meta_cols = [
                    "sequence_id", "frame_id", "timestamp", "subject",
                    "distance_m", "lighting", "hand", "posture", "speed"
                ]
                header = meta_cols + self.feature_names + ["label"]
                writer.writerow(header)

        # 3. Manifest Sekuens (1 baris per sekuens)
        if not os.path.exists(self.manifest_path):
            with open(self.manifest_path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                header = [
                    "sequence_id", "timestamp", "subject", "distance_m",
                    "lighting", "hand", "posture", "speed", "label",
                    "num_frames", "avg_fps"
                ]
                writer.writerow(header)

    def get_last_sequence_id(self):
        """Mendapatkan sequence_id tertinggi yang sudah ada."""
        last_id = 0
        target = self.pure_path if os.path.exists(self.pure_path) else self.manifest_path
        if os.path.exists(target):
            try:
                with open(target, mode="r", newline="", encoding="utf-8") as f:
                    reader = csv.reader(f)
                    next(reader, None)  # Skip header
                    for row in reader:
                        if row and row[0].isdigit():
                            last_id = max(last_id, int(row[0]))
            except Exception:
                pass
        return last_id

    def get_dataset_statistics(self):
        """Menghitung total sekuens per kelas gesture."""
        counter = Counter()
        if os.path.exists(self.manifest_path):
            try:
                with open(self.manifest_path, mode="r", newline="", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        lbl = row.get("label", "")
                        if lbl:
                            counter[lbl] += 1
            except Exception:
                pass
        elif os.path.exists(self.pure_path):
            try:
                seq_labels = {}
                with open(self.pure_path, mode="r", newline="", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        seq_id = row.get("sequence_id")
                        lbl = row.get("label")
                        if seq_id and lbl:
                            seq_labels[seq_id] = lbl
                counter = Counter(seq_labels.values())
            except Exception:
                pass
        return counter

    def save_sequence(self, sequence_id, frames_features, metadata, avg_fps):
        """Menyimpan 1 sequence penuh (30 frame) ke seluruh file dataset."""
        timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 1. Simpan ke dataset murni (train_lstm.ipynb compatible)
        with open(self.pure_path, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            for frame_id, feat in enumerate(frames_features):
                row = [sequence_id, frame_id] + feat + [metadata["label"]]
                writer.writerow(row)

        # 2. Simpan ke dataset metadata lengkap
        with open(self.meta_path, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            for frame_id, feat in enumerate(frames_features):
                row = [
                    sequence_id,
                    frame_id,
                    timestamp_str,
                    metadata["subject"],
                    metadata["distance_m"],
                    metadata["lighting"],
                    metadata["hand"],
                    metadata["posture"],
                    metadata["speed"]
                ] + feat + [metadata["label"]]
                writer.writerow(row)

        # 3. Simpan ke manifest sekuens
        with open(self.manifest_path, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            row = [
                sequence_id,
                timestamp_str,
                metadata["subject"],
                metadata["distance_m"],
                metadata["lighting"],
                metadata["hand"],
                metadata["posture"],
                metadata["speed"],
                metadata["label"],
                len(frames_features),
                round(avg_fps, 1)
            ]
            writer.writerow(row)

    def remove_last_sequence(self, sequence_id):
        """Fungsi Undo: Menghapus sekuens terakhir jika terjadi salah gerak."""
        for path in [self.pure_path, self.meta_path, self.manifest_path]:
            if not os.path.exists(path):
                continue
            rows = []
            with open(path, mode="r", newline="", encoding="utf-8") as f:
                reader = csv.reader(f)
                header = next(reader, None)
                if header:
                    rows.append(header)
                for r in reader:
                    if r and r[0] != str(sequence_id):
                        rows.append(r)
            with open(path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerows(rows)


# ==============================================================================
# 5. KELAS UTAMA DATA COLLECTOR
# ==============================================================================
class GestureDataCollector:
    def __init__(self, camera_id=0):
        self.camera_id = camera_id
        self.cap = cv2.VideoCapture(self.camera_id)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, TARGET_FPS)

        if not self.cap.isOpened():
            print(f"[ERROR] Gagal membuka kamera dengan ID {camera_id}")
            sys.exit(1)

        # MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            model_complexity=0,  # 0 untuk kecepatan real-time (cocok untuk Raspi & Laptop)
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        # Dataset Manager
        self.db = DatasetManager()
        self.sequence_id = self.db.get_last_sequence_id() + 1
        self.stats = self.db.get_dataset_statistics()

        # State Metadata Saat Ini
        self.subject = "S01"
        self.dist_idx = 0       # 1.0 m default
        self.light_idx = 0      # Normal
        self.hand_idx = 0       # Right
        self.posture_idx = 0    # Duduk
        self.speed_idx = 0      # Normal
        self.current_key = "1"  # Default: swipe_right

        # State Perekaman
        self.is_recording = False
        self.is_counting_down = False
        self.countdown_start_time = 0
        self.countdown_duration = 3.0  # 3 detik hitung mundur
        self.current_sequence = []
        self.last_saved_id = None
        self.last_saved_label = ""

        # Visual Trajectory Trail (jejak pergerakan wrist)
        self.wrist_trail = deque(maxlen=30)

        # FPS & Profiling
        self.prev_time = time.time()
        self.fps = 0.0
        self.fps_buffer = deque(maxlen=30)

    def get_current_metadata(self):
        cfg = GESTURE_CONFIG[self.current_key]
        return {
            "label": cfg["label"],
            "action": cfg["action"],
            "subject": self.subject,
            "distance_m": DISTANCE_OPTIONS[self.dist_idx],
            "lighting": LIGHTING_OPTIONS[self.light_idx],
            "hand": HAND_OPTIONS[self.hand_idx],
            "posture": POSTURE_OPTIONS[self.posture_idx],
            "speed": SPEED_OPTIONS[self.speed_idx]
        }

    def start_countdown(self):
        """Memulai hitung mundur 3 detik sebelum merekam."""
        self.is_counting_down = True
        self.is_recording = False
        self.countdown_start_time = time.time()
        self.current_sequence = []
        self.wrist_trail.clear()

    def cancel_recording(self):
        self.is_recording = False
        self.is_counting_down = False
        self.current_sequence = []
        self.wrist_trail.clear()
        print("[INFO] Perekaman dibatalkan.")

    def undo_last_sequence(self):
        if self.last_saved_id is not None:
            deleted_id = self.last_saved_id
            deleted_lbl = self.last_saved_label
            self.db.remove_last_sequence(deleted_id)
            if self.stats[deleted_lbl] > 0:
                self.stats[deleted_lbl] -= 1
            print(f"[UNDO] Sekuens #{deleted_id} ({deleted_lbl}) berhasil dihapus!")
            self.sequence_id = deleted_id
            self.last_saved_id = None
            self.last_saved_label = ""
        else:
            print("[UNDO] Tidak ada sekuens yang baru disimpan untuk di-undo.")

    def run(self):
        print("=" * 65)
        print(" SISTEM PENGUMPULAN DATASET GESTUR DINAMIS (TA ITS)")
        print("=" * 65)
        print(f"File Output (Murni)   : {self.db.pure_path}")
        print(f"File Output (Metadata): {self.db.meta_path}")
        print(f"File Manifest         : {self.db.manifest_path}")
        print(f"Sequence ID Awal      : {self.sequence_id}")
        print("-" * 65)
        print("PILIHAN GESTUR (Tekan Tombol Angka):")
        for k, v in GESTURE_CONFIG.items():
            print(f" [{k}] {v['label']:<13} -> {v['action']}")
        print("-" * 65)
        print("SHORTCUT KONTROL:")
        print(" [SPASI / s] : Mulai Hitung Mundur & Rekam (Countdown 3s -> Rekam 30 frame)")
        print(" [e]         : Batalkan Perekaman (Cancel)")
        print(" [z / Bksp]  : Hapus Sekuens Terakhir (Undo Last Sequence)")
        print(" [d]         : Ubah Jarak Pengambilan (1.0m, 1.5m, 2.0m, 2.5m, 3.0m)")
        print(" [l]         : Ubah Kondisi Pencahayaan (Normal, Terang, Redup)")
        print(" [h]         : Ubah Tangan (Kanan / Kiri)")
        print(" [p]         : Ubah Posisi Tubuh (Duduk / Berdiri)")
        print(" [v]         : Ubah Kecepatan (Normal, Cepat, Lambat)")
        print(" [u]         : Ganti Nama/ID Subjek via Terminal")
        print(" [q]         : Keluar Program")
        print("=" * 65)

        try:
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    time.sleep(0.01)
                    continue

                # Mirror frame (efek cermin alami untuk pengguna)
                frame = cv2.flip(frame, 1)
                h, w, _ = frame.shape

                # Hitung FPS
                now = time.time()
                dt = now - self.prev_time
                self.prev_time = now
                if dt > 0:
                    current_fps = 1.0 / dt
                    self.fps_buffer.append(current_fps)
                    self.fps = sum(self.fps_buffer) / len(self.fps_buffer)

                # Deteksi Tangan MediaPipe
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = self.hands.process(rgb)

                hand_detected = False
                hand_landmarks = None

                if results.multi_hand_landmarks:
                    hand_detected = True
                    hand_landmarks = results.multi_hand_landmarks[0]

                    # Gambar landmark & koneksi
                    self.mp_draw.draw_landmarks(
                        frame,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=3),
                        self.mp_draw.DrawingSpec(color=(255, 100, 0), thickness=2)
                    )

                    # Catat jejak wrist (koordinat piksel)
                    wrist_pt = hand_landmarks.landmark[0]
                    px, py = int(wrist_pt.x * w), int(wrist_pt.y * h)
                    self.wrist_trail.append((px, py))

                # Gambar lintasan gerakan pergelangan tangan (Trajectory Trail)
                if len(self.wrist_trail) > 1:
                    trail_pts = list(self.wrist_trail)
                    for i in range(1, len(trail_pts)):
                        alpha = i / len(trail_pts)
                        thickness = max(1, int(4 * alpha))
                        color = (0, int(255 * alpha), int(255 * (1 - alpha)))
                        cv2.line(frame, trail_pts[i - 1], trail_pts[i], color, thickness)

                # -------------------------------------------------------------
                # LOGIKA COUNTDOWN SEBELUM PEREKAMAN
                # -------------------------------------------------------------
                if self.is_counting_down:
                    elapsed = time.time() - self.countdown_start_time
                    remain = self.countdown_duration - elapsed

                    if remain > 0:
                        # Overlay banner countdown
                        cd_val = int(remain) + 1
                        cv2.rectangle(frame, (w // 2 - 120, h // 2 - 90), (w // 2 + 120, h // 2 + 50), (0, 0, 0), -1)
                        cv2.rectangle(frame, (w // 2 - 120, h // 2 - 90), (w // 2 + 120, h // 2 + 50), (0, 255, 255), 3)
                        cv2.putText(frame, "SIAP-SIAP...", (w // 2 - 90, h // 2 - 50),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                        cv2.putText(frame, str(cd_val), (w // 2 - 25, h // 2 + 30),
                                    cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 255, 255), 5)
                    else:
                        # Masuk ke mode merekam
                        self.is_counting_down = False
                        self.is_recording = True
                        self.current_sequence = []
                        self.wrist_trail.clear()
                        print(f"[START] Merekam Seq #{self.sequence_id} -> {GESTURE_CONFIG[self.current_key]['label']}")

                # -------------------------------------------------------------
                # LOGIKA PEREKAMAN FRAME
                # -------------------------------------------------------------
                if self.is_recording:
                    if hand_detected:
                        feats = extract_features(hand_landmarks)
                        self.current_sequence.append(feats)

                        # Banner proses merekam (Merah menyala)
                        cv2.rectangle(frame, (10, 10), (w - 10, 55), (0, 0, 180), -1)
                        rec_msg = f"RECORDING ({len(self.current_sequence)}/{SEQUENCE_LENGTH}) - LAKUKAN GESTUR!"
                        cv2.putText(frame, rec_msg, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)

                        # Jika sudah genap 30 frame, simpan!
                        if len(self.current_sequence) == SEQUENCE_LENGTH:
                            meta = self.get_current_metadata()
                            self.db.save_sequence(self.sequence_id, self.current_sequence, meta, self.fps)
                            self.stats[meta["label"]] += 1
                            self.last_saved_id = self.sequence_id
                            self.last_saved_label = meta["label"]

                            print(f"[SUKSES] Tersimpan Seq #{self.sequence_id} | "
                                  f"Label: {meta['label']} | Subjek: {meta['subject']} | "
                                  f"Jarak: {meta['distance_m']}m | Cahaya: {meta['lighting']}")

                            self.sequence_id += 1
                            self.is_recording = False
                            self.current_sequence = []
                    else:
                        # Tangan keluar dari jangkauan kamera saat merekam
                        cv2.rectangle(frame, (10, 10), (w - 10, 55), (0, 140, 255), -1)
                        cv2.putText(frame, "PERINGATAN: Tangan Tidak Terdeteksi!", (20, 40),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

                # -------------------------------------------------------------
                # ON-SCREEN DISPLAY (DASHBOARD KONTROL & METADATA)
                # -------------------------------------------------------------
                self._draw_dashboard(frame, hand_detected)

                # Tampilkan frame
                cv2.imshow("Data Collector - Hand Gesture Dinamis (TA ITS)", frame)

                # -------------------------------------------------------------
                # SHORTCUT KEYBOARD HANDLER
                # -------------------------------------------------------------
                key = cv2.waitKey(1) & 0xFF

                if key == ord("q"):
                    break
                elif key in [ord("s"), 32]:  # 32 = Tombol Spasi
                    if not self.is_recording and not self.is_counting_down:
                        if hand_detected or self.current_key == "5":
                            self.start_countdown()
                        else:
                            print("[WARN] Arahkan tangan ke kamera terlebih dahulu!")
                elif key == ord("e"):
                    self.cancel_recording()
                elif key in [ord("z"), 8]:  # 8 = Backspace
                    self.undo_last_sequence()
                elif key in [ord("1"), ord("2"), ord("3"), ord("4"), ord("5")]:
                    self.current_key = chr(key)
                    print(f"[PILIH] Gestur diubah ke: {GESTURE_CONFIG[self.current_key]['label']} "
                          f"({GESTURE_CONFIG[self.current_key]['action']})")
                elif key == ord("d"):  # Jarak
                    self.dist_idx = (self.dist_idx + 1) % len(DISTANCE_OPTIONS)
                    print(f"[PARAM] Jarak diubah ke: {DISTANCE_OPTIONS[self.dist_idx]} meter")
                elif key == ord("l"):  # Cahaya
                    self.light_idx = (self.light_idx + 1) % len(LIGHTING_OPTIONS)
                    print(f"[PARAM] Cahaya diubah ke: {LIGHTING_OPTIONS[self.light_idx]}")
                elif key == ord("h"):  # Tangan
                    self.hand_idx = (self.hand_idx + 1) % len(HAND_OPTIONS)
                    print(f"[PARAM] Tangan diubah ke: {HAND_OPTIONS[self.hand_idx]}")
                elif key == ord("p"):  # Posisi Tubuh
                    self.posture_idx = (self.posture_idx + 1) % len(POSTURE_OPTIONS)
                    print(f"[PARAM] Posisi diubah ke: {POSTURE_OPTIONS[self.posture_idx]}")
                elif key == ord("v"):  # Kecepatan
                    self.speed_idx = (self.speed_idx + 1) % len(SPEED_OPTIONS)
                    print(f"[PARAM] Kecepatan diubah ke: {SPEED_OPTIONS[self.speed_idx]}")
                elif key == ord("u"):  # Input Subjek
                    print("\n--- GANTI ID SUBJEK ---")
                    new_sub = input("Masukkan Nama/ID Subjek baru (contoh S02 / Budi): ").strip()
                    if new_sub:
                        self.subject = new_sub
                        print(f"Subjek aktif: {self.subject}\n")

        except KeyboardInterrupt:
            print("\n[STOP] Program dihentikan pengguna.")
        finally:
            self.cap.release()
            cv2.destroyAllWindows()
            self.hands.close()
            print("\n[SELESAI] Data collector berhasil ditutup.")
            print(f"Total Sequence Terkumpul: {self.db.get_last_sequence_id()}")

    def _draw_dashboard(self, frame, hand_detected):
        """Menggambar panel informasi transparan dan parameter eksperimen."""
        h, w, _ = frame.shape
        cfg = GESTURE_CONFIG[self.current_key]

        # Panel Sidebar Kiri (Parameter Eksperimen)
        sidebar_w = 260
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 60), (sidebar_w, h - 10), (20, 20, 20), -1)
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)

        # Header Info Box
        x = 20
        y = 85
        cv2.putText(frame, "PARAMETER EKSPERIMEN", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)

        y += 24
        cv2.putText(frame, f"Seq ID    : #{self.sequence_id}", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)

        y += 20
        cv2.putText(frame, f"Subjek [u]: {self.subject}", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (100, 255, 100), 1)

        y += 20
        cv2.putText(frame, f"Jarak  [d]: {DISTANCE_OPTIONS[self.dist_idx]} meter", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 200, 100), 1)

        y += 20
        cv2.putText(frame, f"Cahaya [l]: {LIGHTING_OPTIONS[self.light_idx].split()[0]}", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 255), 1)

        y += 20
        cv2.putText(frame, f"Tangan [h]: {HAND_OPTIONS[self.hand_idx].split()[0]}", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)

        y += 20
        cv2.putText(frame, f"Posisi [p]: {POSTURE_OPTIONS[self.posture_idx].split()[0]}", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)

        y += 20
        cv2.putText(frame, f"Speed  [v]: {SPEED_OPTIONS[self.speed_idx]}", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)

        # Garis Pembatas
        y += 12
        cv2.line(frame, (x, y), (sidebar_w - 10, y), (80, 80, 80), 1)

        # Target Gestur & TV Action
        y += 18
        cv2.putText(frame, "TARGET GESTUR [1-5]:", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)

        y += 20
        cv2.putText(frame, f"{cfg['label']}", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)

        y += 18
        cv2.putText(frame, f"Aksi: {cfg['action']}", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 0), 1)

        # Garis Pembatas
        y += 12
        cv2.line(frame, (x, y), (sidebar_w - 10, y), (80, 80, 80), 1)

        # Statistik Distribusi Kelas
        y += 18
        cv2.putText(frame, "DISTRIBUSI DATA:", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)

        gest_short = [
            ("1. swipe_right", "swipe_right"),
            ("2. swipe_left", "swipe_left"),
            ("3. rotate_right", "rotate_right"),
            ("4. rotate_left", "rotate_left"),
            ("5. no_gesture", "no_gesture"),
        ]
        for title, key_lbl in gest_short:
            y += 18
            cnt = self.stats.get(key_lbl, 0)
            is_active = (key_lbl == cfg["label"])
            col = (0, 255, 0) if is_active else (200, 200, 200)
            prefix = "-> " if is_active else "   "
            cv2.putText(frame, f"{prefix}{title.split('.')[1][:11]}: {cnt}", (x, y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, col, 1)

        # Status Tangan & FPS di Pojok Kanan Atas
        status_box_x = w - 160
        cv2.rectangle(frame, (status_box_x, 10), (w - 10, 60), (30, 30, 30), -1)
        cv2.rectangle(frame, (status_box_x, 10), (w - 10, 60), (100, 100, 100), 1)

        fps_text = f"FPS: {self.fps:.1f}"
        cv2.putText(frame, fps_text, (status_box_x + 10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)

        hand_color = (0, 255, 0) if hand_detected else (0, 0, 255)
        hand_text = "Hand: OK" if hand_detected else "Hand: NO"
        cv2.putText(frame, hand_text, (status_box_x + 10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.45, hand_color, 1)


# ==============================================================================
# ENTRY POINT
# ==============================================================================
if __name__ == "__main__":
    # Bisa menerima argumen camera_id (default 0)
    cam_id = 0
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        cam_id = int(sys.argv[1])

    collector = GestureDataCollector(camera_id=cam_id)
    collector.run()
