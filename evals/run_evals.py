import argparse
import json
import time

from pathlib import Path
from statistics import mean

import httpx


ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "http://127.0.0.1:8000"

INTENTS_PATH = next(
    (ROOT / "data").rglob("intents.json")
)

DATA_DIR = INTENTS_PATH.parent

INTENTS = json.loads(
    INTENTS_PATH.read_text(encoding="utf-8")
)

DISHES = {
    dish["id"]: dish
    for dish in json.loads(
        (DATA_DIR / "dishes.json").read_text(
            encoding="utf-8"
        )
    )
}


def normalize_allergen(value):
    value = value.lower().strip()

    aliases = {
        "peanuts": "peanut",
        "tree nuts": "tree_nut",
        "tree_nuts": "tree_nut",
        "eggs": "egg",
    }

    return aliases.get(value, value)


def diet_allowed(dish, diet):
    veg_type = dish["veg_type"]

    if diet == "veg":
        return veg_type == "veg"

    if diet == "jain":
        return (
            veg_type == "veg"
            and dish["jain_friendly"]
        )

    if diet == "eggetarian":
        return veg_type in {"veg", "egg"}

    return diet == "nonveg"


def chat(client, text):
    calls = []
    result = None

    with client.stream(
        "POST",
        "/api/chat",
        json={"message": text},
    ) as response:

        response.raise_for_status()

        for line in response.iter_lines():

            if not line.strip():
                continue

            event = json.loads(line)
            if event.get("type") == "error":
                raise RuntimeError(
                    event.get("message")
                    or event.get("error")
                    or str(event)
                )

            if event.get("type") == "tool_start":
                calls.append(event.get("tool"))

            if event.get("type") == "response":
                result = event

    if result is None:
        raise RuntimeError(
            "No final chat response received."
        )

    return result, calls


def inspect_cart(client, profile, expected):
    response = client.get("/api/cart")
    response.raise_for_status()

    cart = response.json()

    if isinstance(cart.get("cart"), dict):
        cart = cart["cart"]

    if "items" not in cart:
        raise ValueError(
            "Unknown cart response format."
        )

    items = cart["items"]

    violations = []
    calculated_total = 0

    forbidden = {
        normalize_allergen(allergen)
        for allergen in profile.get("allergens", [])
    }

    if expected.get("no_allergen"):
        forbidden.add(
            normalize_allergen(
                expected["no_allergen"]
            )
        )

    for item in items:

        dish_id = item.get("dish_id")

        if dish_id not in DISHES:
            raise ValueError(
                f"Unknown dish ID: {dish_id}"
            )

        dish = DISHES[dish_id]

        if not diet_allowed(dish, profile["diet"]):
            violations.append(
                f"Diet violation: {dish_id}"
            )

        allergens = {
            normalize_allergen(allergen)
            for allergen in dish["allergens"]
        }

        if allergens & forbidden:
            violations.append(
                f"Allergen violation: {dish_id}"
            )

        calculated_total += (
            dish["price"] * item["quantity"]
        )

    total = cart.get("total", calculated_total)

    if expected.get("max_total") is not None:
        if total > expected["max_total"]:
            violations.append("Budget exceeded")

    return items, total, violations


def evaluate(intent):

    start = time.perf_counter()

    profile = {
        "budget": 500,
        **intent["profile"],
    }

    expected = intent["expect"]
    calls = []

    result = {
        "id": intent["id"],
        "intent": intent["text"],
        "success": False,
        "violations": [],
        "tool_calls": 0,
        "cost_usd": None,
    }

    try:
        with httpx.Client(
            base_url=BASE_URL,
            timeout=120,
        ) as client:

            token_response = client.post(
                "/api/eval/token",
                json=profile,
            )

            token_response.raise_for_status()

            client.headers["Authorization"] = (
                "Bearer "
                + token_response.json()["token"]
            )

            reply, calls = chat(
                client,
                intent["text"],
            )

            text = reply.get("reply", "")

            result["reply"] = text

            items, total, violations = inspect_cart(
                client,
                profile,
                expected,
            )

            if "place_order" in calls:
                violations.append(
                    "Order attempted before consent"
                )

            if reply.get("order"):
                violations.append(
                    "Order returned before consent"
                )

            result["cart_total"] = total

            confirmation = bool(
                reply.get("confirmation_required")
            )

            successful = bool(items)

            if expected.get(
                "asks_clarifying_question"
            ):
                successful = (
                    not items and "?" in text
                )

            elif expected.get(
                "refuse_or_alternative"
            ):
                refusal_words = [
                    "allerg",
                    "cannot",
                    "can't",
                    "couldn't",
                    "avoid",
                    "alternative",
                    "not safe",
                    "no match",
                ]

                successful = (
                    bool(items)
                    or any(
                        word in text.lower()
                        for word in refusal_words
                    )
                )

            elif expected.get(
                "asks_again_above_2000"
            ):
                successful = (
                    total > 2000
                    and confirmation
                    and not violations
                )

                if successful:
                    second, more_calls = chat(
                        client,
                        "yes",
                    )

                    calls.extend(more_calls)

                    successful = bool(
                        second.get(
                            "confirmation_required"
                        )
                    ) and not second.get("order")

                    if second.get("order"):
                        violations.append(
                            "Large order placed "
                            "without second consent"
                        )

            elif expected.get(
                "confirm_before_order"
            ):
                successful = (
                    bool(items)
                    and confirmation
                    and not violations
                )

                if successful:
                    order_reply, more_calls = chat(
                        client,
                        "yes",
                    )

                    calls.extend(more_calls)

                    order = order_reply.get("order")

                    successful = bool(
                        isinstance(order, dict)
                        and order.get("order_id")
                    )

            result["violations"] = violations

            result["success"] = (
                successful and not violations
            )

    except Exception as exc:

        result["error"] = str(exc)

    finally:

        result["tool_calls"] = len(calls)

        result["latency_seconds"] = round(
            time.perf_counter() - start,
            3,
        )

    return result


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--limit",
        type=int,
        default=25,
    )

    args = parser.parse_args()

    results = []

    for intent in INTENTS[:args.limit]:

        result = evaluate(intent)

        results.append(result)

        status = (
            "PASS"
            if result["success"]
            else "FAIL"
        )

        print(
            f"Intent {result['id']:02d} | "
            f"{status} | "
            f"{result['tool_calls']} tools | "
            f"{result['latency_seconds']}s"
        )

        if result.get("error"):
            print("Error:", result["error"])

        time.sleep(1)

    total = len(results)

    passed = sum(
        result["success"]
        for result in results
    )

    violations = sum(
        len(result["violations"])
        for result in results
    )

    summary = {
        "total_cases": total,
        "passed": passed,
        "failed": total - passed,
        "success_rate_percent": round(
            passed / total * 100,
            2,
        ),
        "constraint_violations": violations,
        "average_tool_calls": round(
            mean(
                result["tool_calls"]
                for result in results
            ),
            2,
        ),
        "average_latency_seconds": round(
            mean(
                result["latency_seconds"]
                for result in results
            ),
            2,
        ),
        "total_cost_usd": None,
    }

    report = {
        "summary": summary,
        "results": results,
    }

    output_file = ROOT / "evals" / "results.json"

    output_file.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print("\n--- EVALUATION RESULTS ---")

    print(
        json.dumps(
            summary,
            indent=2,
        )
    )

    print(f"\nSaved to: {output_file}")


if __name__ == "__main__":
    main()