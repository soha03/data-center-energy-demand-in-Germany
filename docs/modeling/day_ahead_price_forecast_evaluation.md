# Day-ahead price forecast evaluation

## Purpose

This module evaluates three simple past-only benchmarks for German hourly day-ahead prices. It is a standalone forecast diagnostic. The operational workload scheduler does **not** use these forecasts; it assumes the published delivery-day day-ahead price vector is available before delivery begins.

## Benchmarks

1. **Hourly persistence:** the most recently observed hourly day-ahead price. This is a one-step-ahead benchmark.
2. **Previous-day same hour:** the latest available price recorded at the same local clock hour on the preceding calendar day.
3. **Trailing same-hour mean:** the mean of the preceding seven observations at that local clock hour.

Every forecast is calculated before the current observation is added to the history. Missing forecast values during the initial warm-up are excluded from scoring. The evaluation is performed separately by calendar year.

## Results

| Year | Benchmark | MAE (EUR/MWh) | RMSE (EUR/MWh) |
|---|---|---:|---:|
| 2024 | Hourly persistence | 11.90 | 21.31 |
| 2024 | Previous-day same hour | 27.86 | 44.36 |
| 2024 | Trailing same-hour mean | 27.97 | 44.26 |
| 2025 | Hourly persistence | 13.23 | 22.14 |
| 2025 | Previous-day same hour | 25.96 | 40.45 |
| 2025 | Trailing same-hour mean | 26.77 | 38.45 |

Hourly persistence has the lowest MAE and RMSE in both years. The near-zero mean errors of the benchmarks indicate little average bias, but do not imply low forecast error.

## Metrics

- Mean absolute error (MAE), EUR/MWh.
- Root mean squared error (RMSE), EUR/MWh.
- Mean forecast error (forecast minus actual), EUR/MWh.
- Number of scored observations and the first/last scored timestamps.

Lower MAE and RMSE indicate better point-forecast accuracy. Mean error indicates systematic over- or under-prediction.

## Run

`python src/analysis/day_ahead_price_forecast_evaluation.py`

Input: `data/processed/smard_germany_hourly_system_context_2024_2025.csv`

Output: `outputs/tables/day_ahead_price_forecast_evaluation.csv`

## Interpretation and limitations

This is a historical, past-only one-step benchmark comparison. The hourly persistence result must not be described as a 24-hour day-ahead forecast. A separate rolling-origin evaluation would be needed to assess forecasts for all 24 delivery hours using only information available at the day-ahead auction decision time.

The previous-day same-hour benchmark uses the observation at the same local clock hour on the preceding calendar day. The trailing same-hour mean uses the seven latest observations at that local clock hour, not a calendar-window average. Daylight-saving transitions can affect the spacing between same-hour observations.

The operational flexibility scheduler instead uses published delivery-day prices, assumed to be available before delivery starts. Forecast errors from this diagnostic are not used in the optimisation results. Forecast accuracy is not evidence of causal electricity-price effects.
