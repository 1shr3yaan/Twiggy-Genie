from pydantic import BaseModel


class DishResult(BaseModel):
    dish_id: str
    restaurant_id: str
    restaurant_name: str

    name: str
    cuisine: str

    price: int
    rating: float

    veg_type: str
    jain_friendly: bool
    spice_level: int
    allergens: list[str]

    distance_km: float
    prep_minutes: int
    travel_minutes: int
    eta_minutes: int


class RestaurantResult(BaseModel):
    restaurant_id: str
    name: str
    cuisine: str
    matching_dishes: list[DishResult]


class SearchResult(BaseModel):
    count: int
    restaurants: list[RestaurantResult]


class MenuResult(BaseModel):
    restaurant_id: str
    name: str
    is_open: bool
    dishes: list[DishResult]


class CartItemResult(BaseModel):
    dish_id: str
    name: str
    restaurant: str
    price: int
    quantity: int
    subtotal: int
    eta_minutes: int


class CartResult(BaseModel):
    items: list[CartItemResult]
    total: int
    budget: int
    remaining_budget: int
    eta_minutes: int
    version: int


class PreviewResult(CartResult):
    confirmation_id: str
    expires_in: int
    requires_extra_confirmation: bool


class OrderResult(BaseModel):
    status: str
    order_id: str | None = None
    confirmation_id: str | None = None
    total: int | None = None
    eta_minutes: int | None = None
    items: list[CartItemResult] | None = None
    message: str | None = None