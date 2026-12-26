ALLERGEN_ALIASES = {
    "peanuts": "peanut",
    "groundnut": "peanut",
    "groundnuts": "peanut",
    "milk": "dairy",
    "eggs": "egg",
    "soya": "soy",
    "wheat": "gluten",
    "tree nuts": "tree_nut",
    "tree_nuts": "tree_nut"
}

KNOWN_ALLERGENS = {
    "peanut", "tree_nut", "dairy",
    "egg", "soy", "gluten", "shellfish"
}


def normalize_allergen(allergen):
    allergen = allergen.strip().lower()
    return ALLERGEN_ALIASES.get(allergen, allergen)


def matches_diet(dish, diet):

    if diet == "veg":
        return dish.veg_type == "veg"

    if diet == "jain":
        return dish.veg_type == "veg" and dish.jain_friendly

    if diet == "eggetarian":
        return dish.veg_type in ["veg", "egg"]

    if diet == "nonveg":
        return True

    return False


def is_allergen_safe(dish, user_allergens):

    if not isinstance(dish.allergens, list):
        return False

    restricted = {
        normalize_allergen(item)
        for item in user_allergens
    }

    if not restricted.issubset(KNOWN_ALLERGENS):
        return False

    ingredients = {
        normalize_allergen(item)
        for item in dish.allergens
    }

    name = dish.name.lower()

    if "peanut" in name or "kung pao" in name:
        ingredients.add("peanut")

    if any(word in name for word in ["prawn", "shrimp", "crab"]):
        ingredients.add("shellfish")

    if "egg" in name:
        ingredients.add("egg")

    if any(word in name for word in ["paneer", "butter", "rasmalai", "custard"]):
        ingredients.add("dairy")

    return not bool(restricted.intersection(ingredients))