import pytest

from src.scenarios.baseline_analysis import build_comparison, load_observations, numeric_value


def test_baseline_contains_eurostat_and_borderstep_observations():
    rows = load_observations()
    assert numeric_value(rows, "eurostat_isoc_env_ict_nrg", 2024, "electricity_consumption") == 20000
    assert numeric_value(rows, "bmwk_borderstep_2025", 2030, "electricity_consumption_total") == 31


def test_borderstep_2022_energy_balance_and_implied_pue():
    rows = load_observations()
    it = numeric_value(rows, "borderstep_2023", 2022, "electricity_consumption_IT")
    infrastructure = numeric_value(rows, "borderstep_2023", 2022, "electricity_consumption_facility_infrastructure")
    total = numeric_value(rows, "borderstep_2023", 2022, "electricity_consumption_total")
    assert it + infrastructure == pytest.approx(total)
    assert total / it == pytest.approx(1.517, abs=0.001)


def test_comparison_does_not_claim_boundary_equivalence():
    result = build_comparison(load_observations())
    assert len(result) == 3
    assert all("boundaries are not established as equivalent" in row["interpretation"] for row in result[:2])
