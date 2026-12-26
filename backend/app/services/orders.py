import time
import secrets

from fastapi import HTTPException

from app.models import Order, OrderConfirmation
from app.services.cart import (
    get_cart,
    validate_cart,
    bump_version
)


CONFIRMATION_EXPIRY = 300
HIGH_VALUE_LIMIT = 2000


def create_confirmation(db, user, cart, total, stage=1):

    confirmation = OrderConfirmation(
        id=secrets.token_urlsafe(32),
        user_id=user.id,
        cart_version=cart.version,
        total=total,
        expires_at=time.time() + CONFIRMATION_EXPIRY,
        stage=stage
    )

    db.add(confirmation)

    return confirmation


def preview_order(db, user):

    cart = get_cart(db, user)

    if not cart.items:
        raise HTTPException(
            status_code=400,
            detail="Cart is empty"
        )

    # Invalidate previously issued confirmations.
    bump_version(db, cart)

    summary = validate_cart(db, user, cart)

    confirmation = create_confirmation(
        db,
        user,
        cart,
        summary["total"]
    )

    response = {
        "confirmation_id": confirmation.id,
        "expires_in": CONFIRMATION_EXPIRY,
        "requires_extra_confirmation": (
            summary["total"] > HIGH_VALUE_LIMIT
        ),
        **summary
    }

    db.commit()

    return response


def place_order(db, user, confirmation_id):

    confirmation = (
        db.query(OrderConfirmation)
        .filter(
            OrderConfirmation.id == confirmation_id,
            OrderConfirmation.user_id == user.id
        )
        .first()
    )

    if confirmation is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid confirmation ID"
        )

    if confirmation.used:
        raise HTTPException(
            status_code=400,
            detail="Confirmation already used"
        )

    if time.time() >= confirmation.expires_at:
        raise HTTPException(
            status_code=400,
            detail="Confirmation expired"
        )

    cart = get_cart(db, user)

    if not cart.items:
        raise HTTPException(
            status_code=400,
            detail="Cart is empty"
        )

    if cart.version != confirmation.cart_version:
        raise HTTPException(
            status_code=409,
            detail="Cart changed. Preview your order again."
        )

    # Claim this cart version so a concurrent request
    # cannot successfully place the same cart twice.
    bump_version(db, cart)

    summary = validate_cart(db, user, cart)

    if summary["total"] != confirmation.total:
        raise HTTPException(
            status_code=409,
            detail="Order total changed"
        )

    confirmation.used = True

    if (
        summary["total"] > HIGH_VALUE_LIMIT
        and confirmation.stage == 1
    ):

        second_confirmation = create_confirmation(
            db,
            user,
            cart,
            summary["total"],
            stage=2
        )

        response = {
            "status": "EXTRA_CONFIRMATION_REQUIRED",
            "message": "Additional confirmation required for orders above ₹2000",
            "confirmation_id": second_confirmation.id,
            "total": summary["total"]
        }

        db.commit()

        return response

    order = Order(
        user_id=user.id,
        items=summary["items"],
        total=summary["total"],
        eta_minutes=summary["eta_minutes"],
        address=user.address
    )

    db.add(order)

    cart.items.clear()
    cart.max_total = None
    cart.max_eta = None
    cart.diets = []
    cart.allergens = []

    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "status": "PLACED",
        "items": order.items,
        "total": order.total,
        "eta_minutes": order.eta_minutes
    }
ORDER_STAGES = [
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED"
]

STAGE_DURATION = 15


def get_order_status(order):

    if order.cancelled:
        return "CANCELLED"

    elapsed = max(0, time.time() - order.created_at)

    stage = min(
        int(elapsed // STAGE_DURATION),
        len(ORDER_STAGES) - 1
    )

    return ORDER_STAGES[stage]


def track_order(db, user, order_id):

    order = (
        db.query(Order)
        .filter(
            Order.id == order_id,
            Order.user_id == user.id
        )
        .first()
    )

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return {
        "order_id": order.id,
        "status": get_order_status(order),
        "items": order.items,
        "total": order.total,
        "eta_minutes": order.eta_minutes
    }


def cancel_order(db, user, order_id):

    order = (
        db.query(Order)
        .filter(
            Order.id == order_id,
            Order.user_id == user.id
        )
        .first()
    )

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    status = get_order_status(order)

    if status not in ["PLACED", "ACCEPTED"]:
        raise HTTPException(
            status_code=400,
            detail="Order can no longer be cancelled"
        )

    order.cancelled = True

    db.commit()

    return {
        "order_id": order.id,
        "status": "CANCELLED"
    }