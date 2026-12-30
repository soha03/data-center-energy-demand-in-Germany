"""Descriptive calculations for the German data-centre baseline."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "data" / "reference" / "germany_baseline_observations.csv"
OUTPUT = ROOT / "outputs" / "tables" / "baseline_comparison.csv"


def load_observations(path: Path = INPUT) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def numeric_value(rows: list[dict[str, str]], source: str, year: int, indicator: str) -> float:
    matches = [
        row for row in rows
        if row["source_id"] == source
        and int(row["year"]) == year
        and row["indicator"] == indicator
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected one observation for {source}, {year}, {indicator}; found {len(matches)}")
    return float(matches[0]["value"])


def build_comparison(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    output: list[dict[str, str]] = []
    for year in (2022, 2024):
        eurostat = numeric_value(rows, "eurostat_isoc_env_ict_nrg", year, "electricity_consumption")
        source = "borderstep_2023" if year == 2022 else "bmwk_borderstep_2025"
        borderstep = numeric_value(rows, source, year, "electricity_consumption_total") * 1000
        output.append({
            "year": str(year),
            "eurostat_gwh": f"{eurostat:.1f}",
            "borderstep_gwh": f"{borderstep:.1f}",
            "difference_borderstep_minus_eurostat_gwh": f"{borderstep-eurostat:.1f}",
            "interpretation": "Descriptive difference only; source boundaries are not established as equivalent",
        })

    it = numeric_value(rows, "borderstep_2023", 2022, "electricity_consumption_IT")
    infrastructure = numeric_value(rows, "borderstep_2023", 2022, "electricity_consumption_facility_infrastructure")
    total = numeric_value(rows, "borderstep_2023", 2022, "electricity_consumption_total")
    pue = numeric_value(rows, "borderstep_2023", 2022, "PUE")
    output.append({
        "year": "2022",
        "eurostat_gwh": "",
        "borderstep_gwh": "",
        "difference_borderstep_minus_eurostat_gwh": "",
        "interpretation": f"Borderstep balance: IT {it:.1f} TWh + infrastructure {infrastructure:.1f} TWh = {total:.1f} TWh; implied PUE {total/it:.3f}, reported {pue:.2f}",
    })
    return output


def write_comparison(rows: list[dict[str, str]], path: Path = OUTPUT) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["year", "eurostat_gwh", "borderstep_gwh", "difference_borderstep_minus_eurostat_gwh", "interpretation"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    write_comparison(build_comparison(load_observations()))
    print(f"Wrote baseline comparison to {OUTPUT}")


if __name__ == "__main__":
    main()
