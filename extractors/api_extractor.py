import sys
sys.path.insert(0, '/opt/airflow')

import httpx
from loguru import logger
from config.settings import API_BASE_URL

def fetch_data(endpoint: str = "forecast", params: dict = {}) -> list:
    url = f"{API_BASE_URL}/{endpoint}"

    # พารามิเตอร์สำหรับ Open Meteo
    query = {
        "latitude": 13.7563,       # กรุงเทพฯ
        "longitude": 100.5018,
        "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "timezone": "Asia/Bangkok",
        "past_days": 1,
        **params
    }

    logger.info(f"Fetching weather data from {url}")

    with httpx.Client(timeout=30) as client:
        response = client.get(url, params=query)
        response.raise_for_status()
        data = response.json()

    # แปลง hourly data เป็น list of records
    hourly = data.get("hourly", {})
    times = hourly.get("time", [])
    temps = hourly.get("temperature_2m", [])
    humidity = hourly.get("relative_humidity_2m", [])
    wind = hourly.get("wind_speed_10m", [])

    records = [
        {
            "time": times[i],
            "temperature_c": temps[i],
            "humidity_pct": humidity[i],
            "wind_speed_kmh": wind[i],
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude"),
            "timezone": data.get("timezone"),
        }
        for i in range(len(times))
    ]

    logger.success(f"Fetched {len(records)} hourly records")
    return records