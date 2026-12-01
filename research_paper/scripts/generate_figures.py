import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path("/app/applet")
ARTIFACTS = ROOT / "backend" / "artifacts"
OUT_DIR = ROOT / "research_paper" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

with open(ARTIFACTS / "dataset_summary.json") as f:
    dataset_summary = json.load(f)
with open(ARTIFACTS / "model_metrics.json") as f:
    model_metrics = json.load(f)
with open(ARTIFACTS / "model_comparison.json") as f:
    model_comparison = json.load(f)
with open(ARTIFACTS / "optimization_results.json") as f:
    opt_results = json.load(f)

plt.rcParams.update({
    "font.family": "DejaVu Serif",
    "font.size": 9,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.5,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

NAVY = "#1B365D"
BLUE = "#2B6CB0"
TEAL = "#0D9488"
AMBER = "#D97706"
CRIMSON = "#DC2626"
SLATE = "#475569"
LIGHT_BG = "#F8FAFC"


def save_fig(fig, name: str):
    fig.savefig(OUT_DIR / f"{name}.png", dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(OUT_DIR / f"{name}.pdf", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------
# Figure 1: System & Hyper-Heuristic Pipeline Architecture
# ---------------------------------------------------------
def make_fig1():
    fig, ax = plt.subplots(figsize=(10.6, 4.9))
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 4.9)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc="#EFF6FF", ec=BLUE, tc=NAVY):
        p = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.06,rounding_size=0.1",
            facecolor=fc, edgecolor=ec, linewidth=1.3
        )
        ax.add_patch(p)
        ax.text(x + w / 2, y + h - 0.14, title, ha="center", va="top",
                fontsize=8.1, fontweight="bold", color=tc)
        ax.text(x + w / 2, (y + (y + h - 0.36)) / 2, body, ha="center", va="center",
                fontsize=7.25, color="#1E293B", linespacing=1.28)

    def arrow(x1, y1, x2, y2, label="", dx=0.0, dy=0.0, color=SLATE):
        arr = FancyArrowPatch(
            (x1, y1), (x2, y2),
            arrowstyle="-|>,head_length=5,head_width=3",
            linewidth=1.25, color=color
        )
        ax.add_patch(arr)
        if label:
            mx, my = (x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy
            ax.text(mx, my, label, ha="center", va="center",
                    fontsize=7.2, color=color, fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.92))

    # Top row: Data & Feature Engineering
    box(0.18, 3.10, 2.20, 1.42,
        "1. Streaming Corpus",
        "8 CICIDS2017 CSV Files\n2,830,743 Raw Flows\n2,621,364 Cleaned Flows\n142,086 Stratified Working",
        fc="#F1F5F9", ec=SLATE)
    box(2.74, 3.10, 2.30, 1.42,
        "2. Leakage-Free Split",
        "Stratified 60 / 20 / 20\nTrain: 85,251 | Val: 28,417\nTest: 28,418 (Locked)\nTrain VarianceThreshold\n(78 -> 68 Features)",
        fc="#EFF6FF", ec=BLUE)
    box(5.40, 3.10, 2.25, 1.42,
        "3. Imbalance Weighting",
        "15 Target Categories\nInverse-Freq Balanced\nSample Weights w_i\n(No Synthetic SMOTE)\nSearch Subset: 20,415",
        fc="#ECFDF5", ec=TEAL)
    box(8.02, 3.10, 2.40, 1.42,
        "4. Baseline XGBoost",
        "multi:softprob (hist)\nlr=0.10, depth=6, T=100\nTest Acc: 99.16%\nTest Macro F1: 0.9313",
        fc="#FFFBEB", ec=AMBER)

    arrow(2.38, 3.81, 2.74, 3.81)
    arrow(5.04, 3.81, 5.40, 3.81)
    arrow(7.65, 3.81, 8.02, 3.81)

    # Bottom row: Hyper-Heuristic Search, Optimized Training, Evaluation, Deployment
    box(0.18, 0.35, 3.22, 1.82,
        "5. Selection Hyper-Heuristic (H1-H4)",
        "12 Iterations on X_search -> Val Macro F1\nH1: Learning Rate & L1/L2 Regularization\nH2: Tree Depth, Estimators & Pruning\nH3: Stochastic Row/Col Subsampling\nH4: Global 9-Param Perturbation\nVal Macro F1: 0.8858 -> 0.9054 (Iter 10, H1)",
        fc="#EEF2FF", ec="#4338CA", tc="#312E81")
    box(3.86, 0.35, 2.25, 1.82,
        "6. Final Optimized Model",
        "Full X_train (85,251)\nwith Best Theta* Params\nlr=0.20, depth=7, T=180\nmin_child=5, alpha=0.10\nlambda=2.00 (29.58 s)",
        fc="#EFF6FF", ec=BLUE)
    box(6.48, 0.35, 2.05, 1.82,
        "7. Locked Test Eval",
        "Untouched X_test (28,418)\nAcc: 99.19% (+0.035%)\nW-F1: 0.9920 (+0.0002)\nMacro F1: 0.9280\n47,408 flows/s",
        fc="#FEF2F2", ec=CRIMSON, tc="#991B1B")
    box(8.88, 0.35, 1.54, 1.82,
        "8. Web IDS",
        "FastAPI + React\nSerialized .pkl\nSingle & Batch\nCSV Inference",
        fc="#F0FDF4", ec="#15803D", tc="#14532D")

    # Connections between top & bottom
    arrow(3.89, 3.10, 1.75, 2.17, "X_search, X_val", dx=-0.12, dy=0.02, color="#4338CA")
    arrow(6.52, 3.10, 4.98, 2.17, "w_i, X_train", dx=0.0, dy=0.02, color=TEAL)
    arrow(3.28, 1.26, 3.86, 1.26, "Theta*", dx=0.0, dy=0.20, color="#4338CA")
    arrow(6.11, 1.26, 6.48, 1.26, "", color=BLUE)
    arrow(8.53, 1.26, 8.88, 1.26, "", color=SLATE)
    arrow(9.22, 3.10, 7.50, 2.17, "Compare", dx=0.0, dy=0.02, color=AMBER)

    ax.set_title("End-to-End 15-Class XGBoost Intrusion Detection & Hyper-Heuristic Pipeline", pad=8)
    save_fig(fig, "fig1_system_architecture")


# ---------------------------------------------------------
# Figure 2: Dataset Distribution (Cleaned vs Working)
# ---------------------------------------------------------
def make_fig2():
    cleaned = dataset_summary["cleaned_class_distribution"]
    working = dataset_summary["working_class_distribution"]
    classes = sorted(cleaned.keys(), key=lambda k: cleaned[k])
    c_vals = [cleaned[c] for c in classes]
    w_vals = [working[c] for c in classes]

    y = np.arange(len(classes))
    h = 0.38

    fig, ax = plt.subplots(figsize=(8.6, 5.4))
    b1 = ax.barh(y - h / 2, c_vals, height=h, color=SLATE, alpha=0.82, label="Cleaned Full Corpus (2,621,364 flows)")
    b2 = ax.barh(y + h / 2, w_vals, height=h, color=BLUE, label="Stratified Working Corpus (142,086 flows)")

    ax.set_xscale("log")
    ax.set_xlim(5, 1.5e7)
    ax.set_yticks(y)
    ax.set_yticklabels(classes, fontsize=8.5)
    ax.set_xlabel("Sample Count (Log Scale)")
    ax.set_title("CICIDS2017 Class Distribution: Full Cleaned Corpus vs. Stratified Working Subset")
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.legend(loc="lower right", frameon=True, framealpha=0.95)

    for i, (cv, wv) in enumerate(zip(c_vals, w_vals)):
        if cv == wv or classes[i] in ("FTP-Patator", "SSH-Patator"):
            ax.text(max(cv, wv) * 1.15, i, f"{wv:,}", va="center", fontsize=7.3, color=NAVY)
        else:
            ax.text(cv * 1.15, i - h / 2, f"{cv:,}", va="center", fontsize=7.0, color=SLATE)
            ax.text(wv * 1.15, i + h / 2, f"{wv:,}", va="center", fontsize=7.0, color=BLUE, fontweight="bold")

    save_fig(fig, "fig2_dataset_distribution")


# ---------------------------------------------------------
# Figure 3: Hyper-Heuristic Trajectory & Operator Summary
# ---------------------------------------------------------
def make_fig3():
    hist = opt_results["history"]
    iters = [h["iteration"] for h in hist]
    vals = [h["validation_macro_f1"] for h in hist]
    bests = [h["best_so_far"] for h in hist]
    heurs = [h["heuristic"] for h in hist]
    init_f1 = opt_results["initial_validation_macro_f1"]

    h_colors = {
        "H1": BLUE,
        "H2": TEAL,
        "H3": AMBER,
        "H4": CRIMSON,
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.8), gridspec_kw={"width_ratios": [1.85, 1.0]})

    ax1.axhline(init_f1, linestyle="--", color=SLATE, linewidth=1.2,
                label=f"Initial Baseline ({init_f1:.4f})")
    ax1.plot(iters, bests, color=NAVY, linewidth=2.0, label="Best-So-Far Envelope", zorder=3)
    ax1.plot(iters, vals, color="#CBD5E1", linewidth=1.0, zorder=1)

    seen_h = set()
    for it, val, h_id, is_b in zip(iters, vals, heurs, [x["is_best"] for x in hist]):
        lbl = f"{h_id}" if h_id not in seen_h else None
        seen_h.add(h_id)
        ax1.scatter(it, val, color=h_colors[h_id], s=58 if is_b else 42,
                    edgecolors="black" if is_b else "white", linewidths=1.2 if is_b else 0.7,
                    zorder=4, label=lbl)
        if is_b:
            ax1.annotate(f"Iter {it} ({h_id})\n{val:.4f}",
                         xy=(it, val), xytext=(it - 1.3, val + 0.008),
                         fontsize=7.3, fontweight="bold", color=NAVY,
                         arrowprops=dict(arrowstyle="->", lw=0.8, color=NAVY))

    ax1.set_xticks(iters)
    ax1.set_ylim(0.79, 0.925)
    ax1.set_xlabel("Hyper-Heuristic Search Iteration")
    ax1.set_ylabel("Validation Macro F1-Score")
    ax1.set_title("(a) Search Trajectory (X_search -> X_val)")
    ax1.grid(True, linestyle="--", alpha=0.35)
    ax1.legend(loc="lower right", ncol=2, fontsize=7.5, frameon=True)

    # Panel (b): Heuristic comparison
    hc = opt_results["heuristic_comparison"]
    h_names = [f"{x['heuristic']}\n(n={x['runs']})" for x in hc]
    h_best = [x["best_macro_f1"] for x in hc]
    h_mean = [x["mean_macro_f1"] for x in hc]
    x = np.arange(len(h_names))
    w = 0.35
    ax2.bar(x - w / 2, h_best, width=w, color=BLUE, label="Best Val Macro F1")
    ax2.bar(x + w / 2, h_mean, width=w, color=TEAL, alpha=0.85, label="Mean Val Macro F1")
    for i, (b, m) in enumerate(zip(h_best, h_mean)):
        ax2.text(i - w / 2, b + 0.002, f"{b:.3f}", ha="center", va="bottom", fontsize=7.0, rotation=45)
        ax2.text(i + w / 2, m + 0.002, f"{m:.3f}", ha="center", va="bottom", fontsize=7.0, rotation=45)
    ax2.set_xticks(x)
    ax2.set_xticklabels(h_names, fontsize=8.0)
    ax2.set_ylim(0.79, 0.935)
    ax2.set_ylabel("Validation Macro F1-Score")
    ax2.set_title("(b) Operator Performance")
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.legend(loc="lower right", fontsize=7.5, frameon=True)

    fig.tight_layout()
    save_fig(fig, "fig3_optimization_trajectory")


# ---------------------------------------------------------
# Figure 4: Overall Test Metrics & Resource Profile
# ---------------------------------------------------------
def make_fig4():
    summary = {item["key"]: item for item in model_comparison["summary_comparison"]}
    keys = ["accuracy", "precision_macro", "recall_macro", "macro_f1", "weighted_f1"]
    labels = ["Accuracy", "Macro\nPrecision", "Macro\nRecall", "Macro\nF1", "Weighted\nF1"]
    base_v = [summary[k]["baseline"] * 100 for k in keys]
    opt_v = [summary[k]["optimized"] * 100 for k in keys]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.8, 3.7), gridspec_kw={"width_ratios": [1.75, 1.05]})
    x = np.arange(len(keys))
    w = 0.37
    ax1.bar(x - w / 2, base_v, width=w, color=SLATE, label="Baseline XGBoost")
    ax1.bar(x + w / 2, opt_v, width=w, color=BLUE, label="Hyper-Heuristic XGBoost")
    for i, (bv, ov) in enumerate(zip(base_v, opt_v)):
        ax1.text(i - w / 2 - 0.02, bv + 0.25, f"{bv:.2f}%", ha="center", va="bottom", fontsize=6.6, color=SLATE)
        ax1.text(i + w / 2 + 0.02, ov + 0.25, f"{ov:.2f}%", ha="center", va="bottom", fontsize=6.6, color=NAVY, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels)
    ax1.set_ylim(88.0, 101.8)
    ax1.set_ylabel("Test Score (%)")
    ax1.set_title("(a) Test Classification Performance (n = 28,418)")
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.legend(loc="lower right", frameon=True)

    # Panel (b): Train Time & Log Loss
    metrics_b = ["Train\nTime (s)", "Inference\n(ms / 1k)", "Log Loss\n(x100)"]
    b_cost = [
        summary["train_time_seconds"]["baseline"],
        summary["prediction_time_seconds"]["baseline"] / 28.418 * 1000.0,
        summary["log_loss"]["baseline"] * 100.0,
    ]
    o_cost = [
        summary["train_time_seconds"]["optimized"],
        summary["prediction_time_seconds"]["optimized"] / 28.418 * 1000.0,
        summary["log_loss"]["optimized"] * 100.0,
    ]
    xb = np.arange(len(metrics_b))
    ax2.bar(xb - w / 2, b_cost, width=w, color=SLATE, label="Baseline")
    ax2.bar(xb + w / 2, o_cost, width=w, color=AMBER, label="Optimized")
    for i, (bv, ov) in enumerate(zip(b_cost, o_cost)):
        ax2.text(i - w / 2, bv + 0.6, f"{bv:.2f}", ha="center", va="bottom", fontsize=7.0)
        ax2.text(i + w / 2, ov + 0.6, f"{ov:.2f}", ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    ax2.set_xticks(xb)
    ax2.set_xticklabels(metrics_b, fontsize=8.0)
    ax2.set_ylim(0, 35)
    ax2.set_ylabel("Measured Value (lower = faster/better)")
    ax2.set_title("(b) Cost & Calibration Trade-off")
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.legend(loc="upper right", frameon=True)

    fig.tight_layout()
    save_fig(fig, "fig4_overall_comparison")


# ---------------------------------------------------------
# Figure 5: Per-Class F1 Comparison Across 15 Categories
# ---------------------------------------------------------
def make_fig5():
    rows = sorted(model_comparison["per_class_comparison"], key=lambda r: r["optimized_f1"])
    names = [f"{r['class_name']} (n={r['support']})" for r in rows]
    base_f1 = [r["baseline_f1"] for r in rows]
    opt_f1 = [r["optimized_f1"] for r in rows]

    y = np.arange(len(rows))
    h = 0.38
    fig, ax = plt.subplots(figsize=(8.8, 5.8))
    ax.barh(y - h / 2, base_f1, height=h, color=SLATE, alpha=0.82, label="Baseline XGBoost")
    ax.barh(y + h / 2, opt_f1, height=h, color=BLUE, label="Hyper-Heuristic XGBoost")

    for i, (bf, of) in enumerate(zip(base_f1, opt_f1)):
        delta = of - bf
        d_str = f" ({delta:+.3f})" if abs(delta) >= 0.0005 else ""
        color = TEAL if delta > 0.0005 else (CRIMSON if delta < -0.0005 else NAVY)
        ax.text(max(bf, of) + 0.012, i, f"Base {bf:.3f} | Opt {of:.3f}{d_str}",
                va="center", fontsize=7.2, color=color, fontweight="bold" if d_str else "normal")

    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8.2)
    ax.set_xlim(0.0, 1.38)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xlabel("Test F1-Score")
    ax.set_title("Per-Class F1-Score Comparison Across All 15 CICIDS2017 Categories")
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.legend(loc="lower right", frameon=True)

    save_fig(fig, "fig5_per_class_f1")


# ---------------------------------------------------------
# Figure 6: Normalized 15x15 Confusion Matrix + Web Attack Zoom
# ---------------------------------------------------------
def make_fig6():
    class_names = model_metrics["class_names"]
    short_names = [
        "BENIGN", "Bot", "DDoS", "GoldenEye", "Hulk", "Slowhttp", "Slowloris",
        "FTP-Pat", "Heartbleed", "Infiltr.", "PortScan", "SSH-Pat",
        "WA-Brute", "WA-SQLi", "WA-XSS"
    ]
    cm_opt = np.array(model_metrics["optimized"]["metrics"]["confusion_matrix"], dtype=float)
    cm_base = np.array(model_metrics["baseline"]["metrics"]["confusion_matrix"], dtype=float)
    row_sums = cm_opt.sum(axis=1, keepdims=True)
    cm_norm = np.divide(cm_opt, row_sums, out=np.zeros_like(cm_opt), where=row_sums > 0) * 100.0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 5.1), gridspec_kw={"width_ratios": [1.8, 1.0]})

    im = ax1.imshow(cm_norm, cmap="Blues", vmin=0, vmax=100, aspect="auto")
    ax1.set_xticks(np.arange(len(short_names)))
    ax1.set_yticks(np.arange(len(short_names)))
    ax1.set_xticklabels(short_names, rotation=45, ha="right", fontsize=7.2)
    ax1.set_yticklabels(short_names, fontsize=7.5)
    ax1.set_xlabel("Predicted Class")
    ax1.set_ylabel("True Class")
    ax1.set_title("(a) Optimized XGBoost Row-Normalized Matrix (%)")

    for i in range(len(short_names)):
        for j in range(len(short_names)):
            val = cm_norm[i, j]
            cnt = int(cm_opt[i, j])
            if cnt > 0:
                txt = f"{val:.0f}%" if val >= 1.0 else f"{cnt}"
                ax1.text(j, i, txt, ha="center", va="center",
                         fontsize=6.2, color="white" if val > 55 else "#0F172A")

    fig.colorbar(im, ax=ax1, fraction=0.04, pad=0.02, label="Recall (%)")

    # Right panel: Web Attack 3x3 exact counts (Baseline vs Optimized comparison)
    wa_idx = [12, 13, 14]
    wa_labels = ["Brute Force\n(n=294)", "SQL Inj.\n(n=4)", "XSS\n(n=130)"]
    wa_opt = cm_opt[np.ix_(wa_idx, wa_idx)].astype(int)
    wa_base = cm_base[np.ix_(wa_idx, wa_idx)].astype(int)
    wa_opt_pct = cm_norm[np.ix_(wa_idx, wa_idx)]

    ax2.imshow(wa_opt_pct, cmap="Oranges", vmin=0, vmax=100, aspect="auto")
    ax2.set_xticks([0, 1, 2])
    ax2.set_yticks([0, 1, 2])
    ax2.set_xticklabels(["Brute\nForce", "SQL\nInj.", "XSS"], fontsize=8.0)
    ax2.set_yticklabels(wa_labels, fontsize=8.0)
    ax2.set_xlabel("Predicted Web Attack")
    ax2.set_title("(b) Web Attack Sub-Matrix\n[Optimized (Baseline)]")

    for i in range(3):
        for j in range(3):
            o_c = wa_opt[i, j]
            b_c = wa_base[i, j]
            pct = wa_opt_pct[i, j]
            ax2.text(j, i, f"{o_c}\n(Base: {b_c})",
                     ha="center", va="center", fontsize=8.0,
                     fontweight="bold" if i == j else "normal",
                     color="white" if pct > 55 else "#1E293B")

    fig.tight_layout()
    save_fig(fig, "fig6_confusion_matrix_comparison")


# ---------------------------------------------------------
# Figure 7: Top-15 Feature Importances (Optimized XGBoost)
# ---------------------------------------------------------
def make_fig7():
    feats = model_metrics["top_features"][:15][::-1]
    names = [f["feature"] for f in feats]
    vals = [f["importance"] for f in feats]

    fig, ax = plt.subplots(figsize=(8.0, 4.4))
    y = np.arange(len(names))
    colors = [NAVY if i >= len(names) - 3 else BLUE for i in range(len(names))]
    ax.barh(y, vals, color=colors, height=0.65)
    for i, v in enumerate(vals):
        ax.text(v + 0.0018, i, f"{v:.4f}", va="center", fontsize=7.8, color="#1E293B")

    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8.3)
    ax.set_xlim(0, max(vals) * 1.15)
    ax.set_xlabel("Normalized Gain Importance Score")
    ax.set_title("Top-15 CICIDS2017 Features Ranked by Hyper-Heuristic Optimized XGBoost")
    ax.grid(axis="x", linestyle="--", alpha=0.35)

    save_fig(fig, "fig7_feature_importance")


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    make_fig5()
    make_fig6()
    make_fig7()
    print("Generated all 7 figures in", OUT_DIR)
