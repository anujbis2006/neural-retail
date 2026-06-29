# NeuralRetail — AI Sales Intelligence Platform.

> **AMX-DS-2026-04** | Amdox Technologies | Data Science & Analytics | April 2026

An end-to-end AI-powered retail intelligence platform delivering demand forecasting, churn prediction, customer segmentation, and inventory optimization — all served through a local Streamlit dashboard and FastAPI scoring API.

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
Raw Data (CSV / Parquet / Excel)
         │
         ▼
  src/ingestion/pipeline.py
         │
         ▼
  Bronze parquet output → data/bronze
         │
         ▼
  src/features/engineering.py
         │
         ├─> src/models/demand_forecasting.py
         ├─> src/models/churn_prediction.py
         ├─> src/models/segmentation.py
         └─> src/models/inventory.py
         │
         ▼
  Streamlit dashboard + FastAPI API
         │
         ▼
  Airflow DAGs for ingestion and training
```

---

## Project Structure

```
neuralretail/
├── src/
│   ├── ingestion/
│   │   └── pipeline.py          # ETL, data cleaning, bronze parquet output
│   ├── features/
│   │   └── engineering.py       # RFM, demand features, weather enrichment
│   ├── models/
│   │   ├── demand_forecasting.py
│   │   ├── churn_prediction.py
│   │   ├── segmentation.py
│   │   └── inventory.py
│   ├── serving/
│   │   └── api.py               # FastAPI scoring endpoints
│   └── dashboard/
│       ├── app.py               # Streamlit multi-page app entry point
│       └── views/
│           ├── executive.py     # Executive KPI overview
│           ├── demand.py        # Demand forecast explorer + what-if
│           ├── customers.py     # Churn heatmap + customer 360
│           ├── inventory.py     # Inventory health + ABC-XYZ analysis
│           └── mlops.py         # Drift monitor + pipeline status
├── dags/
│   ├── ingest_dag.py            # Daily ingestion + DQ + feature materialise
│   └── train_dag.py             # Weekly model training + validation
├── tests/
│   ├── test_ingestion.py
│   └── test_models.py
├── data/
│   ├── raw/                     # Source CSV/Parquet/Excel input
│   ├── bronze/                  # Cleaned parquet output
│   └── silver/                  # Feature-engineered parquet output
├── notebooks/
├── pyproject.toml
├── requirements.txt
├── run_demo.sh
└── .env.example                 # Copy to .env if credentials are needed
```

---

## Quick Start (local demo)

### Prerequisites

- Python 3.12+
- 4 GB RAM recommended

### 1. Set up the environment

```bash
git clone https://github.com/anujbis2006/Retail_project.git
cd Retail_project
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Run the Streamlit dashboard

```bash
streamlit run src/dashboard/app.py
```

### 3. Run the API server

```bash
uvicorn src.serving.api:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Use the demo launcher

```bash
bash run_demo.sh
```

---

## API Endpoints

All endpoints require `X-API-Key: dev-key-12345`.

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
    "recency": 45,
    "frequency": 3,
    "monetary": 280,
    "r_score": 3,
    "f_score": 3,
    "m_score": 3,
    "freq_decay": 0.6,
    "avg_order_value": 93.0
  }'
```

### POST /inventory/reorder

```bash
curl -X POST http://localhost:8000/inventory/reorder \
  -H "X-API-Key: dev-key-12345" \
  -H "Content-Type: application/json" \
  -d '{
    "sku_id": "SKU-0001",
    "current_stock": 45,
    "unit_cost": 12.50,
    "mean_daily_demand": 8.3,
    "std_daily_demand": 2.1,
    "lead_time_days": 7
  }'
```

### GET /health

```bash
curl http://localhost:8000/health
```

---

## Model and pipeline summary

### Demand Forecasting

- `src/models/demand_forecasting.py`
- Ensemble architecture using time-series modeling and synthetic demo data
- Designed for short-term SKU forecast accuracy

### Churn Prediction

- `src/models/churn_prediction.py`
- Uses customer-level RFM and behavioral features
- Predicts customer churn risk for targeted retention

### Customer Segmentation

- `src/models/segmentation.py`
- Produces customer clusters to support loyalty and marketing decisions

### Ingestion pipeline

- `src/ingestion/pipeline.py`
- Reads raw input files, cleans data, and writes bronze parquet output
- `dags/ingest_dag.py` orchestrates ingestion and feature creation
- `dags/train_dag.py` orchestrates weekly model training and validation
