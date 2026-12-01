"""
Step 7: Final Optimized Multiclass XGBoost Model
"""

import time
from typing import Any, Dict, Tuple

import numpy as np
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier


def train_optimized_xgboost(
    X_train: np.ndarray,
    y_train: np.ndarray,
    num_classes: int,
    best_params: Dict[str, Any],
    seed: int = 42,
) -> Tuple[XGBClassifier, float]:
    sample_weights = compute_sample_weight(class_weight="balanced", y=y_train)

    t0 = time.perf_counter()
    model = XGBClassifier(
        **best_params,
        objective="multi:softprob",
        num_class=num_classes,
        eval_metric="mlogloss",
        tree_method="hist",
        random_state=seed,
        n_jobs=-1,
    )
    model.fit(X_train, y_train, sample_weight=sample_weights, verbose=False)
    train_time = float(time.perf_counter() - t0)
    return model, train_time
