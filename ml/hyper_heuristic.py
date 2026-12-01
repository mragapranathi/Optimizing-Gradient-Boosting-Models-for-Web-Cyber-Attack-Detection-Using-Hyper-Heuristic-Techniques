"""
Step 6: Hyper-Heuristic Optimization Module (H1, H2, H3, H4)
Optimizes Validation Macro F1-score over 9 XGBoost hyperparameters without touching test data.
"""

import random
import time
from typing import Any, Callable, Dict, List, Tuple

import numpy as np
from sklearn.metrics import f1_score
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

PARAM_SPACE: Dict[str, List[Any]] = {
    "learning_rate": [0.03, 0.05, 0.1, 0.15, 0.2],
    "max_depth": [4, 5, 6, 7, 8],
    "n_estimators": [60, 80, 100, 140, 180],
    "subsample": [0.7, 0.8, 0.9, 1.0],
    "colsample_bytree": [0.6, 0.7, 0.8, 0.9, 1.0],
    "min_child_weight": [1, 3, 5, 7],
    "gamma": [0.0, 0.1, 0.25, 0.5],
    "reg_alpha": [0.0, 0.05, 0.1, 0.5],
    "reg_lambda": [0.5, 1.0, 2.0, 5.0],
}

DEFAULT_BASELINE_PARAMS: Dict[str, Any] = {
    "learning_rate": 0.1,
    "max_depth": 6,
    "n_estimators": 100,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
    "min_child_weight": 1,
    "gamma": 0.0,
    "reg_alpha": 0.0,
    "reg_lambda": 1.0,
}


def heuristic_h1_learning_and_reg(params: Dict[str, Any]) -> Dict[str, Any]:
    new_params = params.copy()
    new_params["learning_rate"] = random.choice(PARAM_SPACE["learning_rate"])
    new_params["reg_alpha"] = random.choice(PARAM_SPACE["reg_alpha"])
    new_params["reg_lambda"] = random.choice(PARAM_SPACE["reg_lambda"])
    return new_params


def heuristic_h2_tree_structure(params: Dict[str, Any]) -> Dict[str, Any]:
    new_params = params.copy()
    new_params["max_depth"] = random.choice(PARAM_SPACE["max_depth"])
    new_params["n_estimators"] = random.choice(PARAM_SPACE["n_estimators"])
    new_params["min_child_weight"] = random.choice(PARAM_SPACE["min_child_weight"])
    new_params["gamma"] = random.choice(PARAM_SPACE["gamma"])
    return new_params


def heuristic_h3_sampling(params: Dict[str, Any]) -> Dict[str, Any]:
    new_params = params.copy()
    new_params["subsample"] = random.choice(PARAM_SPACE["subsample"])
    new_params["colsample_bytree"] = random.choice(PARAM_SPACE["colsample_bytree"])
    return new_params


def heuristic_h4_global_perturbation(params: Dict[str, Any]) -> Dict[str, Any]:
    new_params = params.copy()
    for key, choices in PARAM_SPACE.items():
        new_params[key] = random.choice(choices)
    return new_params


HEURISTICS: List[Tuple[str, str, Callable[[Dict[str, Any]], Dict[str, Any]]]] = [
    ("H1", "Learning Rate & Regularization", heuristic_h1_learning_and_reg),
    ("H2", "Tree Complexity & Pruning", heuristic_h2_tree_structure),
    ("H3", "Stochastic Row/Col Sampling", heuristic_h3_sampling),
    ("H4", "Full Multi-Parameter Exploration", heuristic_h4_global_perturbation),
]


def run_hyper_heuristic_optimization(
    X_search: np.ndarray,
    y_search: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    num_classes: int,
    iterations: int = 12,
    seed: int = 42,
) -> Dict[str, Any]:
    random.seed(seed)
    np.random.seed(seed)

    search_weights = compute_sample_weight(class_weight="balanced", y=y_search)

    def evaluate_candidate(params: Dict[str, Any]) -> Tuple[float, float]:
        t0 = time.perf_counter()
        clf = XGBClassifier(
            **params,
            objective="multi:softprob",
            num_class=num_classes,
            eval_metric="mlogloss",
            tree_method="hist",
            random_state=seed,
            n_jobs=-1,
        )
        clf.fit(X_search, y_search, sample_weight=search_weights, verbose=False)
        preds = clf.predict(X_val)
        macro_f1 = float(f1_score(y_val, preds, average="macro", zero_division=0))
        elapsed = float(time.perf_counter() - t0)
        return macro_f1, elapsed

    best_params = DEFAULT_BASELINE_PARAMS.copy()
    initial_macro_f1, init_time = evaluate_candidate(best_params)
    best_macro_f1 = initial_macro_f1
    print(
        f"[Hyper-Heuristic] Initial Baseline Macro F1 = {initial_macro_f1:.6f} "
        f"(eval {init_time:.2f}s)"
    )

    history: List[Dict[str, Any]] = []
    heuristic_stats: Dict[str, Dict[str, Any]] = {
        h_id: {
            "heuristic": h_id,
            "strategy": h_desc,
            "runs": 0,
            "improvements": 0,
            "best_f1": 0.0,
            "f1_scores": [],
        }
        for h_id, h_desc, _ in HEURISTICS
    }

    for i in range(iterations):
        h_idx = i if i < len(HEURISTICS) else random.randint(0, len(HEURISTICS) - 1)
        h_id, h_desc, h_fn = HEURISTICS[h_idx]
        candidate_params = h_fn(best_params)
        candidate_f1, eval_time = evaluate_candidate(candidate_params)
        is_new_best = candidate_f1 > best_macro_f1

        heuristic_stats[h_id]["runs"] += 1
        heuristic_stats[h_id]["f1_scores"].append(candidate_f1)
        if candidate_f1 > heuristic_stats[h_id]["best_f1"]:
            heuristic_stats[h_id]["best_f1"] = candidate_f1

        if is_new_best:
            best_macro_f1 = candidate_f1
            best_params = candidate_params.copy()
            heuristic_stats[h_id]["improvements"] += 1

        history.append(
            {
                "iteration": i + 1,
                "heuristic": h_id,
                "strategy": h_desc,
                "validation_macro_f1": candidate_f1,
                "best_so_far": best_macro_f1,
                "is_best": is_new_best,
                "eval_time_seconds": eval_time,
                "parameters": candidate_params,
            }
        )
        print(
            f"  Iter {i + 1:02d}/{iterations} | {h_id} ({h_desc}) | "
            f"Val Macro F1 = {candidate_f1:.6f} | Best = {best_macro_f1:.6f}"
            + (" [NEW BEST]" if is_new_best else "")
        )

    heuristic_comparison = []
    for h_id, stats in heuristic_stats.items():
        scores = stats["f1_scores"]
        heuristic_comparison.append(
            {
                "heuristic": h_id,
                "strategy": stats["strategy"],
                "runs": stats["runs"],
                "improvements": stats["improvements"],
                "best_macro_f1": float(stats["best_f1"]),
                "mean_macro_f1": float(np.mean(scores)) if scores else 0.0,
            }
        )

    return {
        "search_space": PARAM_SPACE,
        "initial_validation_macro_f1": initial_macro_f1,
        "best_validation_macro_f1": best_macro_f1,
        "best_params": best_params,
        "history": history,
        "heuristic_comparison": heuristic_comparison,
    }
