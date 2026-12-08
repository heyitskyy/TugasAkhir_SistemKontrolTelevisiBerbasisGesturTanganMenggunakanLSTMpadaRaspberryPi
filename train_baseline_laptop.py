import os, sys, json, pickle, random

os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

import numpy as np
import pandas as pd
import tensorflow as tf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import confusion_matrix, classification_report, ConfusionMatrixDisplay
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, Input
from tensorflow.keras.regularizers import l2
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint

SEED = 42
random.seed(SEED)
np.random.seed(SEED)
tf.keras.utils.set_random_seed(SEED)

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_CSV = os.path.join(ROOT, "dataset_laptop", "dataset_features_laptop.csv")
META_CSV = os.path.join(ROOT, "dataset_laptop", "snapshot_750", "dataset_features_metadata_laptop.csv")
MODEL_DIR = os.path.join(ROOT, "model", "baseline_laptop")
RESULT_DIR = os.path.join(ROOT, "result", "baseline_laptop")
SEQ_LEN = 30
EPOCHS = 150
EPOCHS_LOSO = 120
BATCH = 16
META_COLS = ["subject", "distance_m", "lighting", "hand", "posture", "speed"]

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)


def build_sequences():
    df = pd.read_csv(DATA_CSV)
    exclude = ["sequence_id", "frame_id", "label"]
    feature_cols = [c for c in df.columns if c not in exclude]
    X, y, seq_ids = [], [], []
    for seq_id, g in df.groupby("sequence_id"):
        g = g.sort_values("frame_id")
        if len(g) == SEQ_LEN:
            X.append(g[feature_cols].values.astype(np.float32))
            y.append(g["label"].iloc[0])
            seq_ids.append(seq_id)
    return np.array(X), np.array(y), np.array(seq_ids), feature_cols


def load_meta():
    m = pd.read_csv(META_CSV)
    meta = m.drop_duplicates(subset=["sequence_id"]).set_index("sequence_id")
    return meta[META_COLS + ["label"]]


def make_model(timesteps, num_features, num_classes):
    return Sequential([
        Input(shape=(timesteps, num_features)),
        LSTM(64, return_sequences=True, unroll=True),
        Dropout(0.3),
        LSTM(32, unroll=True),
        Dropout(0.3),
        Dense(32, activation="relu"),
        Dropout(0.2),
        Dense(num_classes, activation="softmax"),
    ])


def fit_scaler(X, idx, num_features):
    scaler = StandardScaler()
    scaler.fit(X[idx].reshape(-1, num_features))
    return scaler


def make_model_reg(timesteps, num_features, num_classes):
    return Sequential([
        Input(shape=(timesteps, num_features)),
        LSTM(32, return_sequences=True, unroll=True, kernel_regularizer=l2(1e-4)),
        Dropout(0.5),
        LSTM(16, unroll=True, kernel_regularizer=l2(1e-4)),
        Dropout(0.5),
        Dense(16, activation="relu", kernel_regularizer=l2(1e-4)),
        Dropout(0.3),
        Dense(num_classes, activation="softmax"),
    ])


def make_model_mid(timesteps, num_features, num_classes):
    return Sequential([
        Input(shape=(timesteps, num_features)),
        LSTM(64, return_sequences=True, unroll=True, kernel_regularizer=l2(1e-4)),
        Dropout(0.4),
        LSTM(32, unroll=True, kernel_regularizer=l2(1e-4)),
        Dropout(0.4),
        Dense(32, activation="relu", kernel_regularizer=l2(1e-4)),
        Dropout(0.3),
        Dense(num_classes, activation="softmax"),
    ])


def augment_jitter(seq, rng, sigma=0.02):
    return seq + rng.normal(0.0, sigma, size=seq.shape).astype(np.float32)


def augment_timewarp(seq, rng, max_warp=0.2):
    n = seq.shape[0]
    factor = 1.0 + rng.uniform(-max_warp, max_warp)
    src = np.linspace(0.0, n - 1, num=int(round(n * factor)))
    src = np.clip(src, 0, n - 1)
    warped = np.stack([np.interp(src, np.arange(n), seq[:, c]) for c in range(seq.shape[1])], axis=1)
    idx = np.linspace(0, len(warped) - 1, num=n).astype(int)
    return warped[idx].astype(np.float32)


def augment_scale(seq, rng, low=0.95, high=1.05):
    return (seq * rng.uniform(low, high)).astype(np.float32)


def expand_with_augmentation(X, y_enc, copies=3, seed=SEED):
    rng = np.random.RandomState(seed)
    aug_X, aug_y = [list(X), list(y_enc)]
    for _ in range(copies):
        for i in range(len(X)):
            s = X[i]
            s = augment_timewarp(s, rng)
            s = augment_scale(s, rng)
            s = augment_jitter(s, rng)
            aug_X.append(s)
            aug_y.append(y_enc[i])
    return np.array(aug_X, np.float32), np.array(aug_y)


def run_baseline(X, y, seq_ids, feature_cols, label_encoder, meta):
    num_classes = len(label_encoder.classes_)
    y_enc = label_encoder.transform(y)
    idx = np.arange(len(y))
    train_idx, test_idx = train_test_split(
        idx, test_size=0.2, random_state=SEED, stratify=y_enc
    )
    num_features = X.shape[2]
    scaler = fit_scaler(X, train_idx, num_features)

    def scale(a):
        n = a.shape[0]
        return scaler.transform(a.reshape(-1, num_features)).reshape(n, SEQ_LEN, num_features)

    X_train, X_test = scale(X[train_idx]), scale(X[test_idx])
    y_train = tf.keras.utils.to_categorical(y_enc[train_idx], num_classes)
    y_test = tf.keras.utils.to_categorical(y_enc[test_idx], num_classes)

    model = make_model(SEQ_LEN, num_features, num_classes)
    model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])

    ckpt = ModelCheckpoint(
        os.path.join(MODEL_DIR, "best_lstm_model.keras"),
        monitor="val_accuracy", save_best_only=True, mode="max", verbose=0
    )
    stop = EarlyStopping(monitor="val_loss", patience=20, restore_best_weights=True)

    print(f"[BASELINE] train={X_train.shape} test={X_test.shape}")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=EPOCHS, batch_size=BATCH,
        callbacks=[ckpt, stop], verbose=2
    )

    loss, acc = model.evaluate(X_test, y_test, verbose=0)
    y_pred = np.argmax(model.predict(X_test, verbose=0), axis=1)
    y_true = y_enc[test_idx]

    report = classification_report(
        y_true, y_pred, target_names=label_encoder.classes_, output_dict=True, zero_division=0
    )
    print(classification_report(y_true, y_pred, target_names=label_encoder.classes_, zero_division=0))

    cm = confusion_matrix(y_true, y_pred)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=label_encoder.classes_)
    disp.plot(cmap="Blues", xticks_rotation=45)
    plt.title("Baseline Laptop 750 - Confusion Matrix")
    plt.tight_layout()
    plt.savefig(os.path.join(RESULT_DIR, "confusion_matrix.png"), bbox_inches="tight")
    plt.close()

    plt.figure()
    plt.plot(history.history["accuracy"], label="Train Acc")
    plt.plot(history.history["val_accuracy"], label="Val Acc")
    plt.xlabel("Epoch"); plt.ylabel("Accuracy"); plt.legend(); plt.grid(True)
    plt.savefig(os.path.join(RESULT_DIR, "accuracy_plot.png"), bbox_inches="tight")
    plt.close()
    plt.figure()
    plt.plot(history.history["loss"], label="Train Loss")
    plt.plot(history.history["val_loss"], label="Val Loss")
    plt.xlabel("Epoch"); plt.ylabel("Loss"); plt.legend(); plt.grid(True)
    plt.savefig(os.path.join(RESULT_DIR, "loss_plot.png"), bbox_inches="tight")
    plt.close()

    per_cond = {}
    test_seq = seq_ids[test_idx]
    test_meta = meta.loc[test_seq]
    for col in META_COLS:
        per_cond[col] = {}
        for val, grp in test_meta.groupby(col):
            positions = np.where(test_meta[col] == val)[0]
            if len(positions) == 0:
                continue
            correct = np.mean(y_pred[positions] == y_true[positions])
            per_cond[col][str(val)] = {"n": int(len(positions)), "acc": round(float(correct), 4)}

    model.save(os.path.join(MODEL_DIR, "final_lstm_model.keras"))
    with open(os.path.join(MODEL_DIR, "scaler.pkl"), "wb") as f:
        pickle.dump(scaler, f)
    with open(os.path.join(MODEL_DIR, "label_encoder.pkl"), "wb") as f:
        pickle.dump(label_encoder, f)
    with open(os.path.join(MODEL_DIR, "labels.txt"), "w") as f:
        f.write("\n".join(label_encoder.classes_))

    metrics = {
        "n_sequences": int(len(y)),
        "n_train": int(len(train_idx)),
        "n_test": int(len(test_idx)),
        "test_accuracy": round(float(acc), 4),
        "epochs_ran": int(len(history.history["loss"])),
        "classification_report": report,
        "confusion_matrix": cm.tolist(),
        "label_order": list(label_encoder.classes_),
        "per_subject": per_subject,
        "history": {
            "accuracy": [round(float(v), 4) for v in history.history["accuracy"]],
            "val_accuracy": [round(float(v), 4) for v in history.history["val_accuracy"]],
            "loss": [round(float(v), 4) for v in history.history["loss"]],
            "val_loss": [round(float(v), 4) for v in history.history["val_loss"]],
        },
    }
    with open(os.path.join(RESULT_DIR, "metrics_baseline.json"), "w") as f:
        json.dump(metrics, f, indent=2)
    print(f"[BASELINE] DONE test_acc={acc:.4f} epochs={len(history.history['loss'])}")


def run_loso(X, y, seq_ids, feature_cols, label_encoder, meta):
    num_classes = len(label_encoder.classes_)
    y_enc = label_encoder.transform(y)
    num_features = X.shape[2]
    subjects = sorted(meta["subject"].unique())
    subj_arr = meta.loc[seq_ids, "subject"].values
    results = {}

    for s in subjects:
        train_idx = np.where(subj_arr != s)[0]
        test_idx = np.where(subj_arr == s)[0]
        scaler = fit_scaler(X, train_idx, num_features)

        def scale(a):
            n = a.shape[0]
            return scaler.transform(a.reshape(-1, num_features)).reshape(n, SEQ_LEN, num_features)

        X_train, X_test = scale(X[train_idx]), scale(X[test_idx])
        y_train = tf.keras.utils.to_categorical(y_enc[train_idx], num_classes)
        y_test = tf.keras.utils.to_categorical(y_enc[test_idx], num_classes)

        model = make_model(SEQ_LEN, num_features, num_classes)
        model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
        stop = EarlyStopping(monitor="val_loss", patience=15, restore_best_weights=True)

        print(f"[LOSO] subject={s} train={X_train.shape} test={X_test.shape}")
        model.fit(
            X_train, y_train,
            validation_data=(X_test, y_test),
            epochs=EPOCHS_LOSO, batch_size=BATCH,
            callbacks=[stop], verbose=0
        )
        loss, acc = model.evaluate(X_test, y_test, verbose=0)
        y_pred = np.argmax(model.predict(X_test, verbose=0), axis=1)
        y_true = y_enc[test_idx]
        per_class = {}
        for ci, cname in enumerate(label_encoder.classes_):
            m = y_true == ci
            if m.sum() > 0:
                per_class[cname] = {"n": int(m.sum()), "acc": round(float(np.mean(y_pred[m] == ci)), 4)}
        results[s] = {
            "n_test": int(len(test_idx)),
            "acc": round(float(acc), 4),
            "per_class": per_class,
        }
        print(f"[LOSO] subject={s} acc={acc:.4f}")

    with open(os.path.join(RESULT_DIR, "metrics_loso.json"), "w") as f:
        json.dump(results, f, indent=2)
    print("[LOSO] DONE")


def run_subjectsplit(X, y, seq_ids, feature_cols, label_encoder, meta, test_subjects=None):
    num_classes = len(label_encoder.classes_)
    y_enc = label_encoder.transform(y)
    num_features = X.shape[2]
    subj_arr = meta.loc[seq_ids, "subject"].values
    dominant = pd.Series(subj_arr).value_counts().idxmax()

    if not test_subjects:
        rng = random.Random(SEED)
        others = sorted(set(subj_arr) - {dominant})
        test_subjects = rng.sample(others, 2)
    train_subjects = sorted(set(subj_arr) - set(test_subjects))
    print(f"[SUBJSPLIT] train subjects: {train_subjects}")
    print(f"[SUBJSPLIT] test subjects : {sorted(test_subjects)}")

    test_mask = np.isin(subj_arr, list(test_subjects))
    train_idx = np.where(~test_mask)[0]
    test_idx = np.where(test_mask)[0]

    scaler = fit_scaler(X, train_idx, num_features)

    def scale(a):
        n = a.shape[0]
        return scaler.transform(a.reshape(-1, num_features)).reshape(n, SEQ_LEN, num_features)

    X_train, X_test = scale(X[train_idx]), scale(X[test_idx])
    y_train = tf.keras.utils.to_categorical(y_enc[train_idx], num_classes)
    y_test = tf.keras.utils.to_categorical(y_enc[test_idx], num_classes)

    model = make_model(SEQ_LEN, num_features, num_classes)
    model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])

    ckpt = ModelCheckpoint(
        os.path.join(MODEL_DIR, "best_subject_split.keras"),
        monitor="val_accuracy", save_best_only=True, mode="max", verbose=0
    )
    stop = EarlyStopping(monitor="val_loss", patience=20, restore_best_weights=True)

    print(f"[SUBJSPLIT] train={X_train.shape} test={X_test.shape}")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=EPOCHS, batch_size=BATCH,
        callbacks=[ckpt, stop], verbose=2
    )

    loss, acc = model.evaluate(X_test, y_test, verbose=0)
    y_pred = np.argmax(model.predict(X_test, verbose=0), axis=1)
    y_true = y_enc[test_idx]

    report = classification_report(
        y_true, y_pred, target_names=label_encoder.classes_, output_dict=True, zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred)

    per_subject = {}
    for s in test_subjects:
        m = subj_arr[test_idx] == s
        per_subject[s] = {
            "n": int(m.sum()),
            "acc": round(float(np.mean(y_pred[m] == y_true[m])), 4),
        }

    with open(os.path.join(MODEL_DIR, "scaler_subject_split.pkl"), "wb") as f:
        pickle.dump(scaler, f)

    metrics = {
        "train_subjects": train_subjects,
        "test_subjects": sorted(test_subjects),
        "n_train": int(len(train_idx)),
        "n_test": int(len(test_idx)),
        "test_accuracy": round(float(acc), 4),
        "epochs_ran": int(len(history.history["loss"])),
        "classification_report": report,
        "confusion_matrix": cm.tolist(),
        "label_order": list(label_encoder.classes_),
        "per_subject": per_subject,
    }
    with open(os.path.join(RESULT_DIR, "metrics_subjectsplit.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    order = list(label_encoder.classes_)
    lines = []
    lines.append("# Evaluasi Subject-Wise Split — sesuai arahan dosen")
    lines.append("")
    lines.append(f"Train subjects: {', '.join(train_subjects)} ({len(train_idx)} sekuens)")
    lines.append(f"Test subjects : {', '.join(sorted(test_subjects))} ({len(test_idx)} sekuens, "
                 f"tidak pernah dilihat model)")
    lines.append("")
    lines.append(f"**Akurasi test (subject-wise): {acc*100:.2f}%**")
    lines.append("")
    lines.append("## Per Kelas")
    lines.append("")
    lines.append("| Kelas | Precision | Recall | F1 | Support |")
    lines.append("|---|---|---|---|---|")
    for c in order:
        r = report[c]
        lines.append(f"| {c} | {r['precision']:.3f} | {r['recall']:.3f} | {r['f1-score']:.3f} | {int(r['support'])} |")
    lines.append("")
    lines.append("## Confusion Matrix (baris = asli, kolom = prediksi)")
    lines.append("")
    lines.append("| | " + " | ".join(order) + " |")
    lines.append("|---" * (len(order) + 1) + "|")
    for i, row in enumerate(cm.tolist()):
        lines.append(f"| **{order[i]}** | " + " | ".join(str(v) for v in row) + " |")
    lines.append("")
    lines.append("## Per Subjek Test")
    lines.append("")
    lines.append("| Subjek | n | Akurasi |")
    lines.append("|---|---|---|")
    for s, d in per_subject.items():
        lines.append(f"| {s} | {d['n']} | {d['acc']*100:.1f}% |")
    lines.append("")

    with open(os.path.join(RESULT_DIR, "REPORT_SUBJECT_SPLIT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[SUBJSPLIT] DONE test_acc={acc:.4f}")
    print("[SUBJSPLIT] laporan:", os.path.join(RESULT_DIR, "REPORT_SUBJECT_SPLIT.md"))


def run_aug(X, y, seq_ids, feature_cols, label_encoder, meta, test_subjects=None,
            tag="aug", model_kind="reg", copies=3, patience=12, title=None):
    num_classes = len(label_encoder.classes_)
    y_enc = label_encoder.transform(y)
    num_features = X.shape[2]
    subj_arr = meta.loc[seq_ids, "subject"].values
    dominant = pd.Series(subj_arr).value_counts().idxmax()

    if not test_subjects:
        rng = random.Random(SEED)
        others = sorted(set(subj_arr) - {dominant})
        test_subjects = rng.sample(others, 2)
    train_subjects = sorted(set(subj_arr) - set(test_subjects))
    print(f"[{tag.upper()}] train subjects: {train_subjects}")
    print(f"[{tag.upper()}] test subjects : {sorted(test_subjects)}")

    test_mask = np.isin(subj_arr, list(test_subjects))
    trainval_idx = np.where(~test_mask)[0]
    test_idx = np.where(test_mask)[0]

    tr_idx, val_idx = train_test_split(
        trainval_idx, test_size=0.15, random_state=SEED, stratify=y_enc[trainval_idx]
    )

    scaler = fit_scaler(X, tr_idx, num_features)

    def scale(a):
        n = a.shape[0]
        return scaler.transform(a.reshape(-1, num_features)).reshape(n, SEQ_LEN, num_features)

    X_tr_raw, y_tr_raw = X[tr_idx], y_enc[tr_idx]
    if copies > 0:
        X_tr_aug, y_tr_aug = expand_with_augmentation(X_tr_raw, y_tr_raw, copies=copies)
    else:
        X_tr_aug, y_tr_aug = X_tr_raw, y_tr_raw
    print(f"[{tag.upper()}] train {len(tr_idx)} -> {len(X_tr_aug)} (aug copies={copies})")

    X_train = scale(X_tr_aug)
    X_val = scale(X[val_idx])
    X_test = scale(X[test_idx])
    y_train = tf.keras.utils.to_categorical(y_tr_aug, num_classes)
    y_val = tf.keras.utils.to_categorical(y_enc[val_idx], num_classes)
    y_test = tf.keras.utils.to_categorical(y_enc[test_idx], num_classes)

    builders = {"orig": make_model, "mid": make_model_mid, "reg": make_model_reg}
    model = builders[model_kind](SEQ_LEN, num_features, num_classes)
    model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])

    ckpt = ModelCheckpoint(
        os.path.join(MODEL_DIR, f"best_{tag}_subject_split.keras"),
        monitor="val_accuracy", save_best_only=True, mode="max", verbose=0
    )
    stop = EarlyStopping(monitor="val_loss", patience=patience, restore_best_weights=True)

    print(f"[{tag.upper()}] train={X_train.shape} val={X_val.shape} test={X_test.shape}")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=EPOCHS, batch_size=BATCH,
        callbacks=[ckpt, stop], verbose=2
    )

    train_acc = float(history.history["accuracy"][-1])
    val_acc = float(max(history.history["val_accuracy"]))
    loss, acc = model.evaluate(X_test, y_test, verbose=0)
    y_pred = np.argmax(model.predict(X_test, verbose=0), axis=1)
    y_true = y_enc[test_idx]

    report = classification_report(
        y_true, y_pred, target_names=label_encoder.classes_, output_dict=True, zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred)

    per_subject = {}
    for s in test_subjects:
        m = subj_arr[test_idx] == s
        per_subject[s] = {
            "n": int(m.sum()),
            "acc": round(float(np.mean(y_pred[m] == y_true[m])), 4),
        }

    with open(os.path.join(MODEL_DIR, f"scaler_{tag}_subject_split.pkl"), "wb") as f:
        pickle.dump(scaler, f)

    metrics = {
        "variant": tag,
        "model_kind": model_kind,
        "aug_copies": copies,
        "patience": patience,
        "train_subjects": train_subjects,
        "test_subjects": sorted(test_subjects),
        "n_train_raw": int(len(tr_idx)),
        "n_train_augmented": int(len(X_tr_aug)),
        "n_val": int(len(val_idx)),
        "n_test": int(len(test_idx)),
        "train_accuracy": round(train_acc, 4),
        "val_accuracy": round(val_acc, 4),
        "test_accuracy": round(float(acc), 4),
        "epochs_ran": int(len(history.history["loss"])),
        "classification_report": report,
        "confusion_matrix": cm.tolist(),
        "label_order": list(label_encoder.classes_),
        "per_subject": per_subject,
        "history": {
            "accuracy": [round(float(v), 4) for v in history.history["accuracy"]],
            "val_accuracy": [round(float(v), 4) for v in history.history["val_accuracy"]],
            "loss": [round(float(v), 4) for v in history.history["loss"]],
            "val_loss": [round(float(v), 4) for v in history.history["val_loss"]],
        },
    }
    with open(os.path.join(RESULT_DIR, f"metrics_{tag}.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    order = list(label_encoder.classes_)
    lines = []
    lines.append(f"# {title or tag} — Subject-Wise Split")
    lines.append("")
    lines.append(f"Model: `{model_kind}` | augmentasi copies: {copies} | early stopping patience: {patience}. "
                 "Validation diambil dari subjek train; test subjects tidak tersentuh.")
    lines.append("")
    lines.append(f"Train subjects: {', '.join(train_subjects)} "
                 f"({len(tr_idx)} seq raw -> {len(X_tr_aug)} augmented)")
    lines.append(f"Test subjects : {', '.join(sorted(test_subjects))} "
                 f"({len(test_idx)} seq, unseen)")
    lines.append("")
    lines.append(f"**Train acc: {train_acc*100:.2f}% | Val acc: {val_acc*100:.2f}% | "
                 f"Test acc (subject-wise): {acc*100:.2f}%**")
    lines.append("")
    lines.append("## Per Kelas (test)")
    lines.append("")
    lines.append("| Kelas | Precision | Recall | F1 | Support |")
    lines.append("|---|---|---|---|---|")
    for c in order:
        r = report[c]
        lines.append(f"| {c} | {r['precision']:.3f} | {r['recall']:.3f} | {r['f1-score']:.3f} | {int(r['support'])} |")
    lines.append("")
    lines.append("## Confusion Matrix (baris = asli, kolom = prediksi)")
    lines.append("")
    lines.append("| | " + " | ".join(order) + " |")
    lines.append("|---" * (len(order) + 1) + "|")
    for i, row in enumerate(cm.tolist()):
        lines.append(f"| **{order[i]}** | " + " | ".join(str(v) for v in row) + " |")
    lines.append("")
    lines.append("## Per Subjek Test")
    lines.append("")
    lines.append("| Subjek | n | Akurasi |")
    lines.append("|---|---|---|")
    for s, d in per_subject.items():
        lines.append(f"| {s} | {d['n']} | {d['acc']*100:.1f}% |")
    lines.append("")

    report_path = os.path.join(RESULT_DIR, f"REPORT_{tag.upper()}.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[{tag.upper()}] DONE train={train_acc:.4f} val={val_acc:.4f} test={acc:.4f}")
    print(f"[{tag.upper()}] laporan:", report_path)


def run_report(label_encoder):
    with open(os.path.join(RESULT_DIR, "metrics_baseline.json")) as f:
        b = json.load(f)
    loso_path = os.path.join(RESULT_DIR, "metrics_loso.json")
    loso = None
    if os.path.exists(loso_path):
        with open(loso_path) as f:
            loso = json.load(f)

    lines = []
    lines.append("# Laporan Diagnostik — Baseline Laptop 750 Sekuens (FASE 1 PRD)")
    lines.append("")
    lines.append(f"Total sekuens: {b['n_sequences']} (train {b['n_train']} / test {b['n_test']}), "
                 f"epoch berjalan: {b['epochs_ran']}")
    lines.append("")
    lines.append(f"**Akurasi test (80/20 stratified): {b['test_accuracy']*100:.2f}%**")
    lines.append("")
    lines.append("## Per Kelas (test set)")
    lines.append("")
    lines.append("| Kelas | Precision | Recall | F1 | Support |")
    lines.append("|---|---|---|---|---|")
    for c in b["label_order"]:
        r = b["classification_report"][c]
        lines.append(f"| {c} | {r['precision']:.3f} | {r['recall']:.3f} | {r['f1-score']:.3f} | {int(r['support'])} |")
    lines.append("")
    lines.append("## Confusion Matrix (baris = asli, kolom = prediksi)")
    lines.append("")
    order = b["label_order"]
    header = "| | " + " | ".join(order) + " |"
    sep = "|---" * (len(order) + 1) + "|"
    lines.append(header)
    lines.append(sep)
    for i, row in enumerate(b["confusion_matrix"]):
        lines.append(f"| **{order[i]}** | " + " | ".join(str(v) for v in row) + " |")
    lines.append("")

    lines.append("## Akurasi per Kondisi Metadata (test set)")
    lines.append("")
    for col, vals in b["per_condition"].items():
        lines.append(f"### {col}")
        lines.append("")
        lines.append("| Nilai | n | Akurasi |")
        lines.append("|---|---|---|")
        for val, d in sorted(vals.items(), key=lambda kv: -kv[1]["n"]):
            lines.append(f"| {val} | {d['n']} | {d['acc']*100:.1f}% |")
        lines.append("")

    if loso:
        lines.append("## Leave-One-Subject-Out (LOSO)")
        lines.append("")
        lines.append("| Subjek di-holdout | n test | Akurasi |")
        lines.append("|---|---|---|")
        for s, d in loso.items():
            lines.append(f"| {s} | {d['n_test']} | {d['acc']*100:.1f}% |")
        avg = np.mean([d["acc"] for d in loso.values()])
        lines.append("")
        lines.append(f"Rata-rata LOSO: **{avg*100:.2f}%** vs akurasi test {b['test_accuracy']*100:.2f}% "
                     f"(gap = {(b['test_accuracy']-avg)*100:.2f} pp)")
        lines.append("")

    lines.append("## Temuan & Prioritas FASE 2")
    lines.append("")
    weak = []
    for col, vals in b["per_condition"].items():
        for val, d in vals.items():
            if d["n"] >= 8 and d["acc"] < 0.85:
                weak.append(f"- `{col}={val}`: akurasi {d['acc']*100:.1f}% (n={d['n']})")
    if weak:
        lines.append("**Kondisi lemah di test set (akurasi < 85%):**")
        lines.extend(weak)
    else:
        lines.append("Tidak ada kondisi dengan akurasi < 85% di test set.")
    lines.append("")
    per_class_weak = [
        f"- `{c}`: recall {b['classification_report'][c]['recall']:.3f}"
        for c in b["label_order"]
        if b["classification_report"][c]["recall"] < 0.85
    ]
    if per_class_weak:
        lines.append("**Kelas dengan recall < 85%:**")
        lines.extend(per_class_weak)
    else:
        lines.append("Semua kelas recall >= 85%.")
    lines.append("")
    if loso:
        worst = min(loso.items(), key=lambda kv: kv[1]["acc"])
        lines.append(f"**Subjek tersulit (LOSO):** {worst[0]} "
                     f"({worst[1]['acc']*100:.1f}%) -> prioritas tambah data subjek baru.")
        lines.append("")

    with open(os.path.join(RESULT_DIR, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("[REPORT] tersimpan di", os.path.join(RESULT_DIR, "REPORT.md"))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    X, y, seq_ids, feature_cols = build_sequences()
    meta = load_meta()
    label_encoder = LabelEncoder()
    label_encoder.fit(y)
    print(f"X={X.shape} fitur={len(feature_cols)} sekuens={len(y)}")

    if mode in ("baseline", "all"):
        run_baseline(X, y, seq_ids, feature_cols, label_encoder, meta)
    if mode in ("loso", "all"):
        run_loso(X, y, seq_ids, feature_cols, label_encoder, meta)
    if mode in ("subjectsplit", "all"):
        override = sys.argv[2] if len(sys.argv) > 2 else None
        test_subjects = override.split(",") if override else None
        run_subjectsplit(X, y, seq_ids, feature_cols, label_encoder, meta, test_subjects)
    variant_cfg = {
        "aug": dict(model_kind="reg", copies=3, patience=12,
                    title="Anti-Overfitting Agresif (LSTM 32->16, dropout 0.5, L2, aug x4)"),
        "control": dict(model_kind="orig", copies=0, patience=20,
                        title="Control (model asli, tanpa aug, validasi bersih)"),
        "augmid": dict(model_kind="mid", copies=1, patience=15,
                       title="Anti-Overfitting Moderat (LSTM 64->32, dropout 0.4, L2, aug x2)"),
    }
    if mode in variant_cfg:
        override = sys.argv[2] if len(sys.argv) > 2 else None
        test_subjects = override.split(",") if override else None
        run_aug(X, y, seq_ids, feature_cols, label_encoder, meta, test_subjects,
                tag=mode, **variant_cfg[mode])
    if mode in ("report", "all"):
        run_report(label_encoder)


if __name__ == "__main__":
    main()
