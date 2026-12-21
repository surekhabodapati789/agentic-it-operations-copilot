import asyncio
import json

from app.tool_service import call_model
from app.mcp_client import (
    discover_mcp_tools,
    call_mcp_tool
)


def investigate_multi(question: str):

    tools = asyncio.run(discover_mcp_tools())

    allowed_tools = {
        "get_error_logs",
        "get_service_health",
        "get_incident"
    }

    tools = [
        tool for tool in tools
        if tool["function"]["name"] in allowed_tools
    ]

    messages = [
        {
            "role": "system",
            "content": (
                "You are an IT operations assistant. "
                "Use the relevant tools to investigate incidents. "
                "Base conclusions on retrieved evidence."
            )
        },
        {"role": "user", "content": question}
    ]

    message = call_model(messages, tools)
    messages.append(message)

    tools_used = []
    evidence = []

    for call in message.get("tool_calls") or []:

        function = call["function"]
        name = function["name"]
        arguments = function["arguments"]

        if name in allowed_tools:

            result = asyncio.run(
                call_mcp_tool(name, arguments)
            )

            tools_used.append(name)

            evidence.append({
                "tool": name,
                "data": result
            })

        else:
            result = {"error": "Unauthorized tool"}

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