from typing import Any, Dict, List
from pydantic import BaseModel, Field


class PredictSingleRequest(BaseModel):
    features: Dict[str, Any] = Field(
        ...,
        description="Mapping of CICIDS2017 flow feature names to finite numeric values.",
    )
    model_type: str = Field(
        default="optimized",
        description="Model selector: 'optimized' (default) or 'baseline'.",
    )
    fill_missing_with_median: bool = Field(
        default=False,
        description="If true, fills omitted features using training set median values.",
    )


class ClassProbability(BaseModel):
    class_name: str
    probability: float
    is_attack: bool


class KeySignal(BaseModel):
    feature: str
    value: float
    training_median: float
    importance: float
    z_score: float


class PredictSingleResponse(BaseModel):
    predicted_class: str
    status: str
    is_attack: bool
    confidence: float
    attack_probability: float
    benign_probability: float
    model_used: str
    class_probabilities: List[ClassProbability]
    input_summary: Dict[str, float]
    key_signals: List[KeySignal]
