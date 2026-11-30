import os
import csv
from pathlib import Path

# Always write this simulation to wastewise_v2.db,
# so the original wastewise.db (and the Power BI dashboard) is never touched.
# This must run BEFORE "from database import ...".
PROJECT_ROOT = Path(__file__).resolve().parents[2]
os.environ["WASTEWISE_DB_PATH"] = str(
    PROJECT_ROOT / "database" / "wastewise_v2.db"
)

from datetime import date, datetime, timedelta
import random

from database import (
    DATABASE_PATH,
    get_connection,
    add_restaurant,
    add_branch,
    add_menu_item,
    add_inventory_item,
    add_inventory_purchase,
    add_production,
    add_order,
    add_order_item,
    add_recipe_ingredient,
    add_inventory_usage,
    clear_orders,
    clear_inventory_usage,
    clear_production,
    fetch_production,
    fetch_branches,
    fetch_menu_items,
    fetch_inventory_items,
    fetch_recipe_ingredients,
)

random.seed(42)  # same simulated data on every run

if not Path(DATABASE_PATH).exists():
    raise SystemExit(
        f"{DATABASE_PATH} not found. Copy database/wastewise.db "
        "and name the copy wastewise_v2.db, then run this again."
    )

print("Writing to database:", DATABASE_PATH)
if Path(DATABASE_PATH).resolve() != (
    PROJECT_ROOT / "database" / "wastewise_v2.db"
).resolve():
    raise SystemExit("Safety stop: incorrect database selected!")


# -------------------------
# Restaurant seed data
# -------------------------

restaurants = [
    ("Perma Cafe", "Cafe"),
    ("Morning Brew", "Cafe"),
    ("Bean & Bloom", "Cafe"),
    ("Urban Roast", "Cafe"),
    ("The Daily Cup", "Cafe"),
]


# -------------------------
# Branch seed data
# -------------------------

branches = [
    (1, "Perma Cafe - Abu Dhabi Mall", "Abu Dhabi", "UAE", "8 AM - 10 PM"),
    (1, "Perma Cafe - Khalidiya", "Abu Dhabi", "UAE", "7 AM - 11 PM"),
    (2, "Morning Brew - Dubai Marina", "Dubai", "UAE", "6 AM - 11 PM"),
    (3, "Bean & Bloom - Reem Mall", "Abu Dhabi", "UAE", "8 AM - 10 PM"),
    (4, "Urban Roast - Al Ain", "Al Ain", "UAE", "7 AM - 9 PM"),
]


# -------------------------
# Menu item seed data
# -------------------------

menu_items = [
    ("Cappuccino", "Coffee", 18.00, 5.50),
    ("Latte", "Coffee", 19.00, 6.00),
    ("Espresso", "Coffee", 12.00, 3.00),
    ("Americano", "Coffee", 16.00, 4.50),
    ("Mocha", "Coffee", 21.00, 7.00),
    ("Croissant", "Bakery", 14.00, 4.00),
    ("Blueberry Muffin", "Bakery", 15.00, 5.00),
    ("Chocolate Brownie", "Dessert", 17.00, 6.00),
    ("Chicken Sandwich", "Sandwich", 24.00, 10.00),
    ("Iced Tea", "Beverage", 13.00, 3.50),
]


# -------------------------
# Inventory item seed data
# -------------------------

inventory_items = [
    ("Coffee Beans", "kg", 5.0, 22.0),
    ("Milk", "litres", 20.0, 65.0),
    ("Sugar", "kg", 10.0, 35.0),
    ("Eggs", "pieces", 100.0, 420.0),
    ("Flour", "kg", 15.0, 50.0),
    ("Butter", "kg", 8.0, 25.0),
    ("Chocolate Syrup", "bottles", 5.0, 18.0),
    ("Tea Bags", "boxes", 10.0, 30.0),
    ("Chicken Breast", "kg", 12.0, 40.0),
    ("Bread Loaves", "pieces", 25.0, 90.0),
]


# -------------------------
# Recipe definitions
# -------------------------

recipe_definitions = {
    "Cappuccino": [
        ("Coffee Beans", 0.018, "kg"),
        ("Milk", 0.20, "litres"),
    ],
    "Latte": [
        ("Coffee Beans", 0.018, "kg"),
        ("Milk", 0.25, "litres"),
    ],
    "Espresso": [
        ("Coffee Beans", 0.018, "kg"),
    ],
    "Americano": [
        ("Coffee Beans", 0.018, "kg"),
    ],
    "Mocha": [
        ("Coffee Beans", 0.018, "kg"),
        ("Milk", 0.20, "litres"),
        ("Chocolate Syrup", 0.02, "bottles"),
    ],
    "Croissant": [
        ("Flour", 0.05, "kg"),
        ("Butter", 0.02, "kg"),
        ("Eggs", 0.20, "pieces"),
    ],
    "Blueberry Muffin": [
        ("Flour", 0.06, "kg"),
        ("Butter", 0.015, "kg"),
        ("Eggs", 0.25, "pieces"),
    ],
    "Chocolate Brownie": [
        ("Flour", 0.04, "kg"),
        ("Butter", 0.02, "kg"),
        ("Eggs", 0.25, "pieces"),
        ("Chocolate Syrup", 0.015, "bottles"),
    ],
    "Chicken Sandwich": [
        ("Chicken Breast", 0.12, "kg"),
        ("Bread Loaves", 0.10, "pieces"),
    ],
    "Iced Tea": [
        ("Tea Bags", 0.02, "boxes"),
        ("Sugar", 0.015, "kg"),
    ],
}


# -------------------------
# Inventory purchase settings
# (supplier, quantity, unit cost, shelf life in days)
# -------------------------

purchase_settings = {
    "Coffee Beans": ("Emirates Coffee Supply", 120.0, 8.50, 270),
    "Milk": ("Al Rawabi", 80.0, 4.20, 5),
    "Sugar": ("Gulf Food Traders", 40.0, 3.10, 540),
    "Eggs": ("Fresh Farm Foods", 300.0, 0.55, 28),
    "Flour": ("National Flour Mills", 50.0, 2.80, 240),
    "Butter": ("Al Ain Farms", 25.0, 18.00, 120),
    "Chocolate Syrup": ("Sweet Line Trading", 20.0, 12.00, 365),
    "Tea Bags": ("Emirates Tea Supply", 30.0, 15.00, 540),
    "Chicken Breast": ("Fresh Poultry UAE", 35.0, 22.00, 3),
    "Bread Loaves": ("Daily Bake Supply", 80.0, 3.50, 4),
}

purchase_dates = [
    date(2026, 7, 1),
    date(2026, 7, 10),
    date(2026, 7, 20),
]


# -------------------------
# Insert restaurants, branches, menu, inventory
# -------------------------

for restaurant_name, business_type in restaurants:
    add_restaurant(restaurant_name, business_type)

for restaurant_id, branch_name, city, country, working_hours in branches:
    add_branch(restaurant_id, branch_name, city, country, working_hours)

for branch in fetch_branches():
    for item_name, category, selling_price, preparation_cost in menu_items:
        add_menu_item(
            branch["branch_id"],
            item_name,
            category,
            selling_price,
            preparation_cost,
        )

for branch in fetch_branches():
    for item_name, unit, minimum_stock_level, current_stock in inventory_items:
        add_inventory_item(
            branch["branch_id"],
            item_name,
            unit,
            minimum_stock_level,
            current_stock,
        )


# -------------------------
# Insert recipe ingredients
# -------------------------

all_menu_items = fetch_menu_items()
all_inventory_items = fetch_inventory_items()

for branch in fetch_branches():

    branch_id = branch["branch_id"]

    menu_by_name = {
        item["item_name"]: item
        for item in all_menu_items
        if item["branch_id"] == branch_id
    }

    inventory_by_name = {
        item["item_name"]: item
        for item in all_inventory_items
        if item["branch_id"] == branch_id
    }

    for menu_item_name, ingredients in recipe_definitions.items():

        menu_item = menu_by_name[menu_item_name]

        for ingredient_name, quantity_required, unit in ingredients:

            inventory_item = inventory_by_name[ingredient_name]

            add_recipe_ingredient(
                menu_item["item_id"],
                inventory_item["inventory_item_id"],
                quantity_required,
                unit,
            )


# -------------------------
# Insert inventory purchases
# -------------------------

for inventory_item in all_inventory_items:

    (
        supplier_name,
        quantity_purchased,
        unit_cost,
        shelf_life_days,
    ) = purchase_settings[inventory_item["item_name"]]

    for purchase_date in purchase_dates:

        expiry_date = purchase_date + timedelta(days=shelf_life_days)

        add_inventory_purchase(
            inventory_item["inventory_item_id"],
            supplier_name,
            purchase_date.isoformat(),
            quantity_purchased,
            unit_cost,
            expiry_date.isoformat(),
        )

print("Seed data inserted successfully.")


# -------------------------
# Typical daily demand range per item (min, max)
# -------------------------

production_settings = {
    "Cappuccino": (45, 70),
    "Latte": (40, 65),
    "Espresso": (25, 45),
    "Americano": (30, 50),
    "Mocha": (25, 45),
    "Croissant": (35, 60),
    "Blueberry Muffin": (20, 40),
    "Chocolate Brownie": (15, 30),
    "Chicken Sandwich": (25, 45),
    "Iced Tea": (20, 40),
}


# -------------------------
# Day-of-week demand multipliers
# -------------------------

day_multipliers = {
    0: 0.90,  # Monday
    1: 0.95,  # Tuesday
    2: 1.00,  # Wednesday
    3: 1.05,  # Thursday
    4: 1.10,  # Friday
    5: 1.20,  # Saturday
    6: 1.10,  # Sunday
}


# -------------------------
# Branch demand multipliers
# -------------------------

branch_multipliers = {
    1: 1.15,  # Perma Cafe - Abu Dhabi Mall
    2: 1.00,  # Perma Cafe - Khalidiya
    3: 1.20,  # Morning Brew - Dubai Marina
    4: 1.10,  # Bean & Bloom - Reem Mall
    5: 0.85,  # Urban Roast - Al Ain
}


# -------------------------
# Demand simulation settings (M4A)
# -------------------------

# Made when the customer orders, so never "unsold"
MADE_TO_ORDER_CATEGORIES = ["Coffee", "Beverage"]

# How unpredictable daily demand is per category
demand_noise = {
    "Coffee": 0.12,
    "Beverage": 0.18,
    "Bakery": 0.20,
    "Dessert": 0.25,
    "Sandwich": 0.22,
}

# How much cafés prepare relative to expected demand (pre-prepared only)
prep_buffer = {
    "Bakery": (1.00, 1.25),
    "Dessert": (1.05, 1.30),
    "Sandwich": (0.90, 1.10),  # short shelf life, so cafés prep cautiously
}


# -------------------------
# Production + demand
# -------------------------

clear_orders()
clear_inventory_usage()
clear_production()

production_start_date = date(2026, 7, 1)
production_end_date = date(2026, 9, 28)
current_date = production_start_date

sales_targets = {}
simulation_rows = []

while current_date <= production_end_date:

    for item in all_menu_items:

        min_quantity, max_quantity = production_settings[item["item_name"]]
        typical_demand = (min_quantity + max_quantity) / 2

        expected_demand = (
            typical_demand
            * day_multipliers[current_date.weekday()]
            * branch_multipliers[item["branch_id"]]
        )

        # 1. Customer demand comes first
        noise = random.gauss(1.0, demand_noise[item["category"]])
        demand = max(0, round(expected_demand * noise))

        # 2. What the café prepared
        if item["category"] in MADE_TO_ORDER_CATEGORIES:
            preparation_type = "made_to_order"
            quantity_produced = demand  # made when ordered
        else:
            preparation_type = "pre_prepared"
            low, high = prep_buffer[item["category"]]
            quantity_produced = round(expected_demand * random.uniform(low, high))

        # 3. You can't sell more than you prepared
        quantity_sold = min(demand, quantity_produced)

        add_production(
            item["branch_id"],
            item["item_id"],
            current_date.isoformat(),
            quantity_produced,
        )

        key = (current_date.isoformat(), item["branch_id"], item["item_id"])
        sales_targets[key] = quantity_sold

        simulation_rows.append({
            "date": current_date.isoformat(),
            "branch_id": item["branch_id"],
            "item_id": item["item_id"],
            "item_name": item["item_name"],
            "category": item["category"],
            "preparation_type": preparation_type,
            "demand": demand,
            "produced": quantity_produced,
            "sold": quantity_sold,
            "leftover": quantity_produced - quantity_sold,
            "shortage": demand - quantity_sold,
        })

    current_date += timedelta(days=1)

print("Production data inserted successfully.")


# -------------------------
# Save true demand for evaluation
# (the database only records sales, not unmet demand)
# -------------------------

csv_path = PROJECT_ROOT / "data" / "simulated_demand.csv"
csv_path.parent.mkdir(exist_ok=True)

with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=simulation_rows[0].keys())
    writer.writeheader()
    writer.writerows(simulation_rows)

print("Demand saved to", csv_path)


# -------------------------
# Inventory usage
# (drinks: produced = made to order, so usage is correct)
# -------------------------

recipes_by_item = {}

for recipe in fetch_recipe_ingredients():
    recipes_by_item.setdefault(recipe["item_id"], []).append(recipe)

for production in fetch_production():

    for recipe in recipes_by_item[production["item_id"]]:

        quantity_used = (
            production["quantity_produced"]
            * recipe["quantity_required"]
        )

        add_inventory_usage(
            recipe["inventory_item_id"],
            production["production_id"],
            quantity_used,
            production["production_date"],
        )

print("Inventory usage inserted successfully.")


# -------------------------
# Generate customer orders from sales
# -------------------------

payment_methods = ["Card", "Cash", "Apple Pay"]

current_date = production_start_date
connection = get_connection()

while current_date <= production_end_date:

    for branch in fetch_branches():

        branch_id = branch["branch_id"]

        branch_menu_items = [
            item
            for item in all_menu_items
            if item["branch_id"] == branch_id
        ]

        menu_by_id = {
            item["item_id"]: item
            for item in branch_menu_items
        }

        remaining_sales = {
            item["item_id"]: sales_targets.get(
                (current_date.isoformat(), branch_id, item["item_id"]),
                0,
            )
            for item in branch_menu_items
        }

        total_units_sold = sum(remaining_sales.values())

        while sum(remaining_sales.values()) > 0:

            basket = {}
            basket_size = random.randint(1, 3)

            available_items = [
                item_id
                for item_id, quantity in remaining_sales.items()
                if quantity > 0
            ]

            selected_items = random.sample(
                available_items,
                min(basket_size, len(available_items)),
            )

            for item_id in selected_items:
                basket[item_id] = 1
                remaining_sales[item_id] -= 1

            total_amount = sum(
                quantity * menu_by_id[item_id]["selling_price"]
                for item_id, quantity in basket.items()
            )

            order_datetime = datetime(
                current_date.year,
                current_date.month,
                current_date.day,
                random.randint(8, 21),
                random.randint(0, 59),
            )

            order_id = add_order(
                branch_id,
                order_datetime.isoformat(sep=" "),
                random.choice(payment_methods),
                total_amount,
                connection=connection,
            )

            for item_id, quantity in basket.items():
                add_order_item(
                    order_id,
                    item_id,
                    quantity,
                    menu_by_id[item_id]["selling_price"],
                    connection=connection,
                )

        print(current_date, "branch", branch_id, "units sold:", total_units_sold)

    connection.commit()
    current_date += timedelta(days=1)

connection.close()

print("Order data inserted successfully.")


# -------------------------
# Quick check: leftovers and shortages by category
# -------------------------

summary = {}

for row in simulation_rows:
    s = summary.setdefault(
        row["category"],
        {"produced": 0, "leftover": 0, "shortage": 0},
    )
    s["produced"] += row["produced"]
    s["leftover"] += row["leftover"]
    s["shortage"] += row["shortage"]

print("\nSummary by category:")

for category, s in summary.items():
    rate = s["leftover"] / s["produced"] * 100 if s["produced"] else 0
    print(f"{category}: leftover {rate:.1f}%, shortage units {s['shortage']}")