import json
from pathlib import Path

LOG_FILE = (
    Path(__file__).resolve().parent.parent
    / "data" / "application_logs.json"
)


def get_logs(service=None, level=None):

    with open(LOG_FILE, "r", encoding="utf-8") as file:
        logs = json.load(file)

    if service:
        logs = [
            log for log in logs
            if log["service"] == service
        ]

    if level:
        logs = [
            log for log in logs
            if log["level"] == level.upper()
        ]

    return logs