import cv2
import time
from threading import Thread
import os
import mediapipe as mp
import csv
import math

os.environ["OPENCV_LOG_LEVEL"] = "ERROR"


class VideoStream:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
        self.cap.set(cv2.CAP_PROP_FPS, 30)

        if not self.cap.isOpened():
            print("Kamera gagal dibuka")
            exit()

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


# MEDIAPIPE
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    model_complexity=0,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# DATASET
sequence_length = 30
sequence = []

label = "swipe_right"

gesture_map = {
    "1": "swipe_right",
    "2": "swipe_left",
    "3": "rotate_right",
    "4": "rotate_left",
    "5": "no_gesture"
}

recording = False

dataset_dir = "/home/kyy/TA/dataset"

if not os.path.exists(dataset_dir):
    os.makedirs(dataset_dir)

file_path = os.path.join(dataset_dir, "dataset_features_v2.csv")


# LANDMARK
# 0  = wrist
# 4  = thumb tip
# 8  = index finger tip
# 12 = middle finger tip
# 16 = ring finger tip
# 20 = pinky tip

TIP_IDS = [4, 8, 12, 16, 20]
TIP_NAMES = ["thumb", "index", "middle", "ring", "pinky"]


# AMBIL SEQUENCE ID TERAKHIR
def get_last_sequence_id(csv_path):
    if not os.path.exists(csv_path):
        return 0

    last_id = 0

    try:
        with open(csv_path, mode="r", newline="") as f:
            reader = csv.reader(f)
            next(reader, None)

            for row in reader:
                if len(row) > 0:
                    try:
                        seq_id = int(row[0])
                        if seq_id > last_id:
                            last_id = seq_id
                    except ValueError:
                        pass

    except Exception:
        last_id = 0

    return last_id


sequence_id = get_last_sequence_id(file_path) + 1


# SAVE CSV
if not os.path.exists(file_path):
    with open(file_path, mode="w", newline="") as f:
        writer = csv.writer(f)

        header = []

        header.append("sequence_id")
        header.append("frame_id")

        # posisi global wrist
        # penting untuk swipe kanan dan swipe kiri
        header.append("wrist_x")
        header.append("wrist_y")

        # 5 ujung jari terhadap wrist (0,0)
        for name in TIP_NAMES:
            header.append(name + "_dx")
            header.append(name + "_dy")
            header.append(name + "_distance")
            header.append(name + "_angle_sin")
            header.append(name + "_angle_cos")

        # sudut tambahan
        header.append("thumb_index_angle_sin")
        header.append("thumb_index_angle_cos")

        header.append("hand_angle_sin")
        header.append("hand_angle_cos")

        header.append("label")

        writer.writerow(header)


# EXTRACTION
def extract_selected_features(hand_landmarks):
    lm = hand_landmarks.landmark

    wrist = lm[0]

    features = []

    # Posisi global wrist disimpan untuk membedakan swipe kanan swipe kiri.
    features.append(wrist.x)
    features.append(wrist.y)

    # 5 ujung jari relatif terhadap wrist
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

    # Sudut antara thumb_tip dan index_tip
    thumb_tip = lm[4]
    index_tip = lm[8]

    thumb_index_angle = math.atan2(
        index_tip.y - thumb_tip.y,
        index_tip.x - thumb_tip.x
    )

    features.append(math.sin(thumb_index_angle))
    features.append(math.cos(thumb_index_angle))

    # Sudut tangan dari telunjuk ke kelingking untuk rotate kanan rotate kiri
    pinky_tip = lm[20]

    hand_angle = math.atan2(
        pinky_tip.y - index_tip.y,
        pinky_tip.x - index_tip.x
    )

    features.append(math.sin(hand_angle))
    features.append(math.cos(hand_angle))

    return features


# START CAMERA
vs = VideoStream().start()
time.sleep(1.0)

fps_time = time.time()
frame_count = 0
fps = 0

print("=== DATASET CAPTURE STARTED ===")
print("1 = swipe_right")
print("2 = swipe_left")
print("3 = rotate_right")
print("4 = rotate_left")
print("5 = no_gesture")
print("s = start recording")
print("e = stop recording")
print("q = quit")
print("Current sequence_id:", sequence_id)


try:
    while True:
        frame = vs.read()

        if frame is None:
            continue

        # Mirror
        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        hand_detected = False

        if results.multi_hand_landmarks:
            hand_detected = True

            hand_landmarks = results.multi_hand_landmarks[0]

            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            feature_list = extract_selected_features(hand_landmarks)

            if recording:
                sequence.append(feature_list)

                cv2.putText(
                    frame,
                    "Recording: " + str(len(sequence)) + "/" + str(sequence_length),
                    (10, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 0, 255),
                    2
                )

                if len(sequence) == sequence_length:
                    with open(file_path, mode="a", newline="") as f:
                        writer = csv.writer(f)

                        for frame_id, seq in enumerate(sequence):
                            row = [sequence_id, frame_id] + seq + [label]
                            writer.writerow(row)

                    print("Saved sequence:", sequence_id, "| label:", label)

                    sequence_id += 1
                    sequence = []
                    recording = False

        else:
            if recording:
                cv2.putText(
                    frame,
                    "Hand not detected",
                    (10, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 0, 255),
                    2
                )

        # FPS COUNTER
        frame_count += 1

        if (time.time() - fps_time) >= 1.0:
            fps = frame_count
            frame_count = 0
            fps_time = time.time()

                # =========================
        # DISPLAY TEXT
        # =========================
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.45
        thickness = 1

        x = 10
        y = 18
        line_gap = 22

        # FPS
        cv2.putText(
            frame,
            "FPS: " + str(fps),
            (x, y),
            font,
            font_scale,
            (0, 255, 0),
            thickness
        )

        # Gesture label
        cv2.putText(
            frame,
            "Gesture: " + label,
            (x, y + line_gap),
            font,
            font_scale,
            (255, 255, 0),
            thickness
        )

        # Recording status
        if recording:
            rec_text = "Rec: " + str(len(sequence)) + "/" + str(sequence_length)
            rec_color = (0, 0, 255)
        else:
            rec_text = "Rec: OFF"
            rec_color = (0, 255, 255)

        cv2.putText(
            frame,
            rec_text,
            (x, y + (line_gap * 2)),
            font,
            font_scale,
            rec_color,
            thickness
        )

        # Sequence ID
        cv2.putText(
            frame,
            "Seq: " + str(sequence_id),
            (x, y + (line_gap * 3)),
            font,
            font_scale,
            (255, 255, 255),
            thickness
        )

        # Hand detection status
        if hand_detected:
            hand_text = "Hand: OK"
            hand_color = (0, 255, 0)
        else:
            hand_text = "Hand: NO"
            hand_color = (0, 0, 255)

        cv2.putText(
            frame,
            hand_text,
            (x, y + (line_gap * 4)),
            font,
            font_scale,
            hand_color,
            thickness
        )

        cv2.imshow("Capture Dataset", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

        elif key == ord("s"):
            if hand_detected:
                recording = True
                sequence = []
                print("Start recording:", label)
            else:
                print("Hand not detected. Recording not started.")

        elif key == ord("e"):
            recording = False
            sequence = []
            print("Stop recording")

        elif key != 255:
            try:
                key_char = chr(key)

                if key_char in gesture_map:
                    label = gesture_map[key_char]
                    print("Gesture:", label)

            except ValueError:
                pass

except KeyboardInterrupt:
    print("STOP")

finally:
    vs.stop()
    cv2.destroyAllWindows()
    hands.close()
    print("Program selesai")