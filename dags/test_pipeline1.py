import sys
import os

# เพิ่ม Path เพื่อให้ Python หา Modules ใน Project เจอ
sys.path.insert(0, '/opt/airflow')

from extractors.api_extractor import (
    fetch_data, fetch_crypto, fetch_weather, fetch_countries, 
    fetch_books, fetch_exchange, fetch_airquality, 
    fetch_jokes, fetch_dogs, fetch_quotes
)
from transformers.data_transformer import transform
from loaders.bigquery_loader import load_raw, load_clean

# นิยามรายการ Source: (ฟังก์ชันที่ใช้ดึงข้อมูล, ชื่อตาราง/ประเภทข้อมูล)
SOURCES = [
    (fetch_crypto,    "crypto"),
    (fetch_weather,   "weather"),
    (fetch_countries, "countries"),
    (fetch_books,     "books"),
    (fetch_exchange,  "exchange"),
    (fetch_airquality, "airquality"),
    (fetch_jokes,     "jokes"),
    (fetch_dogs,      "dogs"),
    (fetch_quotes,    "quotes"),
]

def run_pipeline():
    for fetch_func, name in SOURCES:
        print(f"\n{'='*10} Processing: {name.upper()} {'='*10}")

        # --- Step 1: Extract ---
        print(f"--- Step 1: Extracting {name} ---")
        try:
            raw = fetch_func()
            print(f"Extracted: {len(raw)} records")
        except Exception as e:
            print(f"Error extracting {name}: {e}")
            continue

        # --- Step 2: Load Raw → BigQuery ---
        print(f"--- Step 2: Loading Raw {name} to BigQuery ---")
        load_raw(raw, f"raw_{name}")
        print(f"Raw {name} loaded!")

        # --- Step 3: Transform ---
        print(f"--- Step 3: Transforming {name} ---")
        df = transform(raw)
        print(f"Transformed: {len(df)} rows")
        # print(df.dtypes) # เปิดไว้ถ้าต้องการ Debug ประเภทข้อมูล

        # --- Step 4: Load Clean → BigQuery ---
        print(f"--- Step 4: Loading Clean {name} to BigQuery ---")
        load_clean(df, name)
        print(f"Clean {name} loaded!")

    print("\n" + "="*30)
    print("All Pipelines complete!")
    print("="*30)

if __name__ == "__main__":
    run_pipeline()