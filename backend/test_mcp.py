import asyncio
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


BASE_URL = "http://127.0.0.1:8000"


async def main():

    async with httpx.AsyncClient() as client:

        response = await client.post(
            f"{BASE_URL}/api/eval/token",
            json={
                "diet": "veg",
                "allergens": ["peanut"],
                "city": "Bengaluru",
                "budget": 500
            }
        )

        response.raise_for_status()

        token = response.json()["token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    async with httpx.AsyncClient(headers=headers) as client:

        async with streamable_http_client(
            f"{BASE_URL}/mcp",
            http_client=client
        ) as (read, write, _):

            async with ClientSession(read, write) as session:

                await session.initialize()

                tools = await session.list_tools()

                print("\nAvailable MCP tools:")

                for tool in tools.tools:
                    print("-", tool.name)

                result = await session.call_tool(
                    "search_restaurants",
                    {
                        "max_price": 300,
                        "max_eta_minutes": 30,
                        "min_spice": 4,
                        "limit": 2
                    }
                )

                if result.isError:
                    print("Tool failed:", result.content)
                else:
                    print("\nSearch results:")
                    print(result.structuredContent)


asyncio.run(main())