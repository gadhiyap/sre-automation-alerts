import os
import random
import string
import sys
from pathlib import Path

from crontab import CronTab
from flask import Flask, flash, redirect, render_template, request, url_for
from pymongo import MongoClient

SCRIPT = Path(__file__).resolve().parent / "script.py"

app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]

alerts = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017")).alerts.alerts


@app.route("/")
@app.route("/index.html")
def index():
    return render_template(
        "index.html",
        data=alerts.find(),
        count=alerts.count_documents({}),
        dept_count=len(alerts.distinct("dept")),
    )


@app.route("/sumologic-input.html")
def sumo_input():
    return render_template("sumologic-input.html")


@app.route("/bq-input.html", methods=["GET", "POST"])
def bq_input():
    if request.method == "GET":
        return render_template("bq-input.html")

    freq = request.form["freq"]
    alert = {
        "id": "".join(random.choices(string.ascii_uppercase + string.digits, k=7)),
        "source": "bq",
        "dept": request.form["dept"],
        "query": request.form["query"],
        "description": request.form["description"],
        "threshold": float(request.form["threshold"]),
        "freq": freq,
        "email": request.form["email"] or None,
        "slack": request.form["slack"] or None,
        "jira": request.form["jira"] or None,
        "pagerduty": request.form["pagerduty"] or None,
    }
    alerts.insert_one(alert)

    cron = CronTab(user=True)
    job = cron.new(command=f"{sys.executable} {SCRIPT} {alert['id']}")
    if freq == "weekly":
        job.setall("0 0 * * 0")
    elif freq == "24":
        job.setall("0 0 * * *")
    else:
        job.setall(f"0 */{int(freq)} * * *")
    cron.write()

    flash("Alert saved")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)
