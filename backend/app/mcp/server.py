import os
from urllib.parse import urlsplit
from mcp.server.transport_security import TransportSecuritySettings
from typing import Annotated
from pydantic import Field

from mcp.server.fastmcp import FastMCP
from mcp.server.auth.settings import AuthSettings

from app.database import SessionLocal
from app.models import Restaurant

from app.mcp.auth import (
    TwiggyTokenVerifier,
    get_mcp_user,
)

from app.mcp.schemas import (
    SearchResult,
    MenuResult,
    CartResult,
    PreviewResult,
    OrderResult,
)

from app.schemas import (
    AddToCartRequest,
    UpdateCartRequest,
    Diet,
)

from app.mcp.search_filters import normalize_search_filters

from app.services.catalogue import search_dishes
from app.services import cart as cart_service
from app.services import orders as order_service


BASE_URL = os.getenv(
    "PUBLIC_URL",
    "http://127.0.0.1:8000",
).rstrip("/")


public_host = urlsplit(BASE_URL).netloc

allowed_origins = [
    BASE_URL,
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:6274",
    "http://127.0.0.1:6274",
]

frontend_origin = os.getenv("FRONTEND_ORIGIN")

if frontend_origin:
    allowed_origins.append(frontend_origin.rstrip("/"))


mcp = FastMCP(
    name="Twiggy Commerce",
    instructions="Safe and personalized food ordering.",
    stateless_http=True,
    json_response=True,
    token_verifier=TwiggyTokenVerifier(),

    auth=AuthSettings(
        issuer_url=BASE_URL,
        resource_server_url=f"{BASE_URL}/mcp"
    ),

    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,

        allowed_hosts=[
            "localhost",
            "localhost:*",
            "127.0.0.1",
            "127.0.0.1:*",
            public_host,
        ],

        allowed_origins=allowed_origins
    )
)


# Restaurant search

@mcp.tool()
def search_restaurants(
    query: str = "",
    cuisine: str | None = None,
    max_price: Annotated[int, Field(gt=0)] | None = None,
    max_eta_minutes: Annotated[int, Field(gt=0)] | None = None,
    min_rating: Annotated[float, Field(ge=0, le=5)] = 0,
    min_spice: Annotated[int, Field(ge=1, le=5)] = 1,
    limit: Annotated[int, Field(ge=1, le=120)] = 10,
) -> SearchResult:

    """Search open restaurants and compatible dishes."""

    with SessionLocal() as db:

        user = get_mcp_user(db)

        query, cuisine, min_spice = normalize_search_filters(
            query=query,
            cuisine=cuisine,
            min_spice=min_spice,
            diet=user.diet,
        )

        dishes = search_dishes(
            db=db,
            user=user,
            query=query,
            cuisine=cuisine,
            max_price=max_price,
            max_eta=max_eta_minutes,
            min_rating=min_rating,
            min_spice=min_spice,
        )

        restaurants = {}

        for dish in dishes:

            restaurant_id = dish["restaurant_id"]

            if restaurant_id not in restaurants:
                restaurants[restaurant_id] = {
                    "restaurant_id": restaurant_id,
                    "name": dish["restaurant_name"],
                    "cuisine": dish["cuisine"],
                    "matching_dishes": [],
                }

            matching = restaurants[restaurant_id][
                "matching_dishes"
            ]

            if len(matching) < 5:
                matching.append(dish)

        results = list(restaurants.values())[:limit]

        return SearchResult(
            count=len(results),
            restaurants=results,
        )


# Restaurant menu

@mcp.tool()
def get_menu(restaurant_id: str) -> MenuResult:

    """Retrieve compatible dishes from a restaurant."""

    with SessionLocal() as db:

        user = get_mcp_user(db)

        restaurant = db.get(Restaurant, restaurant_id)

        if not restaurant or restaurant.city != user.city:
            raise ValueError("Restaurant not found")

        dishes = search_dishes(
            db=db,
            user=user,
            restaurant_id=restaurant_id,
        )

        return MenuResult(
            restaurant_id=restaurant.id,
            name=restaurant.name,
            is_open=restaurant.is_open,
            dishes=dishes,
        )


# Cart operations

@mcp.tool()
def add_to_cart(
    dish_id: str,
    quantity: Annotated[int, Field(ge=1, le=100)] = 1,
    max_total: Annotated[int, Field(gt=0)] | None = None,
    max_eta_minutes: Annotated[int, Field(gt=0)] | None = None,
    diet: Diet | None = None,
    allergens: list[str] | None = None,
) -> CartResult:

    """Add a dish after validating user constraints."""

    with SessionLocal() as db:

        user = get_mcp_user(db)

        request = AddToCartRequest(
            dish_id=dish_id,
            quantity=quantity,
            max_total=max_total,
            max_eta=max_eta_minutes,
            diet=diet,
            allergens=allergens or [],
        )

        result = cart_service.add_to_cart(
            db,
            user,
            request,
        )

        return CartResult.model_validate(result)


@mcp.tool()
def view_cart() -> CartResult:

    """View the authenticated user's current shopping cart."""

    with SessionLocal() as db:

        user = get_mcp_user(db)

        cart = cart_service.get_cart(db, user)

        result = cart_service.cart_summary(user, cart)

        db.commit()

        return CartResult.model_validate(result)


@mcp.tool()
def update_cart_item(
    dish_id: str,
    quantity: Annotated[int, Field(ge=0, le=100)],
) -> CartResult:

    """Change quantity. Zero removes the item."""

    with SessionLocal() as db:

        user = get_mcp_user(db)

        request = UpdateCartRequest(
            dish_id=dish_id,
            quantity=quantity,
        )

        result = cart_service.update_cart(
            db,
            user,
            request,
        )

        return CartResult.model_validate(result)


@mcp.tool()
def clear_cart() -> CartResult:

    """Remove all items from the user's shopping cart."""

    with SessionLocal() as db:

        user = get_mcp_user(db)

        result = cart_service.clear_cart(db, user)

        return CartResult.model_validate(result)


# Order confirmation

@mcp.tool()
def preview_order() -> PreviewResult:

    """Validate the cart and create a temporary confirmation ID."""

    with SessionLocal() as db:

        user = get_mcp_user(db)

        result = order_service.preview_order(db, user)

        return PreviewResult.model_validate(result)


@mcp.tool()
def place_order(
    confirmation_id: str,
) -> OrderResult:

    """
    Place an order with a valid confirmation ID.

    Orders above 2000 rupees require additional
    confirmation.
    """

    with SessionLocal() as db:

        user = get_mcp_user(db)

        result = order_service.place_order(
            db,
            user,
            confirmation_id,
        )

        return OrderResult.model_validate(result)


# Order tracking

@mcp.tool()
def track_order(order_id: str) -> OrderResult:

    """Retrieve the current status of the user's order."""

    with SessionLocal() as db:

        user = get_mcp_user(db)

        result = order_service.track_order(
            db,
            user,
            order_id,
        )

        return OrderResult.model_validate(result)


@mcp.tool()
def cancel_order(order_id: str) -> OrderResult:

    """Cancel an eligible order belonging to the user."""

    with SessionLocal() as db:

        user = get_mcp_user(db)

        result = order_service.cancel_order(
            db,
            user,
            order_id,
        )

        return OrderResult.model_validate(result)