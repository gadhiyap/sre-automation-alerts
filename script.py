import csv
import io
import os
import smtplib
import subprocess
import sys
from datetime import datetime
from email.message import EmailMessage

from pymongo import MongoClient


def run_bq(query):
    result = subprocess.run(
        ["bq", "query", "--nouse_legacy_sql", "--format=csv"],
        input=query,
        capture_output=True,
        text=True,
        check=True,
    )
    return list(csv.reader(io.StringIO(result.stdout)))[1:]


def send_email(alert, row):
    user = os.environ["SMTP_USER"]
    msg = EmailMessage()
    msg["Subject"] = f"Alert triggered: {alert['description']}"
    msg["From"] = user
    msg["To"] = alert["email"]
    msg.set_content(
        f"Time: {datetime.now():%Y-%m-%d %H:%M:%S}\n"
        f"Threshold: {alert['threshold']}\n"
        f"Result: {', '.join(row)}\n\n"
        f"Query:\n{alert['query']}\n"
    )
    host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    with smtplib.SMTP(host, int(os.environ.get("SMTP_PORT", "587"))) as server:
        server.starttls()
        server.login(user, os.environ["SMTP_PASSWORD"])
        server.send_message(msg)


def main(alert_id):
    alerts = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017")).alerts.alerts
    alert = alerts.find_one({"id": alert_id})
    if alert is None:
        sys.exit(f"no alert with id {alert_id}")

    for row in run_bq(alert["query"]):
        if float(row[1]) < alert["threshold"] and alert["email"]:
            send_email(alert, row)


if __name__ == "__main__":
    main(sys.argv[1])
