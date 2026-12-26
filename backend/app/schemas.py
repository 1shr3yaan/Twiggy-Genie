from typing import Literal
from pydantic import BaseModel, Field


Diet = Literal["veg", "nonveg", "jain", "eggetarian"]

City = Literal[
    "Bengaluru",
    "Mumbai",
    "Delhi",
    "Hyderabad",
    "Chennai",
    "Pune"
]


class UserProfile(BaseModel):
    city: City
    diet: Diet = "veg"
    allergens: list[str] = Field(default_factory=list)
    budget: int = Field(default=500, gt=0, le=100000)


class RegisterRequest(UserProfile):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(
        max_length=255,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )
    password: str = Field(min_length=8, max_length=128)
    address: str = Field(min_length=5, max_length=500)


class LoginRequest(BaseModel):
    email: str
    password: str = Field(max_length=128)


class TokenResponse(BaseModel):
    token: str


class AddToCartRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=100)

    max_total: int | None = Field(default=None, gt=0)
    max_eta: int | None = Field(default=None, gt=0)

    diet: Diet | None = None
    allergens: list[str] = Field(default_factory=list)


class UpdateCartRequest(BaseModel):
    dish_id: str
    quantity: int = Field(ge=0, le=100)


class PlaceOrderRequest(BaseModel):
    confirmation_id: str = Field(min_length=1, max_length=128)