import io
from collections import Counter
from typing import Any, Dict

import numpy as np
import pandas as pd
from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score

from app.schemas.nids import PredictSingleRequest, PredictSingleResponse
from app.services.model_service import registry
from app.services.preprocess_service import prepare_batch_csv, prepare_single_flow_array
from app.utils.security import MAX_BATCH_ROWS, validate_and_read_csv_upload

router = APIRouter(tags=["Intrusion Prediction"])


@router.post("/api/predict", response_model=PredictSingleResponse)
def predict_single(request: PredictSingleRequest):
    if not registry.loaded:
        raise HTTPException(status_code=503, detail="Models are not loaded.")

    if request.model_type not in ("optimized", "baseline"):
        raise HTTPException(
            status_code=400, detail="model_type must be 'optimized' or 'baseline'."
        )

    model = (
        registry.optimized_model
        if request.model_type == "optimized"
        else registry.baseline_model
    )
    model_label = (
        "Optimized XGBoost (Hyper-Heuristic)"
        if request.model_type == "optimized"
        else "Baseline XGBoost"
    )

    try:
        arr, parsed_map = prepare_single_flow_array(
            payload=request.features,
            selected_features=registry.selected_features,
            medians=registry.medians,
            fill_missing_with_median=request.fill_missing_with_median,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    probs = model.predict_proba(arr)[0]
    pred_idx = int(np.argmax(probs))
    predicted_class = registry.class_names[pred_idx]
    is_attack = predicted_class != "BENIGN"

    benign_idx = registry.class_names.index("BENIGN")
    benign_prob = float(probs[benign_idx])
    attack_prob = float(1.0 - benign_prob)
    confidence = float(probs[pred_idx])

    class_probs = sorted(
        [
            {
                "class_name": cname,
                "probability": float(probs[i]),
                "is_attack": cname != "BENIGN",
            }
            for i, cname in enumerate(registry.class_names)
        ],
        key=lambda x: x["probability"],
        reverse=True,
    )

    sorted_schema = sorted(
        registry.feature_schema, key=lambda x: x["importance"], reverse=True
    )[:10]
    key_signals = []
    for item in sorted_schema:
        fname = item["name"]
        val = float(parsed_map[fname])
        med = float(item["median"])
        std = float(item["std"]) if item["std"] > 1e-9 else 1.0
        key_signals.append(
            {
                "feature": fname,
                "value": val,
                "training_median": med,
                "importance": float(item["importance"]),
                "z_score": float((val - med) / std),
            }
        )

    input_summary = {
        "Destination Port": float(parsed_map.get("Destination Port", 0.0)),
        "Flow Duration": float(parsed_map.get("Flow Duration", 0.0)),
        "Total Fwd Packets": float(parsed_map.get("Total Fwd Packets", 0.0)),
        "Total Backward Packets": float(parsed_map.get("Total Backward Packets", 0.0)),
        "Flow Bytes/s": float(parsed_map.get("Flow Bytes/s", 0.0)),
        "Flow Packets/s": float(parsed_map.get("Flow Packets/s", 0.0)),
    }

    return {
        "predicted_class": predicted_class,
        "status": "ATTACK" if is_attack else "BENIGN",
        "is_attack": is_attack,
        "confidence": confidence,
        "attack_probability": attack_prob,
        "benign_probability": benign_prob,
        "model_used": model_label,
        "class_probabilities": class_probs,
        "input_summary": input_summary,
        "key_signals": key_signals,
    }


@router.post("/api/predict/batch")
async def predict_batch(
    file: UploadFile = File(...),
    model_type: str = Query(default="optimized"),
) -> Dict[str, Any]:
    if not registry.loaded:
        raise HTTPException(status_code=503, detail="Models are not loaded.")

    if model_type not in ("optimized", "baseline"):
        raise HTTPException(
            status_code=400, detail="model_type must be 'optimized' or 'baseline'."
        )

    safe_name, raw_bytes = await validate_and_read_csv_upload(file)

    try:
        stream = io.BytesIO(raw_bytes)
        try:
            df = pd.read_csv(stream, encoding="utf-8", low_memory=False)
        except UnicodeDecodeError:
            stream.seek(0)
            df = pd.read_csv(stream, encoding="latin1", low_memory=False)
    except Exception as exc:
        raise HTTPException(
            status_code=400, detail="Failed to parse uploaded CSV file."
        ) from exc

    if len(df) > MAX_BATCH_ROWS:
        raise HTTPException(
            status_code=413,
            detail=f"CSV contains {len(df):,} rows. Maximum supported per batch is {MAX_BATCH_ROWS:,}.",
        )

    try:
        X_batch, clean_df, meta = prepare_batch_csv(
            df=df,
            raw_feature_names=registry.raw_feature_names,
            selected_features=registry.selected_features,
            class_names=registry.class_names,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    model = (
        registry.optimized_model
        if model_type == "optimized"
        else registry.baseline_model
    )
    model_label = (
        "Optimized XGBoost (Hyper-Heuristic)"
        if model_type == "optimized"
        else "Baseline XGBoost"
    )

    probs = model.predict_proba(X_batch)
    pred_indices = np.argmax(probs, axis=1)
    benign_idx = registry.class_names.index("BENIGN")

    predicted_labels = [registry.class_names[int(idx)] for idx in pred_indices]
    category_counts = dict(Counter(predicted_labels))

    benign_count = int(category_counts.get("BENIGN", 0))
    attack_count = int(len(predicted_labels) - benign_count)

    max_preview = min(len(clean_df), 500)
    rows_preview = []
    gt_labels = meta["ground_truth_labels"]

    for i in range(max_preview):
        p_idx = int(pred_indices[i])
        p_label = predicted_labels[i]
        is_atk = p_label != "BENIGN"
        benign_p = float(probs[i, benign_idx])
        atk_p = float(1.0 - benign_p)
        conf = float(probs[i, p_idx])

        row_obj: Dict[str, Any] = {
            "row_index": int(meta["valid_indices"][i]) + 1,
            "predicted_class": p_label,
            "status": "ATTACK" if is_atk else "BENIGN",
            "is_attack": is_atk,
            "confidence": conf,
            "attack_probability": atk_p,
            "benign_probability": benign_p,
            "destination_port": int(clean_df.iloc[i].get("Destination Port", 0)),
            "flow_duration": float(clean_df.iloc[i].get("Flow Duration", 0.0)),
            "total_fwd_packets": float(clean_df.iloc[i].get("Total Fwd Packets", 0.0)),
            "fwd_pkt_len_max": float(clean_df.iloc[i].get("Fwd Packet Length Max", 0.0)),
        }
        if gt_labels is not None:
            row_obj["true_label"] = gt_labels[i]
            row_obj["is_correct"] = p_label == gt_labels[i]
        rows_preview.append(row_obj)

    evaluation = None
    if gt_labels is not None:
        y_true_idx = registry.label_encoder.transform(gt_labels)
        evaluation = {
            "accuracy": float(accuracy_score(y_true_idx, pred_indices)),
            "precision_macro": float(
                precision_score(y_true_idx, pred_indices, average="macro", zero_division=0)
            ),
            "recall_macro": float(
                recall_score(y_true_idx, pred_indices, average="macro", zero_division=0)
            ),
            "macro_f1": float(
                f1_score(y_true_idx, pred_indices, average="macro", zero_division=0)
            ),
            "weighted_f1": float(
                f1_score(y_true_idx, pred_indices, average="weighted", zero_division=0)
            ),
            "confusion_matrix": confusion_matrix(
                y_true_idx, pred_indices, labels=list(range(len(registry.class_names)))
            ).tolist(),
        }

    return {
        "filename": safe_name,
        "model_used": model_label,
        "summary": {
            "total_raw_rows": meta["total_raw_rows"],
            "valid_rows": meta["valid_rows"],
            "dropped_invalid_rows": meta["dropped_invalid_rows"],
            "benign_count": benign_count,
            "attack_count": attack_count,
            "attack_rate": float(attack_count / meta["valid_rows"]),
            "category_counts": category_counts,
            "truncated_preview": len(clean_df) > max_preview,
            "preview_count": max_preview,
        },
        "evaluation": evaluation,
        "results": rows_preview,
    }
