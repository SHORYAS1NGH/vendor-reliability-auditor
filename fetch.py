"""Collect vendor incidents and save them to MySQL.
Setup:  pip install requests mysql-connector-python
Run:    python fetch.py
"""
import os
from datetime import datetime, timezone
from getpass import getpass

import mysql.connector
import requests

FEEDS = {
    "GitHub": "https://www.githubstatus.com/api/v2/incidents.json",
    "Cloudflare": "https://www.cloudflarestatus.com/api/v2/incidents.json",
    "OpenAI": "https://status.openai.com/api/v2/incidents.json",
    "DigitalOcean": "https://status.digitalocean.com/api/v2/incidents.json",
    "Dropbox": "https://status.dropbox.com/api/v2/incidents.json",
}
HOST = "localhost"
USER = "root"   # change if you log in to MySQL with another user


def to_utc(text):
    """'2026-12-01T10:30:00.000Z' -> UTC time without a zone, or None."""
    if not text:
        return None
    moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if moment.tzinfo:
        moment = moment.astimezone(timezone.utc).replace(tzinfo=None)
    return moment


def connect():
    # The password comes from the MYSQL_PASSWORD setting, so it is not in this file.
    password = os.environ.get("MYSQL_PASSWORD") or getpass("MySQL password: ")
    return mysql.connector.connect(
        host=HOST, user=USER, password=password, database="vendor_audit"
    )


def save(cur, vendor, item):
    incident_id = item["id"]
    values = (
        (item.get("name") or "")[:500],
        item.get("impact"),
        item.get("status"),
        to_utc(item.get("started_at") or item.get("created_at")),
        to_utc(item.get("resolved_at")),
    )
    cur.execute(
        "INSERT INTO incidents (title, impact, status, started_at, resolved_at, "
        "vendor, incident_id) VALUES (%s,%s,%s,%s,%s,%s,%s) AS new "
        "ON DUPLICATE KEY UPDATE title=new.title, impact=new.impact, "
        "status=new.status, started_at=new.started_at, "
        "resolved_at=new.resolved_at, last_checked=CURRENT_TIMESTAMP",
        (*values, vendor, incident_id),
    )


def main():
    db = connect()
    cur = db.cursor()
    for vendor, url in FEEDS.items():
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            items = response.json()["incidents"]
            for item in items:
                save(cur, vendor, item)
            db.commit()
            print(f"{vendor}: {len(items)} incidents checked")
        except Exception as error:   # one bad feed must not stop the others
            db.rollback()
            print(f"{vendor}: FAILED - {error}")
    db.close()


if __name__ == "__main__":
    main()
