# Day-ahead price forecast evaluation

## Purpose
The operational flexibility scheduler currently uses a trailing seven-observation mean of day-ahead prices at the same local clock hour. This evaluation compares that forecast with two simple benchmarks before relying on it in scheduling scenarios.

## Benchmarks
1. **Hourly persistence:** the most recently observed hourly day-ahead price.
2. **Previous-day same hour:** the latest available price recorded at the same local clock hour on the preceding calendar day.
3. **Trailing same-hour mean:** the mean of the preceding seven observations at that local clock hour. This is the operational scheduler's current forecast.

Every forecast is calculated before the current observation is added to the history. Missing forecast values during the initial warm-up are excluded from scoring. The evaluation is performed separately by calendar year.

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
This is a historical, past-only benchmark comparison. It does not establish that the forecast is available at the actual workload scheduling decision time, because day-ahead market publication and workload commitment timing are not modelled. The previous-day same-hour benchmark uses the latest prior observation with the same local clock hour; daylight-saving transitions can therefore affect the spacing between observations. The trailing same-hour mean uses the seven latest observations at that local clock hour, not a calendar-window average. Forecast accuracy should be reported before interpreting operational scheduling results. Forecast errors are not evidence of causal electricity-price effects.
