"""Validate retrieved SMARD hourly panel and produce annual system summaries."""
from __future__ import annotations

import csv
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw" / "smard"
PROCESSED_DIR = ROOT / "data" / "processed"
OUTPUT_DIR = ROOT / "outputs" / "tables"
PANEL = PROCESSED_DIR / "smard_germany_hourly_system_context_2024_2025.csv"
METADATA = RAW_DIR / "hourly_system_context_metadata.json"
BERLIN = ZoneInfo("Europe/Berlin")
ENERGY_SERIES = ("grid_load", "wind_offshore", "wind_onshore", "solar", "residual_load")
ALL_SERIES = (*ENERGY_SERIES, "day_ahead_price")


def expected_hours(year: int) -> int:
    return 8784 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 8760


def load_inputs(panel_path: Path = PANEL, metadata_path: Path = METADATA):
    with panel_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    return rows, metadata


def numeric(value):
    if value in ("", None):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def validate_panel(rows: list[dict[str, str]], metadata: dict) -> dict:
    if not rows:
        raise ValueError("SMARD panel is empty")
    timestamps = [datetime.fromisoformat(row["timestamp_utc"]) for row in rows]
    if timestamps != sorted(timestamps):
        raise ValueError("UTC timestamps are not sorted")
    if len(set(timestamps)) != len(timestamps):
        raise ValueError("Duplicate UTC timestamps in panel")

    expected_start = datetime(2024, 1, 1, tzinfo=BERLIN).astimezone(timezone.utc)
    expected_end = datetime(2026, 1, 1, tzinfo=BERLIN).astimezone(timezone.utc)
    expected_last = expected_end - timedelta(hours=1)
    if timestamps[0] != expected_start or timestamps[-1] != expected_last:
        raise ValueError("Panel does not cover the exact requested Europe/Berlin calendar period")

    gaps = []
    for left, right in zip(timestamps, timestamps[1:]):
        delta = (right - left).total_seconds()
        if delta != 3600:
            gaps.append({"after": left.isoformat(), "before": right.isoformat(),
                         "gap_hours": delta / 3600})
    expected_total = expected_hours(2024) + expected_hours(2025)
    if len(rows) != expected_total:
        gaps.append({"issue": "row_count", "observed": len(rows), "expected": expected_total})

    series_report = {}
    for name in ALL_SERIES:
        values = [row.get(name, "") for row in rows]
        numeric_values = [numeric(v) for v in values]
        invalid = sum(v not in ("", None) and numeric(v) is None for v in values)
        series_meta = metadata.get("series", {}).get(name, {})
        series_report[name] = {
            "observations": len(values),
            "non_missing": sum(v is not None for v in numeric_values),
            "missing": sum(v in ("", None) for v in values),
            "invalid_numeric": invalid,
            "source_units": series_meta.get("unit_values_in_source_metadata", []),
            "region": series_meta.get("region"), "filter": series_meta.get("filter"),
        }

    required = ("grid_load", "wind_offshore", "wind_onshore", "solar", "residual_load")
    units = {
        tuple(metadata.get("series", {}).get(name, {}).get("unit_values_in_source_metadata", []))
        for name in required
    }
    residual_diagnostic = {"status": "not_calculated_units_not_comparable"}
    if units == {("MWh",)}:
        differences = []
        for row in rows:
            vals = {name: numeric(row.get(name)) for name in required}
            if all(value is not None for value in vals.values()):
                reconstructed = vals["grid_load"] - vals["wind_offshore"] - vals["wind_onshore"] - vals["solar"]
                differences.append(vals["residual_load"] - reconstructed)
        if differences:
            residual_diagnostic = {
                "status": "calculated",
                "observations_compared": len(differences),
                "mean_signed_difference_mwh": mean(differences),
                "mean_absolute_difference_mwh": mean(abs(x) for x in differences),
                "maximum_absolute_difference_mwh": max(abs(x) for x in differences),
            }

    status = "pass" if not gaps and all(v["invalid_numeric"] == 0 for v in series_report.values()) else "review"
    return {
        "row_count": len(rows), "expected_row_count": expected_total,
        "first_timestamp_utc": timestamps[0].isoformat(),
        "last_timestamp_utc": timestamps[-1].isoformat(),
        "timestamp_gaps": gaps, "series": series_report,
        "residual_load_identity_check": residual_diagnostic, "status": status,
    }


def annual_summary(rows: list[dict[str, str]], metadata: dict) -> list[dict[str, str]]:
    by_year: dict[int, list[dict[str, str]]] = {}
    for row in rows:
        by_year.setdefault(int(row["year"]), []).append(row)
    result = []
    for year, year_rows in sorted(by_year.items()):
        record = {"year": str(year), "observed_hours": str(len(year_rows))}
        for name in ALL_SERIES:
            units = set(metadata.get("series", {}).get(name, {}).get("unit_values_in_source_metadata", []))
            values = [numeric(row.get(name)) for row in year_rows]
            values = [v for v in values if v is not None]
            if name in ENERGY_SERIES and values and units == {"MWh"}:
                record[f"{name}_annual_twh"] = f"{sum(values) / 1_000_000:.6f}"
            elif name == "day_ahead_price" and values and units == {"EUR/MWh"}:
                record["day_ahead_price_mean_eur_mwh"] = f"{mean(values):.4f}"
            else:
                record[f"{name}_summary_status"] = (
                    "not_aggregated_unit_missing_or_unrecognised" if values else "no_numeric_observations"
                )
        result.append(record)
    return result


def main() -> None:
    rows, metadata = load_inputs()
    report = validate_panel(rows, metadata)
    annual = annual_summary(rows, metadata)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "smard_hourly_validation_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    output = OUTPUT_DIR / "smard_annual_system_summary.csv"
    with output.open("w", newline="", encoding="utf-8") as handle:
        fields = list(dict.fromkeys(key for row in annual for key in row))
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(annual)
    print(f"Validation status: {report['status']}")
    print(f"Rows: {report['row_count']} / {report['expected_row_count']}")
    print(f"Timestamp gaps or coverage issues: {len(report['timestamp_gaps'])}")
    print(f"Residual-load identity check: {report['residual_load_identity_check']['status']}")
    for name, details in report["series"].items():
        print(f"{name}: {details['non_missing']} non-missing; units={details['source_units']}")
    print(f"Annual summary: {output}")


if __name__ == "__main__":
    main()
