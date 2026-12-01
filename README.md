# CyberSentinel IDS — CICIDS2017 Multiclass Hyper-Heuristic XGBoost

Full-stack Network Intrusion Detection System classifying **CICIDS2017** network traffic flows into **BENIGN** and all **14 cyberattack categories** using **XGBoost** and **Hyper-Heuristic Optimization (H1–H4)**.

## Supported Traffic Classes (15 Classes)

- **BENIGN**
- **14 Cyberattack Categories**: `FTP-Patator`, `SSH-Patator`, `DoS slowloris`, `DoS Slowhttptest`, `DoS Hulk`, `DoS GoldenEye`, `Heartbleed`, `Web Attack - Brute Force`, `Web Attack - XSS`, `Web Attack - Sql Injection`, `Infiltration`, `Bot`, `PortScan`, `DDoS`

> **Operational Scope Note**: This system is an ML-based intrusion detection prototype operating on manual 70-feature flow entries and uploaded CICIDS2017 CSV exports. It is not a live packet sniffer or inline network firewall.

## Project Structure

```text
├── ml/                            # Offline 9-step ML training & optimization pipeline
│   ├── data_preprocessing.py      # Streaming chunked loader, float32 cleaning, 60/20/20 split, train-only VarianceThreshold
│   ├── baseline_xgboost.py        # Multiclass XGBoost (objective='multi:softprob', balanced sample weights)
│   ├── model_evaluation.py        # Accuracy, Macro/Weighted F1, Log Loss, Confusion Matrix, Timing
│   ├── hyper_heuristic.py         # H1–H4 search optimizing Validation Macro F1 across 9 parameters
│   ├── optimized_xgboost.py       # Final optimized multiclass XGBoost trainer
│   ├── model_comparison.py        # Untouched test-set comparison (Baseline vs Optimized)
│   └── run_pipeline.py            # End-to-end orchestrator saving models & artifacts
├── backend/
│   ├── app/
│   │   ├── main.py                # FastAPI app + Swagger UI (/docs) + CORS
│   │   ├── routes/                # /api/health, /api/dashboard, /api/predict, /api/predict/batch, /api/model/*, /api/optimization/results
│   │   ├── services/              # ModelRegistry (startup loader) & preprocessing service
│   │   ├── schemas/               # Pydantic request/response contracts
│   │   └── utils/                 # Upload size, filename, CSV security validation
│   ├── models/                    # Saved baseline_xgboost.pkl, optimized_xgboost.pkl, label_encoder.pkl, feature_selector.pkl
│   ├── artifacts/                 # Saved metrics, comparison, optimization history, feature schema, 15-class samples
│   ├── Dockerfile
│   └── requirements.txt
├── src/                           # React + Vite + Tailwind CSS + Recharts dark SOC dashboard
│   ├── pages/                     # DashboardPage, DetectionPage, ResultsPage, EvaluationPage, AboutPage
│   ├── charts/                    # Recharts charts & 15x15 confusion matrix heatmap
│   ├── services/                  # Typed REST client
│   └── types/                     # TypeScript definitions
├── server.ts                      # Express gateway serving frontend & proxying /api + /docs to FastAPI
└── .env.example
```

## Local Setup & Execution

### 1. Train & Export Multiclass Models (Offline)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd ..
PYTHONPATH=ml backend/.venv/bin/python ml/run_pipeline.py
```

### 2. Run Backend & Frontend Locally

```bash
npm install
npm run dev
```

- Web UI: `http://localhost:3000`
- FastAPI Swagger UI: `http://localhost:3000/docs` (proxied from FastAPI on port `8001`)

## Free-Tier Production Deployment

### Option 1: Split Hosting (Recommended)
1. **Backend (Hugging Face Spaces Docker SDK or Render Web Service)**:
   - Deploy `backend/` using `backend/Dockerfile` (`uvicorn app.main:app --host 0.0.0.0 --port 8000`).
   - Set `CORS_ORIGINS` to your frontend domain.
2. **Frontend (Vercel or Netlify)**:
   - Build command: `npm run build`
   - Output directory: `dist`
   - Environment variable: `VITE_API_BASE_URL=https://your-fastapi-space-url`

### Option 2: Unified Node + Python Container
- Run `npm run build` followed by `npm start`.
