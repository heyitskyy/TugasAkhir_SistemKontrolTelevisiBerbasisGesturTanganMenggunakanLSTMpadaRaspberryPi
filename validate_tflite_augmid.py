import os
import pickle

os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

import numpy as np
import tensorflow as tf

from train_baseline_laptop import build_sequences, load_meta, SEQ_LEN

ROOT = os.path.dirname(os.path.abspath(__file__))
KERAS_MODEL = os.path.join(ROOT, "model", "baseline_laptop", "best_augmid_subject_split.keras")
DEPLOY = os.path.join(ROOT, "model", "deploy_augmid")
TFLITE_MODEL = os.path.join(DEPLOY, "gesture_lstm.tflite")
SCALER = os.path.join(DEPLOY, "scaler.pkl")
LABELS = os.path.join(DEPLOY, "labels.txt")
TEST_SUBJECTS = ["Devanka", "Yoga"]

labels = [l.strip() for l in open(LABELS) if l.strip()]
with open(SCALER, "rb") as f:
    scaler = pickle.load(f)

X, y, seq_ids, feature_cols = build_sequences()
meta = load_meta()
subj_arr = meta.loc[seq_ids, "subject"].values
test_mask = np.isin(subj_arr, TEST_SUBJECTS)
X_test = X[test_mask]
y_test = y[test_mask]
nf = X_test.shape[2]

X_scaled = scaler.transform(X_test.reshape(-1, nf)).reshape(-1, SEQ_LEN, nf).astype(np.float32)
label_to_idx = {l: i for i, l in enumerate(labels)}
y_true = np.array([label_to_idx[l] for l in y_test])

print(f"Test sequences: {len(X_scaled)} (subjek {TEST_SUBJECTS})")

keras_model = tf.keras.models.load_model(KERAS_MODEL)
keras_prob = keras_model.predict(X_scaled, verbose=0)
keras_pred = np.argmax(keras_prob, axis=1)

interpreter = tf.lite.Interpreter(model_path=TFLITE_MODEL)
interpreter.allocate_tensors()
inp = interpreter.get_input_details()[0]
out = interpreter.get_output_details()[0]

tflite_prob = np.zeros_like(keras_prob)
for i in range(len(X_scaled)):
    interpreter.set_tensor(inp["index"], X_scaled[i:i + 1])
    interpreter.invoke()
    tflite_prob[i] = interpreter.get_tensor(out["index"])[0]
tflite_pred = np.argmax(tflite_prob, axis=1)

max_abs_diff = float(np.max(np.abs(keras_prob - tflite_prob)))
mean_abs_diff = float(np.mean(np.abs(keras_prob - tflite_prob)))
pred_agree = int(np.sum(keras_pred == tflite_pred))
keras_acc = float(np.mean(keras_pred == y_true))
tflite_acc = float(np.mean(tflite_pred == y_true))

print()
print("=== VALIDASI KERAS vs TFLITE ===")
print(f"Max  abs diff probabilitas : {max_abs_diff:.2e}")
print(f"Mean abs diff probabilitas : {mean_abs_diff:.2e}")
print(f"Prediksi sama (argmax)     : {pred_agree}/{len(X_scaled)}")
print(f"Akurasi Keras              : {keras_acc*100:.2f}%")
print(f"Akurasi TFLite             : {tflite_acc*100:.2f}%")
print()
if pred_agree == len(X_scaled) and max_abs_diff < 1e-4:
    print("STATUS: LOLOS - TFLite identik dengan Keras, siap dideploy ke Raspi.")
else:
    print("STATUS: PERIKSA - ada selisih di luar toleransi numerik.")
