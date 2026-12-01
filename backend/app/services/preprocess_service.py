import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd


def normalize_label_text(raw_label: str) -> str:
    s = str(raw_label).strip()
    s = s.replace("\ufffd", "-").replace("ï¿½", "-").replace("–", "-").replace("—", "-")
    while "  " in s:
        s = s.replace("  ", " ")
    return s


def prepare_single_flow_array(
    payload: Dict[str, Any],
    selected_features: List[str],
    medians: Dict[str, float],
    fill_missing_with_median: bool = False,
) -> Tuple[np.ndarray, Dict[str, float]]:
    normalized = {str(k).strip(): v for k, v in payload.items()}

    missing = [col for col in selected_features if col not in normalized]
    if missing and not fill_missing_with_median:
        raise ValueError(
            f"Missing {len(missing)} required network flow features. "
            f"First missing: {', '.join(missing[:5])}"
        )

    values: List[float] = []
    parsed_map: Dict[str, float] = {}
    for col in selected_features:
        if col not in normalized or normalized[col] is None or normalized[col] == "":
            if fill_missing_with_median:
                val = float(medians[col])
                values.append(val)
                parsed_map[col] = val
                continue
            raise ValueError(f"Feature '{col}' is missing or empty.")

        try:
            val = float(normalized[col])
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"Feature '{col}' must be a valid finite number."
            ) from exc

        if math.isnan(val) or math.isinf(val):
            raise ValueError(f"Feature '{col}' cannot be NaN or Infinity.")

        values.append(val)
        parsed_map[col] = val

    arr = np.array([values], dtype=np.float32)
    return arr, parsed_map


def prepare_batch_csv(
    df: pd.DataFrame,
    raw_feature_names: List[str],
    selected_features: List[str],
    class_names: List[str],
) -> Tuple[np.ndarray, pd.DataFrame, Dict[str, Any]]:
    total_raw_rows = int(len(df))
    if total_raw_rows == 0:
        raise ValueError("Uploaded CSV contains no data rows.")

    df = df.copy()
    df.columns = df.columns.str.strip()

    has_label = "Label" in df.columns
    if has_label:
        df["Label"] = df["Label"].apply(normalize_label_text)

    missing_selected = [col for col in selected_features if col not in df.columns]
    if missing_selected:
        raise ValueError(
            f"CSV is missing {len(missing_selected)} required flow columns. "
            f"First missing: {', '.join(missing_selected[:6])}"
        )

    feat_df = df[selected_features].copy()
    for col in selected_features:
        feat_df[col] = pd.to_numeric(feat_df[col], errors="coerce").astype(np.float32)

    feat_df = feat_df.replace([np.inf, -np.inf], np.nan)
    valid_mask = ~feat_df.isna().any(axis=1)
    dropped_invalid = int((~valid_mask).sum())

    clean_df = feat_df.loc[valid_mask].reset_index(drop=True)
    if len(clean_df) == 0:
        raise ValueError(
            "All rows contained missing, non-numeric, or infinite values after preprocessing."
        )

    ground_truth_labels: Optional[List[str]] = None
    known_class_set = set(class_names)
    if has_label:
        raw_lbls = df.loc[valid_mask, "Label"].tolist()
        if all(lbl in known_class_set for lbl in raw_lbls):
            ground_truth_labels = raw_lbls

    meta = {
        "total_raw_rows": total_raw_rows,
        "valid_rows": int(len(clean_df)),
        "dropped_invalid_rows": dropped_invalid,
        "valid_indices": feat_df.index[valid_mask].tolist(),
        "ground_truth_labels": ground_truth_labels,
    }

    return clean_df.to_numpy(dtype=np.float32), clean_df, meta
