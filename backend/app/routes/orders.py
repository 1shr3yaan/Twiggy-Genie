from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import PlaceOrderRequest
from app.utils.auth import get_current_user
from app.services import orders as order_service


router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)


@router.post("/preview")
def preview(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return order_service.preview_order(db, user)


@router.post("/place")
def place(
    request: PlaceOrderRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return order_service.place_order(
        db,
        user,
        request.confirmation_id
    )


@router.get("/{order_id}")
def track(
    order_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return order_service.track_order(
        db, user, order_id
    )


@router.post("/{order_id}/cancel")
def cancel(
    order_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return order_service.cancel_order(
        db, user, order_id
    )