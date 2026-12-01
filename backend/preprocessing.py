"""
Exact preprocessing pipeline matching the Google Colab notebook:
- Strip column whitespace
- Strip Label strings (if present)
- Coerce feature columns to numeric
- Replace inf / -inf with NaN
- Drop NaN rows (or validate single-flow inputs)
- Align exact 78 CICIDS-2017 feature column order
"""

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"


def load_feature_schema() -> List[Dict[str, Any]]:
    schema_path = ARTIFACTS_DIR / "feature_schema.json"
    with open(schema_path, "r") as f:
        return json.load(f)


def get_feature_names() -> List[str]:
    return [item["name"] for item in load_feature_schema()]


def preprocess_single_flow(
    payload: Dict[str, Any],
    feature_names: List[str],
    fill_missing_with_median: bool = False,
    medians: Optional[Dict[str, float]] = None,
) -> pd.DataFrame:
    # Normalize incoming keys by stripping whitespace to match notebook's columns.str.strip()
    normalized = {str(k).strip(): v for k, v in payload.items()}

    missing_cols = [col for col in feature_names if col not in normalized]
    if missing_cols and not fill_missing_with_median:
        raise ValueError(
            f"Missing {len(missing_cols)} required CICIDS-2017 features. "
            f"First missing: {', '.join(missing_cols[:5])}"
        )

    row: Dict[str, float] = {}
    for col in feature_names:
        if col not in normalized or normalized[col] is None or normalized[col] == "":
            if fill_missing_with_median and medians is not None:
                row[col] = float(medians[col])
                continue
            raise ValueError(f"Feature '{col}' is missing or empty.")

        try:
            val = float(normalized[col])
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Feature '{col}' must be a valid number, got '{normalized[col]}'.") from exc

        if math.isnan(val) or math.isinf(val):
            raise ValueError(f"Feature '{col}' cannot be NaN or Infinity.")

        row[col] = val

    return pd.DataFrame([row], columns=feature_names)


def preprocess_csv_dataframe(
    df: pd.DataFrame,
    feature_names: List[str],
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    total_raw_rows = len(df)
    if total_raw_rows == 0:
        raise ValueError("Uploaded CSV file contains no data rows.")

    # Exact notebook Step: clean column names
    df = df.copy()
    df.columns = df.columns.str.strip()

    # Preserve Label / Target if the user uploaded a labeled CICIDS-2017 CSV
    has_label = "Label" in df.columns
    has_target = "Target" in df.columns

    if has_label:
        df["Label"] = df["Label"].astype(str).str.strip()

    missing_cols = [col for col in feature_names if col not in df.columns]
    if missing_cols:
        raise ValueError(
            f"CSV is missing {len(missing_cols)} required CICIDS-2017 feature columns. "
            f"First missing: {', '.join(missing_cols[:6])}"
        )

    # Extract only features (+ optional ground truth)
    feature_df = df[feature_names].copy()
    for col in feature_names:
        feature_df[col] = pd.to_numeric(feature_df[col], errors="coerce")

    # Exact notebook Step: replace infinite values with NaN
    feature_df = feature_df.replace([np.inf, -np.inf], np.nan)

    # Identify rows containing NaN/inf so we can drop them cleanly just like notebook's dropna()
    valid_mask = ~feature_df.isna().any(axis=1)
    dropped_invalid = int((~valid_mask).sum())

    clean_features = feature_df.loc[valid_mask].copy()
    if len(clean_features) == 0:
        raise ValueError("All rows contained missing or infinite values after preprocessing.")

    ground_truth_labels: Optional[List[str]] = None
    ground_truth_targets: Optional[List[int]] = None

    if has_label:
        raw_labels = df.loc[valid_mask, "Label"].tolist()
        ground_truth_labels = [lbl.replace("ï¿½", "-") for lbl in raw_labels]
        ground_truth_targets = [0 if lbl == "BENIGN" else 1 for lbl in raw_labels]
    elif has_target:
        raw_targets = pd.to_numeric(df.loc[valid_mask, "Target"], errors="coerce").fillna(0).astype(int).tolist()
        ground_truth_targets = [0 if t == 0 else 1 for t in raw_targets]
        ground_truth_labels = ["BENIGN" if t == 0 else "ATTACK" for t in ground_truth_targets]

    meta = {
        "total_raw_rows": total_raw_rows,
        "valid_rows": int(len(clean_features)),
        "dropped_invalid_rows": dropped_invalid,
        "valid_indices": clean_features.index.tolist(),
        "has_ground_truth": ground_truth_targets is not None,
        "ground_truth_labels": ground_truth_labels,
        "ground_truth_targets": ground_truth_targets,
    }

    return clean_features.reset_index(drop=True), meta
