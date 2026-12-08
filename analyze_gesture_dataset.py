from collections import Counter
from pathlib import Path
import csv


DATASET_PATH = Path("dataset_features_v2.csv")


def main():
    if not DATASET_PATH.exists():
        print(f"Dataset tidak ditemukan: {DATASET_PATH}")
        return

    sequence_labels = {}
    frame_counter = Counter()

    with DATASET_PATH.open("r", encoding="utf-8", newline="") as file_handle:
        reader = csv.DictReader(file_handle)

        for row in reader:
            sequence_id = row["sequence_id"]
            label = row["label"]
            frame_counter[label] += 1
            sequence_labels.setdefault(sequence_id, label)

    sequence_counter = Counter(sequence_labels.values())
    total_sequences = sum(sequence_counter.values())
    total_frames = sum(frame_counter.values())

    print("=== DATASET AUDIT ===")
    print(f"Total sequence: {total_sequences}")
    print(f"Total frame: {total_frames}")
    print()
    print("Sequence per kelas:")
    for label, count in sequence_counter.most_common():
        print(f"- {label}: {count}")

    print()
    print("Frame per kelas:")
    for label, count in frame_counter.most_common():
        print(f"- {label}: {count}")

    if sequence_counter:
        max_count = max(sequence_counter.values())
        class_weights = {
            label: round(max_count / count, 4)
            for label, count in sequence_counter.items()
            if count > 0
        }

        print()
        print("Class weights usulan untuk retraining:")
        for label, weight in sorted(class_weights.items(), key=lambda item: item[0]):
            print(f"- {label}: {weight}")

    print()
    print("Catatan:")
    print("- Jika swipe_left masih dominan, cek apakah confidence top-2 margin sering kecil.")
    print("- Jika margin kecil pada kelas rotate, pertimbangkan menambah data atau augmentasi yang lebih spesifik arah gerak.")


if __name__ == "__main__":
    main()