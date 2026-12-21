from fastapi import FastAPI
from app.log_service import get_logs
from app.health_service import get_service_health
from app.incident_service import get_incidents
from app.schemas import (
    LogsResponse,
    HealthResponse,
    IncidentResponse
)
import httpx
from fastapi import HTTPException
from app.llm_service import generate_response
from app.schemas import ChatRequest, ChatResponse
from app.tool_service import investigate
from app.schemas import InvestigationResponse
from app.multi_tool_service import investigate_multi
from app.agent_graph import run_agent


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


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:
        answer = generate_response(request.question)

        return {"answer": answer}

    except httpx.HTTPError:
        raise HTTPException(
            status_code=503,
            detail="Ollama LLM service is unavailable"
        )


@app.post(
    "/investigate",
    response_model=InvestigationResponse
)
def investigate_incident(request: ChatRequest):

    try:
        return investigate(request.question)

    except httpx.HTTPError:
        raise HTTPException(
            status_code=503,
            detail="LLM service is unavailable"
        )

@app.post("/investigate/multi")
def multi_investigation(request: ChatRequest):

    try:
        return investigate_multi(request.question)

    except (httpx.HTTPError, RuntimeError):
        raise HTTPException(
            status_code=503,
            detail="Investigation service unavailable"
        )


@app.post("/agent")
def execute_agent(request: ChatRequest):

    try:
        return run_agent(request.question)

    except (httpx.HTTPError, RuntimeError):
        raise HTTPException(
            status_code=503,
            detail="Agent execution failed"
        )