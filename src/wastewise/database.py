from pathlib import Path
import sqlite3


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "database" / "wastewise.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON;")
    return connection


def fetch_restaurants():
    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT
                restaurant_id,
                restaurant_name,
                business_type
            FROM restaurants;
        """)

        return cursor.fetchall()
    
def add_restaurant(restaurant_name, business_type):
        with get_connection() as connection:
         connection.execute(
            """
            INSERT INTO restaurants (
                restaurant_name,
                business_type
            )
            VALUES (?, ?);
            """,
            (restaurant_name, business_type)
        )

        connection.commit()


if __name__ == "__main__":
  

    restaurants = fetch_restaurants()

    for restaurant in restaurants:
     print(dict(restaurant))