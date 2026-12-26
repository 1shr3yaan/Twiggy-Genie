import json
import re

from app.agent.llm import ask_model
from app.agent.prompts import GENIE_SYSTEM_PROMPT
from app.agent.memory import get_conversation, remember
from app.agent.mcp_client import (
    connect_mcp,
    discover_tools,
    execute_tool
)
from app.utils.security import decode_access_token


ALLOWED_TOOLS = {
    "search_restaurants",
    "get_menu",
    "view_cart",
    "add_to_cart",
    "update_cart_item",
    "clear_cart"
}

CART_TOOLS = {
    "add_to_cart",
    "update_cart_item"
}

CONFIRMATIONS = {
    "yes",
    "yes please",
    "confirm",
    "place order",
    "haan",
    "ha"
}


def extract_constraints(message):

    text = message.lower()

    constraints = {}

    budget = re.search(
        r"(?:under|below|budget(?: of)?)\s*₹?\s*(\d+)(?!\d|\s*min)",
        text
    )

    eta = re.search(
        r"(?:in|within)\s*(\d+)\s*min",
        text
    )

    if budget:
        constraints["max_total"] = int(budget.group(1))

    if eta:
        constraints["max_eta_minutes"] = int(eta.group(1))

    if "jain" in text:
        constraints["diet"] = "jain"

    elif re.search(r"\bvegetarian\b|\bveg\b", text):
        if not re.search(r"\bnon[- ]?veg", text):
            constraints["diet"] = "veg"

    allergens = []

    for allergen in [
        "peanut", "dairy", "egg", "soy",
        "gluten", "shellfish", "tree_nut"
    ]:
        if (
            f"no {allergen}" in text
            or f"without {allergen}" in text
            or f"allergic to {allergen}" in text
            or f"{allergen} free" in text
        ):
            allergens.append(allergen)

    if allergens:
        constraints["allergens"] = allergens

    return constraints



def prepare_arguments(name, arguments, constraints):

    arguments = dict(arguments)

    if name == "add_to_cart":

        for key in ("max_total", "max_eta_minutes"):

            if key in constraints:

                existing = arguments.get(key)

                arguments[key] = min(
                    existing if existing is not None else constraints[key],
                    constraints[key]
                )

        if "diet" in constraints:
            arguments["diet"] = constraints["diet"]

        if "allergens" in constraints:

            arguments["allergens"] = list(set(
                (arguments.get("allergens") or [])
                + constraints["allergens"]
            ))

    if name == "search_restaurants":

        query = (arguments.get("query") or "").lower().strip()

        generic_queries = {
            "spicy",
            "spicy food",
            "something spicy",
            "spicy dish",
            "something hot"
        }

        if query in generic_queries:
            arguments["query"] = ""
            arguments["min_spice"] = max(
                arguments.get("min_spice") or 1,
                4
            )

        if "min_spice" in constraints:
            arguments["min_spice"] = max(
                arguments.get("min_spice") or 1,
                constraints["min_spice"]
            )

        for source, target in [
            ("max_total", "max_price"),
            ("max_eta_minutes", "max_eta_minutes")
        ]:

            if source in constraints:

                existing = arguments.get(target)

                arguments[target] = min(
                    existing if existing is not None else constraints[source],
                    constraints[source]
                )

    return arguments


def finish(conversation, reply, trace, **extra):

    remember(conversation, "assistant", reply)

    return {
        "reply": reply,
        "tool_calls": trace,
        **extra
    }


async def run_genie(message, token, emit=None):

    user_id = decode_access_token(token)

    if not user_id:
        return {
            "reply": "Please sign in first.",
            "tool_calls": []
        }

    conversation = get_conversation(user_id)

    async with conversation.lock:

        return await process_message(
            message,
            token,
            conversation,
            emit

        )


async def process_message(message, token, conversation, emit=None):

    import re
    from app.agent.decision import choose_dish

    normalized = message.lower().strip().rstrip("!.")
    trace = []

    remember(conversation, "user", message)

    async with connect_mcp(token) as session:

        async def call_tool(name, arguments):

            safe_arguments = {
                key: value
                for key, value in arguments.items()
                if key != "confirmation_id"
            }

            if emit is not None:
                await emit({
                    "type": "tool_start",
                    "tool": name,
                    "arguments": safe_arguments
                })

            result = await execute_tool(
                session, name, arguments
            )

            trace.append({
                "tool": name,
                "arguments": safe_arguments,
                "success": result["success"]
            })

            if emit is not None:
                await emit({
                    "type": "tool_end",
                    "tool": name,
                    "success": result["success"]
                })

            return result

        # Order confirmation is controlled by Python,
        # not by the language model.

        if normalized in CONFIRMATIONS:

            if not conversation.confirmation_id:
                return finish(
                    conversation,
                    "There is no pending order to confirm.",
                    trace
                )

            result = await call_tool(
                "place_order",
                {
                    "confirmation_id":
                        conversation.confirmation_id
                }
            )

            conversation.confirmation_id = None

            if not result["success"]:
                return finish(
                    conversation,
                    "Your confirmation is no longer valid. "
                    "Please review your cart again.",
                    trace
                )

            order = result["data"]

            if order["status"] == "EXTRA_CONFIRMATION_REQUIRED":

                conversation.confirmation_id = (
                    order["confirmation_id"]
                )

                return finish(
                    conversation,
                    f"Your order totals ₹{order['total']}. "
                    "Please confirm once more.",
                    trace,
                    confirmation_required=True
                )

            conversation.last_order_id = order["order_id"]

            return finish(
                conversation,
                "Your order has been placed!",
                trace,
                order=order
            )

        # A different message invalidates pending chat consent.

        conversation.confirmation_id = None

        if normalized in {
            "no",
            "not now",
            "don't order"
        }:
            return finish(
                conversation,
                "No problem. Your order has not been placed.",
                trace
            )

        # Order tracking

        if normalized in {
            "track order",
            "track my order"
        }:

            if not conversation.last_order_id:
                return finish(
                    conversation,
                    "You don't have a recent order to track.",
                    trace
                )

            result = await call_tool(
                "track_order",
                {
                    "order_id": conversation.last_order_id
                }
            )

            if result["success"]:

                order = result["data"]

                return finish(
                    conversation,
                    f"Current order status: {order['status']}",
                    trace,
                    order=order
                )

            return finish(
                conversation,
                "I could not retrieve your order.",
                trace
            )

        # Discover available MCP tools.

        discovered = await discover_tools(session)

        tools = [
            tool for tool in discovered
            if tool["function"]["name"] in ALLOWED_TOOLS
        ]

        messages = [
            {
                "role": "system",
                "content": GENIE_SYSTEM_PROMPT
            }
        ] + conversation.messages.copy()

        constraints = extract_constraints(message)

        cart_changed = False
        cart_attempted = False

        last_search = None
        search_arguments = {}

        reply_text = ""

        # Main language model and tool execution loop.

        for _ in range(8):

            response = await ask_model(
                messages,
                tools=tools
            )

            reply = response["choices"][0]["message"]
            calls = reply.get("tool_calls") or []

            if not calls:
                reply_text = reply.get("content") or ""
                break

            messages.append({
                "role": "assistant",
                "content": reply.get("content"),
                "tool_calls": calls
            })

            for call in calls:

                name = call["function"]["name"]

                try:

                    arguments = json.loads(
                        call["function"]["arguments"]
                    )

                    if name not in ALLOWED_TOOLS:
                        raise ValueError("Tool not permitted")

                    arguments = prepare_arguments(
                        name,
                        arguments,
                        constraints
                    )

                    if name in CART_TOOLS or name == "clear_cart":
                        cart_attempted = True

                    result = await call_tool(
                        name, arguments
                    )

                    # Retain the last successful catalogue search.

                    if (
                        name == "search_restaurants"
                        and result["success"]
                    ):
                        last_search = result
                        search_arguments = arguments.copy()

                    if (
                        name in CART_TOOLS
                        and result["success"]
                    ):
                        cart_changed = True

                    if (
                        name == "clear_cart"
                        and result["success"]
                    ):
                        cart_changed = False

                except Exception:

                    result = {
                        "success": False,
                        "error":
                            "The tool request could not be completed"
                    }

                messages.append({
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": json.dumps(
                        result,
                        ensure_ascii=False
                    )
                })

        # Deterministic dish selection for explicit
        # delegated ordering requests.

        delegated_order = re.match(
            r"^(please\s+)?(order|get me)\s+"
            r"(something|anything)\b",
            normalized
        )

        asking_to_choose = re.search(
            r"which (one|dish|option)",
            reply_text.lower()
        )

        browsing_only = re.search(
            r"don't add|do not add|don't order|"
            r"do not order|just show|only show|"
            r"don't choose|do not choose",
            normalized
        )

        if (
            delegated_order
            and asking_to_choose
            and not browsing_only
            and last_search
            and not cart_attempted
            and not cart_changed
        ):

            dish = choose_dish(last_search)

            if dish:

                arguments = {
                    "dish_id": dish["dish_id"],
                    "quantity": 1
                }

                if search_arguments.get("max_price"):
                    arguments["max_total"] = (
                        search_arguments["max_price"]
                    )

                if search_arguments.get("max_eta_minutes"):
                    arguments["max_eta_minutes"] = (
                        search_arguments["max_eta_minutes"]
                    )

                arguments = prepare_arguments(
                    "add_to_cart",
                    arguments,
                    constraints
                )

                result = await call_tool(
                    "add_to_cart",
                    arguments
                )

                if result["success"]:
                    cart_changed = True

        # Generate a fresh confirmation after cart changes.

        if cart_changed or normalized in {
            "checkout",
            "preview order",
            "review cart"
        }:

            result = await call_tool(
                "preview_order", {}
            )

            if result["success"]:

                preview = result["data"]

                conversation.confirmation_id = (
                    preview["confirmation_id"]
                )

                safe_preview = {
                    key: value
                    for key, value in preview.items()
                    if key != "confirmation_id"
                }

                return finish(
                    conversation,
                    f"Your cart total is ₹{preview['total']}. "
                    f"Estimated delivery: "
                    f"{preview['eta_minutes']} minutes. "
                    "Would you like to confirm your order?",
                    trace,
                    cart=safe_preview,
                    confirmation_required=True
                )

            if cart_changed:

                return finish(
                    conversation,
                    "Your cart was updated, but I couldn't "
                    "generate a valid order preview. "
                    "Please review your cart.",
                    trace
                )

        return finish(
            conversation,
            reply_text or
            "Could you clarify what you would like?",
            trace
        )