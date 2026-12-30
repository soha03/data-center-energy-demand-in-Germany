"""Capacity-constrained daily workload shifting sensitivity analysis.

Unlike the unconstrained sensitivity model, recipient hours have a maximum
load equal to a specified percentage above their original diurnal-profile
load. Any shift that cannot fit is left in the original donor hours.

Run:
    python src/analysis/data_centre_flexibility_capacity_constraints.py

Output:
    outputs/tables/data_centre_flexibility_capacity_constraints.csv

All hourly data-centre loads remain analyst scenarios, not observations.
"""
from __future__ import annotations

import csv
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "data" / "processed" / "smard_germany_hourly_system_context_2024_2025.csv"
OUTPUT = ROOT / "outputs" / "tables"
ANNUAL_DEMAND_TWH = {2024: 20.0, 2025: 21.3}
PATTERNS = {
    "flat": {"night": 1.0, "shoulder": 1.0, "day": 1.0},
    "moderate": {"night": 0.9, "shoulder": 1.0, "day": 1.1},
    "pronounced": {"night": 0.75, "shoulder": 1.0, "day": 1.25},
}
FLEX_SHARES = (0.05, 0.10, 0.20, 0.30)
RECEIVER_HEADROOM_PCT = (0.05, 0.10, 0.20, 0.30)


def num(value):
    if value in (None, ""):
        return None
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def load_rows():
    if not INPUT.exists():
        raise FileNotFoundError(f"Missing {INPUT}; retrieve SMARD data first.")
    rows = []
    with INPUT.open(newline="", encoding="utf-8-sig") as f:
        for raw in csv.DictReader(f):
            price, residual = num(raw.get("day_ahead_price")), num(raw.get("residual_load"))
            if price is None or residual is None:
                continue
            stamp = datetime.fromisoformat(raw["timestamp_germany"])
            rows.append({"date": stamp.date().isoformat(), "year": stamp.year,
                         "hour": stamp.hour, "price": price, "residual_load": residual})
    return rows


def weight(hour, pattern):
    if hour <= 6:
        return pattern["night"]
    if hour >= 8 and hour <= 19:
        return pattern["day"]
    return pattern["shoulder"]


def normalise(weights, annual_twh):
    if not weights or sum(weights) <= 0 or any(w < 0 for w in weights):
        raise ValueError("Invalid profile weights.")
    target = annual_twh * 1_000_000
    return [w * target / sum(weights) for w in weights]


def constrained_shift(rows, base, flex_share, headroom_pct):
    """Shift donor load into cheapest hours subject to per-hour receiver caps."""
    if len(rows) != len(base):
        raise ValueError("rows and base must have equal lengths")
    if not 0 <= flex_share <= 1 or headroom_pct < 0:
        raise ValueError("Invalid flexibility or headroom parameter")

    by_date = defaultdict(list)
    for i, row in enumerate(rows):
        by_date[row["date"]].append(i)

    result = list(base)
    requested = 0.0
    moved_total = 0.0

    for indices in by_date.values():
        # Leave DST transition days unchanged because they have 23 or 25 hours.
        if len(indices) != 24:
            continue
        ranked = sorted(indices, key=lambda i: rows[i]["price"])
        receivers, donors = ranked[:6], ranked[-6:]
        requested_day = sum(base[i] * flex_share for i in donors)
        capacities = {i: base[i] * headroom_pct for i in receivers}
        feasible = min(requested_day, sum(capacities.values()))
        requested += requested_day
        if feasible <= 0:
            continue

        # Allocate the feasible amount evenly, respecting each receiver cap.
        remaining = feasible
        active = list(receivers)
        additions = {i: 0.0 for i in receivers}
        while remaining > 1e-8 and active:
            increment = remaining / len(active)
            saturated = []
            allocated = 0.0
            for i in active:
                room = capacities[i] - additions[i]
                add = min(increment, room)
                additions[i] += add
                allocated += add
                if capacities[i] - additions[i] <= 1e-8:
                    saturated.append(i)
            remaining -= allocated
            active = [i for i in active if i not in saturated]
            if allocated <= 1e-8:
                break

        actual = sum(additions.values())
        # Reduce donor loads proportionally so the day’s energy is conserved.
        donor_requested = sum(base[i] * flex_share for i in donors)
        scale = actual / donor_requested if donor_requested else 0.0
        for i in donors:
            result[i] -= base[i] * flex_share * scale
        for i in receivers:
            result[i] += additions[i]
        moved_total += actual

    return result, requested, moved_total


def summarize(rows, loads, requested, moved, year, pattern, flex, cap):
    total = sum(loads)
    mean_load = total / len(loads)
    max_load = max(loads)
    cutoff = sorted(r["price"] for r in rows)[math.floor(.90 * (len(rows) - 1))]
    weighted_price = sum(x * r["price"] for x, r in zip(loads, rows)) / total
    top_share = 100 * sum(x for x, r in zip(loads, rows) if r["price"] >= cutoff) / total
    return {
        "year": year,
        "diurnal_pattern": pattern,
        "requested_flexible_share_of_donor_load_pct": 100 * flex,
        "receiver_headroom_above_base_profile_pct": 100 * cap,
        "annual_demand_twh": total / 1_000_000,
        "mean_load_mw": mean_load,
        "maximum_hourly_load_mw": max_load,
        "load_factor": mean_load / max_load if max_load else None,
        "load_weighted_day_ahead_price_eur_mwh": weighted_price,
        "energy_share_top_decile_price_hours_pct": top_share,
        "requested_shifted_energy_mwh": requested,
        "actually_shifted_energy_mwh": moved,
        "share_of_requested_shift_achieved_pct": 100 * moved / requested if requested else 0.0,
        "status": "analyst scenario; not observed data-centre load",
    }


def run(rows):
    by_year = defaultdict(list)
    for row in rows:
        by_year[row["year"]].append(row)
    output = []
    for year, year_rows in sorted(by_year.items()):
        if year not in ANNUAL_DEMAND_TWH:
            continue
        for pattern_name, pattern in PATTERNS.items():
            base = normalise([weight(r["hour"], pattern) for r in year_rows],
                             ANNUAL_DEMAND_TWH[year])
            for flex in FLEX_SHARES:
                for cap in RECEIVER_HEADROOM_PCT:
                    shifted, requested, moved = constrained_shift(
                        year_rows, base, flex, cap
                    )
                    output.append(summarize(
                        year_rows, shifted, requested, moved,
                        year, pattern_name, flex, cap
                    ))
    return output


def main():
    rows = load_rows()
    output = run(rows)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / "data_centre_flexibility_capacity_constraints.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)
    print(f"Generated {len(output)} capacity-constrained cases from {len(rows)} hours.")
    print(f"Output: {path}")
    print("All cases preserve annual energy; unaccommodated shifts remain in donor hours.")


if __name__ == "__main__":
    main()
