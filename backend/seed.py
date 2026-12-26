import json
from pathlib import Path

from app.database import Base, engine, SessionLocal
from app.models import Restaurant, Dish, User


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_data(filename):
    with open(DATA_DIR / filename, encoding="utf-8") as file:
        return json.load(file)


def seed_database():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        restaurants = load_data("restaurants.json")
        dishes = load_data("dishes.json")

        for restaurant in restaurants:
            db.merge(Restaurant(**restaurant))

        db.flush()

        for dish in dishes:
            db.merge(Dish(**dish))

        db.commit()

        print("Database seeded successfully.")
        print("Restaurants:", db.query(Restaurant).count())
        print("Dishes:", db.query(Dish).count())

    except Exception as error:
        db.rollback()
        print("Seeding failed:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()