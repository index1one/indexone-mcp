"""Minimal Index One MCP client.

    pip install mcp
    export INDEXONE_API_KEY=...      # console -> Team -> API Keys
    python python_client.py

Lists the available tools, then reads a public index end to end.
"""

import asyncio
import json
import os

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

ENDPOINT = "https://api.indexone.io/mcp"


def payload(result):
    """Every tool returns a JSON object.

    Newer clients get it as `structuredContent`; older ones read the JSON out
    of the first text content block. Handle both.
    """
    if getattr(result, "structuredContent", None):
        return result.structuredContent
    return json.loads(result.content[0].text)


async def main():
    api_key = os.environ["INDEXONE_API_KEY"]

    async with streamablehttp_client(
        ENDPOINT, headers={"x-api-key": api_key}
    ) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print(f"{len(tools.tools)} tools available\n")

            # Find something to look at.
            workflows = payload(
                await session.call_tool(
                    "list_workflows", {"scope": "public", "limit": 5}
                )
            )
            print(json.dumps(workflows, indent=2)[:600], "\n")

            index_id = workflows["workflows"][0]["id"]

            stats = payload(
                await session.call_tool("get_index_stats", {"index_id": index_id})
            )
            print(f"stats for {index_id}:")
            print(json.dumps(stats, indent=2))

            holdings = payload(
                await session.call_tool(
                    "get_index_holdings", {"index_id": index_id, "limit": 10}
                )
            )
            print(f"\ntop 10 holdings for {index_id}:")
            print(json.dumps(holdings, indent=2)[:1200])


if __name__ == "__main__":
    asyncio.run(main())
