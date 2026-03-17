import sys
sys.path.insert(0, '/opt/airflow')

import httpx
from loguru import logger

def _get(url: str, params: dict = {}) -> dict:
    with httpx.Client(timeout=30) as client:
        r = client.get(url, params=params)
        r.raise_for_status()
        return r.json()

# 1. CoinGecko — ราคา crypto top 20
def fetch_crypto() -> list:
    data = _get("https://api.coingecko.com/api/v3/coins/markets", {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": 20,
        "page": 1
    })
    records = [{
        "id": c["id"],
        "symbol": c["symbol"],
        "name": c["name"],
        "current_price": c["current_price"],
        "market_cap": c["market_cap"],
        "price_change_24h": c["price_change_percentage_24h"],
        "volume_24h": c["total_volume"],
    } for c in data]
    logger.success(f"CoinGecko: {len(records)} coins")
    return records

# 2. Open-Meteo — อากาศ 5 เมืองใหญ่ในไทย
def fetch_weather() -> list:
    cities = [
        {"name": "Bangkok",    "lat": 13.75, "lon": 100.50},
        {"name": "Chiang Mai", "lat": 18.79, "lon": 98.98},
        {"name": "Phuket",     "lat": 7.89,  "lon": 98.40},
        {"name": "Khon Kaen",  "lat": 16.43, "lon": 102.83},
        {"name": "Pattaya",    "lat": 12.93, "lon": 100.88},
    ]
    records = []
    for city in cities:
        data = _get("https://api.open-meteo.com/v1/forecast", {
            "latitude": city["lat"], "longitude": city["lon"],
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
            "timezone": "Asia/Bangkok"
        })
        current = data.get("current", {})
        records.append({
            "city": city["name"],
            "temperature_c": current.get("temperature_2m"),
            "humidity_pct": current.get("relative_humidity_2m"),
            "wind_speed_kmh": current.get("wind_speed_10m"),
            "time": current.get("time"),
        })
    logger.success(f"Open-Meteo: {len(records)} cities")
    return records

# 3. REST Countries — ข้อมูลประเทศทั้งหมด
def fetch_countries() -> list:
    data = _get("https://restcountries.com/v3.1/all?fields=name,capital,region,population,area,currencies")
    records = [{
        "name": c.get("name", {}).get("common"),
        "capital": c.get("capital", [None])[0] if c.get("capital") else None,  # ← แก้ตรงนี้
        "region": c.get("region"),
        "population": c.get("population"),
        "area_km2": c.get("area"),
        "currency": list(c.get("currencies", {}).keys())[0] if c.get("currencies") else None,
    } for c in data]
    logger.success(f"REST Countries: {len(records)} countries")
    return records

# # 4. NASA APOD — ภาพดาราศาสตร์ 10 วันล่าสุด
# def fetch_nasa() -> list:
#     data = _get("https://api.nasa.gov/planetary/apod", {
#         "api_key": "DEMO_KEY",
#         "count": 10
#     })
#     records = [{
#         "date": d.get("date"),
#         "title": d.get("title"),
#         "explanation": d.get("explanation", "")[:300],
#         "media_type": d.get("media_type"),
#         "url": d.get("url"),
#     } for d in data]
#     logger.success(f"NASA APOD: {len(records)} pictures")
#     return records

# 5. Open Library — หนังสือ bestseller
def fetch_books() -> list:
    data = _get("https://openlibrary.org/search.json", {
        "q": "python programming",
        "limit": 20,
        "fields": "title,author_name,first_publish_year,number_of_pages_median,ratings_average"
    })
    docs = data.get("docs", [])
    records = [{
        "title": d.get("title"),
        "author": d.get("author_name", [None])[0],
        "first_published": d.get("first_publish_year"),
        "pages": d.get("number_of_pages_median"),
        "rating": d.get("ratings_average"),
    } for d in docs]
    logger.success(f"Open Library: {len(records)} books")
    return records

# 6. ExchangeRate — อัตราแลกเปลี่ยนจาก THB
def fetch_exchange() -> list:
    data = _get("https://open.er-api.com/v6/latest/THB")
    rates = data.get("rates", {})
    target = ["USD", "EUR", "JPY", "GBP", "CNY", "SGD", "AUD", "HKD", "KRW", "MYR"]
    records = [{
        "base": "THB",
        "target": currency,
        "rate": rates.get(currency),
        "time_last_update": data.get("time_last_update_utc"),
    } for currency in target if currency in rates]
    logger.success(f"ExchangeRate: {len(records)} currencies")
    return records

# 7. WAQI — คุณภาพอากาศในไทย (ไม่ต้อง API key)
def fetch_airquality() -> list:
    cities = ["bangkok", "chiang-mai", "phuket", "khon-kaen", "pattaya"]
    records = []
    for city in cities:
        try:
            data = _get(f"https://api.waqi.info/feed/{city}/", {"token": "demo"})
            d = data.get("data", {})
            if not isinstance(d, dict):
                logger.warning(f"AirQuality skip {city}: unexpected response")
                continue
            iaqi = d.get("iaqi", {})
            records.append({
                "city": city,
                "aqi": float(d.get("aqi", 0) or 0),          # ← float
                "pm25": float(iaqi.get("pm25", {}).get("v", 0) or 0),  # ← float
                "pm10": float(iaqi.get("pm10", {}).get("v", 0) or 0),  # ← float
                "temperature": float(iaqi.get("t", {}).get("v", 0) or 0),  # ← float
                "humidity": float(iaqi.get("h", {}).get("v", 0) or 0),  # ← float
                "time": d.get("time", {}).get("iso"),
            })
        except Exception as e:
            logger.warning(f"AirQuality skip {city}: {e}")
    logger.success(f"WAQI: {len(records)} cities")
    return records

# 8. JokeAPI — jokes dataset
def fetch_jokes() -> list:
    data = _get("https://v2.jokeapi.dev/joke/Any", {
        "amount": 10,
        "type": "twopart",
        "safe-mode": True
    })
    jokes = data.get("jokes", [])
    records = [{
        "category": j.get("category"),
        "setup": j.get("setup"),
        "delivery": j.get("delivery"),
        "lang": j.get("lang"),
        "safe": j.get("safe"),
    } for j in jokes]
    logger.success(f"JokeAPI: {len(records)} jokes")
    return records

# 9. Dog CEO — breeds dataset
def fetch_dogs() -> list:
    data = _get("https://dog.ceo/api/breeds/list/all")
    breeds = data.get("message", {})
    records = []
    for breed, sub_breeds in breeds.items():
        if sub_breeds:
            for sub in sub_breeds:
                records.append({"breed": breed, "sub_breed": sub})
        else:
            records.append({"breed": breed, "sub_breed": None})
    logger.success(f"Dog CEO: {len(records)} breeds")
    return records

# 10. Quotable — quotes dataset
def fetch_quotes() -> list:
    data = _get("https://zenquotes.io/api/quotes")
    records = [{
        "content": q.get("q"),
        "author": q.get("a"),
        "html": q.get("h"),
    } for q in data]
    logger.success(f"ZenQuotes: {len(records)} quotes")
    return records