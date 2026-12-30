from main.database.database import Session
from main.database.models import City
from sqlalchemy import select


def seedDatabase():
    with Session() as session:
        statement = select(City).where(
            City.cityName == "Winnipeg",
            City.province == "Manitoba",
            City.country == "Canada"
        )

        existingCity = session.scalars(statement).one_or_none()

        if existingCity is not None:
            print("Winnipeg already exists.")
            return

        city = City(
            cityName="Winnipeg",
            province="Manitoba",
            country="Canada"
        )

        session.add(city)
        session.commit()

        print("Winnipeg added successfully.")


if __name__ == "__main__":
    seedDatabase()
