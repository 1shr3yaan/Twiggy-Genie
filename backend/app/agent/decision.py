def choose_dish(search_result):

    if not search_result.get("success"):
        return None

    dishes = [
        dish
        for restaurant in search_result["data"]["restaurants"]
        for dish in restaurant["matching_dishes"]
    ]

    if not dishes:
        return None

    return min(
        dishes,
        key=lambda dish: (
            -dish["rating"],
            dish["eta_minutes"],
            dish["price"],
            dish["dish_id"]
        )
    )