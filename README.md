# sre-automation-alerts

A small web app for creating alerts on BigQuery data. You fill in a form with a query, a threshold and a schedule, and it emails you when a result drops below the threshold.

A 2022 hackathon project by [Minhajuddin](https://github.com/minhajuddin2510) and [Preet Gadhiya](https://github.com/gadhiyap). It is not maintained. The first version was cleaned up in December 2026: secrets moved to environment variables, form passwords removed, and queries no longer pass through a shell.

![Dashboard with the list of alerts](docs/dashboard.png)

## How it works

1. The Flask app saves each alert in MongoDB and adds a cron job for it.
2. Cron runs `script.py` with the alert's ID.
3. The script runs the query with the `bq` command line tool and compares the second column of each row with the threshold.
4. If a value is below the threshold, it sends an email.

## How to run it

You need Python 3, cron, MongoDB on `localhost:27017`, and the `bq` tool signed in to your Google Cloud project.

```bash
pip install -r requirements.txt
export FLASK_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
python3 app.py
```

Open <http://localhost:8000>.

Cron does not read your shell settings, so put the mail login at the top of your crontab (`crontab -e`):

```
SMTP_USER=you@example.com
SMTP_PASSWORD=your-app-password
```

`SMTP_HOST`, `SMTP_PORT` and `MONGO_URL` are optional.

## Limits

- Only the BigQuery form works. The Sumo Logic page is a mock-up.
- Only email is sent. Slack, Jira and PagerDuty details are saved but not used.
- The two charts show sample data.
- There is no login, so run it on your own machine only.

The page design is the [Mazer](https://github.com/zuramai/mazer) template (MIT, see `static/LICENSE-mazer`).
