"""Transparent equipment-stock calculations for data-centre electricity demand.

The module deliberately does not infer missing equipment stocks or scenario
growth rates. Average server power is treated as average operating power;
therefore, no additional utilisation multiplier is applied.
"""

from __future__ import annotations

import calendar


def hours_in_year(year: int) -> int:
    """Return the number of hours in a calendar year."""
    return (8784 if calendar.isleap(year) else 8760)


def server_it_energy_twh(
    server_count: float,
    average_server_power_w: float,
    year: int,
) -> float:
    """Estimate annual server IT electricity use in TWh.

    Assumes average_server_power_w is average power while the server stock
    is in operation over the year. It is not a nameplate/rated-power value.
    """
    if server_count < 0:
        raise ValueError("server_count must be non-negative")
    if average_server_power_w < 0:
        raise ValueError("average_server_power_w must be non-negative")
    if year < 1:
        raise ValueError("year must be a positive calendar year")

    energy_wh = server_count * average_server_power_w * hours_in_year(year)
    return energy_wh / 1_000_000_000_000


def facility_energy_twh(it_energy_twh: float, pue: float) -> float:
    """Convert IT energy to total facility energy using PUE."""
    if it_energy_twh < 0:
        raise ValueError("it_energy_twh must be non-negative")
    if pue < 1:
        raise ValueError("pue must be at least 1.0")
    return it_energy_twh * pue


def server_energy_diagnostic(
    server_count: float,
    average_server_power_w: float,
    pue: float,
    year: int,
) -> dict[str, float | int]:
    """Return server-only IT and facility energy diagnostics."""
    it_energy = server_it_energy_twh(server_count, average_server_power_w, year)
    return {
        "year": year,
        "server_count": server_count,
        "average_server_power_w": average_server_power_w,
        "hours_in_year": hours_in_year(year),
        "server_it_energy_twh": it_energy,
        "pue": pue,
        "server_facility_energy_twh": facility_energy_twh(it_energy, pue),
    }
