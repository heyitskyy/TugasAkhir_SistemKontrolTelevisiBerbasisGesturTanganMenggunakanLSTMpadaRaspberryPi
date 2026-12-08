"""Analisis sequence hasil record_swipe_diag.py (dari Raspi).

Membandingkan sequence rekaman (fitur mentah 30x31) dengan data latih:
1. Prediksi model lokal (harus sama dengan log captures.csv di Raspi)
2. Arah gerakan wrist_x (delta akhir-awal) vs data latih per kelas
3. Z-score tiap fitur vs distribusi swipe_right data latih (semua subjek &
   Zaky saja) -> fitur mana yang keluar distribusi

Jalankan: python analyze_diag_capture.py <folder_hasil_scp_dari_raspi>
"""

import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

try:
    from tflite_runtime.interpreter import Interpreter
except ImportError:
    try:
        from tensorflow.lite import Interpreter
    except ImportError:
        from tensorflow.lite.python.interpreter import Interpreter

MODEL_DIR = Path("model/deploy_augmid")
DATA_DIR = Path("dataset_laptop/snapshot_750")
SEQ_LEN = 30

FEATURE_COLS = [
    "wrist_x", "wrist_y",
    "thumb_dx", "thumb_dy", "thumb_distance", "thumb_angle_sin", "thumb_angle_cos",
    "index_dx", "index_dy", "index_distance", "index_angle_sin", "index_angle_cos",
    "middle_dx", "middle_dy", "middle_distance", "middle_angle_sin", "middle_angle_cos",
    "ring_dx", "ring_dy", "ring_distance", "ring_angle_sin", "ring_angle_cos",
    "pinky_dx", "pinky_dy", "pinky_distance", "pinky_angle_sin", "pinky_angle_cos",
    "thumb_index_angle_sin", "thumb_index_angle_cos", "hand_angle_sin", "hand_angle_cos",
]


def load_training():
    feats = pd.read_csv(DATA_DIR / "dataset_features_laptop.csv")
    manifest = pd.read_csv(DATA_DIR / "dataset_manifest_laptop.csv")
    merged = feats.merge(
        manifest[["sequence_id", "subject"]], on="sequence_id", how="left"
    )
    return merged


def predict_seq(interpreter, input_details, output_details, scaler, seq):
    seq_2d = seq.reshape(-1, seq.shape[-1])
    seq_scaled = scaler.transform(seq_2d).reshape(1, SEQ_LEN, seq.shape[-1])
    interpreter.set_tensor(input_details[0]["index"], seq_scaled.astype(np.float32))
    interpreter.invoke()
    return interpreter.get_tensor(output_details[0]["index"])[0]


def main():
    cap_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "diag_capture")
    npy_files = sorted(cap_dir.glob("seq_*.npy"))
    if not npy_files:
        print(f"Tidak ada seq_*.npy di {cap_dir}")
        sys.exit(1)

    labels = [ln.strip() for ln in open(MODEL_DIR / "labels.txt") if ln.strip()]
    with open(MODEL_DIR / "scaler.pkl", "rb") as f:
        scaler = pickle.load(f)
    interpreter = Interpreter(model_path=str(MODEL_DIR / "gesture_lstm.tflite"))
    interpreter.allocate_tensors()
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()

    train = load_training()

    # --- Statistik arah gerakan (wrist_x) data latih per kelas ---
    print("=" * 70)
    print("ARAH GERAKAN DATA LATIH (delta wrist_x = posisi akhir - awal)")
    print("=" * 70)
    dir_rows = []
    for label in sorted(train["label"].unique()):
        deltas = []
        for seq_id, grp in train[train["label"] == label].groupby("sequence_id"):
            g = grp.sort_values("frame_id")
            deltas.append(g["wrist_x"].iloc[-1] - g["wrist_x"].iloc[0])
        deltas = np.array(deltas)
        dir_rows.append((label, deltas.mean(), deltas.std(), len(deltas)))
        print(f"  {label:14s} mean_delta={deltas.mean():+.4f}  std={deltas.std():.4f}  n={len(deltas)}")

    # Statistik fitur training swipe_right (semua subjek & Zaky)
    sr_all = train[train["label"] == "swipe_right"][FEATURE_COLS]
    sr_zaky = train[(train["label"] == "swipe_right") & (train["subject"] == "Zaky")][FEATURE_COLS]
    mean_all, std_all = sr_all.mean().values, sr_all.std().values + 1e-9
    mean_zk, std_zk = sr_zaky.mean().values, sr_zaky.std().values + 1e-9

    # --- Analisis tiap rekaman ---
    print()
    print("=" * 70)
    print(f"ANALISIS {len(npy_files)} SEQUENCE REKAMAN RASPI")
    print("=" * 70)

    for npy in npy_files:
        seq = np.load(npy)
        assert seq.shape == (SEQ_LEN, len(FEATURE_COLS)), f"{npy}: shape {seq.shape}"

        probs = predict_seq(interpreter, input_details, output_details, scaler, seq)
        order = np.argsort(probs)[::-1]
        top3 = ", ".join(f"{labels[i]}={probs[i]:.3f}" for i in order[:3])

        delta_x = seq[-1, 0] - seq[0, 0]
        x_range = seq[:, 0].max() - seq[:, 0].min()

        flat = seq.reshape(-1, len(FEATURE_COLS))
        z_all = np.abs((flat.mean(axis=0) - mean_all) / std_all)
        z_zk = np.abs((flat.mean(axis=0) - mean_zk) / std_zk)
        worst = np.argsort(z_all)[::-1][:5]

        print(f"\n--- {npy.name} ---")
        print(f"  prediksi model : {top3}")
        print(f"  wrist_x delta  : {delta_x:+.4f} (range {x_range:.4f})")
        print(f"  fitur paling menyimpang vs swipe_right latih (|z| mean-fitur):")
        for i in worst:
            print(
                f"    {FEATURE_COLS[i]:22s} z_semua={z_all[i]:5.2f}  z_zaky={z_zk[i]:5.2f}"
                f"  (rekaman={flat[:, i].mean():+.3f}, latih_all={mean_all[i]:+.3f}, latih_zaky={mean_zk[i]:+.3f})"
            )

    # --- Ringkasan prediksi ---
    print()
    print("=" * 70)
    print("RINGKASAN PREDIKSI SEMUA REKAMAN")
    print("=" * 70)
    from collections import Counter
    preds = []
    for npy in npy_files:
        seq = np.load(npy)
        probs = predict_seq(interpreter, input_details, output_details, scaler, seq)
        preds.append((labels[int(np.argmax(probs))], float(probs.max())))
    for lbl, cnt in Counter(p for p, _ in preds).most_common():
        print(f"  {lbl:14s} : {cnt}x")
    confs = [c for _, c in preds]
    print(f"  confidence rata-rata: {np.mean(confs):.3f} (min {np.min(confs):.3f}, max {np.max(confs):.3f})")


if __name__ == "__main__":
    main()
