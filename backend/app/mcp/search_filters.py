CUISINES = {
    "south indian": "South Indian",
    "north indian": "North Indian",
    "chinese": "Chinese",
    "biryani": "Biryani",
    "street food": "Street Food",
    "healthy": "Healthy",
    "desserts": "Desserts",
    "seafood": "Seafood",
}


DIET_LABELS = {
    "veg": {"veg", "vegetarian", "vegetarian food"},
    "jain": {
        "jain",
        "jain food",
        "veg",
        "vegetarian",
        "vegetarian food",
    },
    "eggetarian": {
        "eggetarian",
        "eggetarian food",
    },
}


def normalize_search_filters(
    query,
    cuisine,
    min_spice,
    diet,
):
    diet = getattr(diet, "value", diet)
    diet = str(diet).strip().lower()

    safe_diet_labels = DIET_LABELS.get(diet, set())

    cuisine_key = (cuisine or "").strip().lower()
    query_key = (query or "").strip().lower()

    if cuisine_key in safe_diet_labels:
        cuisine = None

    elif cuisine_key in CUISINES:
        cuisine = CUISINES[cuisine_key]

    elif cuisine_key in {"spicy", "spicy food"}:
        cuisine = None
        min_spice = max(min_spice, 4)

    if query_key in safe_diet_labels:
        query = ""

    elif query_key in {
        "spicy",
        "spicy food",
        "something spicy",
    }:
        query = ""
        min_spice = max(min_spice, 4)

    return query, cuisine, min_spice