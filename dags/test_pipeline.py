import sys
sys.path.insert(0, '/opt/airflow')

from extractors.api_extractor import fetch_data
from transformers.data_transformer import transform
from loaders.bigquery_loader import load_raw, load_clean

print("=== Step 1: Extract ===")
raw = fetch_data()
print(f"Extracted: {len(raw)} records")

print("\n=== Step 2: Load Raw → BigQuery ===")
load_raw(raw, "raw_weather")
print("Raw loaded!")

print("\n=== Step 3: Transform ===")
df = transform(raw)
print(f"Transformed: {len(df)} rows")
print(df.dtypes)

print("\n=== Step 4: Load Clean → BigQuery ===")
load_clean(df, "weather")
print("Clean loaded!")

print("\nPipeline complete!")