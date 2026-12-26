from sqlalchemy import Column, String, Integer, Float, Boolean, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(String(20), primary_key=True)
    name = Column(String(150), nullable=False)
    city = Column(String(50), nullable=False, index=True)
    cuisine = Column(String(50), nullable=False, index=True)
    description = Column(Text)

    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)

    rating = Column(Float, nullable=False)
    open_hours = Column(String(50))
    is_open = Column(Boolean, default=True, nullable=False)
    price_band = Column(Integer, nullable=False)

    dishes = relationship("Dish", back_populates="restaurant")