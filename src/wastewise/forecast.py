from pathlib import Path
import csv

# Find the project folder
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Location of our simulated demand data
CSV_PATH = PROJECT_ROOT / "data" / "simulated_demand.csv"

# Read the historical data
with open(CSV_PATH, "r", newline="") as file:
    reader = csv.DictReader(file)
    demand_data = list(reader)

print("Historical demand loaded successfully!")
print("Total records:", len(demand_data))
print("First record:", demand_data[0])
from collections import defaultdict
from statistics import mean

# Group historical demand by branch and menu item
history = defaultdict(list)

for row in demand_data:
    key = (row["branch_id"], row["item_name"])
    history[key].append((row["date"], int(row["demand"])))

# Calculate the next-day forecast from the latest 7 days
print("\nNext-day demand forecasts:")

for (branch_id, item_name), records in history.items():
    records.sort(key=lambda record: record[0])

    last_7_days = records[-7:]
    forecast = round(mean(demand for date, demand in last_7_days))

    if branch_id == "1":
        print(f"{item_name}: {forecast} units")

print("\nForecast accuracy test — September 28:")

for (branch_id, item_name), records in history.items():
    if branch_id != "1":
        continue

    records.sort(key=lambda record: record[0])

    # Use September 21–27 to predict September 28
    previous_7_days = records[-8:-1]
    actual_demand = records[-1][1]

    predicted_demand = round(
        mean(demand for date, demand in previous_7_days)
    )

    error = abs(predicted_demand - actual_demand)

    print(
        f"{item_name}: Predicted {predicted_demand}, "
        f"Actual {actual_demand}, Error {error}"
    )

   # Test predictions for every day after the first 7 days
all_errors = []

for (branch_id, item_name), records in history.items():
    records.sort(key=lambda record: record[0])

    for i in range(7, len(records)):
        previous_7_days = records[i-7:i]

        predicted = round(
            mean(demand for date, demand in previous_7_days)
        )

        actual = records[i][1]
        error = abs(predicted - actual)

        all_errors.append(error)

mae = mean(all_errors)

print("\nOverall 7-day forecast MAE:", round(mae, 2))
print("Total predictions evaluated:", len(all_errors))

# Forecast using the previous 4 matching weekdays
weekday_errors = []

for (branch_id, item_name), records in history.items():
    records.sort(key=lambda record: record[0])

    for i in range(28, len(records)):

        # Look at the same weekday over the last 4 weeks
        previous_same_weekdays = [
            records[i - 7 * week][1]
            for week in range(1, 5)
        ]

        predicted = round(mean(previous_same_weekdays))
        actual = records[i][1]

        weekday_errors.append(abs(predicted - actual))

print("\nSame-weekday forecast MAE:", round(mean(weekday_errors), 2))
print("Same-weekday predictions tested:", len(weekday_errors))

# Fair comparison: both methods predict the same dates
seven_day_errors = []
same_weekday_errors = []

for (branch_id, item_name), records in history.items():
    records.sort(key=lambda record: record[0])

    for i in range(28, len(records)):
        actual = records[i][1]

        # Method 1: Previous 7 consecutive days
        last_7 = [record[1] for record in records[i-7:i]]
        prediction_7 = round(mean(last_7))

        # Method 2: Previous 4 matching weekdays
        last_4_weekdays = [
            records[i - 7 * week][1]
            for week in range(1, 5)
        ]
        prediction_weekday = round(mean(last_4_weekdays))

        seven_day_errors.append(abs(prediction_7 - actual))
        same_weekday_errors.append(abs(prediction_weekday - actual))

print("\nFAIR COMPARISON (same 3,100 predictions)")
print("7-day MAE:", round(mean(seven_day_errors), 2))
print("Same-weekday MAE:", round(mean(same_weekday_errors), 2))
def forecast_next_day(records):
    """
    Predict tomorrow's demand using
    the previous 4 matching weekdays.
    """
    records = sorted(records, key=lambda record: record[0])

    previous_same_weekdays = [
        records[-7 * week][1]
        for week in range(1, 5)
    ]

    return round(mean(previous_same_weekdays))


print("\nTomorrow's forecast using our selected method:")

for (branch_id, item_name), records in history.items():
    if branch_id == "1":
        prediction = forecast_next_day(records)
        print(f"{item_name}: {prediction} units")