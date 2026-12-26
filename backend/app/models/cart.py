from sqlalchemy import (
    Column, String, Integer,
    ForeignKey, JSON, CheckConstraint
)
from sqlalchemy.orm import relationship

from app.database import Base


class Cart(Base):
    __tablename__ = "carts"

    user_id = Column(
        String(36),
        ForeignKey("users.id"),
        primary_key=True
    )

    version = Column(Integer, default=0, nullable=False)

    max_total = Column(Integer)
    max_eta = Column(Integer)

    diets = Column(JSON, default=list, nullable=False)
    allergens = Column(JSON, default=list, nullable=False)

    items = relationship(
        "CartItem",
        back_populates="cart",
        cascade="all, delete-orphan"
    )


class CartItem(Base):
    __tablename__ = "cart_items"

    user_id = Column(
        String(36),
        ForeignKey("carts.user_id"),
        primary_key=True
    )

    dish_id = Column(
        String(20),
        ForeignKey("dishes.id"),
        primary_key=True
    )

    quantity = Column(Integer, nullable=False)

    cart = relationship("Cart", back_populates="items")
    dish = relationship("Dish")

    __table_args__ = (
        CheckConstraint(
            "quantity > 0 AND quantity <= 100",
            name="valid_cart_quantity"
        ),
    )