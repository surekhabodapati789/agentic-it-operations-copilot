import asyncio
import json

from typing import TypedDict
from langgraph.graph import StateGraph, START, END

from app.tool_service import call_model
from app.mcp_client import (
    discover_mcp_tools,
    call_mcp_tool
)


MAX_ROUNDS = 3

ALLOWED_TOOLS = {
    "get_error_logs",
    "get_service_health",
    "get_incident"
}


class AgentState(TypedDict):
    messages: list[dict]
    tools: list[dict]
    tools_used: list[str]
    evidence: list[dict]
    rounds: int
    answer: str


def reasoning_node(state: AgentState):

    print("Executing reasoning node")

    tools = (
        state["tools"]
        if state["rounds"] < MAX_ROUNDS
        else None
    )

    message = call_model(state["messages"], tools)

    return {
        "messages": state["messages"] + [message],
        "answer": message.get("content", "")
    }


def tool_node(state: AgentState):

    print("Executing MCP tool node")

    messages = state["messages"].copy()
    evidence = state["evidence"].copy()
    tools_used = state["tools_used"].copy()

    for call in messages[-1].get("tool_calls") or []:

        function = call["function"]
        name = function["name"]
        arguments = function["arguments"]

        if name in ALLOWED_TOOLS:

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

    return {
        "messages": messages,
        "evidence": evidence,
        "tools_used": tools_used,
        "rounds": state["rounds"] + 1
    }


def route_next(state: AgentState):

    if (
        state["messages"][-1].get("tool_calls")
        and state["rounds"] < MAX_ROUNDS
    ):
        return "tools"

    return "finish"


workflow = StateGraph(AgentState)

workflow.add_node("reasoning", reasoning_node)
workflow.add_node("tools", tool_node)

workflow.add_edge(START, "reasoning")

workflow.add_conditional_edges(
    "reasoning",
    route_next,
    {
        "tools": "tools",
        "finish": END
    }
)

workflow.add_edge("tools", "reasoning")

graph = workflow.compile()


def run_agent(question: str):

    discovered_tools = asyncio.run(discover_mcp_tools())

    tools = [
        tool for tool in discovered_tools
        if tool["function"]["name"] in ALLOWED_TOOLS
    ]

    result = graph.invoke({
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an IT incident investigation agent. "
                    "Investigate systematically using available tools. "
                    "Use retrieved evidence to determine the next action. "
                    "Do not invent incident information."
                )
            },
            {"role": "user", "content": question}
        ],
        "tools": tools,
        "tools_used": [],
        "evidence": [],
        "rounds": 0,
        "answer": ""
    })

    return {
        "answer": (
            result["answer"]
            if result["evidence"] and result["answer"]
            else "Investigation could not produce a complete answer."
        ),
        "tools_used": result["tools_used"],
        "evidence": result["evidence"],
        "rounds": result["rounds"]
    }