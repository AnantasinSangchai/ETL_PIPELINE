from google.cloud import bigquery
from loguru import logger
from config.settings import GCP_PROJECT_ID, BQ_DATASET_RAW, BQ_DATASET_CLEAN
import pandas as pd

client = bigquery.Client(project=GCP_PROJECT_ID)

def load_raw(data: list, table_name: str):
    df = pd.DataFrame(data)
    table_id = f"{GCP_PROJECT_ID}.{BQ_DATASET_RAW}.{table_name}"
    job = client.load_table_from_dataframe(df, table_id,
        job_config=bigquery.LoadJobConfig(
            write_disposition="WRITE_APPEND",
            autodetect=True,
        ))
    job.result()
    logger.success(f"Loaded {len(df)} rows → {table_id}")

def load_clean(df: pd.DataFrame, table_name: str):
    table_id = f"{GCP_PROJECT_ID}.{BQ_DATASET_CLEAN}.{table_name}"

    # เช็คว่า table มีอยู่แล้วหรือยัง
    try:
        existing = client.get_table(table_id)
        write_mode = "WRITE_APPEND"
    except Exception:
        write_mode = "WRITE_TRUNCATE"  # สร้างใหม่ครั้งแรก

    job_config = bigquery.LoadJobConfig(
        write_disposition=write_mode,
        autodetect=True,
    )

    # ลบ partitioning ที่ทำให้ error เพราะ column ไม่ตรง
    job = client.load_table_from_dataframe(df, table_id, job_config=job_config)
    job.result()
    logger.success(f"Loaded {len(df)} rows → {table_id}")