"""Rolling-origin day-ahead price forecasting using a pre-auction information set.

For each delivery day D, the forecast is assumed to be issued at 11:00 on D-1,
before the day-ahead auction closes. Features use only historical day-ahead
prices for delivery days strictly before D and calendar information. Models
are retrained monthly using target days whose prices would already have been
published by the forecast issue time.

The 2024 calendar year is the initial training period. Results are reported
for 2025 only. This is a price-forecasting experiment, not an operational
workload scheduler.
"""
from __future__ import annotations

import csv
import math
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import mean, pstdev

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "data" / "processed" / "smard_germany_hourly_system_context_2024_2025.csv"
OUTPUT = ROOT / "outputs" / "tables"
FEATURE_NAMES = [
    "lag_same_hour_1", "lag_same_hour_2", "lag_same_hour_7",
    "lag_same_hour_14", "same_hour_mean_7", "same_hour_std_7",
    "previous_day_mean", "previous_day_std", "previous_day_min",
    "previous_day_max", "last_7_days_mean", "last_7_days_std",
    "hour_sin", "hour_cos", "weekday_sin", "weekday_cos",
    "month_sin", "month_cos",
]
ISSUE_TIME = "11:00 D-1 local time; before day-ahead auction gate closure"
TRAINING_START_YEAR = 2024
TEST_YEAR = 2025


def read_rows(path: Path = INPUT) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}; retrieve and validate SMARD data first.")
    rows = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for raw in csv.DictReader(handle):
            try:
                stamp = datetime.fromisoformat(raw["timestamp_germany"])
                price = float(raw["day_ahead_price"])
            except (KeyError, TypeError, ValueError):
                continue
            if math.isfinite(price):
                rows.append({"timestamp": stamp, "date": stamp.date(), "hour": stamp.hour,
                             "price": price})
    rows.sort(key=lambda row: row["timestamp"])
    if not rows:
        raise ValueError("No valid hourly day-ahead prices found.")
    return rows


def _mean(values: list[float]) -> float:
    return float(mean(values))


def build_daily_samples(rows: list[dict]) -> list[dict]:
    """Build hourly features from prices for delivery days before the target day."""
    by_date: dict[date, list[dict]] = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append(row)

    history_by_hour: dict[int, list[float]] = defaultdict(list)
    daily_history: list[float] = []
    samples = []

    for target_date in sorted(by_date):
        # Features for every hour of D are frozen before D's prices are added.
        previous_date = target_date - timedelta(days=1)
        prev_day = [row["price"] for row in by_date.get(previous_date, [])]
        if len(prev_day) >= 20:
            prev_day_mean = _mean(prev_day)
            prev_day_std = pstdev(prev_day)
            prev_day_min = min(prev_day)
            prev_day_max = max(prev_day)
        else:
            prev_day_mean = prev_day_std = prev_day_min = prev_day_max = None

        for row in by_date[target_date]:
            same_hour = history_by_hour[row["hour"]]
            if len(same_hour) < 14 or len(daily_history) < 7 or prev_day_mean is None:
                continue
            last_seven_days = [
                prior["price"]
                for offset in range(7, 0, -1)
                for prior in by_date.get(target_date - timedelta(days=offset), [])
            ]
            if len(last_seven_days) < 140:
                continue
            hour_angle = 2 * math.pi * row["hour"] / 24
            weekday_angle = 2 * math.pi * target_date.weekday() / 7
            month_angle = 2 * math.pi * (target_date.month - 1) / 12
            values = [
                same_hour[-1], same_hour[-2], same_hour[-7], same_hour[-14],
                _mean(same_hour[-7:]), pstdev(same_hour[-7:]),
                prev_day_mean, prev_day_std, prev_day_min, prev_day_max,
                _mean(last_seven_days), pstdev(last_seven_days),
                math.sin(hour_angle), math.cos(hour_angle),
                math.sin(weekday_angle), math.cos(weekday_angle),
                math.sin(month_angle), math.cos(month_angle),
            ]
            samples.append({
                "target_date": target_date,
                "timestamp": row["timestamp"],
                "actual": row["price"],
                "baseline_previous_same_hour": same_hour[-1],
                "baseline_trailing_same_hour_mean": _mean(same_hour[-7:]),
                "features": values,
            })

        # Only after all target-day features have been constructed is D's
        # realised day-ahead price added to history for later delivery days.
        for row in by_date[target_date]:
            history_by_hour[row["hour"]].append(row["price"])
            daily_history.append(row["price"])
    return samples


def _metrics(actual: list[float], predicted: list[float]) -> dict:
    errors = [p - a for p, a in zip(predicted, actual)]
    return {
        "observations": len(actual),
        "mae_eur_mwh": mean(abs(error) for error in errors),
        "rmse_eur_mwh": math.sqrt(mean(error * error for error in errors)),
        "mean_error_eur_mwh": mean(errors),
    }


def run(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    samples = build_daily_samples(rows)
    test_samples = [sample for sample in samples if sample["target_date"].year == TEST_YEAR]
    if not test_samples:
        raise ValueError(f"No forecast samples found for test year {TEST_YEAR}.")

    predictions = []
    months = sorted({sample["target_date"].replace(day=1) for sample in test_samples})
    for month_start in months:
        train = [sample for sample in samples if sample["target_date"] < month_start]
        test = [sample for sample in test_samples
                if sample["target_date"].replace(day=1) == month_start]
        if len(train) < 500:
            raise ValueError(f"Insufficient training samples before {month_start}: {len(train)}")
        x_train = np.asarray([sample["features"] for sample in train], dtype=float)
        y_train = np.asarray([sample["actual"] for sample in train], dtype=float)
        x_test = np.asarray([sample["features"] for sample in test], dtype=float)

        models = {
            "ridge": make_pipeline(StandardScaler(), Ridge(alpha=10.0)),
            "hist_gradient_boosting": HistGradientBoostingRegressor(
                learning_rate=0.06, max_iter=150, max_leaf_nodes=15,
                l2_regularization=1.0, random_state=42,
            ),
        }
        model_predictions = {}
        for name, model in models.items():
            model.fit(x_train, y_train)
            model_predictions[name] = model.predict(x_test)

        for index, sample in enumerate(test):
            base = {
                "delivery_date": sample["target_date"].isoformat(),
                "timestamp_germany": sample["timestamp"].isoformat(),
                "actual_price_eur_mwh": sample["actual"],
                "previous_same_hour_eur_mwh": sample["baseline_previous_same_hour"],
                "trailing_same_hour_mean_eur_mwh":
                    sample["baseline_trailing_same_hour_mean"],
                "issue_time_assumption": ISSUE_TIME,
                "training_observations": len(train),
            }
            predictions.append({
                **base,
                "ridge_forecast_eur_mwh": float(model_predictions["ridge"][index]),
                "hist_gradient_boosting_forecast_eur_mwh":
                    float(model_predictions["hist_gradient_boosting"][index]),
            })

    summary = []
    model_fields = {
        "previous_same_hour": "previous_same_hour_eur_mwh",
        "trailing_same_hour_mean": "trailing_same_hour_mean_eur_mwh",
        "ridge": "ridge_forecast_eur_mwh",
        "hist_gradient_boosting": "hist_gradient_boosting_forecast_eur_mwh",
    }
    actual = [row["actual_price_eur_mwh"] for row in predictions]
    for model_name, field in model_fields.items():
        scores = _metrics(actual, [row[field] for row in predictions])
        summary.append({
            "test_year": TEST_YEAR,
            "forecast_model": model_name,
            "training_start_year": TRAINING_START_YEAR,
            "forecast_issue_time": ISSUE_TIME,
            **scores,
        })
    return predictions, summary



def diagnostics_by_month_and_spikes(predictions: list[dict]) -> list[dict]:
    """Score each model by calendar month and in the highest-price decile."""
    model_fields = {
        "previous_same_hour": "previous_same_hour_eur_mwh",
        "trailing_same_hour_mean": "trailing_same_hour_mean_eur_mwh",
        "ridge": "ridge_forecast_eur_mwh",
        "hist_gradient_boosting": "hist_gradient_boosting_forecast_eur_mwh",
    }
    actual_all = [row["actual_price_eur_mwh"] for row in predictions]
    ordered = sorted(actual_all)
    threshold = ordered[math.floor(0.9 * (len(ordered) - 1))]
    groups = defaultdict(list)
    for row in predictions:
        month = row["delivery_date"][:7]
        groups[("month", month)].append(row)
        if row["actual_price_eur_mwh"] >= threshold:
            groups[("top_decile_price_hours", "2025")].append(row)

    output = []
    for (group_type, group_value), group_rows in sorted(groups.items()):
        for model_name, field in model_fields.items():
            scores = _metrics(
                [row["actual_price_eur_mwh"] for row in group_rows],
                [row[field] for row in group_rows],
            )
            output.append({
                "group_type": group_type,
                "group": group_value,
                "forecast_model": model_name,
                "actual_price_threshold_eur_mwh":
                    threshold if group_type == "top_decile_price_hours" else "",
                **scores,
            })
    return output


def main() -> None:
    rows = read_rows()
    predictions, summary = run(rows)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    prediction_path = OUTPUT / "day_ahead_price_ml_predictions_2025.csv"
    summary_path = OUTPUT / "day_ahead_price_ml_summary_2025.csv"
    diagnostics_path = OUTPUT / "day_ahead_price_ml_diagnostics_2025.csv"
    with prediction_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(predictions[0]))
        writer.writeheader()
        writer.writerows(predictions)
    with summary_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    diagnostics = diagnostics_by_month_and_spikes(predictions)
    with diagnostics_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(diagnostics[0]))
        writer.writeheader()
        writer.writerows(diagnostics)
    print(f"Generated {len(predictions)} hourly forecasts for {TEST_YEAR}.")
    print(f"Predictions: {prediction_path}")
    print(f"Summary: {summary_path}")
    print(f"Monthly and high-price-hour diagnostics: {diagnostics_path}")
    for result in summary:
        print(f"{result['forecast_model']}: MAE={result['mae_eur_mwh']:.3f}, "
              f"RMSE={result['rmse_eur_mwh']:.3f} EUR/MWh")


if __name__ == "__main__":
    main()
