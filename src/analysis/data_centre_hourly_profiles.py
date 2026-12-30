"""Construct transparent hourly data-centre demand scenarios.

Published annual demand is allocated across the observed SMARD hourly calendar.
The resulting profiles are analyst scenarios, not measured data-centre load.

Run:
    python src/analysis/data_centre_hourly_profiles.py

Outputs:
    outputs/tables/data_centre_hourly_profile_scenarios.csv
    outputs/tables/data_centre_hourly_profile_summary.csv
"""
from __future__ import annotations

import csv
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
SYSTEM_INPUT = ROOT / "data" / "processed" / "smard_germany_hourly_system_context_2024_2025.csv"
OUTPUT_DIR = ROOT / "outputs" / "tables"

# Published Borderstep/Bitkom annual estimates, including smaller IT installations.
# They are not a pure large-data-centre-only measure.
ANNUAL_DEMAND_TWH = {2024: 20.0, 2025: 21.3}

# Analyst-selected diurnal multipliers, normalised to preserve annual energy.
# Local German clock time: night 00-06, shoulder 07 and 20-23, day 08-19.
DIURNAL_MULTIPLIERS = {
    "night": 0.90,
    "shoulder": 1.00,
    "day": 1.10,
}
# Analyst-selected shift assumption: 10% of baseline demand in each day's
# six most expensive hours is moved to that day's six cheapest-price hours.
FLEXIBLE_SHARE_OF_DONOR_LOAD = 0.10
HOURS_PER_DAY = 24


def parse_number(value: str | None) -> float | None:
    if value in (None, ""):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def load_system_rows(path: Path = SYSTEM_INPUT) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}; retrieve the SMARD hourly panel first.")
    rows = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for raw in csv.DictReader(handle):
            required = ("day_ahead_price", "residual_load")
            values = {key: parse_number(raw.get(key)) for key in required}
            if any(value is None for value in values.values()):
                continue
            stamp = datetime.fromisoformat(raw["timestamp_germany"])
            rows.append({
                "timestamp_germany": stamp.isoformat(),
                "date": stamp.date().isoformat(),
                "year": stamp.year,
                "hour": stamp.hour,
                "day_ahead_price": values["day_ahead_price"],
                "residual_load": values["residual_load"],
            })
    if not rows:
        raise ValueError("No complete SMARD price and residual-load observations.")
    return rows


def diurnal_multiplier(hour: int) -> float:
    if 0 <= hour <= 6:
        return DIURNAL_MULTIPLIERS["night"]
    if 8 <= hour <= 19:
        return DIURNAL_MULTIPLIERS["day"]
    return DIURNAL_MULTIPLIERS["shoulder"]


def normalise_to_annual_energy(weights: list[float], annual_twh: float) -> list[float]:
    if not weights or any(weight < 0 for weight in weights):
        raise ValueError("Weights must be a non-empty, non-negative sequence.")
    total = sum(weights)
    if total <= 0 or annual_twh < 0:
        raise ValueError("Annual demand and total profile weight must be non-negative.")
    target_mwh = annual_twh * 1_000_000
    return [weight * target_mwh / total for weight in weights]


def shift_daily_load(
    rows: list[dict], baseline: list[float],
    flexible_share: float = FLEXIBLE_SHARE_OF_DONOR_LOAD,
) -> list[float]:
    """Shift a share of high-price-hour load to low-price hours within each day."""
    if len(rows) != len(baseline):
        raise ValueError("Rows and baseline profile must have equal length.")
    if not 0 <= flexible_share <= 1:
        raise ValueError("flexible_share must be between zero and one.")

    by_date: dict[str, list[int]] = defaultdict(list)
    for index, row in enumerate(rows):
        by_date[row["date"]].append(index)

    shifted = list(baseline)
    for date, indices in by_date.items():
        if len(indices) != HOURS_PER_DAY:
            # Do not shift incomplete calendar days, including DST transition days.
            continue
        ranked = sorted(indices, key=lambda i: rows[i]["day_ahead_price"])
        receivers = ranked[:6]
        donors = ranked[-6:]
        moved = sum(baseline[i] * flexible_share for i in donors)
        for i in donors:
            shifted[i] -= baseline[i] * flexible_share
        for i in receivers:
            shifted[i] += moved / len(receivers)
    return shifted


def profile_metrics(rows: list[dict], demand: list[float], year: int, scenario: str) -> dict:
    total = sum(demand)
    weighted_price = sum(
        load * row["day_ahead_price"] for load, row in zip(demand, rows)
    ) / total if total else float("nan")
    max_load = max(demand)
    mean_load = total / len(demand)
    top_price_cutoff = sorted(r["day_ahead_price"] for r in rows)[
        math.floor(0.90 * (len(rows) - 1))
    ]
    top_price_load_share = (
        100 * sum(load for load, row in zip(demand, rows)
                  if row["day_ahead_price"] >= top_price_cutoff) / total
        if total else float("nan")
    )
    return {
        "year": year,
        "scenario": scenario,
        "hours": len(rows),
        "annual_demand_twh": total / 1_000_000,
        "mean_load_mw": mean_load,
        "maximum_hourly_load_mw": max_load,
        "load_factor": mean_load / max_load if max_load else float("nan"),
        "data_centre_load_weighted_day_ahead_price_eur_mwh": weighted_price,
        "share_of_annual_data_centre_energy_in_top_decile_price_hours_pct":
            top_price_load_share,
        "status": "analyst scenario; not observed data-centre load",
    }


def build_scenarios(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    by_year: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        by_year[row["year"]].append(row)

    profile_output, summary_output = [], []
    for year, year_rows in sorted(by_year.items()):
        if year not in ANNUAL_DEMAND_TWH:
            continue
        annual_twh = ANNUAL_DEMAND_TWH[year]
        flat = normalise_to_annual_energy([1.0] * len(year_rows), annual_twh)
        diurnal_weights = [diurnal_multiplier(row["hour"]) for row in year_rows]
        diurnal = normalise_to_annual_energy(diurnal_weights, annual_twh)
        flexible = shift_daily_load(year_rows, diurnal)

        for scenario, loads in (
            ("flat", flat),
            ("diurnal", diurnal),
            ("diurnal_price_shift_10pct", flexible),
        ):
            summary_output.append(profile_metrics(year_rows, loads, year, scenario))
            for row, load in zip(year_rows, loads):
                profile_output.append({
                    "timestamp_germany": row["timestamp_germany"],
                    "year": year,
                    "scenario": scenario,
                    "data_centre_load_mw": load,
                    "day_ahead_price_eur_mwh": row["day_ahead_price"],
                    "residual_load_mw": row["residual_load"],
                    "profile_status": "analyst scenario; not observed data-centre load",
                })
    return profile_output, summary_output


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"No output rows for {path.name}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rows = load_system_rows()
    profiles, summaries = build_scenarios(rows)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT_DIR / "data_centre_hourly_profile_scenarios.csv", profiles)
    write_csv(OUTPUT_DIR / "data_centre_hourly_profile_summary.csv", summaries)
    print(f"Built {len(summaries)} annual profile summaries from {len(rows)} system hours.")
    print("Profiles preserve the published annual demand totals.")
    print("All hourly data-centre loads are analyst scenarios, not observations.")


if __name__ == "__main__":
    main()
