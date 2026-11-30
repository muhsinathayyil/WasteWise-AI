"""Export the data behind the WasteWise web demo (demo/data.json).

Run from the project folder:
    .venv\\Scripts\\python.exe src\\wastewise\\export_demo.py

All numbers are computed here, in Python, with the same functions as evaluate.py and
recommend.py. The web page only displays them (and re-applies the buffer you pick).
"""
from pathlib import Path
import json
import sqlite3

import pandas as pd

import evaluate
import recommend

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUT = PROJECT_ROOT / "demo" / "data.json"
METHOD_KEYS = list(evaluate.METHODS)


def main():
    df = evaluate.add_features(evaluate.load_demand())
    train, test, test_start = evaluate.split(df)
    test = evaluate.add_random_forest(train, test)
    errors = evaluate.score_errors(test)

    with sqlite3.connect(evaluate.PROJECT_ROOT / "database" / "wastewise_v2.db") as conn:
        branches = pd.read_sql("SELECT branch_id, branch_name, city FROM branches ORDER BY branch_id", conn)

    # Daily history per branch-item, with each method's forecast on test days
    rows = df[["date", "branch_id", "item_id", "item_name", "category", "preparation_type",
               "demand", "produced", "sold", "leftover", "shortage"]].copy()
    rows = rows.merge(test[["date", "branch_id", "item_id", *METHOD_KEYS]], how="left",
                      on=["date", "branch_id", "item_id"])
    rows["date"] = rows["date"].dt.strftime("%Y-%m-%d")
    for k in METHOD_KEYS:
        rows[k] = rows[k].round(2)

    items = (rows[["branch_id", "item_id", "item_name", "category", "preparation_type"]]
             .drop_duplicates().sort_values(["branch_id", "item_id"]))

    plans = {}
    raw = pd.read_csv(recommend.CSV_PATH, parse_dates=["date"])
    for b in branches["branch_id"]:
        plan, next_day = recommend.forecast_next_day(raw, int(b))
        needs = recommend.ingredient_needs(plan)
        plans[int(b)] = {
            "date": next_day.strftime("%Y-%m-%d"),
            "items": plan.drop(columns="item_id").to_dict("records"),
            "ingredients": needs.to_dict("records"),
        }

    history = {
        "columns": ["date", "branch_id", "item_id", "demand", "produced", "sold", "leftover", "shortage", *METHOD_KEYS],
        "rows": rows[["date", "branch_id", "item_id", "demand", "produced", "sold", "leftover", "shortage", *METHOD_KEYS]]
                .astype(object).where(rows.notna(), None).values.tolist(),
    }

    data = {
        "generated_from": "synthetic data, src/wastewise/export_demo.py",
        "test_start": test_start.strftime("%Y-%m-%d"),
        "test_end": test["date"].max().strftime("%Y-%m-%d"),
        "train_rows": len(train),
        "test_rows": len(test),
        "methods": evaluate.METHODS,
        "errors": errors.round(2).to_dict("records"),
        "branches": branches.to_dict("records"),
        "items": items.to_dict("records"),
        "plans": plans,
        "buffer_default": recommend.BUFFER,
        "history": history,
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, separators=(",", ":"), default=str), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(PROJECT_ROOT)} ({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
