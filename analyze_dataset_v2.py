"""
SKRIP AUDIT & ANALISIS DATASET GESTUR DINAMIS (TA ITS)
======================================================
Menganalisis keseimbangan data berdasarkan:
  - Kelas Gestur & Perintah TV
  - Distribusi per Subjek
  - Distribusi per Jarak (1.0m, 1.5m, 2.0m, dll.)
  - Distribusi per Kondisi Pencahayaan (Terang, Normal, Redup)
  - Rekomendasi Stratified Data Splitting (70% Train, 15% Val, 15% Test)
"""

import os
import csv
from collections import Counter
from pathlib import Path

MANIFEST_PATH = Path("dataset_manifest.csv")
DATASET_PURE_PATH = Path("dataset_features_v2.csv")


def audit():
    print("=" * 65)
    print(" AUDIT DATASET GESTUR DINAMIS - TUGAS AKHIR")
    print("=" * 65)

    if MANIFEST_PATH.exists():
        print(f"[OK] Membaca manifest dataset: {MANIFEST_PATH}\n")
        total_seq = 0
        gesture_counter = Counter()
        subject_counter = Counter()
        distance_counter = Counter()
        lighting_counter = Counter()
        hand_counter = Counter()

        with MANIFEST_PATH.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                total_seq += 1
                gesture_counter[row.get("label", "unknown")] += 1
                subject_counter[row.get("subject", "unknown")] += 1
                distance_counter[f"{row.get('distance_m', '?')} m"] += 1
                lighting_counter[row.get("lighting", "unknown")] += 1
                hand_counter[row.get("hand", "unknown")] += 1

        print(f"Total Sequence Terkumpul: {total_seq} (setara {total_seq * 30} frames)")
        print("-" * 65)

        print("1. Distribusi per Kelas Gestur:")
        for lbl, count in gesture_counter.most_common():
            pct = (count / total_seq) * 100 if total_seq > 0 else 0
            print(f"   - {lbl:<15}: {count:>4} sequence ({pct:>5.1f}%)")

        print("\n2. Distribusi per Jarak Pengambilan:")
        for dist, count in sorted(distance_counter.items()):
            pct = (count / total_seq) * 100 if total_seq > 0 else 0
            print(f"   - {dist:<15}: {count:>4} sequence ({pct:>5.1f}%)")

        print("\n3. Distribusi per Subjek Pengguna:")
        for subj, count in sorted(subject_counter.items()):
            pct = (count / total_seq) * 100 if total_seq > 0 else 0
            print(f"   - {subj:<15}: {count:>4} sequence ({pct:>5.1f}%)")

        print("\n4. Distribusi Kondisi Pencahayaan:")
        for light, count in sorted(lighting_counter.items()):
            pct = (count / total_seq) * 100 if total_seq > 0 else 0
            print(f"   - {light:<15}: {count:>4} sequence ({pct:>5.1f}%)")

        print("\n5. Usulan Data Splitting (Bab 3 Metodologi: 70% Train, 15% Val, 15% Test):")
        train_cnt = int(total_seq * 0.70)
        val_cnt = int(total_seq * 0.15)
        test_cnt = total_seq - train_cnt - val_cnt
        print(f"   - Training Set   (70%): {train_cnt} sequence")
        print(f"   - Validation Set (15%): {val_cnt} sequence")
        print(f"   - Testing Set    (15%): {test_cnt} sequence")

    elif DATASET_PURE_PATH.exists():
        print(f"[INFO] Membaca dataset format murni: {DATASET_PURE_PATH}")
        seq_labels = {}
        with DATASET_PURE_PATH.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                seq_id = row["sequence_id"]
                label = row["label"]
                seq_labels.setdefault(seq_id, label)

        seq_counter = Counter(seq_labels.values())
        total_seq = sum(seq_counter.values())
        print(f"Total Sequence: {total_seq} (setara {total_seq * 30} frames)\n")
        print("Distribusi per Kelas Gestur:")
        for lbl, count in seq_counter.most_common():
            pct = (count / total_seq) * 100 if total_seq > 0 else 0
            print(f"   - {lbl:<15}: {count:>4} sequence ({pct:>5.1f}%)")
    else:
        print("[WARN] Belum ada data yang dikumpulkan. Jalankan data_collector.py terlebih dahulu!")

    print("=" * 65)


if __name__ == "__main__":
    audit()
