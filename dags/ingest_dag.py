import os
import sys

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


default_args = {
    "owner": "neuralretail",
    "depends_on_past": False,
    "email_on_failure": False,
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
    "retry_exponential_backoff": True,
}


def task_ingest_bronze(**context):
    from src.ingestion.pipeline import run_ingestion_pipeline

    source_file = os.getenv(
        "NEURALRETAIL_SOURCE_FILE",
        os.path.join(PROJECT_ROOT, "data", "raw", "online_retail_II.csv"),
    )
    source_file = os.path.abspath(source_file)
    result = run_ingestion_pipeline(source_file)

    context["ti"].xcom_push(key="rows_loaded", value=result["rows_loaded"])
    context["ti"].xcom_push(key="dq_score", value=result["dq_score"])
    context["ti"].xcom_push(key="bronze_path", value=result["bronze_path"])

    print(
        f"Ingestion complete: {result['rows_loaded']:,} rows | DQ: {result['dq_score']}% | {result['elapsed_seconds']:.1f}s"
    )
    return result


def task_validate_dq(**context):
    dq_score = context["ti"].xcom_pull(task_ids="ingest_bronze", key="dq_score")
    HARD_FAIL_THRESHOLD = 95.0
    WARN_THRESHOLD = 98.0

    if dq_score is None:
        raise ValueError("DQ score not found in XCom — ingestion task may have failed.")

    if dq_score < HARD_FAIL_THRESHOLD:
        raise ValueError(
            f"DQ score {dq_score}% is below the hard-fail threshold of {HARD_FAIL_THRESHOLD}%. "
            "Pipeline halted. Investigate raw data quality."
        )

    if dq_score < WARN_THRESHOLD:
        print(
            f"⚠️  DQ score {dq_score}% is below warning threshold {WARN_THRESHOLD}%. Monitor closely."
        )
    else:
        print(f"✅ DQ score {dq_score}% passes validation.")

    return dq_score


def task_feature_materialize(**context):
    from src.features.engineering import (
        compute_rfm,
        compute_demand_features,
        add_weather_features,
    )
    import pandas as pd

    bronze_path = context["ti"].xcom_pull(task_ids="ingest_bronze", key="bronze_path")

    if not bronze_path:
        print("No bronze path in XCom — skipping feature materialisation.")
        return

    df = pd.read_parquet(bronze_path)
    df["transaction_date"] = pd.to_datetime(df["transaction_date"])

    rfm = compute_rfm(df)
    print(
        f"RFM computed: {len(rfm):,} customers | segments: {rfm['segment'].value_counts().to_dict()}"
    )

    demand_features = compute_demand_features(df)
    demand_features = add_weather_features(demand_features)
    print(
        f"Demand features: {len(demand_features):,} rows | {demand_features['sku_id'].nunique():,} SKUs"
    )

    context["ti"].xcom_push(key="n_customers", value=len(rfm))
    context["ti"].xcom_push(key="n_sku_days", value=len(demand_features))


def task_notify_success(**context):
    import json
    import urllib.request

    rows = context["ti"].xcom_pull(task_ids="ingest_bronze", key="rows_loaded")
    dq = context["ti"].xcom_pull(task_ids="ingest_bronze", key="dq_score")
    customers = context["ti"].xcom_pull(task_ids="feature_materialize", key="n_customers")
    run_date = context["ds"]

    rows_display = f"{rows:,}" if isinstance(rows, int) else str(rows or "?")
    customers_display = f"{customers:,}" if isinstance(customers, int) else str(customers or "?")
    dq_display = str(dq if dq is not None else "?")

    message = (
        f"✅ *NeuralRetail ingestion pipeline complete* [{run_date}]\n"
        f"• Rows loaded: {rows_display} | DQ score: {dq_display}%\n"
        f"• Customers with RFM: {customers_display}\n"
        f"• Next: demand forecast training at 03:00 UTC Sunday"
    )

    webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    if webhook_url:
        payload = json.dumps({"text": message}).encode("utf-8")
        req = urllib.request.Request(
            webhook_url, data=payload, headers={"Content-Type": "application/json"}
        )
        try:
            urllib.request.urlopen(req, timeout=10)
            print("Slack notification sent.")
        except Exception as e:
            print(f"Slack notification failed (non-fatal): {e}")
    else:
        print(f"SLACK_WEBHOOK_URL not set — would have posted:\n{message}")


with DAG(
    dag_id="neuralretail_ingest",
    default_args=default_args,
    description="Daily ingestion pipeline from raw source to feature materialisation",
    schedule_interval="0 2 * * *",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["neuralretail", "ingestion", "etl"],
    doc_md="""
NeuralRetail daily ingestion pipeline.

Runs daily at 02:00 UTC.

Steps
1. ingest_bronze reads raw source and writes bronze parquet.
2. validate_dq checks data quality and fails if score is too low.
3. feature_materialize computes RFM and demand features.
4. notify_success sends a summary notification.

SLA
Entire pipeline must complete in under four minutes.
""",
) as dag:

    start = EmptyOperator(task_id="start")

    ingest_bronze = PythonOperator(
        task_id="ingest_bronze",
        python_callable=task_ingest_bronze,
        doc_md="Ingest raw source data into bronze layer.",
    )

    validate_dq = PythonOperator(
        task_id="validate_dq",
        python_callable=task_validate_dq,
        doc_md="Validate data quality from ingestion.",
    )

    feature_materialize = PythonOperator(
        task_id="feature_materialize",
        python_callable=task_feature_materialize,
        doc_md="Create feature sets for model training.",
    )

    notify_success = PythonOperator(
        task_id="notify_success",
        python_callable=task_notify_success,
        doc_md="Send a pipeline completion notification.",
    )

    end = EmptyOperator(task_id="end")

    start >> ingest_bronze >> validate_dq >> feature_materialize >> notify_success >> end
