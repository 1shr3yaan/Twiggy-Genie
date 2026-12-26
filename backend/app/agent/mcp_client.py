import os

from contextlib import asynccontextmanager

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


MCP_URL = os.getenv(
    "MCP_URL",
    "http://127.0.0.1:8000/mcp"
)


@asynccontextmanager
async def connect_mcp(token):

    headers = {
        "Authorization": f"Bearer {token}"
    }

    async with httpx.AsyncClient(
        headers=headers,
        timeout=60
    ) as client:

        async with streamable_http_client(
            MCP_URL,
            http_client=client
        ) as (read, write, _):

            async with ClientSession(read, write) as session:

                await session.initialize()

                yield session


async def discover_tools(session):

    result = await session.list_tools()

    tools = []

    for tool in result.tools:

        tools.append({
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.inputSchema
            }
        })

    return tools


async def execute_tool(session, name, arguments):

    result = await session.call_tool(name, arguments)

    if result.isError:

        messages = [
            item.text
            for item in result.content
            if hasattr(item, "text")
        ]

        return {
            "success": False,
            "error": " ".join(messages)
        }

    return {
        "success": True,
        "data": result.structuredContent
    }