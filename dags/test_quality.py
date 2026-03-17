import sys
sys.path.insert(0, '/opt/airflow')

from extractors.api_extractor import fetch_data
from transformers.data_transformer import transform
from transformers.quality_checks import assert_quality

raw = fetch_data()
df = transform(raw)
assert_quality(df)