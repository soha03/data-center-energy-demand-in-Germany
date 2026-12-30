"""Compare published German data-centre demand with observed SMARD system totals.

Run after retrieving and validating SMARD data:
    python src/analysis/system_comparison.py

Input: outputs/tables/smard_annual_system_summary.csv
Outputs: outputs/tables/historical_data_centre_system_comparison.csv
         outputs/tables/future_data_centre_scenario_scale.csv

The historical comparison is approximate because Borderstep's data-centre
boundary includes smaller IT installations and is not identical to SMARD's
system boundary. Future rows show data-centre demand only: no future grid-load
forecast is available in this project, so no future share is calculated.
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "outputs" / "tables" / "smard_annual_system_summary.csv"
OUTPUT_DIR = ROOT / "outputs" / "tables"

# Published Borderstep/Bitkom estimates, TWh. 2024 and 2025 cover data centres
# and smaller IT installations. The 2025 series is a chart/report estimate.
HISTORICAL_DC_TWH = {
    2024: {"demand_twh": 20.0, "source": "Bitkom/Borderstep 2025 report"},
    2025: {"demand_twh": 21.3, "source": "Bitkom/Borderstep 2025 report"},
}

# Published 2026 study scenario anchors. Intermediate years are intentionally
# not interpolated here: only published anchor years are reported.
FUTURE_ANCHORS = [
    {"scenario": "trend", "year": 2026, "demand_twh": 23.2, "status": "published 2026 estimate"},
    {"scenario": "trend", "year": 2030, "demand_twh": 35.0, "status": "published scenario anchor"},
    {"scenario": "trend", "year": 2035, "demand_twh": 56.0, "status": "published scenario anchor"},
    {"scenario": "accelerated", "year": 2026, "demand_twh": 23.2, "status": "published 2026 estimate"},
    {"scenario": "accelerated", "year": 2030, "demand_twh": 38.0, "status": "published scenario anchor"},
    {"scenario": "accelerated", "year": 2035, "demand_twh": 69.0, "status": "published scenario anchor"},
]


def read_system_summary(path: Path = INPUT) -> dict[int, dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Run python src/data/validate_smard.py first."
        )
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return {int(row["year"]): row for row in csv.DictReader(handle)}


def build_historical(system: dict[int, dict[str, str]]) -> list[dict[str, str]]:
    rows = []
    for year, dc in HISTORICAL_DC_TWH.items():
        if year not in system:
            raise ValueError(f"SMARD annual summary has no row for {year}")
        observed = system[year]
        grid = float(observed["grid_load_annual_twh"])
        residual = float(observed["residual_load_annual_twh"])
        offshore = float(observed["wind_offshore_annual_twh"])
        onshore = float(observed["wind_onshore_annual_twh"])
        solar = float(observed["solar_annual_twh"])
        renewable = offshore + onshore + solar
        demand = dc["demand_twh"]
        rows.append({
            "year": str(year),
            "data_centre_demand_twh": f"{demand:.3f}",
            "german_grid_load_twh": f"{grid:.3f}",
            "data_centre_demand_share_of_grid_load_pct": f"{100*demand/grid:.3f}",
            "residual_load_twh": f"{residual:.3f}",
            "wind_and_solar_generation_twh": f"{renewable:.3f}",
            "wind_and_solar_share_of_grid_load_pct": f"{100*renewable/grid:.3f}",
            "mean_day_ahead_price_eur_mwh": observed["day_ahead_price_mean_eur_mwh"],
            "data_centre_source": dc["source"],
            "boundary_note": "Approximate comparison: Borderstep includes smaller IT installations; SMARD is total German grid load.",
        })
    return rows


def main() -> None:
    system = read_system_summary()
    historical = build_historical(system)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    historical_path = OUTPUT_DIR / "historical_data_centre_system_comparison.csv"
    with historical_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(historical[0]))
        writer.writeheader()
        writer.writerows(historical)

    future_path = OUTPUT_DIR / "future_data_centre_scenario_scale.csv"
    with future_path.open("w", newline="", encoding="utf-8") as handle:
        fields = ["scenario", "year", "data_centre_demand_twh", "status",
                  "grid_share_status"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in FUTURE_ANCHORS:
            writer.writerow({
                "scenario": row["scenario"],
                "year": row["year"],
                "data_centre_demand_twh": f'{row["demand_twh"]:.1f}',
                "status": row["status"],
                "grid_share_status": "not_calculated_no_future_grid_load_forecast",
            })

    print(f"Wrote {len(historical)} historical comparison rows: {historical_path}")
    print(f"Wrote {len(FUTURE_ANCHORS)} published scenario anchors: {future_path}")
    for row in historical:
        print(
            f'{row["year"]}: data-centre demand is '
            f'{row["data_centre_demand_share_of_grid_load_pct"]}% of observed grid load '
            f'(boundary mismatch noted in output).'
        )


if __name__ == "__main__":
    main()
