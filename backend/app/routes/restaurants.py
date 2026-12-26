from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Restaurant
from app.utils.auth import get_current_user
from app.services.catalogue import search_dishes


router = APIRouter(
    prefix="/api/restaurants",
    tags=["Restaurants"]
)


@router.get("")
def search_restaurants(
    query: str | None = None,
    cuisine: str | None = None,
    max_price: int | None = Query(default=None, gt=0),
    max_eta: int | None = Query(default=None, gt=0),
    min_rating: float = Query(default=0, ge=0, le=5),
    min_spice: int = Query(default=1, ge=1, le=5),
    limit: int = Query(default=20, ge=1, le=120),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    dishes = search_dishes(
        db=db,
        user=user,
        query=query,
        cuisine=cuisine,
        max_price=max_price,
        max_eta=max_eta,
        min_rating=min_rating,
        min_spice=min_spice
    )

    restaurants = {}

    for dish in dishes:
        restaurant_id = dish["restaurant_id"]

        if restaurant_id not in restaurants:
            restaurants[restaurant_id] = {
                "restaurant_id": restaurant_id,
                "name": dish["restaurant_name"],
                "cuisine": dish["cuisine"],
                "matching_dishes": []
            }

        restaurants[restaurant_id]["matching_dishes"].append(dish)

    results = list(restaurants.values())[:limit]

    return {
        "count": len(results),
        "restaurants": results
    }


@router.get("/{restaurant_id}/menu")
def get_menu(
    restaurant_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    restaurant = db.get(Restaurant, restaurant_id)

    if not restaurant or restaurant.city != user.city:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    dishes = search_dishes(
        db=db,
        user=user,
        restaurant_id=restaurant_id
    )

    return {
        "restaurant_id": restaurant_id,
        "name": restaurant.name,
        "is_open": restaurant.is_open,
        "dishes": dishes
    }