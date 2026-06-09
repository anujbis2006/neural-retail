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
    "retries": 2,
    "retry_delay": timedelta(minutes=10),
}


def task_check_drift(**context):
    force_retrain = os.getenv("FORCE_RETRAIN", "false").lower() == "true"
    psi_threshold = float(os.getenv("PSI_THRESHOLD", "0.2"))

    import random

    random.seed(42)
    current_psi = float(
        os.getenv("CURRENT_PSI", str(round(random.uniform(0.05, 0.25), 3)))
    )

    print(
        f"Current PSI: {current_psi} | Threshold: {psi_threshold} | Force: {force_retrain}"
    )
    context["ti"].xcom_push(key="current_psi", value=current_psi)

    needs_retrain = force_retrain or current_psi > psi_threshold
    context["ti"].xcom_push(key="needs_retrain", value=needs_retrain)
    return needs_retrain


def task_train_demand(**context):
    import numpy as np
    import pandas as pd
    from src.models.demand_forecasting import DemandForecastEnsemble

    print("Training demand forecast model...")

    np.random.seed(42)
    dates = pd.date_range("2023-01-01", "2024-12-31", freq="D")
    n = len(dates)
    test_df = pd.DataFrame(
        {
            "sku_id": "SKU001",
            "transaction_date": dates,
            "demand": np.maximum(
                50
                + 20 * np.sin(2 * np.pi * np.arange(n) / 365)
                + np.random.normal(0, 5, n),
                0,
            ),
            "is_holiday": 0,
        }
    )

    ensemble = DemandForecastEnsemble()
    ensemble.fit(test_df, "SKU001")

    split = len(test_df) - 30
    metrics = ensemble.evaluate(test_df.iloc[split:])

    context["ti"].xcom_push(key="demand_mape", value=metrics["mape_pct"])
    context["ti"].xcom_push(key="demand_meets_target", value=metrics["mape_pct"] <= 10.0)
    print(f"Demand model MAPE: {metrics['mape_pct']}% | Target: ≤ 10%")
    return metrics


def task_train_churn(**context):
    import numpy as np
    import pandas as pd
    from src.models.churn_prediction import ChurnPredictor

    print("Training churn prediction model...")

    np.random.seed(42)
    n = 2000
    dummy = pd.DataFrame(
        {
            "customer_id": [f"C{i:04d}" for i in range(n)],
            "recency": np.random.exponential(30, n),
            "frequency": np.random.poisson(5, n),
            "monetary": np.random.exponential(200, n),
            "r_score": np.random.randint(1, 6, n),
            "f_score": np.random.randint(1, 6, n),
            "m_score": np.random.randint(1, 6, n),
            "category_diversity": np.random.randint(1, 10, n),
            "freq_last_30d": np.random.poisson(2, n),
            "freq_last_90d": np.random.poisson(5, n),
            "freq_decay": np.random.beta(2, 3, n),
            "avg_order_value": np.random.exponential(50, n),
            "churned": np.random.binomial(1, 0.25, n),
        }
    )

    split = int(len(dummy) * 0.8)
    predictor = ChurnPredictor()
    predictor.fit(dummy.iloc[:split], optimize=False)
    metrics = predictor.evaluate(dummy.iloc[split:])

    context["ti"].xcom_push(key="churn_auc", value=metrics["auc_roc"])
    context["ti"].xcom_push(key="churn_meets_target", value=metrics["auc_roc"] >= 0.90)
    print(f"Churn model AUC: {metrics['auc_roc']} | Target: ≥ 0.90")
    return metrics


def task_train_segmentation(**context):
    import numpy as np
    import pandas as pd
    from src.models.segmentation import CustomerSegmentation

    print("Training customer segmentation model...")

    np.random.seed(42)
    n = 1000
    dummy = pd.DataFrame(
        {
            "customer_id": [f"C{i:04d}" for i in range(n)],
            "recency": np.abs(np.random.normal(60, 45, n)),
            "frequency": np.random.poisson(4, n) + 1,
            "monetary": np.abs(np.random.normal(300, 200, n)),
            "r_score": np.random.randint(1, 6, n),
            "f_score": np.random.randint(1, 6, n),
            "m_score": np.random.randint(1, 6, n),
        }
    )

    seg = CustomerSegmentation(method="kmeans")
    seg.fit(dummy)

    context["ti"].xcom_push(key="silhouette", value=seg.silhouette)
    context["ti"].xcom_push(key="seg_meets_target", value=(seg.silhouette or 0) >= 0.55)
    print(f"Segmentation silhouette: {seg.silhouette} | Target: ≥ 0.55")
    return {"silhouette": seg.silhouette, "n_segments": seg.n_clusters}


def task_validate_models(**context):
    demand_mape = context["ti"].xcom_pull(task_ids="train_demand", key="demand_mape")
    churn_auc = context["ti"].xcom_pull(task_ids="train_churn", key="churn_auc")
    silhouette = context["ti"].xcom_pull(task_ids="train_segmentation", key="silhouette")

    demand_ok = demand_mape is not None and demand_mape <= 10.0
    churn_ok = churn_auc is not None and churn_auc >= 0.90
    seg_ok = silhouette is not None and silhouette >= 0.55

    print("Model validation results:")
    print(f"  Demand MAPE: {demand_mape}% {'✔' if demand_ok else '✘'}")
    print(f"  Churn AUC:   {churn_auc}   {'✔' if churn_ok else '✘'}")
    print(f"  Silhouette:  {silhouette}   {'✔' if seg_ok else '✘'}")

    if not (demand_ok and churn_ok and seg_ok):
        raise ValueError(
            "One or more models failed validation. Promotion to Production cancelled."
        )

    return {"demand_mape": demand_mape, "churn_auc": churn_auc, "silhouette": silhouette}


def task_promote_models(**context):
    demand_mape = context["ti"].xcom_pull(task_ids="train_demand", key="demand_mape")
    churn_auc = context["ti"].xcom_pull(task_ids="train_churn", key="churn_auc")

    champion_demand_mape = 9.8
    champion_churn_auc = 0.923

    demand_improve = (champion_demand_mape - demand_mape) / champion_demand_mape
    churn_improve = (churn_auc - champion_churn_auc) / champion_churn_auc

    print(f"Demand improvement: {demand_improve * 100:.1f}%")
    print(f"Churn improvement: {churn_improve * 100:.1f}%")

    if demand_improve >= 0.05:
        print("Demand model challenger will be promoted.")
    else:
        print("Demand model challenger retained.")

    if churn_improve >= 0.05:
        print("Churn model challenger will be promoted.")
    else:
        print("Churn model challenger retained.")


def task_run_drift_report(**context):
    from datetime import date

    report_date = date.today().isoformat()
    report_path = f"s3://neuralretail-artifacts/drift-reports/drift_{report_date}.html"

    print(f"Evidently AI drift report would be saved to: {report_path}")
    context["ti"].xcom_push(key="drift_report_path", value=report_path)


def task_notify_completion(**context):
    demand_mape = context["ti"].xcom_pull(task_ids="train_demand", key="demand_mape")
    churn_auc = context["ti"].xcom_pull(task_ids="train_churn", key="churn_auc")
    silhouette = context["ti"].xcom_pull(task_ids="train_segmentation", key="silhouette")
    psi = context["ti"].xcom_pull(task_ids="check_drift", key="current_psi")
    run_date = context["ds"]

    message = (
        f"NeuralRetail weekly training complete [{run_date}]\n"
        f"Demand MAPE: {demand_mape}% | Churn AUC: {churn_auc} | Silhouette: {silhouette}\n"
        f"PSI: {psi}"
    )
    print(message)


with DAG(
    dag_id="neuralretail_train",
    default_args=default_args,
    description="Weekly model training and drift retraining pipeline",
    schedule_interval="0 3 * * 0",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["neuralretail", "training", "mlops"],
    doc_md="""
NeuralRetail weekly training pipeline.

Runs every Sunday at 03:00 UTC.

Steps
1. check_drift decides whether retraining is needed.
2. train_demand fits the demand model.
3. train_churn fits the churn model.
4. train_segmentation fits the segmentation model.
5. validate_models checks metrics.
6. promote_models decides whether to promote challengers.
7. run_drift_report writes a report path.
8. notify_completion prints a summary.
""",
) as dag:

    start = EmptyOperator(task_id="start")

    check_drift = PythonOperator(task_id="check_drift", python_callable=task_check_drift)
    train_demand = PythonOperator(task_id="train_demand", python_callable=task_train_demand)
    train_churn = PythonOperator(task_id="train_churn", python_callable=task_train_churn)
    train_segmentation = PythonOperator(
        task_id="train_segmentation", python_callable=task_train_segmentation
    )
    validate_models = PythonOperator(
        task_id="validate_models",
        python_callable=task_validate_models,
        trigger_rule="all_success",
    )
    promote_models = PythonOperator(task_id="promote_models", python_callable=task_promote_models)
    run_drift_report = PythonOperator(
        task_id="run_drift_report", python_callable=task_run_drift_report
    )
    notify_completion = PythonOperator(
        task_id="notify_completion",
        python_callable=task_notify_completion,
        trigger_rule="all_done",
    )
    end = EmptyOperator(task_id="end")

    start >> check_drift
    check_drift >> [train_demand, train_churn, train_segmentation]
    [train_demand, train_churn, train_segmentation] >> validate_models
    validate_models >> promote_models >> run_drift_report >> notify_completion >> end
