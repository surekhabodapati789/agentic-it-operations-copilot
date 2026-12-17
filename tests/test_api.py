from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_logs():
    response = client.get(
        "/logs?service=payment-service&level=ERROR"
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["logs"][0]["level"] == "ERROR"


def test_service_health():
    response = client.get(
        "/services/health?service=payment-service"
    )

    assert response.status_code == 200
    assert response.json()["services"][0]["status"] == "DEGRADED"


def test_incidents():
    response = client.get("/incidents?incident_id=INC001")

    assert response.status_code == 200
    assert response.json()["incidents"][0]["incident_id"] == "INC001"