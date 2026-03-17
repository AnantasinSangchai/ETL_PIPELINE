import sys
sys.path.insert(0, '/opt/airflow')

from extractors.sources import (
    fetch_crypto, fetch_weather, fetch_countries, fetch_nasa,
    fetch_books, fetch_exchange, fetch_airquality, fetch_jokes,
    fetch_dogs, fetch_quotes
)

sources = [
    ("CoinGecko",    fetch_crypto),
    ("Open-Meteo",   fetch_weather),
    ("Countries",    fetch_countries),
    #("NASA",         fetch_nasa),
    ("Books",        fetch_books),
    ("Exchange",     fetch_exchange),
    ("AirQuality",   fetch_airquality),
    ("Jokes",        fetch_jokes),
    ("Dogs",         fetch_dogs),
    ("Quotes",       fetch_quotes),
]

for name, fn in sources:
    try:
        data = fn()
        print(f"OK  {name}: {len(data)} records — sample: {list(data[0].keys())}")
    except Exception as e:
        print(f"ERR {name}: {e}")