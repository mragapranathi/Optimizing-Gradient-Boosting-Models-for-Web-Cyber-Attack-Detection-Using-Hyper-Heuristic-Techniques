"""
End-to-End 9-Step Multiclass Training Pipeline Orchestrator
"""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from baseline_xgboost import BASELINE_PARAMS, train_baseline_xgboost
from data_preprocessing import load_and_clean_all_files, prepare_splits_and_features
from hyper_heuristic import run_hyper_heuristic_optimization
from model_comparison import build_model_comparison
from model_evaluation import evaluate_multiclass_model
from optimized_xgboost import train_optimized_xgboost

ROOT_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT_DIR / "backend" / "models"
ARTIFACTS_DIR = ROOT_DIR / "backend" / "artifacts"

MODELS_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    print("=" * 72)
    print("STEP 1 & 2: Collecting and Preprocessing All 8 CICIDS2017 Files")
    print("=" * 72)
    df_working, dataset_summary = load_and_clean_all_files()
    raw_feature_names = [c for c in df_working.columns if c != "Label"]

    print("\n" + "=" * 72)
    print("STEP 3: Stratified Train (60%) / Val (20%) / Test (20%) Split")
    print("=" * 72)
    prep = prepare_splits_and_features(df_working, raw_feature_names, seed=42)
    del df_working

    X_train = prep["X_train"]
    y_train = prep["y_train"]
    X_val = prep["X_val"]
    y_val = prep["y_val"]
    X_test = prep["X_test"]
    y_test = prep["y_test"]
    X_search = prep["X_search"]
    y_search = prep["y_search"]
    class_names = prep["class_names"]
    selected_features = prep["selected_features"]
    num_classes = len(class_names)

    print(f"Classes ({num_classes}): {class_names}")
    print(f"Train shape: {X_train.shape} | Val shape: {X_val.shape} | Test shape: {X_test.shape}")
    print(f"Search subset shape: {X_search.shape}")
    print(
        f"Features: {len(raw_feature_names)} raw -> {len(selected_features)} selected "
        f"(removed {len(prep['removed_constant_features'])} constant zero-variance columns)"
    )

    dataset_summary["split_counts"] = {
        "train_rows": int(len(X_train)),
        "validation_rows": int(len(X_val)),
        "test_rows": int(len(X_test)),
        "search_subset_rows": int(len(X_search)),
    }
    dataset_summary["selected_feature_count"] = len(selected_features)
    dataset_summary["removed_constant_features"] = prep["removed_constant_features"]
    dataset_summary["class_names"] = class_names

    print("\n" + "=" * 72)
    print("STEP 4 & 5: Training & Evaluating Baseline Multiclass XGBoost")
    print("=" * 72)
    baseline_model, baseline_train_time = train_baseline_xgboost(
        X_train, y_train, num_classes=num_classes, seed=42
    )
    baseline_metrics = evaluate_multiclass_model(
        baseline_model, X_test, y_test, class_names=class_names, train_time_seconds=baseline_train_time
    )
    print(
        f"Baseline Test -> Accuracy: {baseline_metrics['accuracy']:.6f} | "
        f"Macro F1: {baseline_metrics['macro_f1']:.6f} | "
        f"Weighted F1: {baseline_metrics['weighted_f1']:.6f} | "
        f"Train: {baseline_train_time:.2f}s"
    )

    print("\n" + "=" * 72)
    print("STEP 6: Hyper-Heuristic Optimization (H1, H2, H3, H4 on Validation Set)")
    print("=" * 72)
    opt_results = run_hyper_heuristic_optimization(
        X_search=X_search,
        y_search=y_search,
        X_val=X_val,
        y_val=y_val,
        num_classes=num_classes,
        iterations=12,
        seed=42,
    )
    best_params = opt_results["best_params"]
    print(f"Best Hyper-Heuristic Params: {best_params}")

    print("\n" + "=" * 72)
    print("STEP 7 & 8: Training & Evaluating Final Optimized XGBoost")
    print("=" * 72)
    optimized_model, optimized_train_time = train_optimized_xgboost(
        X_train, y_train, num_classes=num_classes, best_params=best_params, seed=42
    )
    optimized_metrics = evaluate_multiclass_model(
        optimized_model, X_test, y_test, class_names=class_names, train_time_seconds=optimized_train_time
    )
    print(
        f"Optimized Test -> Accuracy: {optimized_metrics['accuracy']:.6f} | "
        f"Macro F1: {optimized_metrics['macro_f1']:.6f} | "
        f"Weighted F1: {optimized_metrics['weighted_f1']:.6f} | "
        f"Train: {optimized_train_time:.2f}s"
    )

    comparison = build_model_comparison(
        baseline_metrics=baseline_metrics,
        optimized_metrics=optimized_metrics,
        baseline_params=BASELINE_PARAMS,
        optimized_params=best_params,
    )

    print("\n" + "=" * 72)
    print("STEP 9: Saving Models, Preprocessing Artifacts & Test Samples")
    print("=" * 72)
    joblib.dump(baseline_model, MODELS_DIR / "baseline_xgboost.pkl")
    joblib.dump(optimized_model, MODELS_DIR / "optimized_xgboost.pkl")
    joblib.dump(prep["label_encoder"], MODELS_DIR / "label_encoder.pkl")
    joblib.dump(prep["selector"], MODELS_DIR / "feature_selector.pkl")

    importances = optimized_model.feature_importances_
    feature_schema = []
    for stat, imp in zip(prep["feature_stats"], importances):
        entry = dict(stat)
        entry["importance"] = float(imp)
        feature_schema.append(entry)

    feature_config = {
        "raw_feature_names": prep["raw_feature_names"],
        "selected_features": selected_features,
        "removed_constant_features": prep["removed_constant_features"],
        "class_names": class_names,
    }
    with open(ARTIFACTS_DIR / "feature_config.json", "w") as f:
        json.dump(feature_config, f, indent=2)

    with open(ARTIFACTS_DIR / "feature_schema.json", "w") as f:
        json.dump(feature_schema, f, indent=2)

    top_features = sorted(feature_schema, key=lambda x: x["importance"], reverse=True)[:20]

    with open(ARTIFACTS_DIR / "dataset_summary.json", "w") as f:
        json.dump(dataset_summary, f, indent=2)

    with open(ARTIFACTS_DIR / "model_metrics.json", "w") as f:
        json.dump(
            {
                "dataset": dataset_summary,
                "class_names": class_names,
                "baseline": {
                    "params": BASELINE_PARAMS,
                    "metrics": baseline_metrics,
                },
                "optimized": {
                    "params": best_params,
                    "best_validation_macro_f1": opt_results["best_validation_macro_f1"],
                    "metrics": optimized_metrics,
                },
                "top_features": [
                    {"feature": x["name"], "importance": x["importance"]}
                    for x in top_features
                ],
            },
            f,
            indent=2,
        )

    with open(ARTIFACTS_DIR / "model_comparison.json", "w") as f:
        json.dump(comparison, f, indent=2)

    with open(ARTIFACTS_DIR / "optimization_results.json", "w") as f:
        json.dump(opt_results, f, indent=2)

    y_test_proba = optimized_model.predict_proba(X_test)
    y_test_pred = np.argmax(y_test_proba, axis=1)

    sample_flows = []
    sample_csv_rows = []
    for cls_idx, cls_name in enumerate(class_names):
        cls_indices = np.where(y_test == cls_idx)[0]
        if len(cls_indices) == 0:
            continue
        correct_indices = [i for i in cls_indices if y_test_pred[i] == cls_idx]
        chosen_idx = int(correct_indices[0] if correct_indices else cls_indices[0])

        feat_dict = {
            fname: float(X_test[chosen_idx, j])
            for j, fname in enumerate(selected_features)
        }
        full_row = {fname: 0.0 for fname in prep["raw_feature_names"]}
        full_row.update(feat_dict)
        full_row["Label"] = cls_name
        sample_csv_rows.append(full_row)

        sample_flows.append(
            {
                "id": f"test_{cls_idx}_{cls_name.lower().replace(' ', '_')}",
                "name": f"{cls_name} (Test #{chosen_idx})",
                "true_label": cls_name,
                "true_class_index": int(cls_idx),
                "is_attack": cls_name != "BENIGN",
                "expected_confidence": float(y_test_proba[chosen_idx, int(y_test_pred[chosen_idx])]),
                "features": feat_dict,
            }
        )

    with open(ARTIFACTS_DIR / "sample_flows.json", "w") as f:
        json.dump(sample_flows, f, indent=2)

    pd.DataFrame(sample_csv_rows).to_csv(
        ARTIFACTS_DIR / "sample_multiclass_flows.csv", index=False
    )

    print("Pipeline completed successfully. Models in:", MODELS_DIR)
    print("Artifacts in:", ARTIFACTS_DIR)


if __name__ == "__main__":
    main()
