import asyncio
import json

import httpx

from app.agent.mcp_client import (
    connect_mcp,
    execute_tool,
)


async def main():

    async with httpx.AsyncClient() as client:

        response = await client.post(
            "http://127.0.0.1:8000/api/eval/token",
            json={
                "diet": "veg",
                "allergens": ["peanut"],
                "city": "Bengaluru",
                "budget": 300,
            },
        )

        response.raise_for_status()

        token = response.json()["token"]

    async with connect_mcp(token) as session:

        tests = [
            {
                "name": "Without cuisine filter",
                "arguments": {
                    "max_price": 300,
                    "max_eta_minutes": 30,
                    "min_spice": 4,
                    "limit": 5,
                },
            },
            {
                "name": "With vegetarian cuisine normalization",
                "arguments": {
                    "cuisine": "Vegetarian",
                    "max_price": 300,
                    "max_eta_minutes": 30,
                    "min_spice": 4,
                    "limit": 5,
                },
            },
            {
                "name": "Without ETA restriction",
                "arguments": {
                    "max_price": 300,
                    "min_spice": 4,
                    "limit": 5,
                },
            },
        ]

        for test in tests:

            print("\nTEST:", test["name"])

            result = await execute_tool(
                session,
                "search_restaurants",
                test["arguments"],
            )

            print(
                json.dumps(
                    result,
                    indent=2,
                    ensure_ascii=False,
                    default=str,
                )
            )


if __name__ == "__main__":
    asyncio.run(main())