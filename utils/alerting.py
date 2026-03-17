import sys
sys.path.insert(0, '/opt/airflow')

from airflow.utils.email import send_email
from loguru import logger
from datetime import datetime

def send_failure_alert(context):
    dag_id = context["dag"].dag_id
    task_id = context["task_instance"].task_id
    run_id = context["run_id"]
    log_url = context["task_instance"].log_url
    execution_date = context["execution_date"]
    exception = context.get("exception", "Unknown error")

    subject = f"[ETL ALERT] Pipeline failed: {dag_id}.{task_id}"

    body = f"""
    <h2 style="color:red">ETL Pipeline Failure Alert</h2>
    <table border="1" cellpadding="8" style="border-collapse:collapse">
        <tr><td><b>DAG</b></td><td>{dag_id}</td></tr>
        <tr><td><b>Task</b></td><td>{task_id}</td></tr>
        <tr><td><b>Run ID</b></td><td>{run_id}</td></tr>
        <tr><td><b>Time</b></td><td>{execution_date}</td></tr>
        <tr><td><b>Error</b></td><td style="color:red">{exception}</td></tr>
    </table>
    <br>
    <a href="{log_url}">View Full Logs</a>
    """

    try:
        send_email(
            to=["your.email@gmail.com"],  # ← เปลี่ยนเป็น email จริง
            subject=subject,
            html_content=body
        )
        logger.success(f"Alert sent for {dag_id}.{task_id}")
    except Exception as e:
        logger.error(f"Failed to send alert: {e}")


def send_retry_alert(context):
    dag_id = context["dag"].dag_id
    task_id = context["task_instance"].task_id
    try_number = context["task_instance"].try_number

    subject = f"[ETL RETRY] {dag_id}.{task_id} — attempt {try_number}"

    body = f"""
    <h2 style="color:orange">ETL Pipeline Retry Alert</h2>
    <table border="1" cellpadding="8" style="border-collapse:collapse">
        <tr><td><b>DAG</b></td><td>{dag_id}</td></tr>
        <tr><td><b>Task</b></td><td>{task_id}</td></tr>
        <tr><td><b>Attempt</b></td><td>{try_number}</td></tr>
        <tr><td><b>Time</b></td><td>{datetime.now()}</td></tr>
    </table>
    """

    try:
        send_email(
            to=["your.email@gmail.com"],  # ← เปลี่ยนเป็น email จริง
            subject=subject,
            html_content=body
        )
        logger.success(f"Retry alert sent for {dag_id}.{task_id}")
    except Exception as e:
        logger.error(f"Failed to send retry alert: {e}")