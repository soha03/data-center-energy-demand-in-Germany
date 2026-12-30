import pytest

from src.scenarios.equipment_model import (
    facility_energy_twh,
    hours_in_year,
    server_it_energy_twh,
)


def test_hours_in_year_handles_leap_year():
    assert hours_in_year(2024) == 8784
    assert hours_in_year(2025) == 8760


def test_server_energy_calculation():
    # 1 million servers at 100 W average for a 8760-hour year = 0.876 TWh.
    assert server_it_energy_twh(1_000_000, 100, 2025) == pytest.approx(0.876)


def test_pue_converts_it_energy_to_facility_energy():
    assert facility_energy_twh(10.0, 1.5) == pytest.approx(15.0)


@pytest.mark.parametrize(
    "args",
    [
        (-1, 100, 2025),
        (1_000_000, -100, 2025),
        (1_000_000, 100, 0),
    ],
)
def test_invalid_server_inputs_are_rejected(args):
    with pytest.raises(ValueError):
        server_it_energy_twh(*args)


def test_pue_below_one_is_rejected():
    with pytest.raises(ValueError):
        facility_energy_twh(10.0, 0.99)


def test_2024_leap_year_server_energy_arithmetic():
    # Conditional arithmetic only: assumes 443 W is annual-average power.
    # This test validates unit conversion, not the source interpretation.
    assert server_it_energy_twh(2_400_000, 443, 2024) == pytest.approx(9.3391488)


def test_server_diagnostic_does_not_apply_facility_pue_to_server_only_energy():
    from src.scenarios.equipment_model import server_energy_diagnostic

    result = server_energy_diagnostic(2_400_000, 443, 2024)
    assert result["server_it_energy_twh"] == pytest.approx(9.3391488)
    assert "server_facility_energy_twh" not in result
