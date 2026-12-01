from fastapi import APIRouter, HTTPException
from app.services.model_service import registry

router = APIRouter(tags=["Model Evaluation & Optimization"])


@router.get("/api/model/metrics")
def get_model_metrics():
    if not registry.loaded:
        raise HTTPException(status_code=503, detail="Models are not loaded.")
    return registry.model_metrics


@router.get("/api/model/comparison")
def get_model_comparison():
    if not registry.loaded:
        raise HTTPException(status_code=503, detail="Models are not loaded.")
    return registry.model_comparison


@router.get("/api/optimization/results")
def get_optimization_results():
    if not registry.loaded:
        raise HTTPException(status_code=503, detail="Models are not loaded.")
    return registry.optimization_results
