"""
FastAPI Application Entrypoint for CyberSentinel IDS (CICIDS2017 Multiclass XGBoost).
Exposes Swagger UI at /docs and loads pre-trained models once on startup.
"""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import dashboard, health, model, predict
from app.services.model_service import registry


@asynccontextmanager
async def lifespan(_app: FastAPI):
    registry.load_all()
    yield


app = FastAPI(
    title="CyberSentinel IDS — CICIDS2017 Hyper-Heuristic XGBoost API",
    description=(
        "Multiclass Network Intrusion Detection System classifying CICIDS2017 flow features "
        "into BENIGN and 14 cyberattack categories using Hyper-Heuristic Optimized XGBoost."
    ),
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

cors_env = os.getenv("CORS_ORIGINS", "*")
allowed_origins = (
    [o.strip() for o in cors_env.split(",") if o.strip()]
    if cors_env != "*"
    else ["*"]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(dashboard.router)
app.include_router(predict.router)
app.include_router(model.router)
