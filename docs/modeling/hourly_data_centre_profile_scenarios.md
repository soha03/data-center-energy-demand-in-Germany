# Hourly data-centre demand profile scenarios

## Purpose

This stage allocates published annual data-centre electricity-demand estimates across the 2024 and 2025 SMARD hourly calendars. It creates three transparent profiles for system-impact sensitivity analysis.

The annual totals are 20.0 TWh for 2024 and 21.3 TWh for 2025, from the Bitkom/Borderstep 2025 estimate series. Those estimates include data centres and smaller IT installations. The profiles are not measurements of actual data-centre hourly consumption.

## Scenario definitions

### 1. Flat baseline

Annual demand is divided equally across every hourly observation in the relevant calendar year. This is a constant annual-average load.

### 2. Diurnal profile

The profile uses analyst-selected multipliers in Germany local time:

| Local hours | Multiplier |
|---|---:|
| 00:00–06:59 | 0.90 |
| 07:00–07:59 | 1.00 |
| 08:00–19:59 | 1.10 |
| 20:00–23:59 | 1.00 |

The multipliers are normalised so the annual energy exactly matches the published annual demand. These values are illustrative assumptions, not empirically estimated data-centre operating patterns.

### 3. Diurnal price-shift scenario

Starting from the diurnal profile, the model shifts 10% of load in each complete calendar day's six highest day-ahead-price hours into that day's six lowest-price hours, equally across recipient hours. This is an analyst-selected flexibility stress test. It preserves daily and annual energy. Incomplete days, including daylight-saving transition days, are left unchanged.

The price series is treated as exogenous. The model does not recalculate market prices after shifting demand, so the resulting price-weighted cost metric is an exposure calculation, not a market equilibrium or causal price-impact estimate.

## Outputs

Run:

`python src/analysis/data_centre_hourly_profiles.py`

The script writes:
- `outputs/tables/data_centre_hourly_profile_scenarios.csv`: hourly load profiles and corresponding SMARD system conditions.
- `outputs/tables/data_centre_hourly_profile_summary.csv`: annual energy, mean and maximum hourly load, load factor, load-weighted day-ahead price and share of data-centre energy in top-decile price hours.

## Interpretation limits

1. The profiles are scenarios, not observed data-centre load.
2. The diurnal multipliers and 10% shift share are analyst-selected and require sensitivity analysis.
3. Borderstep's annual demand population includes smaller IT installations and is not identical to SMARD's system boundary.
4. The model does not estimate actual data-centre effects on wholesale prices.
5. The price-shift scenario assumes a perfect within-day response to realised day-ahead prices. This is an upper-bound-style operational simplification, not a demonstrated feasible control strategy.
