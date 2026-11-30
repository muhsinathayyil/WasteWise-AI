"""M4B: compare forecasting methods fairly and test preparation buffers.

Run from the project folder:
    .venv\\Scripts\\python.exe src\\wastewise\\evaluate.py

What it does
1. Builds four next-day forecasts for every branch and menu item. Each one only
   uses information available before the day it predicts.
2. Holds out the final 21 days as a test period. The Random Forest is trained only
   on the days before it.
3. Scores each method by forecast error (MAE, bias).
4. For pre-prepared items (bakery, desserts, sandwiches), turns each forecast into a
   preparation quantity with a 0/5/10/15% buffer and counts the leftovers and
   shortages that would have happened. Made-to-order drinks are skipped there,
   because they are only made after a customer orders.
5. Writes the tables to reports/ and docs/EVALUATION_RESULTS.md.

The results are reported as they come out, even when a simple baseline wins.
"""
from pathlib import Path
import math

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = PROJECT_ROOT / "data" / "simulated_demand.csv"
REPORTS_DIR = PROJECT_ROOT / "reports"
RESULTS_MD = PROJECT_ROOT / "docs" / "EVALUATION_RESULTS.md"

HOLDOUT_DAYS = 21
BUFFERS = [0.00, 0.05, 0.10, 0.15]
RANDOM_SEED = 42

METHODS = {
    "last_week": "Same weekday last week",
    "weekday_avg_4": "Average of the last 4 matching weekdays",
    "moving_avg_7": "7-day moving average",
    "random_forest": "Random Forest (lag features)",
}

FEATURES = [
    "branch_id", "item_id", "day_of_week",
    "lag_1", "lag_7", "moving_avg_7", "weekday_avg_4",
]


def load_demand() -> pd.DataFrame:
    df = pd.read_csv(CSV_PATH, parse_dates=["date"])
    return df.sort_values(["branch_id", "item_id", "date"]).reset_index(drop=True)


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Lag features. shift() only looks backwards, so nothing leaks from the future."""
    df = df.copy()
    demand = df.groupby(["branch_id", "item_id"])["demand"]
    df["day_of_week"] = df["date"].dt.dayofweek
    df["lag_1"] = demand.shift(1)
    df["lag_7"] = demand.shift(7)
    df["moving_avg_7"] = demand.transform(lambda s: s.shift(1).rolling(7).mean())
    df["weekday_avg_4"] = demand.transform(
        lambda s: (s.shift(7) + s.shift(14) + s.shift(21) + s.shift(28)) / 4
    )
    # Baseline forecasts are just the matching features
    df["last_week"] = df["lag_7"]
    return df


def split(df: pd.DataFrame):
    test_start = df["date"].max() - pd.Timedelta(days=HOLDOUT_DAYS - 1)
    usable = df.dropna(subset=FEATURES)
    train = usable[usable["date"] < test_start]
    test = usable[usable["date"] >= test_start].copy()
    return train, test, test_start


def add_random_forest(train: pd.DataFrame, test: pd.DataFrame) -> pd.DataFrame:
    model = RandomForestRegressor(n_estimators=200, min_samples_leaf=2, random_state=RANDOM_SEED, n_jobs=-1)
    model.fit(train[FEATURES], train["demand"])
    test["random_forest"] = model.predict(test[FEATURES])
    return test


def score_errors(test: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for key, label in METHODS.items():
        err = test[key] - test["demand"]
        rows.append({
            "method": label,
            "mae": err.abs().mean(),
            "bias": err.mean(),
            "mape_pct": (err.abs() / test["demand"].clip(lower=1)).mean() * 100,
        })
    return pd.DataFrame(rows).sort_values("mae").reset_index(drop=True)


def simulate_preparation(test: pd.DataFrame) -> pd.DataFrame:
    """Leftovers and shortages if the café had prepared forecast x (1 + buffer)."""
    prepared_items = test[test["preparation_type"] == "pre_prepared"]
    total_demand = prepared_items["demand"].sum()
    # Starting point: what the simulated café actually prepared on those days
    current = prepared_items["produced"]
    cur_left = (current - prepared_items["demand"]).clip(lower=0).sum()
    cur_short = (prepared_items["demand"] - current).clip(lower=0).sum()
    rows = [{
        "method": "Current preparation (simulated cafe)",
        "buffer_pct": 0,
        "prepared": int(current.sum()),
        "leftover": int(cur_left),
        "shortage": int(cur_short),
        "leftover_rate_pct": cur_left / current.sum() * 100,
        "demand_served_pct": (total_demand - cur_short) / total_demand * 100,
    }]
    for key, label in METHODS.items():
        for buffer in BUFFERS:
            prep = np.ceil(prepared_items[key] * (1 + buffer))
            leftover = (prep - prepared_items["demand"]).clip(lower=0).sum()
            shortage = (prepared_items["demand"] - prep).clip(lower=0).sum()
            rows.append({
                "method": label,
                "buffer_pct": int(buffer * 100),
                "prepared": int(prep.sum()),
                "leftover": int(leftover),
                "shortage": int(shortage),
                "leftover_rate_pct": leftover / prep.sum() * 100,
                "demand_served_pct": (total_demand - shortage) / total_demand * 100,
            })
    return pd.DataFrame(rows)


def by_category(test: pd.DataFrame, method_key: str) -> pd.DataFrame:
    test = test.assign(abs_err=(test[method_key] - test["demand"]).abs())
    return (test.groupby("category")
                .agg(items=("item_id", "nunique"), avg_daily_demand=("demand", "mean"), mae=("abs_err", "mean"))
                .reset_index())


def to_markdown(df: pd.DataFrame, decimals: int = 2) -> str:
    def fmt(v):
        if isinstance(v, float):
            return f"{v:,.{decimals}f}"
        if isinstance(v, (int, np.integer)):
            return f"{v:,}"
        return str(v)
    header = "| " + " | ".join(df.columns) + " |"
    sep = "| " + " | ".join("---" for _ in df.columns) + " |"
    body = ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([header, sep, *body])


def main():
    df = add_features(load_demand())
    train, test, test_start = split(df)
    test = add_random_forest(train, test)

    errors = score_errors(test)
    prep = simulate_preparation(test)
    best_key = [k for k, v in METHODS.items() if v == errors.loc[0, "method"]][0]
    categories = by_category(test, best_key)

    REPORTS_DIR.mkdir(exist_ok=True)
    errors.to_csv(REPORTS_DIR / "forecast_errors.csv", index=False)
    prep.to_csv(REPORTS_DIR / "preparation_buffers.csv", index=False)
    categories.to_csv(REPORTS_DIR / "errors_by_category.csv", index=False)

    period = f"{test_start.date()} to {test['date'].max().date()}"
    print(f"Training rows: {len(train):,}   Test rows: {len(test):,}   Test period: {period}\n")
    print("Forecast error (lower is better)")
    print(errors.round(2).to_string(index=False))
    print("\nPreparation simulation, pre-prepared items only")
    print(prep.round(1).to_string(index=False))

    zero = prep[prep["buffer_pct"] == 0].set_index("method")
    best_prep = prep.sort_values(["shortage", "leftover"]).groupby("method").head(1)
    RESULTS_MD.write_text("\n".join([
        "# Forecast evaluation results",
        "",
        f"Generated by `src/wastewise/evaluate.py`. Synthetic data, test period **{period}** "
        f"({HOLDOUT_DAYS} days, {len(test):,} branch-item-days). The Random Forest was trained only on "
        f"the {len(train):,} rows before the test period.",
        "",
        "## Forecast error",
        "",
        "MAE is the average number of units each forecast was off by. Bias above zero means the "
        "method tends to over-forecast.",
        "",
        to_markdown(errors),
        "",
        f"## Error by category ({errors.loc[0, 'method']})",
        "",
        to_markdown(categories),
        "",
        "## Preparation buffers (pre-prepared items only)",
        "",
        "Each forecast is turned into a preparation quantity, rounded up, with a safety buffer. "
        "Leftovers are units prepared but not wanted. Shortages are customers who wanted an item "
        "after it sold out.",
        "",
        to_markdown(prep, decimals=1),
        "",
        "## Notes",
        "",
        "- Leftover is not the same as waste: some leftovers can be sold the next day or discounted.",
        "- The simulation knows true demand. A real café only sees sales, which hide demand once an item "
        "sells out, so real results will be noisier.",
        "- No claim of real-world waste reduction is made until the method is tested with a real café.",
        "",
    ]), encoding="utf-8")
    print(f"\nWrote {RESULTS_MD.relative_to(PROJECT_ROOT)} and reports/*.csv")


if __name__ == "__main__":
    main()
