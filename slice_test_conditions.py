"""Slice akurasi per kondisi metadata pada TEST SET subject-wise (augmid).

Output: tabel markdown per kondisi (jarak, cahaya, tangan, kecepatan, subjek)
dihitung dari prediksi model augmid pada 100 sekuens uji (Devanka + Yoga).
"""

import pickle

import numpy as np
import pandas as pd
from tensorflow import keras
from sklearn.preprocessing import StandardScaler

MODEL_PATH = "model/baseline_laptop/best_augmid_subject_split.keras"
SCALER_PATH = "model/baseline_laptop/scaler_augmid_subject_split.pkl"
FEATURES_CSV = "dataset_laptop/dataset_features_laptop.csv"
MANIFEST_CSV = "dataset_laptop/dataset_manifest_laptop.csv"
TEST_SUBJECTS = ["Devanka", "Yoga"]

LABELS = ["no_gesture", "rotate_left", "rotate_right", "swipe_left", "swipe_right"]

df = pd.read_csv(FEATURES_CSV)
manifest = pd.read_csv(MANIFEST_CSV)

feature_cols = [c for c in df.columns if c != "sequence_id" and c != "label"]
if "label" in df.columns:
    pass
# tentukan kolom fitur: semua kolom selain sequence_id & label
non_feature = {"sequence_id", "label", "frame_id"}
feature_cols = [c for c in df.columns if c not in non_feature]

print(f"kolom fitur: {len(feature_cols)} (harus 31)")

df_test = df[df["subject"].isin(TEST_SUBJECTS)].copy() if "subject" in df.columns else None
if df_test is None:
    # gabung dengan manifest untuk dapat subject
    df = df.merge(manifest[["sequence_id", "subject"]], on="sequence_id", how="left")
    df_test = df[df["subject"].isin(TEST_SUBJECTS)].copy()

X_list, y_true, seq_ids = [], [], []
for seq_id, group in df_test.groupby("sequence_id"):
    group = group.sort_values("frame_id") if "frame_id" in group.columns else group
    feats = group[feature_cols].to_numpy(dtype=np.float32)
    if feats.shape[0] != 30:
        continue
    X_list.append(feats)
    y_true.append(group["label"].iloc[0])
    seq_ids.append(seq_id)

X = np.stack(X_list)
print(f"test seq: {len(X)} (harus 100)")

with open(SCALER_PATH, "rb") as f:
    scaler = pickle.load(f)
X_scaled = scaler.transform(X.reshape(-1, X.shape[-1])).reshape(X.shape)

model = keras.models.load_model(MODEL_PATH)
proba = model.predict(X_scaled, verbose=0)
y_pred = [LABELS[int(np.argmax(p))] for p in proba]

rows = pd.DataFrame({
    "sequence_id": seq_ids,
    "y_true": y_true,
    "y_pred": y_pred,
    "correct": [t == p for t, p in zip(y_true, y_pred)],
})
meta = manifest.set_index("sequence_id")
for col in ["subject", "distance_m", "lighting", "hand", "speed"]:
    if col in meta.columns:
        rows[col] = rows["sequence_id"].map(meta[col])

print(f"\nAKURASI KESELURUHAN: {rows['correct'].mean()*100:.1f}% ({rows['correct'].sum()}/{len(rows)})\n")

for col in ["subject", "distance_m", "lighting", "hand", "speed"]:
    print(f"### per {col}")
    g = rows.groupby(col)["correct"].agg(["sum", "count", "mean"])
    for val, r in g.iterrows():
        print(f"  {val}: {int(r['sum'])}/{int(r['count'])} = {r['mean']*100:.1f}%")
    print()
