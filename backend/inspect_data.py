import json
from pathlib import Path
from collections import Counter

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(filename):
    with open(DATA_DIR / filename, encoding="utf-8") as file:
        return json.load(file)


restaurants = load_json("restaurants.json")
dishes = load_json("dishes.json")
intents = load_json("intents.json")

print("\n--- DATASET OVERVIEW ---")

print("Restaurants:", len(restaurants))
print("Dishes:", len(dishes))
print("Sample intents:", len(intents))

print("\n--- RESTAURANT DISTRIBUTION ---")

cities = Counter(r["city"] for r in restaurants)

for city, count in cities.items():
    print(city, ":", count)

print("\n--- CUISINES ---")

cuisines = Counter(r["cuisine"] for r in restaurants)

for cuisine, count in cuisines.items():
    print(cuisine, ":", count)

print("\n--- DIET DISTRIBUTION ---")

diet_types = Counter(d["veg_type"] for d in dishes)

for diet, count in diet_types.items():
    print(diet, ":", count)

print("\n--- RESTAURANT AVAILABILITY ---")

closed = sum(1 for r in restaurants if not r["is_open"])

print("Open:", len(restaurants) - closed)
print("Closed:", closed)

print("\n--- SAMPLE RESTAURANT ---")
print(json.dumps(restaurants[0], indent=4))

print("\n--- SAMPLE DISH ---")
print(json.dumps(dishes[0], indent=4))