from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError

from app.models import Cart, CartItem, Dish
from app.services.guardrails import (
    matches_diet,
    is_allergen_safe,
    normalize_allergen
)
from app.services.delivery import calculate_eta


def get_cart(db, user):

    cart = db.get(Cart, user.id)

    if cart is None:
        cart = Cart(user_id=user.id)

        db.add(cart)

        try:
            db.flush()
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=409,
                detail="Cart changed. Please retry."
            )

    return cart


def validate_dish(user, dish, cart):

    if not dish.restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is currently closed"
        )

    if dish.restaurant.city != user.city:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is outside your delivery city"
        )

    diets = [user.diet] + cart.diets

    for diet in diets:
        if not matches_diet(dish, diet):
            raise HTTPException(
                status_code=400,
                detail="Dish conflicts with dietary preferences"
            )

    allergens = user.allergens + cart.allergens

    if not is_allergen_safe(dish, allergens):
        raise HTTPException(
            status_code=400,
            detail="Dish conflicts with allergen restrictions"
        )

    delivery = calculate_eta(
        user,
        dish.restaurant,
        dish
    )

    if cart.max_eta is not None:
        if delivery["eta_minutes"] > cart.max_eta:
            raise HTTPException(
                status_code=400,
                detail="Dish exceeds the requested delivery time"
            )


def cart_summary(user, cart):

    items = []
    total = 0
    eta = 0

    for item in cart.items:

        dish = item.dish

        subtotal = dish.price * item.quantity

        delivery = calculate_eta(
            user,
            dish.restaurant,
            dish
        )

        total += subtotal
        eta = max(eta, delivery["eta_minutes"])

        items.append({
            "dish_id": dish.id,
            "name": dish.name,
            "restaurant": dish.restaurant.name,
            "price": dish.price,
            "quantity": item.quantity,
            "subtotal": subtotal,
            "eta_minutes": delivery["eta_minutes"]
        })

    budget = min(
        user.budget,
        cart.max_total or user.budget
    )

    return {
        "items": items,
        "total": total,
        "budget": budget,
        "remaining_budget": budget - total,
        "eta_minutes": eta,
        "version": cart.version
    }


def bump_version(db, cart):

    previous_version = cart.version

    result = db.execute(
        update(Cart)
        .where(
            Cart.user_id == cart.user_id,
            Cart.version == previous_version
        )
        .values(version=previous_version + 1)
        .execution_options(synchronize_session=False)
    )

    if result.rowcount != 1:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cart changed. Please retry."
        )

    db.refresh(cart)


def validate_cart(db, user, cart):

    for item in cart.items:
        validate_dish(user, item.dish, cart)

    summary = cart_summary(user, cart)

    if summary["total"] > summary["budget"]:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail="Cart total exceeds the allowed budget"
        )

    return summary


def add_to_cart(db, user, request):

    dish = db.get(Dish, request.dish_id)

    if dish is None:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    cart = get_cart(db, user)
    bump_version(db, cart)

    if request.max_total is not None:
        cart.max_total = min(
            cart.max_total or user.budget,
            request.max_total,
            user.budget
        )

    if request.max_eta is not None:
        cart.max_eta = min(
            cart.max_eta or request.max_eta,
            request.max_eta
        )

    if request.diet:
        cart.diets = list(set(cart.diets + [request.diet]))

    cart.allergens = list(set(
        cart.allergens
        + [normalize_allergen(a) for a in request.allergens]
    ))

    validate_dish(user, dish, cart)

    existing = db.get(
        CartItem,
        (user.id, dish.id)
    )

    if existing:
        new_quantity = existing.quantity + request.quantity

        if new_quantity > 100:
            raise HTTPException(
                status_code=400,
                detail="Maximum quantity exceeded"
            )

        existing.quantity = new_quantity

    else:
        cart.items.append(
            CartItem(
                user_id=user.id,
                dish_id=dish.id,
                quantity=request.quantity,
                dish=dish
            )
        )

    db.flush()

    summary = validate_cart(db, user, cart)

    db.commit()

    return summary


def update_cart(db, user, request):

    cart = get_cart(db, user)
    bump_version(db, cart)

    item = db.get(
        CartItem,
        (user.id, request.dish_id)
    )

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Item not found in your cart"
        )

    if request.quantity == 0:
        cart.items.remove(item)
    else:
        item.quantity = request.quantity

    db.flush()

    summary = validate_cart(db, user, cart)

    db.commit()

    return summary


def clear_cart(db, user):

    cart = get_cart(db, user)
    bump_version(db, cart)

    cart.items.clear()
    cart.max_total = None
    cart.max_eta = None
    cart.diets = []
    cart.allergens = []

    db.commit()

    return cart_summary(user, cart)