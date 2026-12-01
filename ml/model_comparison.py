"""
Step 8: Model Comparison Module
"""

from typing import Any, Dict


def build_model_comparison(
    baseline_metrics: Dict[str, Any],
    optimized_metrics: Dict[str, Any],
    baseline_params: Dict[str, Any],
    optimized_params: Dict[str, Any],
) -> Dict[str, Any]:
    metric_keys = [
        ("accuracy", "Accuracy"),
        ("precision_macro", "Macro Precision"),
        ("precision_weighted", "Weighted Precision"),
        ("recall_macro", "Macro Recall"),
        ("recall_weighted", "Weighted Recall"),
        ("macro_f1", "Macro F1-Score"),
        ("weighted_f1", "Weighted F1-Score"),
        ("log_loss", "Multiclass Log Loss"),
        ("train_time_seconds", "Training Time (s)"),
        ("prediction_time_seconds", "Prediction Time (s)"),
    ]

    rows = []
    for key, label in metric_keys:
        b_val = float(baseline_metrics[key])
        o_val = float(optimized_metrics[key])
        rows.append(
            {
                "key": key,
                "metric": label,
                "baseline": b_val,
                "optimized": o_val,
                "delta": o_val - b_val,
            }
        )

    base_by_cls = {r["class_name"]: r for r in baseline_metrics["per_class_report"]}
    opt_by_cls = {r["class_name"]: r for r in optimized_metrics["per_class_report"]}
    per_class_delta = []
    for cls_name, b_stats in base_by_cls.items():
        o_stats = opt_by_cls.get(cls_name, b_stats)
        per_class_delta.append(
            {
                "class_name": cls_name,
                "support": o_stats["support"],
                "baseline_f1": b_stats["f1_score"],
                "optimized_f1": o_stats["f1_score"],
                "f1_delta": o_stats["f1_score"] - b_stats["f1_score"],
                "baseline_recall": b_stats["recall"],
                "optimized_recall": o_stats["recall"],
            }
        )

    return {
        "summary_comparison": rows,
        "per_class_comparison": per_class_delta,
        "baseline_params": baseline_params,
        "optimized_params": optimized_params,
    }
