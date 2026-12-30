# Data Centre Energy Demand in Germany

## 1. Introduction

This project studies data-centre electricity demand in Germany and its interaction with the electricity system. It combines published estimates of annual data-centre consumption with hourly electricity-market data from SMARD.

The analysis covers 2024–2025. It examines system conditions, constructs hourly demand profiles, forecasts day-ahead prices and models the shifting of flexible workloads between hours. Since SMARD does not report data-centre consumption separately, the hourly demand profiles are constructed scenarios rather than observed facility load.

## 2. Data

### Electricity-system data

The SMARD dataset contains 17,544 hourly observations for 2024 and 2025 in German local time. It includes grid load, onshore and offshore wind generation, solar generation, residual load and day-ahead prices. Validation checks timestamp coverage, continuity, duplicates, missing values, units and the residual-load identity.

| Indicator | 2024 | 2025 |
|---|---:|---:|
| Grid load | 465.50 TWh | 465.82 TWh |
| Offshore wind | 25.67 TWh | 26.19 TWh |
| Onshore wind | 112.56 TWh | 106.77 TWh |
| Solar | 63.15 TWh | 73.78 TWh |
| Residual load | 264.13 TWh | 259.07 TWh |
| Mean day-ahead price | €78.51/MWh | €89.32/MWh |

### Data-centre demand

The annual demand baseline uses Borderstep/Bitkom estimates of 20.0 TWh for 2024 and 21.3 TWh for 2025. The reported boundary includes data centres and smaller IT installations. Compared with SMARD grid load, these estimates correspond to approximately 4.30% and 4.57%, respectively. The ratio is indicative because the source boundaries are not identical.

The 2026 Borderstep/Bitkom study reports 23.2 TWh for 2026, 35 TWh and 38 TWh in 2030 under its trend and accelerated scenarios, and 56 TWh and 69 TWh in 2035. These are published scenario values, not projections produced by this project.

## 3. Hourly demand profiles

SMARD provides system-level hourly demand but does not identify data-centre load. Borderstep/Bitkom provides annual data-centre consumption estimates, which do not specify how that consumption is distributed across hours. The annual estimates are therefore allocated over the SMARD hourly calendar to construct demand profiles for the scheduling model.

Three profiles are used:

| Profile | Night | Shoulder | Day |
|---|---:|---:|---:|
| Flat | 1.00 | 1.00 | 1.00 |
| Moderate | 0.90 | 1.00 | 1.10 |
| Pronounced | 0.75 | 1.00 | 1.25 |

The weights are normalised so that each profile preserves the published annual demand. The profiles are illustrative operating patterns, not measured German data-centre load curves. The flat and pronounced cases test sensitivity to the assumed hourly shape; the moderate case is used as the reference profile.

## 4. Electricity-system analysis

Hourly day-ahead prices are compared with residual load, grid load and combined wind and solar generation.

| Pearson correlation with day-ahead price | 2024 | 2025 |
|---|---:|---:|
| Residual load | 0.789 | 0.876 |
| Grid load | 0.272 | 0.346 |
| Wind and solar generation | -0.607 | -0.705 |

Mean day-ahead prices also increase across residual-load quartiles. In 2025, the mean price was €26.40/MWh in the lowest quartile and €141.80/MWh in the highest. Around 93.2% of the top-decile price hours also occurred in the highest residual-load quartile.

![Hourly price correlations](../../outputs/figures/01_hourly_price_correlations.png)

![Prices by residual-load quartile](../../outputs/figures/02_price_by_residual_load_quartile.png)

These are descriptive associations. They do not identify a causal effect of data-centre demand on electricity prices. Fuel prices, imports, outages, interconnector constraints and other market conditions also affect prices.

## 5. Day-ahead price forecasting

The forecasting experiment estimates all hourly prices for delivery day D using information assumed available at 11:00 on D-1, before the day-ahead auction closes. Features contain historical day-ahead prices and calendar variables. Realised prices and system conditions from the delivery day are excluded. Models are re-estimated monthly, using 2024 as the initial training period and 2025 as the out-of-sample year.

Ridge regression and Histogram Gradient Boosting are compared with two historical benchmarks.

| Model | MAE (€/MWh) | RMSE (€/MWh) |
|---|---:|---:|
| Previous same hour | 25.964 | 40.447 |
| Trailing same-hour mean | 26.767 | 38.450 |
| Ridge regression | 23.580 | 33.921 |
| Histogram Gradient Boosting | 22.970 | 34.086 |

Histogram Gradient Boosting has the lowest MAE; Ridge regression has the lowest RMSE. Compared with the best historical benchmark for each metric, the reductions are approximately 11.5% for MAE and 11.8% for RMSE.

![Day-ahead price forecast errors](../../outputs/figures/03_day_ahead_forecast_accuracy.png)

The following figure compares actual and forecast daily mean prices over 2025. The forecast evaluation itself uses all 8,760 hourly observations; daily averaging is used only to make the full-year figure readable.

![Actual and forecast day-ahead prices](../../outputs/figures/04_actual_and_forecast_prices_2025.png)

The models use historical prices and calendar variables only. They do not include weather forecasts, renewable-generation forecasts or load forecasts. The results are therefore a baseline forecasting experiment rather than a full market-price forecasting system.

## 6. Workload scheduling

### Mathematical formulation

Let (x_{ij}) denote the amount of workload, in MWh, released in hour (i) and executed in a later hour (j). Let (p_i) and (p_j) be the corresponding day-ahead prices, and let (b_i) be the baseline modelled demand in hour (i).

The optimisation maximises the reduction in modelled day-ahead price exposure:

\[
\max_{x_{ij}} \quad \sum_{(i,j)\in E}(p_i-p_j)x_{ij}
\]

The eligible assignment set (E) contains only moves to a later hour on the same local calendar day, within the selected deadline, where the receiving-hour price is strictly lower than the release-hour price.

The constraints are:

\[
\sum_{j:(i,j)\in E}x_{ij} \leq f b_i
\quad \forall i
\]

\[
\sum_{i:(i,j)\in E}x_{ij} \leq h b_j
\quad \forall j
\]

\[
x_{ij}\geq 0
\]

Here, (f) is the flexible share of baseline hourly demand and (h) is the receiving headroom as a share of baseline demand. The first constraint limits workload shifted out of each release hour. The second limits additional workload received by each target hour. The non-negativity constraint prevents negative assignments.

The resulting hourly load is:

\[
L_t=b_t-\sum_{j:(t,j)\in E}x_{tj}
+\sum_{i:(i,t)\in E}x_{it}
\]

The objective maximises price-exposure reduction under these constraints. It does not minimise total system cost or account for price feedback from the shifted demand.

### Scheduling assumptions

| Parameter | Values tested |
|---|---|
| Flexible workload share | 5%, 10%, 20%, 30% |
| Receiving headroom | 5%, 10%, 20%, 30% |
| Maximum delay | 2, 4, 8, 12 hours |
| Scheduling boundary | Same local calendar day |
| Eligible target hour | Strictly lower day-ahead price |
| Price response | Fixed; no market-price feedback |

Workload flexibility is supported by trace-based studies of production and cloud workloads. Cao et al. (2022) analyse periodic batch workloads using production traces. Caprara et al. (2026) examine deferrable tasks in Alibaba traces and estimate flexibility for selected GPU workloads. These studies support the existence of deferrable workloads, but do not establish that the same flexibility shares or deadlines apply to the German data-centre fleet.

The tested flexibility and headroom values are sensitivity parameters, not measured operating characteristics. Receiving headroom is an assumed power allowance above the baseline profile, not a measured grid connection limit.

### Forecast-driven scheduling

The forecast-driven scheduler selects workload assignments using each forecast price vector and evaluates the resulting schedule using realised 2025 prices. The reference case uses the moderate profile, 10% flexible share, 10% receiver headroom and a four-hour maximum delay.

| Strategy | Realised weighted price | Reduction vs no shift |
|---|---:|---:|
| Previous same hour | €87.637/MWh | 1.597% |
| Trailing same-hour mean | €87.558/MWh | 1.685% |
| Ridge | €87.549/MWh | 1.695% |
| Histogram Gradient Boosting | €87.565/MWh | 1.677% |
| Published-price perfect information | €87.445/MWh | 1.812% |

The perfect-information result is an ex-post benchmark. It uses realised delivery-day prices to choose the schedule and is not an implementable forecast strategy.

### Scheduling strategy sensitivity

The sensitivity experiment evaluates five strategies over 64 combinations of flexible share, receiving headroom and deadline, producing 320 observations. Across the 64 combinations, Ridge gives the lowest realised weighted price among the four forecast-driven strategies in 61 cases; Histogram Gradient Boosting is best in the other three.

Mean realised weighted prices across the 64 operating combinations are:

| Strategy | Mean realised weighted price |
|---|---:|
| Ridge | €87.093/MWh |
| Trailing same-hour mean | €87.107/MWh |
| Histogram Gradient Boosting | €87.120/MWh |
| Previous same hour | €87.215/MWh |
| Published-price perfect information | €86.948/MWh |

![Scheduling strategy comparison](../../outputs/figures/05_scheduling_strategy_comparison.png)

The average gap between the best forecast-driven strategy in each operating combination and the perfect-information benchmark is €0.145/MWh. The perfect-information benchmark remains lower because it uses realised prices when choosing the schedule.

Average modelled price-exposure reductions across the four forecast-driven strategies increase with flexible share, receiving headroom and maximum delay:

| Parameter | Setting | Mean reduction |
|---|---:|---:|
| Flexible share | 5% | 1.06% |
|  | 10% | 1.77% |
|  | 20% | 2.67% |
|  | 30% | 3.15% |
| Receiving headroom | 5% | 1.07% |
|  | 10% | 1.78% |
|  | 20% | 2.66% |
|  | 30% | 3.13% |
| Maximum delay | 2 hours | 1.31% |
|  | 4 hours | 2.03% |
|  | 8 hours | 2.60% |
|  | 12 hours | 2.71% |

These are averages over the other parameter settings, not isolated causal effects. Higher flexibility and headroom allow more workload to move, but can also increase peak demand in receiving hours.

![Scheduling sensitivity to flexible share](../../outputs/figures/06_scheduling_flexibility_sensitivity.png)

![Price exposure and peak-load trade-off](../../outputs/figures/07_scheduling_price_peak_tradeoff.png)

At the most permissive tested setting (30% flexible share, 30% headroom and a 12-hour delay), Ridge achieves a realised weighted price of €83.403/MWh, a 6.35% modelled reduction relative to no shifting, and a peak hourly load of 3,406 MW. These are high-flexibility scenario results, not expected savings or measured facility performance.

## 7. Limitations

- No observed hourly data-centre facility load is available.
- Borderstep/Bitkom demand estimates include smaller IT installations and do not have the same boundary as SMARD grid load.
- Hourly demand profiles are constructed scenarios.
- Flexibility shares, deadlines and receiving headroom are analyst-selected.
- The optimisation treats workloads as divisible and does not model task dependencies, service-level penalties, cooling, storage, location-specific network constraints or price feedback.
- Forecasting uses historical prices and calendar variables only.
- The analysis covers two years and one out-of-sample forecasting year.

## 8. Conclusion

The analysis finds a strong descriptive relationship between German day-ahead prices and residual load in 2024–2025. The machine-learning forecasts improve on historical benchmarks in the out-of-sample year, and forecast-driven scheduling reduces modelled price exposure under the tested assumptions.

The size of the scheduling benefit depends more strongly on the assumed flexible share, receiving headroom and deadline than on the choice among the four forecast strategies. These findings are conditional on synthetic hourly demand profiles and should not be interpreted as measured data-centre savings or national flexibility potential.

## References

- Brown, T., Hörsch, J. and Schlachtberger, D. (2018). [PyPSA: Python for Power System Analysis](https://doi.org/10.5334/jors.188). *Journal of Open Research Software*, 6(1).
- Cao et al. (2022). [Data-driven flexibility assessment for internet data center towards periodic batch workloads](https://doi.org/10.1016/j.apenergy.2022.119665). *Applied Energy*, 324, 119665.
- Caprara et al. (2026). [Data center workload flexibility for power system demand response: Evidence from Alibaba traces](https://doi.org/10.1016/j.ijepes.2026.111940). *International Journal of Electrical Power & Energy Systems*, 178, 111940.
- Hintemann, R., Hinterholzer, S. and San Juan Sosa, D. (2026). [Rechenzentren in Deutschland: Aktuelle Marktentwicklungen – Stand 2026](https://www.borderstep.de/publikation/hintemann-r-hinterholzer-s-san-juan-sosa-d-2026-rechenzentren-in-deutschland-aktuelle-marktentwicklungen-stand-2026-berlin-bitkom/). Borderstep / Bitkom.
- [SMARD electricity market data](https://www.smard.de/en/downloadcenter/download-market-data/).
- [Eurostat, Data centres' electricity consumption](https://ec.europa.eu/eurostat/databrowser/view/isoc_env_ict_nrg/default/table).
- [EPEX SPOT trading information](https://www.epexspot.com/en/tradingproducts).
