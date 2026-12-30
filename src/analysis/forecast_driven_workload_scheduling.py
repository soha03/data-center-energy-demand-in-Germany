"""Evaluate forecast-driven workload scheduling against realised 2025 prices.

Each forecast strategy chooses a schedule using only its forecast price vector.
The resulting load is then scored using the realised day-ahead price vector.
The published-price optimisation is included as an ex-post perfect-information
benchmark, not as an implementable forecast strategy.
"""
from __future__ import annotations

import csv
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path

try:
    from src.analysis.data_centre_operational_flexibility_optimised import (
        ANNUAL_DEMAND_TWH, PATTERNS, optimise_schedule, make_profile,
    )
except ModuleNotFoundError:
    # Support direct execution as documented on Windows and other platforms.
    from data_centre_operational_flexibility_optimised import (
        ANNUAL_DEMAND_TWH, PATTERNS, optimise_schedule, make_profile,
    )

ROOT = Path(__file__).resolve().parents[2]
PREDICTIONS = ROOT / "outputs" / "tables" / "day_ahead_price_ml_predictions_2025.csv"
OUTPUT = ROOT / "outputs" / "tables"
REFERENCE_PATTERN = "moderate"
REFERENCE_FLEX = 0.10
REFERENCE_HEADROOM = 0.10
REFERENCE_DEADLINE = 4


def read_predictions(path: Path = PREDICTIONS) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}; run the ML forecasting script first.")
    rows = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for raw in csv.DictReader(handle):
            try:
                stamp = datetime.fromisoformat(raw["timestamp_germany"])
                rows.append({
                    "timestamp": stamp,
                    "date": stamp.date().isoformat(),
                    "hour": stamp.hour,
                    "actual": float(raw["actual_price_eur_mwh"]),
                    "previous_same_hour": float(raw["previous_same_hour_eur_mwh"]),
                    "trailing_same_hour_mean": float(
                        raw["trailing_same_hour_mean_eur_mwh"]),
                    "ridge": float(raw["ridge_forecast_eur_mwh"]),
                    "hist_gradient_boosting": float(
                        raw["hist_gradient_boosting_forecast_eur_mwh"]),
                })
            except (KeyError, TypeError, ValueError):
                continue
    rows.sort(key=lambda row: row["timestamp"])
    if len(rows) != 8760:
        raise ValueError(f"Expected 8,760 complete 2025 forecasts; found {len(rows)}.")
    return rows


def realised_metrics(rows: list[dict], loads: list[float], base: list[float]) -> dict:
    total = sum(loads)
    actual_cost = sum(load * row["actual"] for load, row in zip(loads, rows))
    baseline_cost = sum(load * row["actual"] for load, row in zip(base, rows))
    return {
        "realised_load_weighted_price_eur_mwh": actual_cost / total,
        "realised_cost_eur": actual_cost,
        "baseline_cost_eur": baseline_cost,
        "realised_cost_reduction_vs_no_shift_eur": baseline_cost - actual_cost,
        "realised_cost_reduction_vs_no_shift_pct":
            100 * (baseline_cost - actual_cost) / baseline_cost if baseline_cost else 0,
        "maximum_hourly_load_mw": max(loads),
        "net_hourly_load_reduction_mwh": sum(
            max(0.0, b - l) for b, l in zip(base, loads)
        ),
    }


def run(rows: list[dict]) -> list[dict]:
    year = 2025
    pattern = PATTERNS[REFERENCE_PATTERN]
    base = make_profile(rows, pattern, ANNUAL_DEMAND_TWH[year])
    strategies = {
        "previous_same_hour": "previous_same_hour",
        "trailing_same_hour_mean": "trailing_same_hour_mean",
        "ridge": "ridge",
        "hist_gradient_boosting": "hist_gradient_boosting",
        "published_price_perfect_information": "actual",
    }
    no_shift = realised_metrics(rows, base, base)
    output = []
    for strategy, price_field in strategies.items():
        decision_rows = [
            {"date": row["date"], "price": row[price_field]}
            for row in rows
        ]
        loads, requested, moved, covered = optimise_schedule(
            decision_rows, base, REFERENCE_FLEX,
            REFERENCE_HEADROOM, REFERENCE_DEADLINE,
        )
        metrics = realised_metrics(rows, loads, base)
        output.append({
            "year": year,
            "diurnal_pattern": REFERENCE_PATTERN,
            "flexible_share_pct": REFERENCE_FLEX * 100,
            "receiver_headroom_pct": REFERENCE_HEADROOM * 100,
            "maximum_delay_hours": REFERENCE_DEADLINE,
            "scheduling_strategy": strategy,
            "requested_deferrable_energy_mwh": requested,
            "scheduled_energy_mwh": moved,
            "share_requested_scheduled_pct": 100 * moved / requested if requested else 0,
            "hours_with_eligible_release_opportunities": covered,
            **metrics,
            "baseline_no_shift_weighted_price_eur_mwh":
                no_shift["realised_load_weighted_price_eur_mwh"],
            "status": (
                "ex-post perfect-information benchmark"
                if strategy == "published_price_perfect_information"
                else "forecast-driven schedule evaluated at realised prices"
            ),
        })
    return output


def main() -> None:
    rows = read_predictions()
    results = run(rows)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / "forecast_driven_workload_scheduling_2025.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    print(f"Evaluated {len(results)} scheduling strategies over {len(rows)} hours.")
    print(f"Output: {path}")
    for result in results:
        print(
            f"{result['scheduling_strategy']}: realised weighted price "
            f"{result['realised_load_weighted_price_eur_mwh']:.3f} EUR/MWh; "
            f"cost reduction {result['realised_cost_reduction_vs_no_shift_pct']:.3f}%"
        )


if __name__ == "__main__":
    main()
