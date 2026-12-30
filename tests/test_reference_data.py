import csv
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_borderstep_2022_energy_balance_reconciles():
    source = ROOT / "data" / "reference" / "borderstep_2022_energy_balance.csv"
    with source.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    values = {row["component"]: float(row["energy_twh"]) for row in rows}
    assert values["it_components"] + values["facility_infrastructure"] == pytest.approx(
        values["total_facility"]
    )
