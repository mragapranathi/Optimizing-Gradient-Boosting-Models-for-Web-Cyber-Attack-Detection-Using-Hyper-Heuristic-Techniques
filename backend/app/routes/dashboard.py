from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.services.model_service import ARTIFACTS_DIR, registry

router = APIRouter(tags=["Dashboard & Metadata"])


@router.get("/api/dashboard")
def get_dashboard():
    if not registry.loaded:
        raise HTTPException(status_code=503, detail="Models are not loaded.")

    ds = registry.dataset_summary
    base_metrics = registry.model_metrics["baseline"]["metrics"]
    opt_metrics = registry.model_metrics["optimized"]["metrics"]

    working_dist = ds["working_class_distribution"]
    benign_working = int(working_dist.get("BENIGN", 0))
    attack_working = int(ds["working_total_rows"] - benign_working)

    cleaned_dist = ds["cleaned_class_distribution"]
    benign_cleaned = int(cleaned_dist.get("BENIGN", 0))
    attack_cleaned = int(ds["cleaned_total_rows"] - benign_cleaned)

    return {
        "project_title": "Intelligent Network Intrusion Detection System",
        "dataset_name": "CICIDS2017",
        "selected_model": "Optimized XGBoost (Hyper-Heuristic)",
        "supported_classes": registry.class_names,
        "total_supported_categories": len(registry.class_names),
        "total_attack_categories": len(registry.class_names) - 1,
        "dataset": ds,
        "traffic_distribution": {
            "working": {"benign": benign_working, "malicious": attack_working},
            "cleaned_corpus": {"benign": benign_cleaned, "malicious": attack_cleaned},
        },
        "baseline_summary": {
            "accuracy": base_metrics["accuracy"],
            "macro_f1": base_metrics["macro_f1"],
            "weighted_f1": base_metrics["weighted_f1"],
            "precision_macro": base_metrics["precision_macro"],
            "recall_macro": base_metrics["recall_macro"],
            "train_time_seconds": base_metrics["train_time_seconds"],
        },
        "optimized_summary": {
            "accuracy": opt_metrics["accuracy"],
            "macro_f1": opt_metrics["macro_f1"],
            "weighted_f1": opt_metrics["weighted_f1"],
            "precision_macro": opt_metrics["precision_macro"],
            "recall_macro": opt_metrics["recall_macro"],
            "train_time_seconds": opt_metrics["train_time_seconds"],
        },
    }


@router.get("/api/features")
def get_features():
    if not registry.loaded:
        raise HTTPException(status_code=503, detail="Models are not loaded.")
    return {
        "selected_count": len(registry.selected_features),
        "raw_count": len(registry.raw_feature_names),
        "features": registry.feature_schema,
    }


@router.get("/api/samples")
def get_samples():
    if not registry.loaded:
        raise HTTPException(status_code=503, detail="Models are not loaded.")
    return {
        "count": len(registry.sample_flows),
        "samples": registry.sample_flows,
    }


@router.get("/api/samples/csv")
def download_sample_csv():
    csv_path = ARTIFACTS_DIR / "sample_multiclass_flows.csv"
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="Sample multiclass CSV not found.")
    return FileResponse(
        path=str(csv_path),
        media_type="text/csv",
        filename="cicids2017_15class_sample_flows.csv",
    )
