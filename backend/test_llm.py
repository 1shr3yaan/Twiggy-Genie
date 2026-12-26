import asyncio

from app.agent.llm import ask_model


async def main():

    messages = [
        {
            "role": "system",
            "content": "You are Genie, Twiggy's food ordering assistant."
        },
        {
            "role": "user",
            "content": "Introduce yourself in one sentence."
        }
    ]

    result = await ask_model(messages)

    print("\nGENIE RESPONSE:\n")
    print(result["choices"][0]["message"]["content"])

    print("\nTOKEN USAGE:")
    print(result.get("usage", {}))


asyncio.run(main())