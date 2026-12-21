import sys
import json

from mcp import Client, StdioServerParameters


async def call_mcp_tool(tool_name: str, arguments: dict):

    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_server"]
    )

    async with Client(server) as client:

        result = await client.call_tool(
            tool_name,
            arguments
        )

        if result.is_error:
            raise RuntimeError("MCP tool execution failed")

        print("MCP tool executed:", tool_name)

        if result.structured_content is not None:
            return result.structured_content

        for item in result.content:
            if item.type == "text":
                return json.loads(item.text)

        raise RuntimeError("No MCP tool data received")


async def discover_mcp_tools():

    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_server"]
    )

    async with Client(server) as client:

        response = await client.list_tools()

        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.input_schema
                }
            }
            for tool in response.tools
        ]