# Hourly electricity-system diagnostics

## Objective

This stage examines whether German day-ahead prices are descriptively associated with residual load and other system variables at hourly frequency. It establishes the electricity-system context needed before constructing data-centre demand profiles.

## Critical data limitation

The current Borderstep/Bitkom figures used in this project are annual data-centre-plus-smaller-IT demand estimates. They do not provide observed hourly data-centre consumption. The SMARD hourly panel contains total grid load, generation by source, residual load and day-ahead prices, but no data-centre-specific load series.

Consequently, this stage does **not** estimate the effect of data centres on hourly prices or residual load. It measures system-level relationships only. A data-centre-specific hourly analysis requires a defensible hourly profile, ideally based on measured facility data or a clearly documented profile model.

## Diagnostics

`src/analysis/hourly_system_diagnostics.py` calculates, separately for 2024 and 2025:

- Pearson correlations between day-ahead price and residual load, grid load, and combined wind/solar generation.
- Residual-load quartiles and mean day-ahead prices within rank-based residual-load quartiles.
- The share of top-decile price hours that also fall in the top quartile of residual load.
- Mean hourly profiles by Germany-local hour for grid load, residual load, wind/solar generation and day-ahead price.

The rank-based quartile groups contain approximately equal numbers of observations. This avoids assigning tied boundary observations to multiple groups.

## Interpretation

These statistics are descriptive. Correlations do not identify causal effects, and the same-hour association does not account for fuel prices, imports, outages, interconnector constraints, weather, or other market fundamentals. The hourly price series is the day-ahead market price, not an intraday or real-time price.

The top-decile/top-quartile overlap is a coincidence statistic, not evidence that residual load alone determines prices.

## Reproducibility

Run after retrieving and validating the SMARD panel:

`python src/analysis/hourly_system_diagnostics.py`

Outputs:
- `outputs/tables/hourly_system_correlations.csv`
- `outputs/tables/price_by_residual_load_quartile.csv`
- `outputs/tables/hourly_system_profiles.csv`

The outputs directory is git-ignored; generated local results are not committed.
