import sys
sys.path.insert(0, '/opt/airflow')

from google.cloud import bigquery
from config.settings import GCP_PROJECT_ID

client = bigquery.Client(project=GCP_PROJECT_ID)

views = [
    # Section 1: Market Overview
    {
        "table_id": f"{GCP_PROJECT_ID}.clean_api.vw_market_overview",
        "query": f"""
            SELECT
                SUM(market_cap) as total_market_cap,
                ROUND(AVG(price_change_24h), 2) as avg_change_24h,
                SUM(volume_24h) as total_volume_24h
            FROM {GCP_PROJECT_ID}.clean_api.vw_crypto_latest
        """
    },
    # Section 2: Top coins
    {
        "table_id": f"{GCP_PROJECT_ID}.clean_api.vw_top_market_cap",
        "query": f"""
            SELECT name, symbol, current_price, market_cap, price_change_24h, volume_24h
            FROM {GCP_PROJECT_ID}.clean_api.vw_crypto_latest
            ORDER BY market_cap DESC
            LIMIT 10
        """
    },
    {
        "table_id": f"{GCP_PROJECT_ID}.clean_api.vw_top_gainers",
        "query": f"""
            SELECT name, symbol, current_price, price_change_24h
            FROM {GCP_PROJECT_ID}.clean_api.vw_crypto_latest
            WHERE price_change_24h IS NOT NULL
            ORDER BY price_change_24h DESC
            LIMIT 5
        """
    },
    {
        "table_id": f"{GCP_PROJECT_ID}.clean_api.vw_top_losers",
        "query": f"""
            SELECT name, symbol, current_price, price_change_24h
            FROM {GCP_PROJECT_ID}.clean_api.vw_crypto_latest
            WHERE price_change_24h IS NOT NULL
            ORDER BY price_change_24h ASC
            LIMIT 5
        """
    },
    # Section 3: Crypto in THB
    {
        "table_id": f"{GCP_PROJECT_ID}.clean_api.vw_crypto_thb",
        "query": f"""
            SELECT
                c.name,
                c.symbol,
                c.current_price as price_usd,
                ROUND(c.current_price / e.rate, 2) as price_thb,
                c.price_change_24h,
                c._ingested_at as time
            FROM {GCP_PROJECT_ID}.clean_api.vw_crypto_latest c
            CROSS JOIN (
                SELECT rate FROM {GCP_PROJECT_ID}.clean_api.vw_exchange_latest
                WHERE currency = 'USD'
            ) e
            WHERE c.symbol IN ('btc', 'eth', 'bnb', 'xrp')
        """
    },
    {
        "table_id": f"{GCP_PROJECT_ID}.clean_api.vw_crypto_thb_history",
        "query": f"""
            SELECT
                c.symbol,
                c.time,
                ROUND(c.current_price / e.rate, 2) as price_thb
            FROM {GCP_PROJECT_ID}.clean_api.vw_crypto_history c
            CROSS JOIN (
                SELECT rate FROM {GCP_PROJECT_ID}.clean_api.vw_exchange_latest
                WHERE currency = 'USD'
            ) e
            WHERE c.symbol IN ('btc', 'eth')
            ORDER BY c.time
        """
    },
    # Section 4: Exchange rates history
    {
        "table_id": f"{GCP_PROJECT_ID}.clean_api.vw_fx_history",
        "query": f"""
            SELECT
                currency,
                time,
                ROUND(1/rate, 4) as thb_rate
            FROM {GCP_PROJECT_ID}.clean_api.vw_exchange_history
            WHERE currency IN ('USD', 'EUR', 'JPY')
            ORDER BY time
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