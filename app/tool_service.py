import json
import httpx
import asyncio

from app.mcp_client import call_mcp_tool
from app.llm_service import OLLAMA_URL, MODEL_NAME


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_error_logs",
            "description": "Retrieve error logs for a specific service",
            "parameters": {
                "type": "object",
                "properties": {
                    "service": {
                        "type": "string",
                        "description": "Name of the microservice"
                    }
                },
                "required": ["service"]
            }
        }
    }
]


def call_model(messages, tools=None):

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False,
        "options": {"temperature": 0}
    }

    if tools:
        payload["tools"] = tools

    response = httpx.post(
        OLLAMA_URL,
        json=payload,
        timeout=120.0
    )

    response.raise_for_status()

    return response.json()["message"]


def investigate(question: str):

    messages = [
        {
            "role": "system",
            "content": (
                "You are an IT incident investigation assistant. "
                "Use the available tool to retrieve error logs. "
                "Base incident findings only on retrieved evidence."
            )
        },
        {"role": "user", "content": question}
    ]

    message = call_model(messages, TOOLS)

    messages.append(message)

    tools_used = []
    evidence = []

    for call in message.get("tool_calls") or []:

        function = call["function"]
        name = function["name"]
        arguments = function["arguments"]

        service = arguments.get("service")

        if name == "get_error_logs" and isinstance(service, str):

            mcp_result = asyncio.run(
                call_mcp_tool(
                    "get_error_logs",
                    {"service": service}
                )
            )

            result = mcp_result["logs"]

            evidence.extend(result)
            tools_used.append(name)

        else:
            result = {"error": "Invalid tool or arguments"}

        messages.append({
            "role": "tool",
            "tool_name": name,
            "content": json.dumps(result)
        })

    if not tools_used:
        return {
            "answer": "No evidence was retrieved.",
            "tools_used": [],
            "evidence": []
        }

    final = call_model(messages)

    return {
        "answer": final["content"],
        "tools_used": tools_used,
        "evidence": evidence
    }