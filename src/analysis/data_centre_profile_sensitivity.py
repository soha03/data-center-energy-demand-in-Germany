"""Sensitivity analysis for hourly data-centre demand profiles.

All hourly profiles are analyst scenarios, not measured data-centre load.
Annual demand is preserved for every combination.

Run:
    python src/analysis/data_centre_profile_sensitivity.py

Output:
    outputs/tables/data_centre_profile_sensitivity.csv
"""
from __future__ import annotations

import csv
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "data" / "processed" / "smard_germany_hourly_system_context_2024_2025.csv"
OUTPUT = ROOT / "outputs" / "tables"
ANNUAL_DEMAND_TWH = {2024: 20.0, 2025: 21.3}
FLEXIBLE_SHARES = (0.00, 0.05, 0.10, 0.20, 0.30)

# Illustrative multipliers by German local clock time. They are assumptions,
# not estimated operating profiles. Each profile is normalised to annual TWh.
DIURNAL_PATTERNS = {
    "flat": {"night": 1.00, "shoulder": 1.00, "day": 1.00},
    "moderate": {"night": 0.90, "shoulder": 1.00, "day": 1.10},
    "pronounced": {"night": 0.75, "shoulder": 1.00, "day": 1.25},
}


def as_number(value: str | None) -> float | None:
    if value in (None, ""):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def load_rows(path: Path = INPUT) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}; retrieve the SMARD hourly panel first.")
    result = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for raw in csv.DictReader(handle):
            price = as_number(raw.get("day_ahead_price"))
            residual = as_number(raw.get("residual_load"))
            if price is None or residual is None:
                continue
            stamp = datetime.fromisoformat(raw["timestamp_germany"])
            result.append({
                "timestamp_germany": stamp.isoformat(),
                "date": stamp.date().isoformat(),
                "year": stamp.year,
                "hour": stamp.hour,
                "price": price,
                "residual_load": residual,
            })
    if not result:
        raise ValueError("No complete hourly price and residual-load observations.")
    return result


def multiplier(hour: int, pattern: dict[str, float]) -> float:
    if 0 <= hour <= 6:
        return pattern["night"]
    if 8 <= hour <= 19:
        return pattern["day"]
    return pattern["shoulder"]


def normalise(weights: list[float], annual_twh: float) -> list[float]:
    if not weights or any(w < 0 for w in weights) or sum(weights) <= 0:
        raise ValueError("Profile weights must be non-negative with a positive sum.")
    if annual_twh < 0:
        raise ValueError("Annual demand cannot be negative.")
    target_mwh = annual_twh * 1_000_000
    return [w * target_mwh / sum(weights) for w in weights]


def shift_by_day(rows: list[dict], loads: list[float], flexible_share: float) -> list[float]:
    if len(rows) != len(loads):
        raise ValueError("Rows and loads must have equal lengths.")
    if not 0 <= flexible_share <= 1:
        raise ValueError("Flexible share must be between zero and one.")
    by_day: dict[str, list[int]] = defaultdict(list)
    for i, row in enumerate(rows):
        by_day[row["date"]].append(i)

    shifted = list(loads)
    for indices in by_day.values():
        # DST transition dates have 23 or 25 local-clock hours; leave them
        # unchanged rather than misidentifying a six-hour block.
        if len(indices) != 24:
            continue
        ranked = sorted(indices, key=lambda i: rows[i]["price"])
        receivers, donors = ranked[:6], ranked[-6:]
        moved = sum(loads[i] * flexible_share for i in donors)
        for i in donors:
            shifted[i] -= loads[i] * flexible_share
        for i in receivers:
            shifted[i] += moved / len(receivers)
    return shifted


def metrics(rows: list[dict], loads: list[float]) -> dict:
    total = sum(loads)
    mean_load = total / len(loads)
    max_load = max(loads)
    prices = sorted(row["price"] for row in rows)
    cutoff = prices[math.floor(0.90 * (len(prices) - 1))]
    weighted_price = sum(load * row["price"] for load, row in zip(loads, rows)) / total
    top_decile_share = 100 * sum(
        load for load, row in zip(loads, rows) if row["price"] >= cutoff
    ) / total
    return {
        "annual_demand_twh": total / 1_000_000,
        "mean_load_mw": mean_load,
        "maximum_hourly_load_mw": max_load,
        "load_factor": mean_load / max_load if max_load else None,
        "load_weighted_day_ahead_price_eur_mwh": weighted_price,
        "energy_share_top_decile_price_hours_pct": top_decile_share,
    }


def run_sensitivity(rows: list[dict]) -> list[dict]:
    by_year: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        by_year[row["year"]].append(row)

    output = []
    for year, year_rows in sorted(by_year.items()):
        if year not in ANNUAL_DEMAND_TWH:
            continue
        annual_twh = ANNUAL_DEMAND_TWH[year]
        for pattern_name, pattern in DIURNAL_PATTERNS.items():
            base = normalise(
                [multiplier(row["hour"], pattern) for row in year_rows],
                annual_twh,
            )
            for share in FLEXIBLE_SHARES:
                loads = shift_by_day(year_rows, base, share)
                result = metrics(year_rows, loads)
                output.append({
                    "year": year,
                    "diurnal_pattern": pattern_name,
                    "flexible_share_of_donor_load_pct": 100 * share,
                    **result,
                    "status": "analyst scenario; not observed data-centre load",
                    "flexibility_method": (
                        "Move the selected share of load in each complete day's "
                        "six highest-price hours equally to its six lowest-price hours"
                    ),
                })
    return output


def main() -> None:
    rows = load_rows()
    output = run_sensitivity(rows)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / "data_centre_profile_sensitivity.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)
    print(f"Generated {len(output)} sensitivity cases from {len(rows)} hourly observations.")
    print(f"Output: {path}")
    print("All cases preserve annual demand; assumptions are scenario inputs, not observations.")


if __name__ == "__main__":
    main()
