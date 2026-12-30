# Sensitivity analysis for hourly data-centre demand profiles

## Purpose

The sensitivity analysis tests whether modelled price exposure and peak demand depend on the assumed diurnal profile and flexible share. It uses 2024 and 2025 SMARD day-ahead prices to rank the six highest- and six lowest-price hours within each complete local calendar day.

## Scenario dimensions

### Diurnal profile

All multipliers are analyst-selected and normalised to preserve annual demand.

| Pattern | 00:00–06:59 | 07:00, 20:00–23:59 | 08:00–19:59 |
|---|---:|---:|---:|
| Flat | 1.00 | 1.00 | 1.00 |
| Moderate | 0.90 | 1.00 | 1.10 |
| Pronounced | 0.75 | 1.00 | 1.25 |

### Flexible share

The model tests 0%, 5%, 10%, 20% and 30% of the donor load in each day's six highest-price hours. The selected amount is moved equally into the six lowest-price hours of that same day.

The flexible share is defined as a fraction of load in donor hours, not a fraction of total daily or annual demand. Annual and daily energy are preserved. Incomplete 23-hour and 25-hour daylight-saving transition days are not shifted.

## Metrics

For every year, diurnal profile and flexibility level, the output reports:
- Annual demand and mean hourly load.
- Maximum hourly load and load factor.
- Data-centre-load-weighted day-ahead price.
- Share of annual modelled energy consumed in the top decile of day-ahead price hours.

The flat profile at 0% flexibility is the reference case within each year. Comparisons should be made within year because annual demand and market-price levels differ.

## Interpretation limits

1. These are analyst-designed hourly profiles, not observed data-centre load.
2. The diurnal multipliers and flexibility shares are sensitivity assumptions, not empirically estimated operating parameters.
3. The shift uses realised same-day day-ahead prices and therefore represents a perfect-foresight simplification.
4. The model holds market prices fixed after demand is shifted. It does not estimate price formation, equilibrium effects, or realised savings.
5. The price ranking does not include workload deadlines, data-centre capacity constraints, transmission constraints, or operational costs.
6. Higher peak demand is a system-relevant trade-off, but this national aggregate model cannot establish local network impacts.

## Reproducibility

Run:

`python src/analysis/data_centre_profile_sensitivity.py`

Output:
- `outputs/tables/data_centre_profile_sensitivity.csv`
