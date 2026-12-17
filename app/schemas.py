from pydantic import BaseModel


class LogEntry(BaseModel):
    timestamp: str
    service: str
    level: str
    message: str


class LogsResponse(BaseModel):
    total: int
    logs: list[LogEntry]


class ServiceHealth(BaseModel):
    service: str
    status: str
    cpu_usage: float
    memory_usage: float
    latency_ms: float
    error_rate: float


class HealthResponse(BaseModel):
    total: int
    services: list[ServiceHealth]


class Incident(BaseModel):
    incident_id: str
    title: str
    service: str
    priority: str
    status: str
    description: str


class IncidentResponse(BaseModel):
    total: int
    incidents: list[Incident]