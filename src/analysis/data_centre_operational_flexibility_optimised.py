"""Globally optimise day-ahead data-centre workload shifting with a linear programme."""
from __future__ import annotations

import csv
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "data" / "processed" / "smard_germany_hourly_system_context_2024_2025.csv"
OUTPUT = ROOT / "outputs" / "tables"
ANNUAL_DEMAND_TWH = {2024: 20.0, 2025: 21.3}
PATTERNS = {
    "flat": {"night": 1.0, "shoulder": 1.0, "day": 1.0},
    "moderate": {"night": 0.9, "shoulder": 1.0, "day": 1.1},
    "pronounced": {"night": 0.75, "shoulder": 1.0, "day": 1.25},
}
FLEX = (0.05, 0.10, 0.20, 0.30)
HEADROOM = (0.05, 0.10, 0.20, 0.30)
DEADLINES = (2, 4, 8, 12)


def read_rows():
    if not INPUT.exists():
        raise FileNotFoundError(f"Missing {INPUT}; retrieve SMARD data first.")
    rows = []
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        for raw in csv.DictReader(handle):
            try:
                price = float(raw["day_ahead_price"])
                stamp = datetime.fromisoformat(raw["timestamp_germany"])
            except (KeyError, TypeError, ValueError):
                continue
            if math.isfinite(price):
                rows.append({
                    "timestamp": stamp, "date": stamp.date().isoformat(),
                    "year": stamp.year, "hour": stamp.hour, "price": price,
                })
    return rows


def make_profile(rows, pattern, annual_twh):
    weights = []
    for row in rows:
        hour = row["hour"]
        weights.append(
            pattern["night"] if hour <= 6
            else pattern["day"] if 8 <= hour <= 19
            else pattern["shoulder"]
        )
    total = sum(weights)
    if total <= 0:
        raise ValueError("Invalid profile weights")
    target_mwh = annual_twh * 1_000_000
    return [weight * target_mwh / total for weight in weights]


def optimise_schedule(rows, base, flex_share, headroom_pct, deadline_hours):
    """Maximise total day-ahead cost reduction under release and receiver caps.

    Each decision variable is MWh moved from release hour i to a later target j.
    A move is allowed only within the same local day, within the deadline, and
    when the published target price is strictly below the release-hour price.
    """
    n = len(rows)
    if len(base) != n:
        raise ValueError("Input lengths differ")
    if not 0 <= flex_share <= 1 or headroom_pct < 0 or deadline_hours < 0:
        raise ValueError("Invalid parameter")
    # With no flexible workload or receiving capacity, no jobs can be scheduled.
    if flex_share == 0 or headroom_pct == 0 or deadline_hours == 0:
        return list(base), 0.0, 0.0, 0

    edges = []
    for release in range(n):
        end = min(n - 1, release + deadline_hours)
        for target in range(release + 1, end + 1):
            if rows[target]["date"] != rows[release]["date"]:
                break
            saving = rows[release]["price"] - rows[target]["price"]
            if saving > 0:
                edges.append((release, target, saving))

    if not edges:
        return list(base), 0.0, 0.0, 0

    # Two capacity constraints per edge: one release-job limit and one
    # receiving-hour headroom limit. Sparse storage keeps the annual LP small.
    edge_count = len(edges)
    variable_ids = np.arange(edge_count)
    release_ids = np.fromiter((edge[0] for edge in edges), dtype=int)
    target_ids = np.fromiter((edge[1] for edge in edges), dtype=int)
    costs = np.fromiter((-edge[2] for edge in edges), dtype=float)

    row_indices = np.concatenate((release_ids, n + target_ids))
    col_indices = np.concatenate((variable_ids, variable_ids))
    values = np.ones(2 * edge_count, dtype=float)
    matrix = coo_matrix(
        (values, (row_indices, col_indices)), shape=(2 * n, edge_count)
    ).tocsr()

    release_caps = np.asarray(base, dtype=float) * flex_share
    receiver_caps = np.asarray(base, dtype=float) * headroom_pct
    bounds = np.concatenate((release_caps, receiver_caps))

    result = linprog(
        costs, A_ub=matrix, b_ub=bounds,
        bounds=(0, None), method="highs",
    )
    if not result.success:
        raise RuntimeError(f"Workload optimisation failed: {result.message}")

    shifted_by_release = np.bincount(
        release_ids, weights=result.x, minlength=n
    )
    added_by_target = np.bincount(
        target_ids, weights=result.x, minlength=n
    )
    loads = (
        np.asarray(base, dtype=float) - shifted_by_release + added_by_target
    )
    moved = float(result.x.sum())
    eligible_releases = len(set(release_ids.tolist()))
    requested = float(sum(release_caps[i] for i in set(release_ids.tolist())))
    return loads.tolist(), requested, moved, eligible_releases


def summarise(rows, loads, requested, moved, year, pattern, flex, cap,
              deadline, covered):
    total = sum(loads)
    mean_load = total / len(loads)
    peak = max(loads)
    weighted_price = sum(
        load * row["price"] for load, row in zip(loads, rows)
    ) / total
    cutoff = sorted(row["price"] for row in rows)[
        math.floor(0.9 * (len(rows) - 1))
    ]
    top_decile_share = 100 * sum(
        load for load, row in zip(loads, rows) if row["price"] >= cutoff
    ) / total
    return {
        "year": year,
        "diurnal_pattern": pattern,
        "flexible_share_of_hourly_load_pct": 100 * flex,
        "receiver_headroom_above_base_profile_pct": 100 * cap,
        "maximum_workload_delay_hours": deadline,
        "annual_demand_twh": total / 1_000_000,
        "mean_load_mw": mean_load,
        "maximum_hourly_load_mw": peak,
        "load_factor": mean_load / peak if peak else None,
        "load_weighted_day_ahead_price_eur_mwh": weighted_price,
        "energy_share_top_decile_price_hours_pct": top_decile_share,
        "eligible_deferrable_energy_mwh": requested,
        "actually_deferred_energy_mwh": moved,
        "share_of_eligible_deferrable_energy_scheduled_pct":
            100 * moved / requested if requested else 0,
        "hours_with_eligible_future_delivery_hours": covered,
        "scheduler": "global linear programme; maximum day-ahead cost reduction",
        "scheduling_information":
            "published day-ahead prices for the delivery day; assumed known before delivery starts",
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
            base = make_profile(year_rows, pattern, ANNUAL_DEMAND_TWH[year])
            for flex in FLEX:
                for headroom in HEADROOM:
                    for deadline in DEADLINES:
                        loads, requested, moved, covered = optimise_schedule(
                            year_rows, base, flex, headroom, deadline
                        )
                        output.append(summarise(
                            year_rows, loads, requested, moved, year,
                            pattern_name, flex, headroom, deadline, covered,
                        ))
    return output


def main():
    rows = read_rows()
    output = run(rows)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / "data_centre_operational_flexibility_optimised.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)
    print(f"Generated {len(output)} optimised scenarios from {len(rows)} hours.")
    print(f"Output: {path}")
    print("Solver: scipy.optimize.linprog(method='highs').")


if __name__ == "__main__":
    main()
