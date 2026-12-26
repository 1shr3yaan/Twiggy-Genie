import time
from uuid import uuid4

from sqlalchemy import (
    Column, String, Integer, JSON,
    Boolean, Float, ForeignKey
)

from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    user_id = Column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    items = Column(JSON, nullable=False)
    total = Column(Integer, nullable=False)
    eta_minutes = Column(Integer, nullable=False)

    address = Column(String(500))

    created_at = Column(
        Float,
        default=time.time,
        nullable=False
    )

    cancelled = Column(
        Boolean,
        default=False,
        nullable=False
    )


class OrderConfirmation(Base):
    __tablename__ = "order_confirmations"

    id = Column(String(64), primary_key=True)

    user_id = Column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    cart_version = Column(Integer, nullable=False)
    total = Column(Integer, nullable=False)

    expires_at = Column(Float, nullable=False)

    used = Column(Boolean, default=False, nullable=False)
    stage = Column(Integer, default=1, nullable=False)