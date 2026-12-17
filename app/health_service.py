import json
from pathlib import Path

HEALTH_FILE = (
    Path(__file__).resolve().parent.parent
    / "data" / "service_health.json"
)


def get_service_health(service=None):

    with open(HEALTH_FILE, "r", encoding="utf-8") as file:
        services = json.load(file)

    if service:
        services = [
            item for item in services
            if item["service"] == service
        ]

    return services