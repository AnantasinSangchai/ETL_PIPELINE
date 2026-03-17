import sys
sys.path.insert(0, '/opt/airflow')
from utils.alerting import send_email
from airflow.utils.email import send_email

send_email(
    to=["anantasin.s14@gmail.com"],
    subject="[ETL TEST] Alert system working!",
    html_content="<h2>Alert system is working correctly!</h2>"
)
print("Test email sent!")