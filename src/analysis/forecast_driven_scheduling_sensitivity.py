"""Sensitivity of forecast-driven workload scheduling to operating constraints.

Schedules are selected from each forecast vector and evaluated at realised
prices. Published realised prices are included only as an ex-post benchmark.
"""
from __future__ import annotations

import csv
from pathlib import Path

try:
    from src.analysis.forecast_driven_workload_scheduling import (
        read_predictions, realised_metrics,
    )
    from src.analysis.data_centre_operational_flexibility_optimised import (
        ANNUAL_DEMAND_TWH, PATTERNS, make_profile, optimise_schedule,
    )
except ModuleNotFoundError:
    from forecast_driven_workload_scheduling import read_predictions, realised_metrics
    from data_centre_operational_flexibility_optimised import (
        ANNUAL_DEMAND_TWH, PATTERNS, make_profile, optimise_schedule,
    )

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "outputs" / "tables"
YEAR = 2025
PROFILE = "moderate"
FLEX_VALUES = (0.05, 0.10, 0.20, 0.30)
HEADROOM_VALUES = (0.05, 0.10, 0.20, 0.30)
DEADLINE_VALUES = (2, 4, 8, 12)
STRATEGIES = {
    "previous_same_hour": "previous_same_hour",
    "trailing_same_hour_mean": "trailing_same_hour_mean",
    "ridge": "ridge",
    "hist_gradient_boosting": "hist_gradient_boosting",
    "published_price_perfect_information": "actual",
}


def run_sensitivity(
    rows: list[dict],
    flex_values=FLEX_VALUES,
    headroom_values=HEADROOM_VALUES,
    deadline_values=DEADLINE_VALUES,
) -> list[dict]:
    """Evaluate every strategy over the supplied operating-constraint grid."""
    if not rows:
        raise ValueError("No forecast rows supplied")
    if any(not 0 <= value <= 1 for value in flex_values):
        raise ValueError("Flexibility shares must be between zero and one")
    if any(value < 0 for value in headroom_values):
        raise ValueError("Headroom values must be non-negative")
    if any(value < 0 for value in deadline_values):
        raise ValueError("Deadlines must be non-negative")

    base = make_profile(rows, PATTERNS[PROFILE], ANNUAL_DEMAND_TWH[YEAR])
    no_shift = realised_metrics(rows, base, base)
    baseline_price = no_shift["realised_load_weighted_price_eur_mwh"]
    output = []

    for flex in flex_values:
        for headroom in headroom_values:
            for deadline in deadline_values:
                for strategy, price_field in STRATEGIES.items():
                    decision_rows = [
                        {"date": row["date"], "price": row[price_field]}
                        for row in rows
                    ]
                    loads, requested, moved, covered = optimise_schedule(
                        decision_rows, base, flex, headroom, deadline
                    )
                    metrics = realised_metrics(rows, loads, base)
                    output.append({
                        "year": YEAR,
                        "diurnal_profile": PROFILE,
                        "flexible_share_pct": 100 * flex,
                        "receiver_headroom_pct": 100 * headroom,
                        "maximum_delay_hours": deadline,
                        "scheduling_strategy": strategy,
                        "baseline_no_shift_weighted_price_eur_mwh": baseline_price,
                        "realised_weighted_price_eur_mwh":
                            metrics["realised_load_weighted_price_eur_mwh"],
                        "cost_reduction_vs_no_shift_pct":
                            metrics["realised_cost_reduction_vs_no_shift_pct"],
                        "cost_reduction_vs_no_shift_eur":
                            metrics["realised_cost_reduction_vs_no_shift_eur"],
                        "peak_hourly_load_mw": metrics["maximum_hourly_load_mw"],
                        "requested_deferrable_energy_mwh": requested,
                        "scheduled_energy_mwh": moved,
                        "share_requested_scheduled_pct":
                            100 * moved / requested if requested else 0,
                        "hours_with_eligible_release_opportunities": covered,
                        "information_set": (
                            "ex-post realised prices; upper benchmark"
                            if strategy == "published_price_perfect_information"
                            else "forecast prices available before delivery day"
                        ),
                    })
    return output


def main() -> None:
    rows = read_predictions()
    results = run_sensitivity(rows)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / "forecast_driven_scheduling_sensitivity_2025.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    print(
        f"Evaluated {len(STRATEGIES)} strategies across "
        f"{len(FLEX_VALUES) * len(HEADROOM_VALUES) * len(DEADLINE_VALUES)} "
        f"operating scenarios ({len(results)} rows)."
    )
    print(f"Output: {path}")


if __name__ == "__main__":
    main()
