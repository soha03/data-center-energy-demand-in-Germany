# Rolling day-ahead price forecasting with machine learning

## Research question

Can a forecast of German day-ahead electricity prices, constructed before the day-ahead auction closes, improve on simple historical benchmarks?

This experiment is deliberately separate from the operational workload scheduler. The existing optimisation uses published day-ahead prices for the delivery day and is therefore a post-auction scheduling benchmark. The models in this experiment forecast those prices before publication.

## Forecast decision time and information set

For delivery day D, the forecast issue time is assumed to be 11:00 local German time on D-1. The day-ahead auction gate closes around midday on D-1. The model uses only:

- historical SMARD day-ahead prices for delivery days strictly before D;
- lagged prices at the same local clock hour;
- historical same-hour averages and dispersion;
- summary statistics from the preceding delivery day and preceding seven days;
- calendar variables for hour, weekday and month.

No realised load, wind, solar, residual load or price from delivery day D is used. Nor are realised system variables from D-1 used as features. This avoids treating delivery-day outcomes as if they were known before the auction.

The historical SMARD price for D-1 is assumed to be available by 11:00 on D-1 because it was determined in the preceding day's auction. The issue-time convention should be revisited if a specific data vendor or operational process has a different publication timestamp.

## Evaluation design

- Initial training data: 2024.
- Out-of-sample evaluation: 2025.
- Re-estimation: monthly, using target-day observations strictly before the first day of each test month.
- Forecast horizon: all observed hours in the delivery day, normally 24 and 23/25 on daylight-saving transition days.
- Benchmarks: most recent available same-hour price and trailing seven-observation same-hour mean.
- ML models: standardised Ridge regression and histogram-based gradient boosting.
- Metrics: MAE, RMSE and mean forecast error in EUR/MWh.

The monthly expanding-window design prevents target prices from the test month from entering model fitting. Features for each delivery day are constructed from prices belonging to earlier delivery days only. The first observations are omitted until the lag and rolling features are available.

## Outputs

Run:

`python src/analysis/day_ahead_price_ml_forecasting.py`

The script writes:

- `outputs/tables/day_ahead_price_ml_predictions_2025.csv`: hourly actual prices, benchmarks and model forecasts.
- `outputs/tables/day_ahead_price_ml_summary_2025.csv`: full-year out-of-sample model metrics.\n- `outputs/tables/day_ahead_price_ml_diagnostics_2025.csv`: monthly metrics and metrics for the highest-price decile of hours.

## Interpretation

A lower MAE or RMSE indicates better point-forecast accuracy. It does not by itself establish better workload-scheduling outcomes. The next step, if forecasts outperform benchmarks, is to feed each forecast vector into the existing workload LP and compare realised costs and system impacts against:

1. a simple historical benchmark forecast;
2. the ML forecast;
3. the published day-ahead price vector, retained as an ex-post perfect-information benchmark.

The third case is not a forecast and should not be presented as one.

## Limitations

The feature set is intentionally limited to historical prices and calendar variables. It does not use weather forecasts, renewable-generation forecasts, load forecasts, fuel prices, cross-border market information or forecast vintages. This is a clean baseline experiment, not a production-grade electricity-price forecasting system.

The dataset covers 2024–2025 only. Training on one calendar year and testing on the next provides a short evaluation window and may not represent other market regimes. Monthly retraining is a modelling choice. Forecasts are national German price forecasts and do not capture local network congestion or locational price differences.

The model does not forecast data-centre demand or classify AI workloads. It is an ML component in the electricity-market forecasting part of the project, not evidence that the project has solved AI workload modelling.


## Full-year results from the 2025 run

The local run reported 8,760 hourly observations for each strategy:

| Model | MAE (EUR/MWh) | RMSE (EUR/MWh) |
|---|---:|---:|
| Previous same hour | 25.964 | 40.447 |
| Trailing same-hour mean | 26.767 | 38.450 |
| Ridge regression | 23.580 | 33.921 |
| Histogram gradient boosting | 22.970 | 34.086 |

Gradient boosting has the lowest full-year MAE; Ridge has the lowest RMSE. Relative to the best historical benchmark on each metric, the reductions are approximately 11.5% in MAE and 11.8% in RMSE. These are point-forecast results; the monthly and high-price-hour diagnostic file should be examined before claiming that the improvement is consistent across seasons or price spikes.
