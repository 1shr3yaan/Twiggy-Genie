from math import radians, sin, cos, sqrt, asin, ceil


CITY_CENTERS = {
    "Bengaluru": (12.9716, 77.5946),
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.6139, 77.2090),
    "Hyderabad": (17.3850, 78.4867),
    "Chennai": (13.0827, 80.2707),
    "Pune": (18.5204, 73.8567)
}


def calculate_distance(lat1, lng1, lat2, lng2):
    earth_radius = 6371

    dlat = radians(lat2 - lat1)
    dlng = radians(lng2 - lng1)

    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1))
        * cos(radians(lat2))
        * sin(dlng / 2) ** 2
    )

    return 2 * earth_radius * asin(sqrt(min(1, a)))


def calculate_eta(user, restaurant, dish):

    user_lat = user.lat
    user_lng = user.lng

    if user_lat is None or user_lng is None:
        user_lat, user_lng = CITY_CENTERS[user.city]

    distance = calculate_distance(
        user_lat,
        user_lng,
        restaurant.lat,
        restaurant.lng
    )

    travel_time = ceil(4 + distance * 3)

    return {
        "distance_km": round(distance, 2),
        "prep_minutes": dish.prep_minutes,
        "travel_minutes": travel_time,
        "eta_minutes": dish.prep_minutes + travel_time
    }