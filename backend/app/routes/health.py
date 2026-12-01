from fastapi import APIRouter
from app.services.model_service import registry

router = APIRouter(tags=["Health"])


@router.get("/api/health")
def health():
    return {
        "status": "ok" if registry.loaded else "uninitialized",
        "model_loaded": registry.loaded,
        "models": ["Optimized XGBoost", "Baseline XGBoost"],
        "num_classes": len(registry.class_names),
        "selected_feature_count": len(registry.selected_features),
        "raw_feature_count": len(registry.raw_feature_names),
    }
