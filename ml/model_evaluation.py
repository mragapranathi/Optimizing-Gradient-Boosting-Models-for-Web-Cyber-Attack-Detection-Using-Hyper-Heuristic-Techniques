"""
Step 5 & Step 8: Multiclass Model Evaluation Module
"""

import time
from typing import Any, Dict, List

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
)


def evaluate_multiclass_model(
    model: Any,
    X_test: Any,
    y_test: np.ndarray,
    class_names: List[str],
    train_time_seconds: float,
) -> Dict[str, Any]:
    start_pred = time.perf_counter()
    y_proba = model.predict_proba(X_test)
    y_pred = np.argmax(y_proba, axis=1)
    pred_time_seconds = float(time.perf_counter() - start_pred)

    labels_idx = list(range(len(class_names)))

    acc = float(accuracy_score(y_test, y_pred))
    prec_macro = float(precision_score(y_test, y_pred, average="macro", zero_division=0))
    prec_weighted = float(
        precision_score(y_test, y_pred, average="weighted", zero_division=0)
    )
    rec_macro = float(recall_score(y_test, y_pred, average="macro", zero_division=0))
    rec_weighted = float(
        recall_score(y_test, y_pred, average="weighted", zero_division=0)
    )
    f1_macro = float(f1_score(y_test, y_pred, average="macro", zero_division=0))
    f1_weighted = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))

    y_proba_clipped = np.clip(y_proba, 1e-7, 1.0 - 1e-7)
    ll = float(log_loss(y_test, y_proba_clipped, labels=labels_idx))

    cm = confusion_matrix(y_test, y_pred, labels=labels_idx).tolist()

    report_dict = classification_report(
        y_test,
        y_pred,
        labels=labels_idx,
        target_names=class_names,
        output_dict=True,
        zero_division=0,
    )

    per_class_report = []
    for cls_name in class_names:
        stats = report_dict.get(cls_name, {})
        per_class_report.append(
            {
                "class_name": cls_name,
                "precision": float(stats.get("precision", 0.0)),
                "recall": float(stats.get("recall", 0.0)),
                "f1_score": float(stats.get("f1-score", 0.0)),
                "support": int(stats.get("support", 0)),
            }
        )

    return {
        "accuracy": acc,
        "precision_macro": prec_macro,
        "precision_weighted": prec_weighted,
        "recall_macro": rec_macro,
        "recall_weighted": rec_weighted,
        "macro_f1": f1_macro,
        "weighted_f1": f1_weighted,
        "log_loss": ll,
        "train_time_seconds": float(train_time_seconds),
        "prediction_time_seconds": pred_time_seconds,
        "samples_per_second": float(len(y_test) / max(pred_time_seconds, 1e-6)),
        "confusion_matrix": cm,
        "per_class_report": per_class_report,
    }
