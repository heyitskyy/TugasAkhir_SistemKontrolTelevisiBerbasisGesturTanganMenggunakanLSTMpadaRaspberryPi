import os
import shutil
import pickle

os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

import numpy as np
import tensorflow as tf

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC_MODEL = os.path.join(ROOT, "model", "baseline_laptop", "best_augmid_subject_split.keras")
SRC_SCALER = os.path.join(ROOT, "model", "baseline_laptop", "scaler_augmid_subject_split.pkl")
SRC_LABELS = os.path.join(ROOT, "model", "baseline_laptop", "labels.txt")

DEPLOY_DIR = os.path.join(ROOT, "model", "deploy_augmid")
OUT_TFLITE = os.path.join(DEPLOY_DIR, "gesture_lstm.tflite")
OUT_SCALER = os.path.join(DEPLOY_DIR, "scaler.pkl")
OUT_LABELS = os.path.join(DEPLOY_DIR, "labels.txt")

os.makedirs(DEPLOY_DIR, exist_ok=True)

print("Memuat model Keras:", SRC_MODEL)
model = tf.keras.models.load_model(SRC_MODEL)
print("Input shape :", model.input_shape)
print("Output shape:", model.output_shape)

converter = tf.lite.TFLiteConverter.from_keras_model(model)
try:
    tflite_model = converter.convert()
    print("Konversi: TFLITE_BUILTINS (default) berhasil")
except Exception as exc:
    print("Default gagal, fallback SELECT_TF_OPS:", exc)
    converter.target_spec.supported_ops = [
        tf.lite.OpsSet.TFLITE_BUILTINS,
        tf.lite.OpsSet.SELECT_TF_OPS,
    ]
    tflite_model = converter.convert()
    print("Konversi: TFLITE_BUILTINS + SELECT_TF_OPS berhasil")

with open(OUT_TFLITE, "wb") as f:
    f.write(tflite_model)

shutil.copyfile(SRC_SCALER, OUT_SCALER)
shutil.copyfile(SRC_LABELS, OUT_LABELS)

interpreter = tf.lite.Interpreter(model_path=OUT_TFLITE)
interpreter.allocate_tensors()
inp = interpreter.get_input_details()[0]
out = interpreter.get_output_details()[0]

print()
print("=== HASIL EXPORT ===")
print("TFLite  :", OUT_TFLITE, f"({os.path.getsize(OUT_TFLITE)/1024:.1f} KB)")
print("Scaler  :", OUT_SCALER)
print("Labels  :", OUT_LABELS)
print("Input  details:", inp["shape"], inp["dtype"])
print("Output details:", out["shape"], out["dtype"])
with open(OUT_LABELS) as f:
    print("Label order  :", [l.strip() for l in f if l.strip()])
