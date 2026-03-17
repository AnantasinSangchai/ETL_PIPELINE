import pandas as pd
from datetime import datetime, timezone
from loguru import logger

def transform(raw_data: list) -> pd.DataFrame:
    df = pd.DataFrame(raw_data)
    logger.info(f"Transforming {len(df)} rows")

    df["_ingested_at"] = pd.Timestamp.now(tz="UTC")
    df["_source"] = "rest_api"

    # แปลง time column เฉพาะถ้ามีอยู่จริง
    if "time" in df.columns:
        df["time"] = pd.to_datetime(df["time"])

    df = df.drop_duplicates().reset_index(drop=True)

    if "id" in df.columns:
        df = df.dropna(subset=["id"])

    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str)

    logger.success(f"Transform complete: {len(df)} rows")
    return df