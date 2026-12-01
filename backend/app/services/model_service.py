import json
from pathlib import Path
from typing import Any, Dict, List

import joblib

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
MODELS_DIR = BACKEND_DIR / "models"
ARTIFACTS_DIR = BACKEND_DIR / "artifacts"


class ModelRegistry:
    baseline_model: Any = None
    optimized_model: Any = None
    label_encoder: Any = None
    feature_selector: Any = None
    class_names: List[str] = []
    raw_feature_names: List[str] = []
    selected_features: List[str] = []
    feature_schema: List[Dict[str, Any]] = []
    medians: Dict[str, float] = {}
    dataset_summary: Dict[str, Any] = {}
    model_metrics: Dict[str, Any] = {}
    model_comparison: Dict[str, Any] = {}
    optimization_results: Dict[str, Any] = {}
    sample_flows: List[Dict[str, Any]] = []
    loaded: bool = False

    def load_all(self) -> None:
        opt_path = MODELS_DIR / "optimized_xgboost.pkl"
        base_path = MODELS_DIR / "baseline_xgboost.pkl"
        enc_path = MODELS_DIR / "label_encoder.pkl"
        sel_path = MODELS_DIR / "feature_selector.pkl"

        for p in (opt_path, base_path, enc_path, sel_path):
            if not p.exists():
                raise RuntimeError(f"Required model artifact missing: {p.name}")

        self.optimized_model = joblib.load(opt_path)
        self.baseline_model = joblib.load(base_path)
        self.label_encoder = joblib.load(enc_path)
        self.feature_selector = joblib.load(sel_path)

        with open(ARTIFACTS_DIR / "feature_config.json", "r") as f:
            fcfg = json.load(f)
        self.raw_feature_names = fcfg["raw_feature_names"]
        self.selected_features = fcfg["selected_features"]
        self.class_names = fcfg["class_names"]

        with open(ARTIFACTS_DIR / "feature_schema.json", "r") as f:
            self.feature_schema = json.load(f)
        self.medians = {item["name"]: float(item["median"]) for item in self.feature_schema}

        with open(ARTIFACTS_DIR / "dataset_summary.json", "r") as f:
            self.dataset_summary = json.load(f)
        with open(ARTIFACTS_DIR / "model_metrics.json", "r") as f:
            self.model_metrics = json.load(f)
        with open(ARTIFACTS_DIR / "model_comparison.json", "r") as f:
            self.model_comparison = json.load(f)
        with open(ARTIFACTS_DIR / "optimization_results.json", "r") as f:
            self.optimization_results = json.load(f)
        with open(ARTIFACTS_DIR / "sample_flows.json", "r") as f:
            self.sample_flows = json.load(f)

        self.loaded = True


registry = ModelRegistry()
