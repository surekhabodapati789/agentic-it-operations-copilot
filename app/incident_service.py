import json
from pathlib import Path

INCIDENT_FILE = (
    Path(__file__).resolve().parent.parent
    / "data" / "incidents.json"
)


def get_incidents(incident_id=None):

    with open(INCIDENT_FILE, "r", encoding="utf-8") as file:
        incidents = json.load(file)

    if incident_id:
        incidents = [
            item for item in incidents
            if item["incident_id"] == incident_id
        ]

    return incidents