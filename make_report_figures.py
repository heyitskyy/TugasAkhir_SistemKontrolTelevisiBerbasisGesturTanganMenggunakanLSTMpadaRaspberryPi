import os, json

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "result", "laporan_figures")
RES = os.path.join(ROOT, "result", "baseline_laptop")
MANIFEST = os.path.join(ROOT, "dataset_laptop", "snapshot_750", "dataset_manifest_laptop.csv")

os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"figure.dpi": 200, "font.size": 10, "axes.titlesize": 11,
                     "axes.spines.top": False, "axes.spines.right": False})

BLUE = "#4C72B0"
RED = "#C44E52"
GREEN = "#55A868"
ORANGE = "#DD8452"
GRAY = "#8C8C8C"


def load(name):
    with open(os.path.join(RES, name)) as f:
        return json.load(f)


def label_bars(ax, bars, fmt="{:.0f}", dy=2):
    for b in bars:
        h = b.get_height()
        ax.annotate(fmt.format(h), (b.get_x() + b.get_width() / 2, h),
                    ha="center", va="bottom", xytext=(0, dy),
                    textcoords="offset points", fontsize=8)


def fig_distribusi_kelas(manifest):
    counts = manifest.groupby("label").size().sort_index()
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    bars = ax.bar(range(len(counts)), counts.values, color=BLUE, width=0.6)
    ax.set_xticks(range(len(counts)))
    ax.set_xticklabels(counts.index, rotation=20, ha="right")
    ax.set_ylabel("Jumlah sekuens")
    ax.set_title(f"Distribusi sekuens per kelas gestur (total {counts.sum()})")
    ax.set_ylim(0, counts.max() * 1.15)
    ax.grid(axis="y", alpha=0.3)
    label_bars(ax, bars)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "01_distribusi_per_kelas.png"), bbox_inches="tight")
    plt.close(fig)


def fig_distribusi_subjek(manifest):
    counts = manifest.groupby("subject").size().sort_values(ascending=False)
    colors = [RED if c == counts.idxmax() else BLUE for c in counts.index]
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    bars = ax.bar(counts.index, counts.values, color=colors, width=0.6)
    ax.set_ylabel("Jumlah sekuens")
    ax.set_title("Distribusi sekuens per subjek (ketimpangan 73% satu subjek)")
    ax.set_ylim(0, counts.max() * 1.15)
    ax.grid(axis="y", alpha=0.3)
    label_bars(ax, bars)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "02_distribusi_per_subjek.png"), bbox_inches="tight")
    plt.close(fig)


def fig_distribusi_kondisi(manifest):
    cols = ["distance_m", "lighting", "hand", "posture", "speed"]
    titles = ["Jarak (m)", "Pencahayaan", "Tangan", "Posisi", "Kecepatan"]
    fig, axes = plt.subplots(2, 3, figsize=(11, 6))
    for ax, col, t in zip(axes.flat, cols, titles):
        counts = manifest.groupby(col).size()
        bars = ax.bar([str(i) for i in counts.index], counts.values, color=BLUE, width=0.55)
        ax.set_title(t)
        ax.set_ylim(0, counts.max() * 1.2)
        ax.grid(axis="y", alpha=0.3)
        label_bars(ax, bars)
    axes.flat[5].axis("off")
    axes.flat[5].text(0.02, 0.7, "Kondisi kosong:\n- Jarak 3.0 m: 0\n- Cahaya Terang: 0\n- Kecepatan Lambat: 0",
                      fontsize=10, va="top",
                      bbox=dict(boxstyle="round", facecolor="#FDF2E9", edgecolor=ORANGE))
    fig.suptitle("Distribusi kondisi metadata pengambilan data", fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(os.path.join(OUT, "03_distribusi_kondisi.png"), bbox_inches="tight")
    plt.close(fig)


def fig_kurva_training(aug):
    h = aug["history"]
    eps = range(1, len(h["loss"]) + 1)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    best_ep = int(np.argmax(h["val_accuracy"])) + 1

    axes[0].plot(eps, h["accuracy"], color=BLUE, label="Train")
    axes[0].plot(eps, h["val_accuracy"], color=ORANGE, label="Validasi")
    axes[0].axvline(best_ep, color=GRAY, ls="--", lw=1, alpha=0.7)
    axes[0].set_xlabel("Epoch"); axes[0].set_ylabel("Akurasi")
    axes[0].set_ylim(0, 1.05)
    axes[0].grid(alpha=0.3)
    axes[0].legend(loc="lower right")
    axes[0].set_title(f"Akurasi — epoch terbaik: {best_ep}")

    axes[1].plot(eps, h["loss"], color=BLUE, label="Train")
    axes[1].plot(eps, h["val_loss"], color=ORANGE, label="Validasi")
    axes[1].set_xlabel("Epoch"); axes[1].set_ylabel("Loss")
    axes[1].grid(alpha=0.3)
    axes[1].legend(loc="upper right")
    axes[1].set_title("Loss (categorical cross-entropy)")

    fig.suptitle("Kurva training konfigurasi akhir (AugMid, subject-wise split)", fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(os.path.join(OUT, "04_kurva_training_augmid.png"), bbox_inches="tight")
    plt.close(fig)


def fig_confusion(aug, fname, title):
    cm = np.array(aug["confusion_matrix"])
    order = aug["label_order"]
    fig, ax = plt.subplots(figsize=(6.8, 5.6))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(len(order))); ax.set_yticks(range(len(order)))
    ax.set_xticklabels(order, rotation=30, ha="right")
    ax.set_yticklabels(order)
    thresh = cm.max() / 2 if cm.max() > 0 else 0.5
    for i in range(len(order)):
        for j in range(len(order)):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center", fontsize=11,
                    color="white" if cm[i, j] > thresh else "black")
    ax.set_xlabel("Prediksi"); ax.set_ylabel("Kelas sebenarnya")
    ax.set_title(title)
    fig.colorbar(im, ax=ax, shrink=0.85, label="Jumlah sekuens")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, fname), bbox_inches="tight")
    plt.close(fig)


def fig_per_kelas(aug):
    order = aug["label_order"]
    rep = aug["classification_report"]
    metrics = ["precision", "recall", "f1-score"]
    names = ["Presisi", "Recall", "F1"]
    colors = [BLUE, ORANGE, GREEN]
    x = np.arange(len(order))
    w = 0.26
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for k, (m, nm, c) in enumerate(zip(metrics, names, colors)):
        vals = [rep[o][m] for o in order]
        bars = ax.bar(x + (k - 1) * w, vals, w, label=nm, color=c)
        label_bars(ax, bars, fmt="{:.2f}")
    ax.set_xticks(x); ax.set_xticklabels(order, rotation=20, ha="right")
    ax.set_ylim(0, 1.13); ax.set_ylabel("Skor")
    ax.axhline(0.8, color=GRAY, ls="--", lw=1)
    ax.annotate("target recall >= 0.8", (0.99, 0.81), ha="right", fontsize=8, color=GRAY)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(loc="lower left", ncols=3)
    ax.set_title(f"Presisi / Recall / F1 per kelas (AugMid, test subjek tak dikenal)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "06_per_kelas_augmid.png"), bbox_inches="tight")
    plt.close(fig)


def fig_loso(loso):
    names = list(loso.keys())
    accs = [loso[n]["acc"] * 100 for n in names]
    ns = [loso[n]["n_test"] for n in names]
    avg = float(np.mean(accs))
    colors = [RED if a < 60 else (ORANGE if a < 85 else GREEN) for a in accs]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    bars = ax.bar([f"{n}\n(n={m})" for n, m in zip(names, ns)], accs, color=colors, width=0.55)
    ax.axhline(avg, color=GRAY, ls="--", lw=1)
    ax.annotate(f"rata-rata {avg:.1f}%", (0.02, avg + 1.5), fontsize=9, color=GRAY)
    ax.set_ylabel("Akurasi (%)")
    ax.set_ylim(0, 108)
    ax.grid(axis="y", alpha=0.3)
    label_bars(ax, bars, fmt="{:.1f}")
    ax.set_title("Akurasi Leave-One-Subject-Out per subjek di-holdout\n(model tak pernah melihat subjek tsb)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "07_loso_akurasi.png"), bbox_inches="tight")
    plt.close(fig)


def fig_perbandingan(baseline, subjectsplit, control, aug, augmid):
    labels = [
        "Random 80/20\n(referensi — bocor)",
        "Subject-split\n(checkpoint bocor)",
        "Control\n(bersih, tanpa aug)",
        "Aug agresif\n(underfit)",
        "AugMid\n(DIPILIH)",
    ]
    accs = [baseline["test_accuracy"] * 100, subjectsplit["test_accuracy"] * 100,
           control["test_accuracy"] * 100, aug["test_accuracy"] * 100,
           augmid["test_accuracy"] * 100]
    colors = [GRAY, GRAY, BLUE, BLUE, GREEN]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    bars = ax.bar(labels, accs, color=colors, width=0.6)
    ax.axhline(90, color=RED, ls="--", lw=1.4)
    ax.annotate("Target skripsi 90%", (4.45, 91), ha="right", fontsize=9, color=RED)
    ax.set_ylabel("Akurasi test (%)")
    ax.set_ylim(0, 108)
    ax.grid(axis="y", alpha=0.3)
    label_bars(ax, bars, fmt="{:.1f}")
    ax.set_title("Perbandingan protokol evaluasi & konfigurasi anti-overfitting\n(test = subjek tak dikenal kecuali random split)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "08_perbandingan_varian.png"), bbox_inches="tight")
    plt.close(fig)


def fig_per_kondisi(baseline):
    per = baseline["per_condition"]
    cols = ["subject", "distance_m", "lighting", "hand", "posture", "speed"]
    titles = ["Subjek", "Jarak (m)", "Pencahayaan", "Tangan", "Posisi", "Kecepatan"]
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.4))
    for ax, col, t in zip(axes.flat, cols, titles):
        vals = per.get(col, {})
        if not vals:
            ax.set_title(t); ax.text(0.5, 0.5, "n/a", ha="center"); continue
        items = sorted(vals.items(), key=lambda kv: -kv[1]["n"])
        names = [f"{k}\n(n={d['n']})" for k, d in items]
        accs = [d["acc"] * 100 for _, d in items]
        colors = [RED if a < 85 else BLUE for a in accs]
        bars = ax.bar(names, accs, color=colors, width=0.55)
        ax.set_title(t)
        ax.set_ylim(0, 115)
        ax.grid(axis="y", alpha=0.3)
        label_bars(ax, bars, fmt="{:.0f}")
        ax.tick_params(axis="x", labelsize=7)
    fig.suptitle("Akurasi per kondisi metadata (test set random split, baseline)", fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(os.path.join(OUT, "09_akurasi_per_kondisi.png"), bbox_inches="tight")
    plt.close(fig)


def main():
    manifest = pd.read_csv(MANIFEST)
    baseline = load("metrics_baseline.json")
    subjectsplit = load("metrics_subjectsplit.json")
    loso = load("metrics_loso.json")
    control = load("metrics_control.json")
    aug = load("metrics_aug.json")
    augmid = load("metrics_augmid.json")

    fig_distribusi_kelas(manifest)
    fig_distribusi_subjek(manifest)
    fig_distribusi_kondisi(manifest)
    fig_kurva_training(augmid)
    fig_confusion(augmid, "05_confusion_matrix_augmid.png",
                  f"Confusion matrix — AugMid, subject-wise split\n"
                  f"(test: {', '.join(augmid['test_subjects'])}, akurasi {augmid['test_accuracy']*100:.0f}%)")
    fig_confusion(subjectsplit, "05b_confusion_matrix_subjeksplit.png",
                  f"Confusion matrix — subject-wise split, model asli\n"
                  f"(akurasi {subjectsplit['test_accuracy']*100:.0f}%, checkpoint memantau test — bocor halus)")
    fig_per_kelas(augmid)
    fig_loso(loso)
    fig_perbandingan(baseline, subjectsplit, control, aug, augmid)
    fig_per_kondisi(baseline)

    for f in sorted(os.listdir(OUT)):
        print("OK:", os.path.join(OUT, f))


if __name__ == "__main__":
    main()
