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

## Operating-constraint sensitivity analysis

The follow-on experiment evaluates all five scheduling strategies over a 64-scenario operating grid:

- flexible workload share: 5%, 10%, 20%, 30% of baseline hourly load;
- receiver headroom: 5%, 10%, 20%, 30% above the baseline profile;
- maximum workload delay: 2, 4, 8, 12 hours;
- diurnal profile: moderate;
- evaluation year: 2025.

This produces 320 strategy-scenario observations. For each combination, schedules are selected using the relevant forecast vector and evaluated using realised prices. The published-price strategy remains an ex-post perfect-information benchmark.

The output includes realised weighted price, percentage and euro cost-exposure reduction against no shifting, peak hourly load, requested and scheduled energy, the share of requested energy scheduled, and the number of eligible release hours.

Run:

`python src/analysis/forecast_driven_scheduling_sensitivity.py`

Output: `outputs/tables/forecast_driven_scheduling_sensitivity_2025.csv`.

The grid is designed to test whether relative strategy performance is robust to operating constraints. It does not calibrate those constraints to observed data-centre operations.

## Results from the 2025 sensitivity run

The supplied output contains 320 rows: 64 combinations of flexibility share, receiving headroom and delay, each evaluated with five scheduling strategies. All scenarios use the moderate synthetic demand profile and the 2025 SMARD day-ahead price series. The no-shift load-weighted price is €89.059/MWh.

Across the 64 operating combinations, Ridge produced the lowest realised weighted price among the four implementable forecast strategies in 61 combinations; histogram gradient boosting was best in the remaining three. Neither simple benchmark was the best forecast-driven strategy in this grid. This does not establish that Ridge is universally superior: the comparison is limited to this year, profile, forecast design and parameter grid.

The mean realised weighted prices across all 64 operating combinations for each strategy were:

| Scheduling information | Mean realised weighted price |
|---|---:|
| Ridge | €87.093/MWh |
| Trailing same-hour mean | €87.107/MWh |
| Histogram gradient boosting | €87.120/MWh |
| Previous same hour | €87.215/MWh |
| Published-price perfect information | €86.948/MWh |

For each operating combination, the best of the four forecast-driven strategies remained above the ex-post perfect-information benchmark. The average gap between the best forecast-driven result and perfect information was €0.145/MWh; the largest gap was €0.376/MWh. The perfect-information case is not deployable because it uses realised delivery-day prices to choose the schedule.

Average modelled cost-exposure reductions across the four forecast-driven strategies increased with each of the tested operating parameters:

| Parameter | Tested value | Mean reduction vs no shifting |
|---|---:|---:|
| Flexible workload share | 5% | 1.06% |
|  | 10% | 1.77% |
|  | 20% | 2.67% |
|  | 30% | 3.15% |
| Receiver headroom | 5% | 1.07% |
|  | 10% | 1.78% |
|  | 20% | 2.66% |
|  | 30% | 3.13% |
| Maximum delay | 2 hours | 1.31% |
|  | 4 hours | 2.03% |
|  | 8 hours | 2.60% |
|  | 12 hours | 2.71% |

These are marginal averages over the other grid dimensions, not isolated causal effects. The gains from longer deadlines are smaller between eight and twelve hours than between two and four hours. Higher flexibility and headroom create more scheduling opportunity, but they also permit greater concentration of demand in receiving hours. Peak hourly load therefore needs to be considered alongside price exposure.

At the most permissive tested setting (30% flexible share, 30% receiver headroom and a 12-hour delay), Ridge achieved a realised weighted price of €83.403/MWh, a 6.35% modelled reduction relative to the no-shift baseline, and a peak hourly load of 3,406 MW. The ex-post perfect-information benchmark at the same setting achieved €83.031/MWh and a 6.77% reduction. These are high-flexibility scenario outcomes, not expected savings or measured facility performance.

The results show that the relative ranking of forecast strategies is fairly stable in this grid, while the magnitude of the scheduling benefit is much more sensitive to operational flexibility and receiving capacity than to the choice among the four forecast models.

## Limitations

Workloads are divisible and aggregated; tasks, service-level requirements, cooling, storage, local network constraints, and price feedback are not represented. The synthetic hourly demand profile and flexibility parameters are analyst-selected. Results are not observed facility operations.
