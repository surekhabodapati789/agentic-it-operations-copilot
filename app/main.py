from fastapi import FastAPI
from app.log_service import get_logs
from app.health_service import get_service_health
from app.incident_service import get_incidents
from app.schemas import (
    LogsResponse,
    HealthResponse,
    IncidentResponse
)

app = FastAPI(
    title="Agentic IT Operations Copilot",
    description="AI-powered incident investigation platform",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to Agentic IT Operations Copilot"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "it-operations-copilot"
    }


@app.get("/logs", response_model=LogsResponse)
def retrieve_logs(
    service: str | None = None,
    level: str | None = None
):
    logs = get_logs(service, level)

    return {
        "total": len(logs),
        "logs": logs
    }


@app.get(
    "/services/health",
    response_model=HealthResponse
)
def retrieve_service_health(service: str | None = None):
    services = get_service_health(service)

    return {
        "total": len(services),
        "services": services
    }


@app.get("/incidents", response_model=IncidentResponse)
def retrieve_incidents(incident_id: str | None = None):

    incidents = get_incidents(incident_id)

    return {
        "total": len(incidents),
        "incidents": incidents
    }