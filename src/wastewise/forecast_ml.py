from pathlib import Path
import pandas as pd

# Locate the WasteWise AI project folder
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load our simulated demand data
CSV_PATH = PROJECT_ROOT / "data" / "simulated_demand.csv"

df = pd.read_csv(CSV_PATH)

# Convert the date column into actual dates
df["date"] = pd.to_datetime(df["date"])

print("ML dataset loaded successfully!")
print("Total records:", len(df))
print("\nFirst 5 rows:")
print(df.head())
# Extract the day of the week from each date
df["day_of_week"] = df["date"].dt.dayofweek

print("\nDates and weekdays:")
print(df[["date", "item_name", "day_of_week"]].head(10))
# Arrange records by branch, item, and date
df = df.sort_values(["branch_id", "item_id", "date"])

# Get the previous day's demand for each item in each branch
df["previous_day_demand"] = (
    df.groupby(["branch_id", "item_id"])["demand"].shift(1)
)

print("\nPrevious-day demand:")
print(
    df[["date", "branch_id", "item_name", "demand", "previous_day_demand"]]
    .head(10)
)

# Demand from the same weekday last week
df["previous_week_demand"] = (
    df.groupby(["branch_id", "item_id"])["demand"].shift(7)
)

print("\nPrevious-week demand:")
print(
    df[["date", "item_name", "demand", "previous_week_demand"]]
    .head(10)
)
# Calculate the average demand over the previous 7 days
df["last_7_days_avg"] = (
    df.groupby(["branch_id", "item_id"])["demand"]
    .transform(lambda x: x.shift(1).rolling(7).mean())
)

print("\n7-day demand average:")
print(
    df[["date", "item_name", "demand", "last_7_days_avg"]]
    .head(10)
)

# Remove rows that don't have enough historical data
ml_df = df.dropna(
    subset=[
        "previous_day_demand",
        "previous_week_demand",
        "last_7_days_avg"
    ]
).copy()

print("\nML dataset is ready!")
print("Original rows:", len(df))
print("Usable rows:", len(ml_df))
print("Removed rows:", len(df) - len(ml_df))
# Split data by date
split_date = pd.Timestamp("2026-09-09")

train_df = ml_df[ml_df["date"] < split_date].copy()
test_df = ml_df[ml_df["date"] >= split_date].copy()

print("\nTraining and testing data:")
print("Training rows:", len(train_df))
print("Testing rows:", len(test_df))

from sklearn.ensemble import RandomForestRegressor

features = [
    "branch_id",
    "item_id",
    "day_of_week",
    "previous_day_demand",
    "previous_week_demand",
    "last_7_days_avg"
]

X_train = train_df[features]
y_train = train_df["demand"]

X_test = test_df[features]
y_test = test_df["demand"]

print("\nML features prepared!")
print("Training inputs:", X_train.shape)
print("Testing inputs:", X_test.shape)
# Create our machine-learning model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

# Train the model
model.fit(X_train, y_train)

print("\nRandom Forest model trained successfully!")

from sklearn.metrics import mean_absolute_error

# Predict demand using our testing data
predictions = model.predict(X_test)

# Compare predictions with actual demand
mae = mean_absolute_error(y_test, predictions)

print("\nRandom Forest evaluation:")
print("Mean Absolute Error (MAE):", round(mae, 2))

model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

print("\nRandom Forest model trained successfully!")
from sklearn.metrics import mean_absolute_error

# Random Forest predictions
rf_predictions = model.predict(X_test)

# Our earlier same-weekday baseline:
# Average demand from the previous 4 matching weekdays
df["same_weekday_avg"] = (
    df.groupby(["branch_id", "item_id"])["demand"]
    .transform(
        lambda x: (
            x.shift(7)
            + x.shift(14)
            + x.shift(21)
            + x.shift(28)
        ) / 4
    )
)

# Compare on the same test dates with enough history
comparison = test_df[["date", "branch_id", "item_id", "demand"]].copy()
comparison["rf_prediction"] = rf_predictions

comparison = comparison.merge(
    df[["date", "branch_id", "item_id", "same_weekday_avg"]],
    on=["date", "branch_id", "item_id"],
    how="left"
)

comparison = comparison.dropna(subset=["same_weekday_avg"])

rf_mae = mean_absolute_error(
    comparison["demand"],
    comparison["rf_prediction"]
)

baseline_mae = mean_absolute_error(
    comparison["demand"],
    comparison["same_weekday_avg"]
)

print("\nFair model comparison:")
print("Random Forest MAE:", round(rf_mae, 2))
print("Same-weekday baseline MAE:", round(baseline_mae, 2))
