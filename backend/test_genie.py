import asyncio
import json
import httpx

from app.agent.genie import run_genie


async def main():

    async with httpx.AsyncClient() as client:

        response = await client.post(
            "http://127.0.0.1:8000/api/eval/token",
            json={
                "city": "Bengaluru",
                "diet": "veg",
                "allergens": ["peanut"],
                "budget": 500
            }
        )

        response.raise_for_status()

        token = response.json()["token"]

    print("\nGenie is ready. Type exit to quit.\n")

    while True:

        message = input("You: ").strip()

        if message.lower() == "exit":
            break

        result = await run_genie(message, token)

        print("\nGenie:", result["reply"])

        if result.get("cart"):
            print(json.dumps(
                result["cart"],
                indent=2,
                ensure_ascii=False
            ))

        for tool in result["tool_calls"]:
         print("Tool:", tool["tool"])
         print("Arguments:", tool.get("arguments", {}))
         print("Success:", tool.get("success"))
         print()


asyncio.run(main())