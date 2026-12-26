from uuid import uuid4

from sqlalchemy import (
    Column, String, Integer, Float,
    JSON, DateTime, CheckConstraint
)
from sqlalchemy.sql import func

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True)
    password_hash = Column(String(255))

    city = Column(String(50), nullable=False)
    address = Column(String(500))

    lat = Column(Float)
    lng = Column(Float)

    diet = Column(String(20), default="veg", nullable=False)
    allergens = Column(JSON, default=list, nullable=False)
    budget = Column(Integer, default=500, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "diet IN ('veg', 'jain', 'eggetarian', 'nonveg')",
            name="valid_user_diet"
        ),
        CheckConstraint("budget > 0", name="positive_budget"),
    )