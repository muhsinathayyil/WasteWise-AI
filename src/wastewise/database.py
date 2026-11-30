from pathlib import Path
import os
import sqlite3

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = Path(
    os.environ.get(
        "WASTEWISE_DB_PATH",
        PROJECT_ROOT / "database" / "wastewise.db"
    )
)



def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON;")
    return connection


# -------------------------
# Restaurants
# -------------------------

def fetch_restaurants():
    with get_connection() as connection:
        cursor = connection.execute(
            """
            SELECT
                restaurant_id,
                restaurant_name,
                business_type
            FROM restaurants;
            """
        )

        return cursor.fetchall()


def add_restaurant(restaurant_name, business_type):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO restaurants (
                restaurant_name,
                business_type
            )
            SELECT ?, ?
            WHERE NOT EXISTS (
                SELECT 1
                FROM restaurants
                WHERE restaurant_name = ?
            );
            """,
            (
                restaurant_name,
                business_type,
                restaurant_name,
            ),
        )

        connection.commit()


# -------------------------
# Branches
# -------------------------

def fetch_branches():
    with get_connection() as connection:
        cursor = connection.execute(
            """
            SELECT
                branch_id,
                restaurant_id,
                branch_name,
                city,
                country,
                working_hours
            FROM branches;
            """
        )

        return cursor.fetchall()


def add_branch(
    restaurant_id,
    branch_name,
    city,
    country,
    working_hours
):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO branches (
                restaurant_id,
                branch_name,
                city,
                country,
                working_hours
            )
            SELECT ?, ?, ?, ?, ?
            WHERE NOT EXISTS (
                SELECT 1
                FROM branches
                WHERE restaurant_id = ?
                  AND branch_name = ?
            );
            """,
            (
                restaurant_id,
                branch_name,
                city,
                country,
                working_hours,
                restaurant_id,
                branch_name,
            ),
        )

        connection.commit()




def fetch_menu_items():
    with get_connection() as connection:
        cursor = connection.execute(
            """
            SELECT
                item_id,
                branch_id,
                item_name,
                category,
                selling_price,
                preparation_cost,
                is_active
            FROM menu_items;
            """
        )

        return cursor.fetchall()

def add_menu_item(
    branch_id,
    item_name,
    category,
    selling_price,
    preparation_cost,
):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO menu_items (
                branch_id,
                item_name,
                category,
                selling_price,
                preparation_cost
            )
            SELECT ?, ?, ?, ?, ?
            WHERE NOT EXISTS (
                SELECT 1
                FROM menu_items
                WHERE branch_id = ?
                  AND item_name = ?
            );
            """,
            (
                branch_id,
                item_name,
                category,
                selling_price,
                preparation_cost,
                branch_id,
                item_name,
            ),
        )

        connection.commit()

# -------------------------
# Inventory Items
# -------------------------

def fetch_inventory_items():
    with get_connection() as connection:
        cursor = connection.execute(
            """
            SELECT
                inventory_item_id,
                branch_id,
                item_name,
                unit,
                minimum_stock_level,
                current_stock
            FROM inventory_items;
            """
        )

        return cursor.fetchall()


def add_inventory_item(
    branch_id,
    item_name,
    unit,
    minimum_stock_level,
    current_stock,
):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO inventory_items (
                branch_id,
                item_name,
                unit,
                minimum_stock_level,
                current_stock
            )
            SELECT ?, ?, ?, ?, ?
            WHERE NOT EXISTS (
                SELECT 1
                FROM inventory_items
                WHERE branch_id = ?
                  AND item_name = ?
            );
            """,
            (
                branch_id,
                item_name,
                unit,
                minimum_stock_level,
                current_stock,
                branch_id,
                item_name,
            ),
        )

        connection.commit()

# -------------------------
# Inventory Purchases
# -------------------------

def fetch_inventory_purchases():
    with get_connection() as connection:
        cursor = connection.execute(
            """
            SELECT
                purchase_id,
                inventory_item_id,
                supplier_name,
                purchase_date,
                quantity_purchased,
                unit_cost,
                expiry_date
            FROM inventory_purchases;
            """
        )

        return cursor.fetchall()


def add_inventory_purchase(
    inventory_item_id,
    supplier_name,
    purchase_date,
    quantity_purchased,
    unit_cost,
    expiry_date,
):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO inventory_purchases (
                inventory_item_id,
                supplier_name,
                purchase_date,
                quantity_purchased,
                unit_cost,
                expiry_date
            )
            SELECT ?, ?, ?, ?, ?, ?
            WHERE NOT EXISTS (
                SELECT 1
                FROM inventory_purchases
                WHERE inventory_item_id = ?
                  AND purchase_date = ?
            );
            """,
            (
                inventory_item_id,
                supplier_name,
                purchase_date,
                quantity_purchased,
                unit_cost,
                expiry_date,
                inventory_item_id,
                purchase_date,
            ),
        )

        connection.commit()

def fetch_production():
    with get_connection() as connection:
        cursor = connection.execute(
            """
            SELECT
                production_id,
                branch_id,
                item_id,
                production_date,
                quantity_produced,
                created_at
            FROM production;
            """
        )

        return cursor.fetchall()

def add_production(
    branch_id,
    item_id,
    production_date,
    quantity_produced,
):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO production (
                branch_id,
                item_id,
                production_date,
                quantity_produced
            )
            SELECT ?, ?, ?, ?
            WHERE NOT EXISTS (
                SELECT 1
                FROM production
                WHERE branch_id = ?
                  AND item_id = ?
                  AND production_date = ?
            );
            """,
            (
                branch_id,
                item_id,
                production_date,
                quantity_produced,
                branch_id,
                item_id,
                production_date,
            ),
        )

        connection.commit()

def clear_production():
    with get_connection() as connection:
        connection.execute("DELETE FROM production;")
        connection.commit()

# -------------------------
# Orders
# -------------------------
def clear_orders():
    with get_connection() as connection:
        connection.execute("DELETE FROM order_items;")
        connection.execute("DELETE FROM orders;")
        connection.commit()

def add_order(
    branch_id,
    order_datetime,
    payment_method,
    total_amount,
    connection=None,
):
    if connection is None:
        with get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO orders (
                    branch_id,
                    order_datetime,
                    payment_method,
                    total_amount
                )
                VALUES (?, ?, ?, ?);
                """,
                (
                    branch_id,
                    order_datetime,
                    payment_method,
                    total_amount,
                ),
            )
            conn.commit()
            return cursor.lastrowid

    cursor = connection.execute(
        """
        INSERT INTO orders (
            branch_id,
            order_datetime,
            payment_method,
            total_amount
        )
        VALUES (?, ?, ?, ?);
        """,
        (
            branch_id,
            order_datetime,
            payment_method,
            total_amount,
        ),
    )
    return cursor.lastrowid

def add_order_item(
    order_id,
    item_id,
    quantity,
    selling_price,
    connection=None,
):
    subtotal = quantity * selling_price

    if connection is None:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO order_items (
                    order_id,
                    item_id,
                    quantity,
                    selling_price,
                    subtotal
                )
                VALUES (?, ?, ?, ?, ?);
                """,
                (
                    order_id,
                    item_id,
                    quantity,
                    selling_price,
                    subtotal,
                ),
            )
            conn.commit()
    else:
        connection.execute(
            """
            INSERT INTO order_items (
                order_id,
                item_id,
                quantity,
                selling_price,
                subtotal
            )
            VALUES (?, ?, ?, ?, ?);
            """,
            (
                order_id,
                item_id,
                quantity,
                selling_price,
                subtotal,
            ),
        )

def fetch_orders():
    with get_connection() as connection:
        cursor = connection.execute(
            """
            SELECT
                order_id,
                branch_id,
                order_datetime,
                payment_method,
                total_amount,
                created_at
            FROM orders;
            """
        )

        return cursor.fetchall()


def fetch_order_items():
    with get_connection() as connection:
        cursor = connection.execute(
            """
            SELECT
                order_item_id,
                order_id,
                item_id,
                quantity,
                selling_price,
                subtotal
            FROM order_items;
            """
        )

        return cursor.fetchall()

# -------------------------
# Development cleanup
# -------------------------

def clear_restaurant_data():
    with get_connection() as connection:
        connection.execute("DELETE FROM order_items;")
        connection.execute("DELETE FROM inventory_usage;")
        connection.execute("DELETE FROM inventory_purchases;")
        connection.execute("DELETE FROM recipe_ingredients;")
        connection.execute("DELETE FROM production;")
        connection.execute("DELETE FROM ai_recommendations;")

        connection.execute("DELETE FROM orders;")
        connection.execute("DELETE FROM menu_items;")
        connection.execute("DELETE FROM inventory_items;")

        connection.execute("DELETE FROM branches;")
        connection.execute("DELETE FROM restaurants;")

        connection.commit()

# -------------------------
# Recipe Ingredients
# -------------------------

def add_recipe_ingredient(
    item_id,
    inventory_item_id,
    quantity_required,
    unit,
):
    with get_connection() as connection:
       connection.execute(
    """
    INSERT INTO recipe_ingredients (
        item_id,
        inventory_item_id,
        quantity_required,
        unit
    )
    SELECT ?, ?, ?, ?
    WHERE NOT EXISTS (
        SELECT 1
        FROM recipe_ingredients
        WHERE item_id = ?
          AND inventory_item_id = ?
    );
    """,
    (
        item_id,
        inventory_item_id,
        quantity_required,
        unit,
        item_id,
        inventory_item_id,
    ),
)
    connection.commit()

def fetch_recipe_ingredients():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                recipe_ingredient_id,
                item_id,
                inventory_item_id,
                quantity_required,
                unit
            FROM recipe_ingredients
            ORDER BY recipe_ingredient_id;
            """
        ).fetchall()

    return rows

# -------------------------
# Inventory Usage
# -------------------------

def add_inventory_usage(
    inventory_item_id,
    production_id,
    quantity_used,
    usage_date,
):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO inventory_usage (
                inventory_item_id,
                production_id,
                quantity_used,
                usage_date
            )
            SELECT ?, ?, ?, ?
            WHERE NOT EXISTS (
                SELECT 1
                FROM inventory_usage
                WHERE inventory_item_id = ?
                  AND production_id = ?
            );
            """,
            (
                inventory_item_id,
                production_id,
                quantity_used,
                usage_date,
                inventory_item_id,
                production_id,
            ),
        )

        connection.commit()

def fetch_inventory_usage():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                usage_id,
                inventory_item_id,
                production_id,
                quantity_used,
                usage_date
            FROM inventory_usage
            ORDER BY usage_id;
            """
        ).fetchall()

    return rows

def clear_inventory_usage():
    with get_connection() as connection:
        connection.execute("DELETE FROM inventory_usage;")
        connection.commit()


if __name__ == "__main__":
    pass

