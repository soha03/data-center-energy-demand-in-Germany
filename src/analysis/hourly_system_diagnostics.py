"""Hourly diagnostics for German electricity-system conditions.

This script analyses observed SMARD system variables only. It does NOT create
an hourly data-centre demand series: Borderstep's published demand figures are
annual estimates and cannot identify actual hourly data-centre consumption.

Run:
    python src/analysis/hourly_system_diagnostics.py

Input:
    data/processed/smard_germany_hourly_system_context_2024_2025.csv

Outputs:
    outputs/tables/hourly_system_correlations.csv
    outputs/tables/price_by_residual_load_quartile.csv
    outputs/tables/hourly_system_profiles.csv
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
OUTPUT_DIR = ROOT / "outputs" / "tables"
VARIABLES = ("grid_load", "wind_offshore", "wind_onshore", "solar",
             "residual_load", "day_ahead_price")


def number(value: str | None) -> float | None:
    if value in (None, ""):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def percentile(values: list[float], probability: float) -> float:
    """Linear-interpolated percentile, with probability in [0, 1]."""
    if not values:
        raise ValueError("Cannot calculate percentile of an empty sample")
    if not 0 <= probability <= 1:
        raise ValueError("probability must be between 0 and 1")
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


def pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) != len(y) or len(x) < 2:
        return None
    mx, my = mean(x), mean(y)
    dx, dy = [v - mx for v in x], [v - my for v in y]
    denominator = math.sqrt(sum(v * v for v in dx) * sum(v * v for v in dy))
    if denominator == 0:
        return None
    return sum(a * b for a, b in zip(dx, dy)) / denominator


def read_rows(path: Path = INPUT) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Run the SMARD retrieval and validation scripts first."
        )
    rows = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for raw in csv.DictReader(handle):
            parsed = {name: number(raw.get(name)) for name in VARIABLES}
            if any(parsed[name] is None for name in VARIABLES):
                continue
            stamp = datetime.fromisoformat(raw["timestamp_germany"])
            parsed.update(year=stamp.year, month=stamp.month,
                          hour=stamp.hour, weekday=stamp.weekday())
            rows.append(parsed)
    if not rows:
        raise ValueError("No complete numeric hourly observations found")
    return rows


def analyse_year(year_rows: list[dict], year: int) -> tuple[dict, list[dict]]:
    prices = [r["day_ahead_price"] for r in year_rows]
    residual = [r["residual_load"] for r in year_rows]
    q25, q50, q75 = (percentile(residual, p) for p in (0.25, 0.5, 0.75))
    p90 = percentile(prices, 0.90)
    high_residual = [r["residual_load"] >= q75 for r in year_rows]
    high_price = [r["day_ahead_price"] >= p90 for r in year_rows]
    overlap = sum(a and b for a, b in zip(high_residual, high_price))
    high_price_count = sum(high_price)

    correlations = {
        "year": year,
        "observations": len(year_rows),
        "pearson_price_residual_load": pearson(prices, residual),
        "pearson_price_grid_load": pearson(
            prices, [r["grid_load"] for r in year_rows]),
        "pearson_price_wind_solar_generation": pearson(
            prices, [r["wind_offshore"] + r["wind_onshore"] + r["solar"]
                     for r in year_rows]),
        "residual_load_q25_mwh": q25,
        "residual_load_median_mwh": q50,
        "residual_load_q75_mwh": q75,
        "price_p90_eur_mwh": p90,
        "share_top_decile_price_hours_also_top_quartile_residual_pct":
            100 * overlap / high_price_count if high_price_count else None,
        "interpretation": "Descriptive hourly association; not causal.",
    }

    buckets = []
    for label, lower, upper in (
        ("Q1_lowest", None, q25),
        ("Q2", q25, q50),
        ("Q3", q50, q75),
        ("Q4_highest", q75, None),
    ):
        selected = [
            r["day_ahead_price"] for r in year_rows
            if (lower is None or r["residual_load"] >= lower)
            and (upper is None or r["residual_load"] <= upper)
        ]
        # Use rank-based assignment below to avoid double-counting boundary ties.
        buckets.append({"year": year, "residual_load_quartile": label,
                        "hours": len(selected),
                        "mean_day_ahead_price_eur_mwh":
                            mean(selected) if selected else None})
    ranked = sorted(year_rows, key=lambda r: r["residual_load"])
    for i, label in enumerate(("Q1_lowest", "Q2", "Q3", "Q4_highest")):
        start, end = i * len(ranked) // 4, (i + 1) * len(ranked) // 4
        selected = ranked[start:end]
        buckets[i]["hours"] = len(selected)
        buckets[i]["mean_day_ahead_price_eur_mwh"] = (
            mean(r["day_ahead_price"] for r in selected) if selected else None
        )
        buckets[i]["mean_residual_load_mwh"] = (
            mean(r["residual_load"] for r in selected) if selected else None
        )
    return correlations, buckets


def build_profiles(rows: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for row in rows:
        groups[(row["year"], row["hour"])].append(row)
    result = []
    for (year, hour), group in sorted(groups.items()):
        result.append({
            "year": year,
            "hour_of_day_germany": hour,
            "mean_grid_load_mwh": mean(r["grid_load"] for r in group),
            "mean_residual_load_mwh": mean(r["residual_load"] for r in group),
            "mean_wind_solar_generation_mwh": mean(
                r["wind_offshore"] + r["wind_onshore"] + r["solar"]
                for r in group),
            "mean_day_ahead_price_eur_mwh": mean(
                r["day_ahead_price"] for r in group),
            "observations": len(group),
        })
    return result


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"No rows to write to {path.name}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rows = read_rows()
    by_year = defaultdict(list)
    for row in rows:
        by_year[row["year"]].append(row)

    correlations, quartiles = [], []
    for year, year_rows in sorted(by_year.items()):
        summary, bins = analyse_year(year_rows, year)
        correlations.append(summary)
        quartiles.extend(bins)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT_DIR / "hourly_system_correlations.csv", correlations)
    write_csv(OUTPUT_DIR / "price_by_residual_load_quartile.csv", quartiles)
    write_csv(OUTPUT_DIR / "hourly_system_profiles.csv", build_profiles(rows))
    print(f"Analysed {len(rows)} complete hourly observations.")
    print("Wrote hourly correlations, residual-load price bins and hour-of-day profiles.")
    print("These are system-level diagnostics, not data-centre-specific effects.")


if __name__ == "__main__":
    main()
