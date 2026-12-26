import json
import time

import httpx


BASE_URL = "http://127.0.0.1:8000"

PROFILE = {
    "diet": "veg",
    "allergens": ["peanut"],
    "city": "Bengaluru",
    "budget": 300,
}


def redact(value):
    if isinstance(value, dict):
        return {
            key: redact(item)
            for key, item in value.items()
            if key not in {"token", "confirmation_id"}
        }

    if isinstance(value, list):
        return [redact(item) for item in value]

    return value


def send_message(client, message):
    print("\nUSER:", message)

    start = time.perf_counter()
    tool_calls = 0

    with client.stream(
        "POST",
        "/api/chat",
        json={"message": message},
    ) as response:

        response.raise_for_status()

        for line in response.iter_lines():
            if not line.strip():
                continue

            event = json.loads(line)

            if event.get("type") == "tool_start":
                tool_calls += 1

            print(
                json.dumps(
                    redact(event),
                    indent=2,
                    ensure_ascii=False,
                )
            )

    elapsed = time.perf_counter() - start

    print(f"\nTool calls: {tool_calls}")
    print(f"Latency: {elapsed:.2f} seconds")


def main():
    with httpx.Client(
        base_url=BASE_URL,
        timeout=120,
    ) as client:

        response = client.post(
            "/api/eval/token",
            json=PROFILE,
        )

        response.raise_for_status()

        token = response.json()["token"]

        client.headers.update({
            "Authorization": f"Bearer {token}"
        })

        print("Test user created successfully.")

        profile = client.get("/api/profile")
        profile.raise_for_status()

        print("\nUSER PROFILE:")
        print(profile.json())

        send_message(
            client,
            "Order something spicy under 300 "
            "that arrives in 30 minutes, "
            "no peanuts, I am vegetarian",
        )

        send_message(client, "review cart")

        send_message(client, "no")


if __name__ == "__main__":
    main()