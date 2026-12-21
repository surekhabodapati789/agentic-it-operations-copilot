import asyncio
import sys
import json

from mcp import Client, StdioServerParameters


async def main():

    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_server"]
    )

    async with Client(server) as client:

        tools = await client.list_tools()

        print("Available MCP tools:")

        for tool in tools.tools:
            print(tool.name)

        result = await client.call_tool(
            "get_error_logs",
            {"service": "payment-service"}
        )

        print("\nTool response:")

        print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(main())