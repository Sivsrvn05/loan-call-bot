"""MCP client: starts the server and calls its tool."""
import asyncio
import os
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def _call(tool: str, args: dict) -> str:
    server = StdioServerParameters(command=sys.executable,
                                   args=["-m", "app.mcp_server"],
                                   env=dict(os.environ))
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(tool, args)
            return result.content[0].text


def get_loan(loan_id: str) -> str:
    return asyncio.run(_call("get_loan", {"loan_id": loan_id}))


def verify_caller(loan_id: str, code: str) -> bool:
    args = {"loan_id": loan_id, "code": code}
    return asyncio.run(_call("verify_caller", args)) == "yes"
