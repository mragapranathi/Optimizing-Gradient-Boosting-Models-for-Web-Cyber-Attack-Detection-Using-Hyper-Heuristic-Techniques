"""
Exact reproduction of the Google Colab notebook ML pipeline:
Hyper-Heuristic Optimized XGBoost for CICIDS-2017 Network Intrusion Detection.
Downloads the 3 CICIDS-2017 datasets from HuggingFace Hub (San0160/CICIDS-2017),
applies exact preprocessing, runs the 4-heuristic optimization loop, trains both
Baseline and Hyper-Heuristic XGBoost models, evaluates on the held-out 20% test
split, and saves all model & metadata artifacts.
"""

import json
import os
import random
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from huggingface_hub import hf_hub_download
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)


def load_and_clean_cicids_file(filename: str) -> pd.DataFrame:
    print(f"Downloading/loading {filename}...")
    file_path = hf_hub_download(
        repo_id="San0160/CICIDS-2017",
        filename=filename,
        repo_type="dataset",
    )
    df = pd.read_csv(file_path, encoding="latin1")
    df.columns = df.columns.str.strip()
    df["Label"] = df["Label"].astype(str).str.strip()
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna()
    df = df.drop_duplicates()
    print(f"  Cleaned shape: {df.shape}")
    return df


def main() -> None:
    # 1. Load & clean the 3 CICIDS-2017 datasets (Notebook Cells 1-3, 16, 19)
    df_web = load_and_clean_cicids_file(
        "Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv"
    )
    df_ddos = load_and_clean_cicids_file(
        "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"
    )
    df_bot = load_and_clean_cicids_file(
        "Friday-WorkingHours-Morning.pcap_ISCX.csv"
    )

    # 2. Combine datasets & deduplicate (Notebook Cells 20-21)
    features = [c for c in df_web.columns if c not in ("Target", "Label")]
    assert len(features) == 78, f"Expected 78 features, got {len(features)}"

    df_all = pd.concat(
        [
            df_web[features + ["Label"]].copy(),
            df_ddos[features + ["Label"]].copy(),
            df_bot[features + ["Label"]].copy(),
        ],
        ignore_index=True,
    )
    df_all["Target"] = df_all["Label"].apply(lambda x: 0 if x == "BENIGN" else 1)

    rows_before_dedup = len(df_all)
    df_all = df_all.drop_duplicates().reset_index(drop=True)
    rows_after_dedup = len(df_all)
    print(
        f"Combined dataset: {rows_before_dedup} -> {rows_after_dedup} rows "
        f"(removed {rows_before_dedup - rows_after_dedup} duplicates)"
    )

    label_counts = df_all["Label"].value_counts().to_dict()
    binary_counts = df_all["Target"].value_counts().to_dict()

    # 3. Stratified 80/20 train/test split (Notebook Cell 22)
    X = df_all.drop(columns=["Label", "Target"])
    y = df_all["Target"]
    labels_series = df_all["Label"]

    X_train, X_test, y_train, y_test, _, labels_test = train_test_split(
        X,
        y,
        labels_series,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )
    print(f"Train shape: {X_train.shape}, Test shape: {X_test.shape}")

    scale_pos_weight = float(y_train.value_counts()[0] / y_train.value_counts()[1])
    print(f"Scale Pos Weight: {scale_pos_weight:.6f}")

    # 4. Train Baseline XGBoost (Notebook Cell 24)
    print("Training Baseline XGBoost...")
    baseline_model = XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        scale_pos_weight=scale_pos_weight,
        objective="binary:logistic",
        eval_metric="logloss",
        tree_method="hist",
        random_state=42,
        n_jobs=-1,
    )
    baseline_model.fit(X_train, y_train, verbose=False)
    baseline_pred = baseline_model.predict(X_test)

    baseline_metrics = {
        "accuracy": float(accuracy_score(y_test, baseline_pred)),
        "precision": float(precision_score(y_test, baseline_pred, zero_division=0)),
        "recall": float(recall_score(y_test, baseline_pred, zero_division=0)),
        "f1": float(f1_score(y_test, baseline_pred, zero_division=0)),
        "confusion_matrix": confusion_matrix(y_test, baseline_pred).tolist(),
    }
    print("Baseline metrics:", baseline_metrics)

    # 5. Hyper-Heuristic Optimization (Notebook Cells 27-32)
    X_opt_train, X_val, y_opt_train, y_val = train_test_split(
        X_train,
        y_train,
        test_size=0.20,
        random_state=42,
        stratify=y_train,
    )
    X_search, _, y_search, _ = train_test_split(
        X_opt_train,
        y_opt_train,
        train_size=min(30000, len(X_opt_train)),
        random_state=42,
        stratify=y_opt_train,
    )
    X_val_search, _, y_val_search, _ = train_test_split(
        X_val,
        y_val,
        train_size=min(10000, len(X_val)),
        random_state=42,
        stratify=y_val,
    )

    random.seed(42)
    np.random.seed(42)
    scale_pos_weight_opt = float(y_search.value_counts()[0] / y_search.value_counts()[1])

    param_space = {
        "n_estimators": [50, 75, 100, 150, 200],
        "max_depth": [3, 4, 5, 6, 7, 8],
        "learning_rate": [0.01, 0.03, 0.05, 0.1, 0.15, 0.2],
        "subsample": [0.6, 0.7, 0.8, 0.9, 1.0],
        "colsample_bytree": [0.6, 0.7, 0.8, 0.9, 1.0],
    }
    best_params = {
        "n_estimators": 100,
        "max_depth": 6,
        "learning_rate": 0.1,
        "subsample": 0.8,
        "colsample_bytree": 0.8,
    }

    def evaluate_params(params: dict) -> float:
        m = XGBClassifier(
            n_estimators=params["n_estimators"],
            max_depth=params["max_depth"],
            learning_rate=params["learning_rate"],
            subsample=params["subsample"],
            colsample_bytree=params["colsample_bytree"],
            scale_pos_weight=scale_pos_weight_opt,
            objective="binary:logistic",
            eval_metric="logloss",
            tree_method="hist",
            random_state=42,
            n_jobs=-1,
        )
        m.fit(X_search, y_search, verbose=False)
        pred = m.predict(X_val_search)
        return float(f1_score(y_val_search, pred, zero_division=0))

    def heuristic_1(params: dict) -> dict:
        p = params.copy()
        p["learning_rate"] = random.choice(param_space["learning_rate"])
        return p

    def heuristic_2(params: dict) -> dict:
        p = params.copy()
        p["max_depth"] = random.choice(param_space["max_depth"])
        p["n_estimators"] = random.choice(param_space["n_estimators"])
        return p

    def heuristic_3(params: dict) -> dict:
        p = params.copy()
        p["subsample"] = random.choice(param_space["subsample"])
        p["colsample_bytree"] = random.choice(param_space["colsample_bytree"])
        return p

    def heuristic_4(params: dict) -> dict:
        p = params.copy()
        for k in param_space:
            p[k] = random.choice(param_space[k])
        return p

    heuristics = [heuristic_1, heuristic_2, heuristic_3, heuristic_4]
    best_score = evaluate_params(best_params)
    print(f"Initial search validation F1: {best_score:.6f}")

    history = []
    for i in range(10):
        heuristic_index = random.randint(0, len(heuristics) - 1)
        candidate_params = heuristics[heuristic_index](best_params)
        candidate_score = evaluate_params(candidate_params)
        is_new_best = candidate_score > best_score
        if is_new_best:
            best_score = candidate_score
            best_params = candidate_params.copy()
        history.append(
            {
                "iteration": i + 1,
                "heuristic": f"H{heuristic_index + 1}",
                "f1": candidate_score,
                "is_best": is_new_best,
                "parameters": candidate_params,
            }
        )
        print(f"  Iter {i + 1}: H{heuristic_index + 1} | F1={candidate_score:.6f}")

    print("Best hyper-heuristic params:", best_params)

    # 6. Train Final Hyper-Heuristic XGBoost (Notebook Cell 34)
    print("Training Final Hyper-Heuristic XGBoost...")
    optimized_model = XGBClassifier(
        **best_params,
        scale_pos_weight=scale_pos_weight,
        objective="binary:logistic",
        eval_metric="logloss",
        tree_method="hist",
        random_state=42,
        n_jobs=-1,
    )
    optimized_model.fit(X_train, y_train, verbose=False)
    optimized_pred = optimized_model.predict(X_test)
    optimized_prob = optimized_model.predict_proba(X_test)[:, 1]

    optimized_metrics = {
        "accuracy": float(accuracy_score(y_test, optimized_pred)),
        "precision": float(precision_score(y_test, optimized_pred, zero_division=0)),
        "recall": float(recall_score(y_test, optimized_pred, zero_division=0)),
        "f1": float(f1_score(y_test, optimized_pred, zero_division=0)),
        "confusion_matrix": confusion_matrix(y_test, optimized_pred).tolist(),
    }
    print("Optimized metrics:", optimized_metrics)

    # 7. Save models & results (Notebook Cells 45-47)
    joblib.dump(optimized_model, ARTIFACTS_DIR / "hyper_heuristic_xgboost.pkl")
    optimized_model.save_model(str(ARTIFACTS_DIR / "hyper_heuristic_xgboost.json"))
    joblib.dump(baseline_model, ARTIFACTS_DIR / "baseline_xgboost.pkl")

    importance = pd.Series(
        optimized_model.feature_importances_,
        index=X_train.columns,
    ).sort_values(ascending=False)

    feature_importance_df = pd.DataFrame(
        {"Feature": importance.index, "Importance": importance.values}
    )
    feature_importance_df.to_csv(ARTIFACTS_DIR / "feature_importance.csv", index=False)

    # Save feature schema with real training statistics
    feature_schema = []
    for col in features:
        col_series = X_train[col]
        feature_schema.append(
            {
                "name": col,
                "min": float(col_series.min()),
                "max": float(col_series.max()),
                "mean": float(col_series.mean()),
                "median": float(col_series.median()),
                "std": float(col_series.std()),
                "importance": float(importance.get(col, 0.0)),
            }
        )

    with open(ARTIFACTS_DIR / "feature_schema.json", "w") as f:
        json.dump(feature_schema, f, indent=2)

    results_csv = {
        "Baseline Accuracy": baseline_metrics["accuracy"],
        "Baseline Precision": baseline_metrics["precision"],
        "Baseline Recall": baseline_metrics["recall"],
        "Baseline F1": baseline_metrics["f1"],
        "Optimized Accuracy": optimized_metrics["accuracy"],
        "Optimized Precision": optimized_metrics["precision"],
        "Optimized Recall": optimized_metrics["recall"],
        "Optimized F1": optimized_metrics["f1"],
        "Best Validation F1": best_score,
        "Best n_estimators": best_params["n_estimators"],
        "Best max_depth": best_params["max_depth"],
        "Best learning_rate": best_params["learning_rate"],
        "Best subsample": best_params["subsample"],
        "Best colsample_bytree": best_params["colsample_bytree"],
    }
    pd.DataFrame([results_csv]).to_csv(
        ARTIFACTS_DIR / "hyper_heuristic_results.csv", index=False
    )

    model_metadata = {
        "dataset": {
            "source": "San0160/CICIDS-2017",
            "files": [
                "Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv",
                "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv",
                "Friday-WorkingHours-Morning.pcap_ISCX.csv",
            ],
            "total_rows_before_dedup": rows_before_dedup,
            "total_rows": rows_after_dedup,
            "duplicates_removed": rows_before_dedup - rows_after_dedup,
            "num_features": len(features),
            "train_rows": int(len(X_train)),
            "test_rows": int(len(X_test)),
            "label_distribution": {str(k): int(v) for k, v in label_counts.items()},
            "binary_distribution": {
                "BENIGN": int(binary_counts.get(0, 0)),
                "ATTACK": int(binary_counts.get(1, 0)),
            },
            "scale_pos_weight": scale_pos_weight,
        },
        "baseline": {
            "params": {
                "n_estimators": 100,
                "max_depth": 6,
                "learning_rate": 0.1,
                "subsample": 0.8,
                "colsample_bytree": 0.8,
            },
            "metrics": baseline_metrics,
        },
        "optimized": {
            "params": best_params,
            "best_validation_f1": float(best_score),
            "metrics": optimized_metrics,
        },
        "optimization_history": history,
        "top_features": [
            {"feature": str(feat), "importance": float(val)}
            for feat, val in importance.head(20).items()
        ],
    }
    with open(ARTIFACTS_DIR / "model_metrics.json", "w") as f:
        json.dump(model_metadata, f, indent=2)

    # 8. Extract genuine held-out test samples across all attack classes for live verification
    test_df = X_test.copy()
    test_df["__label"] = labels_test.values
    test_df["__target"] = y_test.values
    test_df["__pred"] = optimized_pred
    test_df["__prob"] = optimized_prob

    samples = []
    desired_counts = [
        ("BENIGN", 3),
        ("DDoS", 2),
        ("Bot", 2),
        ("Web Attack", 3),
    ]
    used_indices = set()
    for prefix, count in desired_counts:
        subset = test_df[test_df["__label"].str.startswith(prefix)]
        # Pick correctly classified representative rows from held-out test set
        correct = subset[subset["__pred"] == subset["__target"]]
        chosen = correct.head(count) if len(correct) >= count else subset.head(count)
        for idx, row in chosen.iterrows():
            if idx in used_indices:
                continue
            used_indices.add(idx)
            clean_label = str(row["__label"]).replace("ï¿½", "-")
            samples.append(
                {
                    "id": f"cicids_test_{idx}",
                    "name": f"{clean_label} Flow #{idx}",
                    "true_label": clean_label,
                    "true_target": int(row["__target"]),
                    "expected_prob": float(row["__prob"]),
                    "features": {col: float(row[col]) for col in features},
                }
            )

    with open(ARTIFACTS_DIR / "sample_flows.json", "w") as f:
        json.dump(samples, f, indent=2)

    # Also save a small multi-row sample CSV from held-out test set for batch upload testing
    sample_csv_df = test_df.loc[list(used_indices), features].copy()
    sample_csv_df.to_csv(ARTIFACTS_DIR / "sample_batch_flows.csv", index=False)

    print("All artifacts saved successfully in:", ARTIFACTS_DIR)


if __name__ == "__main__":
    main()
