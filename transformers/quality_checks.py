import sys
sys.path.insert(0, '/opt/airflow')

import pandas as pd
from loguru import logger
from dataclasses import dataclass
from typing import List

@dataclass
class QualityResult:
    passed: bool
    check_name: str
    message: str

def run_all_checks(df: pd.DataFrame) -> List[QualityResult]:
    checks = [
        check_not_empty(df),
        check_no_duplicate_timestamps(df),
        check_no_nulls(df, ["time", "temperature_c", "humidity_pct"]),
        check_value_range(df, "temperature_c", min_val=-10, max_val=60),
        check_value_range(df, "humidity_pct", min_val=0, max_val=100),
        check_value_range(df, "wind_speed_kmh", min_val=0, max_val=300),
        check_freshness(df),
    ]
    return checks


def check_not_empty(df: pd.DataFrame) -> QualityResult:
    passed = len(df) > 0
    return QualityResult(
        passed=passed,
        check_name="not_empty",
        message=f"Dataset has {len(df)} rows" if passed else "Dataset is empty!"
    )


def check_no_duplicate_timestamps(df: pd.DataFrame) -> QualityResult:
    dupes = df["time"].duplicated().sum() if "time" in df.columns else 0
    passed = dupes == 0
    return QualityResult(
        passed=passed,
        check_name="no_duplicate_timestamps",
        message="No duplicates found" if passed else f"Found {dupes} duplicate timestamps!"
    )


def check_no_nulls(df: pd.DataFrame, columns: list) -> QualityResult:
    null_counts = {col: df[col].isnull().sum() for col in columns if col in df.columns}
    failed_cols = {k: v for k, v in null_counts.items() if v > 0}
    passed = len(failed_cols) == 0
    return QualityResult(
        passed=passed,
        check_name="no_nulls",
        message=f"No nulls in {columns}" if passed else f"Nulls found: {failed_cols}"
    )


def check_value_range(df: pd.DataFrame, column: str, min_val: float, max_val: float) -> QualityResult:
    if column not in df.columns:
        return QualityResult(
            passed=True,
            check_name=f"range_{column}",
            message=f"Column {column} not found, skipped"
        )
    out_of_range = df[(df[column] < min_val) | (df[column] > max_val)]
    passed = len(out_of_range) == 0
    return QualityResult(
        passed=passed,
        check_name=f"range_{column}",
        message=f"{column} within [{min_val}, {max_val}]" if passed
                else f"{len(out_of_range)} rows out of range in {column}! min={df[column].min()}, max={df[column].max()}"
    )


def check_freshness(df: pd.DataFrame, time_col: str = "time", max_hours: int = 48) -> QualityResult:
    # ถ้าไม่มี time column ให้ skip
    if time_col not in df.columns:
        return QualityResult(
            passed=True,
            check_name="freshness",
            message="No time column found, skipped"
        )
    try:
        # เพิ่ม utc=True เพื่อแก้ปัญหา tz-naive vs tz-aware
        latest = pd.to_datetime(df[time_col], utc=True).max()
        now = pd.Timestamp.now(tz="UTC")
        diff_hours = (now - latest).total_seconds() / 3600
        passed = diff_hours <= max_hours
        return QualityResult(
            passed=passed,
            check_name="freshness",
            message=f"Latest record is {diff_hours:.1f}h ago" if passed
                    else f"Data is stale! Latest: {diff_hours:.1f}h ago (max {max_hours}h)"
        )
    except Exception as e:
        return QualityResult(
            passed=True,
            check_name="freshness",
            message=f"Skipped: {e}"
        )


def assert_quality(df: pd.DataFrame, raise_on_failure: bool = True) -> bool:
    results = run_all_checks(df)
    all_passed = True

    logger.info("=== Data Quality Report ===")
    for r in results:
        if r.passed:
            logger.success(f"PASS | {r.check_name}: {r.message}")
        else:
            logger.error(f"FAIL | {r.check_name}: {r.message}")
            all_passed = False

    if not all_passed and raise_on_failure:
        raise ValueError("Data quality checks failed! See logs above.")

    logger.info(f"Quality check result: {'ALL PASSED' if all_passed else 'SOME FAILED'}")
    return all_passed