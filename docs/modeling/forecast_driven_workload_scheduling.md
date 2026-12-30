# Forecast-driven workload scheduling evaluation

## Purpose

This experiment tests whether a day-ahead price forecast can translate into a better workload schedule. Forecast accuracy alone does not establish operational value: the schedule is chosen using predicted prices, then evaluated using realised prices.

## Design

The analysis uses the 8,760 hourly 2025 forecasts produced by `day_ahead_price_ml_forecasting.py`. It evaluates five scheduling strategies under the presentation reference scenario:

- diurnal profile: moderate;
- flexible workload share: 10% of baseline hourly load;
- receiver headroom: 10% above baseline hourly load;
- maximum delay: four hours;
- scheduling boundary: same local calendar day.

The four implementable forecast strategies are previous-same-hour, trailing same-hour mean, Ridge regression and histogram gradient boosting. Each strategy constructs its schedule from its own forecast price vector. The resulting hourly load is evaluated against the realised SMARD day-ahead price.

The published-price perfect-information schedule is included as an ex-post upper benchmark. It uses the realised price vector to choose the schedule and is not an implementable forecast strategy.

## Outcomes

The output reports:
- realised load-weighted day-ahead price;
- realised modelled cost and cost reduction relative to no shifting;
- peak hourly modelled load;
- scheduled MWh and share of requested deferrable energy;
- number of hours with eligible receiving opportunities.

The cost calculation is a price-exposure metric for the synthetic demand profile. It is not a real data-centre bill or a causal estimate of market-price effects.

## Run

First generate the forecast file:

`python src/analysis/day_ahead_price_ml_forecasting.py`

Then run:

`python src/analysis/forecast_driven_workload_scheduling.py`

Output: `outputs/tables/forecast_driven_workload_scheduling_2025.csv`.

## Interpretation

A forecast with lower MAE or RMSE may still produce a worse schedule if its errors occur around the relative ranking of candidate hours. The scheduling comparison therefore evaluates realised price exposure directly.

The perfect-information result should be lower-bound cost exposure under the model constraints, because it selects assignments with knowledge of realised prices. Forecast-driven strategies cannot be expected to match it.

## Limitations

This is a single reference-scenario comparison, not a full sensitivity analysis. Workloads are divisible and aggregated; tasks, service-level requirements, cooling, storage, local network constraints, and price feedback are not represented. The synthetic hourly demand profile and flexibility parameters are analyst-selected. Results are not observed facility operations.
