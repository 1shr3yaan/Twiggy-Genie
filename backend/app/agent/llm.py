import os
import asyncio
import random
import httpx
from dotenv import load_dotenv
from pathlib import Path


load_dotenv(Path(__file__).resolve().parents[2] / ".env")


GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

async def post_with_retry(client, *args, **kwargs):

    max_attempts = 4

    for attempt in range(max_attempts):

        response = await client.post(
            *args,
            **kwargs
        )

        if response.status_code != 429:
            return response

        if attempt == max_attempts - 1:
            return response

        retry_after = response.headers.get("Retry-After")

        try:
            delay = float(retry_after)
        except (TypeError, ValueError):
            delay = 10 * (2 ** attempt)

        if delay > 60:
            return response

        delay = max(1, delay) + random.uniform(0, 1)

        print(
            f"Groq rate limit reached. "
            f"Retrying in {delay:.1f} seconds..."
        )

        await asyncio.sleep(delay)

async def ask_model(messages, tools=None):

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

    if not api_key:
        raise RuntimeError("Groq API key is missing")

    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.3
    }

    if tools:
        payload["tools"] = tools
        payload["tool_choice"] = "auto"

    async with httpx.AsyncClient(timeout=60) as client:

        response = await post_with_retry(
    client,
            GROQ_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json=payload
        )

        response.raise_for_status()

        return response.json()