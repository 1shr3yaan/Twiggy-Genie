from app.models import Restaurant, Dish

from app.services.delivery import calculate_eta
from app.services.guardrails import matches_diet, is_allergen_safe


def search_dishes(
    db,
    user,
    query=None,
    cuisine=None,
    max_price=None,
    max_eta=None,
    min_rating=0,
    min_spice=1,
    restaurant_id=None
):

    budget = user.budget

    if max_price is not None:
        budget = min(budget, max_price)

    dishes = (
        db.query(Dish)
        .join(Restaurant)
        .filter(
            Restaurant.city == user.city,
            Restaurant.is_open == True,
            Restaurant.rating >= min_rating,
            Dish.price <= budget,
            Dish.spice_level >= min_spice
        )
    )

    if cuisine:
        dishes = dishes.filter(Restaurant.cuisine.ilike(cuisine))

    if restaurant_id:
        dishes = dishes.filter(Dish.restaurant_id == restaurant_id)

    if query:
        dishes = dishes.filter(
            Dish.name.ilike(f"%{query}%")
            | Restaurant.name.ilike(f"%{query}%")
        )

    results = []

    for dish in dishes.all():

        if not matches_diet(dish, user.diet):
            continue

        if not is_allergen_safe(dish, user.allergens):
            continue

        delivery = calculate_eta(
            user,
            dish.restaurant,
            dish
        )

        if max_eta is not None:
            if delivery["eta_minutes"] > max_eta:
                continue

        results.append({
            "dish_id": dish.id,
            "restaurant_id": dish.restaurant_id,
            "restaurant_name": dish.restaurant.name,
            "name": dish.name,
            "cuisine": dish.restaurant.cuisine,
            "price": dish.price,
            "rating": dish.rating,
            "veg_type": dish.veg_type,
            "jain_friendly": dish.jain_friendly,
            "spice_level": dish.spice_level,
            "allergens": dish.allergens,
            **delivery
        })

    results.sort(
        key=lambda item: (
            -item["rating"],
            item["eta_minutes"],
            item["price"]
        )
    )

    return results