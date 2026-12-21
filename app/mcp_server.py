import httpx
from mcp.server import MCPServer

mcp = MCPServer("IT Operations Tools")

API_URL = "http://127.0.0.1:8001"


async def fetch_data(endpoint, params):

    async with httpx.AsyncClient(timeout=30) as client:

        response = await client.get(
            f"{API_URL}{endpoint}",
            params=params
        )

        response.raise_for_status()

        return response.json()


@mcp.tool()
async def get_error_logs(service: str) -> dict:
    """Retrieve error logs for a microservice."""

    return await fetch_data(
        "/logs",
        {"service": service, "level": "ERROR"}
    )


@mcp.tool()
async def get_service_health(service: str) -> dict:
    """Retrieve operational health metrics for a service."""

    return await fetch_data(
        "/services/health",
        {"service": service}
    )


@mcp.tool()
async def get_incident(incident_id: str) -> dict:
    """Retrieve incident details using an incident ID."""

    return await fetch_data(
        "/incidents",
        {"incident_id": incident_id}
    )


if __name__ == "__main__":
    mcp.run()