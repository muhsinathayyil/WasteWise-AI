"""Tomorrow's preparation plan and ingredient needs for one branch.

Run from the project folder:
    .venv\\Scripts\\python.exe src\\wastewise\\recommend.py            (branch 1)
    .venv\\Scripts\\python.exe src\\wastewise\\recommend.py 3          (branch 3)

Forecast: average demand of the last 4 matching weekdays. In evaluate.py it was as
accurate as the Random Forest, and it is simple enough to explain to a café manager.
Pre-prepared items get a safety buffer. Made-to-order drinks get no buffer; they only
feed the ingredient estimate. Ingredients come from the recipe table in
wastewise_v2.db, and are compared with current stock.
"""
from pathlib import Path
import math
import sqlite3
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = PROJECT_ROOT / "data" / "simulated_demand.csv"
DB_PATH = PROJECT_ROOT / "database" / "wastewise_v2.db"
BUFFER = 0.10  # see docs/EVALUATION_RESULTS.md for the leftover/shortage trade-off


def forecast_next_day(df: pd.DataFrame, branch_id: int) -> pd.DataFrame:
    df = df[df["branch_id"] == branch_id]
    next_day = df["date"].max() + pd.Timedelta(days=1)
    same_weekday = df[df["date"].dt.dayofweek == next_day.dayofweek]
    last_4 = same_weekday[same_weekday["date"] >= next_day - pd.Timedelta(days=28)]
    plan = (last_4.groupby(["item_id", "item_name", "category", "preparation_type"])["demand"]
                  .mean().rename("forecast").reset_index())
    pre = plan["preparation_type"] == "pre_prepared"
    plan["prepare"] = plan["forecast"].round().astype(int)
    plan.loc[pre, "prepare"] = plan.loc[pre, "forecast"].mul(1 + BUFFER).apply(math.ceil)
    plan["forecast"] = plan["forecast"].round(1)
    return plan, next_day


def ingredient_needs(plan: pd.DataFrame) -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as conn:
        recipes = pd.read_sql(
            """SELECT r.item_id, i.item_name AS ingredient, r.quantity_required, r.unit,
                      i.current_stock, i.minimum_stock_level
               FROM recipe_ingredients r
               JOIN inventory_items i ON i.inventory_item_id = r.inventory_item_id""",
            conn,
        )
    merged = recipes.merge(plan[["item_id", "prepare"]], on="item_id")
    merged["needed"] = merged["quantity_required"] * merged["prepare"]
    needs = (merged.groupby(["ingredient", "unit"])
                   .agg(needed=("needed", "sum"), in_stock=("current_stock", "first"))
                   .reset_index())
    needs["status"] = needs.apply(lambda r: "ORDER" if r["needed"] > r["in_stock"] else "ok", axis=1)
    return needs.sort_values(["status", "ingredient"]).round(2)


def main():
    branch_id = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    df = pd.read_csv(CSV_PATH, parse_dates=["date"])
    plan, next_day = forecast_next_day(df, branch_id)
    print(f"Preparation plan for branch {branch_id}, {next_day:%A %d %B %Y}\n")
    print(plan.drop(columns="item_id").to_string(index=False))
    print("\nIngredient needs against current stock\n")
    print(ingredient_needs(plan).to_string(index=False))


if __name__ == "__main__":
    main()
