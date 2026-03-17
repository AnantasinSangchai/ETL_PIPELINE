import sys
sys.path.insert(0, '/opt/airflow')

from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import pandas as pd
from extractors.sources import (
    fetch_crypto, fetch_weather, fetch_countries, #fetch_nasa#,  # ← NASA API มีปัญหา SSL
    fetch_books, fetch_exchange, fetch_airquality, fetch_jokes,
    fetch_dogs, fetch_quotes
)
from transformers.data_transformer import transform
from transformers.quality_checks import assert_quality
from loaders.bigquery_loader import load_raw, load_clean
from utils.alerting import send_failure_alert, send_retry_alert

def make_etl_task(fetch_fn, table_name: str):
    def run(**ctx):
        try:
            raw = fetch_fn()
            if not raw:
                return
            load_raw(raw, f"raw_{table_name}")
            df = transform(raw)
            assert_quality(df, raise_on_failure=False)
            load_clean(df, table_name)
        except Exception as e:
            from loguru import logger
            logger.error(f"{table_name} failed: {e}")
            raise
    run.__name__ = f"etl_{table_name}"
    return run

default_args = {
    "owner": "airflow",
    "retries": 2,
    "retry_delay": timedelta(minutes=1),
    "email_on_failure": False,        # ใช้ callback แทน
    "on_failure_callback": send_failure_alert,   # ← alert เมื่อ fail
    "on_retry_callback": send_retry_alert,       # ← alert เมื่อ retry
}

SOURCES = [
    (fetch_crypto,      "crypto"),
    (fetch_weather,     "weather"),
    (fetch_countries,   "countries"),
    #(fetch_nasa,        "nasa"),
    (fetch_books,       "books"),
    (fetch_exchange,    "exchange"),
    (fetch_airquality,  "airquality"),
    (fetch_jokes,       "jokes"),
    (fetch_dogs,        "dogs"),
    (fetch_quotes,      "quotes"),
]

with DAG("etl_pipeline",
    default_args=default_args,
    schedule_interval="*/15 * * * *",
    start_date=datetime(2025, 1, 1),
    catchup=False,
) as dag:

    for fetch_fn, name in SOURCES:
        PythonOperator(
            task_id=f"etl_{name}",
            python_callable=make_etl_task(fetch_fn, name)
        )