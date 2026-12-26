import asyncio
import json
import httpx


async def main():

    base = "http://127.0.0.1:8000"

    async with httpx.AsyncClient(timeout=120) as client:

        response = await client.post(
            f"{base}/api/eval/token",
            json={
                "city": "Bengaluru",
                "diet": "veg",
                "allergens": ["peanut"],
                "budget": 500
            }
        )

        response.raise_for_status()

        token = response.json()["token"]

        async with client.stream(
            "POST",
            f"{base}/api/chat",
            headers={
                "Authorization": f"Bearer {token}"
            },
            json={
                "message": "Find vegetarian food under 300."
            }
        ) as stream:

            stream.raise_for_status()

            async for line in stream.aiter_lines():

                if line:
                    print(json.loads(line))


asyncio.run(main())