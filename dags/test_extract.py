import sys
sys.path.insert(0, '/opt/airflow')
from extractors.api_extractor import fetch_data

data = fetch_data()
print(f'Got {len(data)} records')
print('Sample:', data[0])