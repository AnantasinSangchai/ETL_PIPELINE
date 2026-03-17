import sys
sys.path.insert(0, '/opt/airflow')

from google.cloud import bigquery
from config.settings import GCP_PROJECT_ID

client = bigquery.Client(project=GCP_PROJECT_ID)

views = [
    # Crypto latest prices
    {
        "table_id": f"{GCP_PROJECT_ID}.clean_api.vw_crypto_latest",
        "query": f"""
            SELECT
                name,
                symbol,
                current_price,
                market_cap,
                price_change_24h,
                volume_24h,
                _ingested_at
            FROM {GCP_PROJECT_ID}.clean_api.crypto
            WHERE _ingested_at = (
                SELECT MAX(_ingested_at) FROM {GCP_PROJECT_ID}.clean_api.crypto
            )
            ORDER BY market_cap DESC
        """
    },
    # Crypto price history (for time series)
    {
        "table_id": f"{GCP_PROJECT_ID}.clean_api.vw_crypto_history",
        "query": f"""
            SELECT
                name,
                symbol,
                current_price,
                price_change_24h,
                _ingested_at as time
            FROM {GCP_PROJECT_ID}.clean_api.crypto
            ORDER BY _ingested_at DESC
            LIMIT 1000
        """
    },
    # Exchange rates latest
    {
        "table_id": f"{GCP_PROJECT_ID}.clean_api.vw_exchange_latest",
        "query": f"""
            SELECT
                target as currency,
                rate,
                ROUND(1/rate, 4) as thb_per_unit,
                _ingested_at
            FROM {GCP_PROJECT_ID}.clean_api.exchange
            WHERE _ingested_at = (
                SELECT MAX(_ingested_at) FROM {GCP_PROJECT_ID}.clean_api.exchange
            )
            ORDER BY target
        """
    },
    # Exchange rate history
    {
        "table_id": f"{GCP_PROJECT_ID}.clean_api.vw_exchange_history",
        "query": f"""
            SELECT
                target as currency,
                rate,
                _ingested_at as time
            FROM {GCP_PROJECT_ID}.clean_api.exchange
            ORDER BY _ingested_at DESC
            LIMIT 1000
        """
    },
]

for v in views:
    view = bigquery.Table(v["table_id"])
    view.view_query = v["query"]
    try:
        client.create_table(view)
        print(f"Created: {v['table_id']}")
    except Exception:
        client.update_table(view, ["view_query"])
        print(f"Updated: {v['table_id']}")

print("All views ready!")