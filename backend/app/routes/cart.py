from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import AddToCartRequest, UpdateCartRequest
from app.utils.auth import get_current_user
from app.services import cart as cart_service


router = APIRouter(
    prefix="/api/cart",
    tags=["Cart"]
)


@router.get("")
def view_cart(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    cart = cart_service.get_cart(db, user)

    summary = cart_service.cart_summary(user, cart)

    db.commit()

    return summary


@router.post("/add")
def add_item(
    request: AddToCartRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return cart_service.add_to_cart(db, user, request)


@router.patch("/update")
def update_item(
    request: UpdateCartRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return cart_service.update_cart(db, user, request)


@router.delete("/clear")
def clear(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return cart_service.clear_cart(db, user)