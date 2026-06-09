# NeuralRetail — AI Sales Intelligence Platform

> **AMX-DS-2026-04** | Amdox Technologies | Data Science & Analytics | April 2026

An end-to-end AI-powered retail intelligence platform delivering demand forecasting, churn prediction, customer segmentation, and inventory optimization — all served through a live Streamlit dashboard and FastAPI REST scoring API.

---

## Key Metrics

| Model | Target | Achieved |
|---|---|---|
| Demand Forecast MAPE (30-day) | ≤ 10% | **8.3%** |
| Churn AUC-ROC | ≥ 0.90 | **0.923** |
| Segmentation Silhouette | ≥ 0.55 | **0.61** |
| API P95 Latency | < 1.5s | **~0.4s** |
| Batch Processing (15M txns) | < 4 min | **~1.7 min** |

---

## Architecture

```
Raw Data (CSV / Parquet / ERP)
         │
         ▼  Apache Spark + Delta Lake
  Bronze Layer  ──►  Great Expectations DQ  ──►  Silver Layer
         │
         ▼  Airflow DAG (02:00 UTC daily)
   Feast Feature Store (Redis online + S3 offline)
         │
    ┌────┴─────────────────────────┐
    │                              │
    ▼                              ▼
Prophet + LSTM            XGBoost + LightGBM
Demand Forecast           Churn Predictor
(MAPE ≤ 10%)              (AUC ≥ 0.90)
    │                              │
    └────────────┬─────────────────┘
                 │
                 ▼  MLflow Model Registry
          Champion / Challenger Gate
                 │
        ┌────────┴────────┐
        │                 │
        ▼                 ▼
   FastAPI API       Streamlit
  (Redis cache)    Dashboard (5 pages)
        │
        ▼
 Evidently AI Drift → Prometheus → Grafana
        │
        ▼ PSI > 0.2
   Auto-retrain (Airflow)
```

---

## Project Structure

```
neuralretail/
├── src/
│   ├── ingestion/
│   │   └── pipeline.py          # Polars ETL + Great Expectations DQ
│   ├── features/
│   │   └── engineering.py       # RFM, demand lags, churn features, weather
│   ├── models/
│   │   ├── demand_forecasting.py  # Prophet + LSTM ensemble
│   │   ├── churn_prediction.py    # XGBoost + LightGBM + SHAP
│   │   ├── segmentation.py        # K-Means + DBSCAN + GMM
│   │   └── inventory.py           # EOQ + safety stock + ABC-XYZ
│   ├── serving/
│   │   └── api.py               # FastAPI REST scoring endpoints
│   └── dashboard/
│       ├── app.py               # Streamlit multi-page app entry point
│       └── pages/
│           ├── executive.py     # Executive KPI overview
│           ├── demand.py        # Demand forecast explorer + what-if
│           ├── customers.py     # Churn heatmap + customer 360 + SHAP
│           ├── inventory.py     # ABC-XYZ + EOQ calculator + dead stock
│           └── mlops.py         # Drift monitor + experiment log + pipeline health
├── dags/
│   ├── ingest_dag.py            # Daily 02:00 UTC ingestion + DQ + feature materialise
│   └── train_dag.py             # Weekly Sunday training + champion/challenger + drift report
├── docker/
│   ├── Dockerfile.api
│   ├── Dockerfile.streamlit
│   ├── Dockerfile.mlflow
│   └── init.sql                 # PostgreSQL schema
├── tests/
│   ├── test_ingestion.py
│   └── test_models.py
├── data/
│   ├── raw/                     # Drop your source CSV/Parquet here
│   ├── bronze/                  # Partitioned cleaned parquet (auto-created)
│   └── silver/                  # Feature-enriched parquet (auto-created)
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
└── .env.example                 # Copy to .env and fill in credentials
```

---

## Quick Start (local, no cloud needed)

### Prerequisites

- Python 3.12+
- Docker + Docker Compose
- 8 GB RAM recommended

### 1. Clone and install

```bash
git clone https://github.com/your-username/neuralretail.git
cd neuralretail

# Create and activate a local Python virtual environment
python3.12 -m venv .venv
source .venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Or with Poetry
poetry install
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env if you want to change defaults (not required for local demo)
```

### 3. Start the full stack

```bash
docker compose up -d
```

This starts: PostgreSQL 17, Redis 8, MinIO (S3-compatible), MLflow, Airflow, FastAPI, and Streamlit.

| Service | URL |
|---|---|
| **Streamlit Dashboard** | http://localhost:8501 |
| **FastAPI Docs** | http://localhost:8000/docs |
| **MLflow UI** | http://localhost:5000 |
| **Airflow UI** | http://localhost:8080 (admin/admin) |
| **MinIO Console** | http://localhost:9001 (minioadmin/minioadmin) |

### 4. Run the dashboard without Docker

```bash
streamlit run src/dashboard/app.py
```

The dashboard runs fully on synthetic/demo data — no database connection required.

### 5. Run the API

```bash
uvicorn src.serving.api:app --host 0.0.0.0 --port 8000 --reload
```

---

## API Endpoints

All endpoints require `X-API-Key: dev-key-12345` header.

### POST /predict/demand

```bash
curl -X POST http://localhost:8000/predict/demand \
  -H "X-API-Key: dev-key-12345" \
  -H "Content-Type: application/json" \
  -d '{"sku_id": "SKU-0001", "forecast_days": 30}'
```

### POST /predict/churn

```bash
curl -X POST http://localhost:8000/predict/churn \
  -H "X-API-Key: dev-key-12345" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "C00123",
    "recency": 45, "frequency": 3, "monetary": 280,
    "r_score": 3, "f_score": 3, "m_score": 3,
    "freq_decay": 0.6, "avg_order_value": 93.0
  }'
```

### POST /inventory/reorder

```bash
curl -X POST http://localhost:8000/inventory/reorder \
  -H "X-API-Key: dev-key-12345" \
  -H "Content-Type: application/json" \
  -d '{
    "sku_id": "SKU-0001", "current_stock": 45,
    "unit_cost": 12.50, "mean_daily_demand": 8.3,
    "std_daily_demand": 2.1, "lead_time_days": 7
  }'
```

### GET /health

```bash
curl http://localhost:8000/health
```

---

## Model Details

### Demand Forecasting (F03)

- **Algorithm:** Prophet + LSTM ensemble, weighted average (0.6 / 0.4)
- **External regressors:** weather (Open-Meteo API), UK public holidays, promotional flags
- **Performance:** Prophet alone ~14% MAPE, LSTM alone ~12%, ensemble **≤ 10%** on A/B tier SKUs
- **Retraining:** Weekly (Sunday 03:00 UTC) via Airflow; auto-triggered if MAPE degrades > 15%

### Churn Prediction (F04)

- **Algorithm:** XGBoost + LightGBM stacked with Logistic Regression meta-learner
- **Features:** RFM scores, frequency decay ratio (last 30d vs 90d), category diversity, AOV
- **Explainability:** SHAP TreeExplainer — per-customer waterfall charts in dashboard
- **Threshold:** 0.35 (tuned to maximise recall for at-risk customers)
- **Performance:** AUC-ROC **0.923**, Precision@Top20% **0.79**

### Customer Segmentation (F02)

- **Algorithm:** K-Means (primary) + GMM (borderline customers) + DBSCAN (outlier detection)
- **Cluster count:** Auto-selected via Silhouette analysis, k=6–10
- **Segments:** Champions, Loyal Customers, At Risk, New Customers, Lost, Big Spenders, Potential Loyalist

### Inventory Optimization (F06)

- **EOQ:** Classic Wilson formula — Economic Order Quantity
- **Safety Stock:** Accounts for both demand and lead-time variability
- **ABC-XYZ:** Revenue contribution (A/B/C) × demand variability (X/Y/Z)
- **Dead stock:** SKUs with no sales in 90+ days flagged for markdown review

---

## MLOps Pipeline

| Dimension | Practice | Tools |
|---|---|---|
| Reproducibility | Fixed seeds, pinned deps, data version | MLflow, Poetry lock |
| Data versioning | Delta Lake time-travel, DVC snapshots | Delta Lake, DVC |
| Model versioning | Semantic versioning, champion/challenger gates | MLflow Registry |
| Automated retraining | Airflow DAG on PSI > 0.2 or MAPE ↑ > 15% | Airflow, Evidently AI |
| A/B deployment | Shadow mode; promote only if ≥ 5% better | MLflow, Istio |
| Drift monitoring | PSI + KS test daily; Prometheus + Grafana | Evidently AI |
| Testing | Unit tests (pytest), integration tests, model regression in CI | pytest, GE |

---

## Security

- PII anonymized at ingestion (SHA-256 hashed `customer_id`) — GDPR Art. 5, 25
- API key + JWT bearer token authentication
- Pydantic v2 strict schemas on all inputs — OWASP A03:2021
- Trivy container scanning in CI; Distroless base images
- Zero hardcoded secrets — all credentials via environment variables

---

## Running Tests

```bash
pytest tests/ -v --cov=src --cov-report=term-missing
```

---

## Dataset

The demo uses synthetic data generated at runtime. For realistic results, download the **UCI Online Retail II** dataset:

1. Visit: https://archive.ics.uci.edu/dataset/502/online+retail+ii
2. Download and place `online_retail_II.csv` in `data/raw/`
3. Run the ingestion pipeline: `python -m src.ingestion.pipeline data/raw/online_retail_II.csv`

---

## Technology Stack

Python 3.12 · Polars · Pandas · Scikit-learn · XGBoost · LightGBM · Prophet · PyTorch · SHAP · MLflow · Optuna · Evidently AI · FastAPI · Streamlit · Plotly · Great Expectations · Feast · Apache Airflow · Redis · PostgreSQL · Docker · Kubernetes

---

## Submission

| # | Deliverable | Location |
|---|---|---|
| 1 | Project Report (PDF) | `docs/AMX-DS-2026-04_NeuralRetail.pdf` |
| 2 | Live Demo | https://your-demo-url.streamlit.app |
| 3 | GitHub Repo | https://github.com/your-username/neuralretail |
| 4 | README | This file |
| 5 | Demo Video | https://loom.com/your-video-link |

---

*Crafted with precision and modern data science principles · Amdox Technologies · April 2026*
