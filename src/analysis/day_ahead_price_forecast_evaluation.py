"""Evaluate simple, strictly past-only German day-ahead price forecasts.

Benchmarks:
- hourly persistence: previous observed hourly price;
- same local hour yesterday: most recent available observation for that clock hour;
- trailing seven-observation same-hour mean: the operational scheduler's current forecast.

The evaluation is descriptive and uses historical day-ahead prices. It does not
claim a tradable forecast or prove that a data centre could access these prices
at the required decision time.
"""
from __future__ import annotations

import csv
import math
from collections import defaultdict, deque
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "data" / "processed" / "smard_germany_hourly_system_context_2024_2025.csv"
OUTPUT = ROOT / "outputs" / "tables"
LOOKBACK_SAME_HOUR = 7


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
                rows.append({"timestamp": stamp, "date": stamp.date().isoformat(),
                             "year": stamp.year, "hour": stamp.hour, "price": price})
    rows.sort(key=lambda row: row["timestamp"])
    if not rows:
        raise ValueError("No valid hourly price observations found.")
    return rows


def make_forecasts(rows: list[dict], lookback: int = LOOKBACK_SAME_HOUR) -> dict[str, list[float | None]]:
    """Create forecasts before appending each current observed price."""
    if lookback < 1:
        raise ValueError("lookback must be positive")
    same_hour_history = defaultdict(deque)
    date_hour_history = {}
    forecasts = {"hourly_persistence": [], "previous_day_same_hour": [],
                 "trailing_same_hour_mean": []}
    previous_price = None

    for row in rows:
        history = same_hour_history[row["hour"]]
        forecasts["hourly_persistence"].append(previous_price)
        forecasts["previous_day_same_hour"].append(
            date_hour_history.get(((row["timestamp"].date() - timedelta(days=1)).isoformat(), row["hour"]), None)
        )
        forecasts["trailing_same_hour_mean"].append(
            mean(history) if len(history) == lookback else None
        )

        previous_price = row["price"]
        date_hour_history[(row["date"], row["hour"])] = row["price"]
        history.append(row["price"])
        if len(history) > lookback:
            history.popleft()
    return forecasts


def score(actual: list[float], predicted: list[float]) -> dict:
    if len(actual) != len(predicted) or not actual:
        raise ValueError("Scoring requires equally sized, non-empty samples.")
    errors = [p - a for p, a in zip(predicted, actual)]
    mae = mean(abs(error) for error in errors)
    rmse = math.sqrt(mean(error * error for error in errors))
    return {"observations": len(actual), "mae_eur_mwh": mae,
            "rmse_eur_mwh": rmse, "mean_error_eur_mwh": mean(errors)}


def evaluate(rows: list[dict], lookback: int = LOOKBACK_SAME_HOUR) -> list[dict]:
    forecasts = make_forecasts(rows, lookback)
    years = sorted({row["year"] for row in rows})
    output = []
    for year in years:
        indices = [i for i, row in enumerate(rows) if row["year"] == year]
        for model, predictions in forecasts.items():
            valid = [i for i in indices if predictions[i] is not None]
            actual = [rows[i]["price"] for i in valid]
            predicted = [predictions[i] for i in valid]
            if not valid:
                continue
            metrics = score(actual, predicted)
            output.append({"year": year, "forecast_model": model,
                           "lookback_same_hour_observations": lookback,
                           **metrics,
                           "first_forecast_timestamp": rows[valid[0]]["timestamp"].isoformat(),
                           "last_forecast_timestamp": rows[valid[-1]]["timestamp"].isoformat(),
                           "information_set": "past observations only"})
    return output


def main() -> None:
    rows = read_rows()
    results = evaluate(rows)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / "day_ahead_price_forecast_evaluation.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    print(f"Evaluated {len(rows)} hourly prices across {len({r['year'] for r in rows})} years.")
    print(f"Wrote {len(results)} forecast evaluation rows to {path}")
    print("Compare MAE and RMSE; lower values indicate better point-forecast accuracy.")


if __name__ == "__main__":
    main()
