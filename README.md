# Data Centre Energy Demand in Germany

This repository contains an analysis of data-centre electricity demand in Germany and its interaction with the electricity system. The work uses published estimates of annual data-centre consumption and hourly electricity-market data from SMARD.

The analysis covers 2024–2025. It includes hourly demand-profile construction, electricity-price analysis, day-ahead price forecasting and workload scheduling.

## Data

- [SMARD](https://www.smard.de/en/downloadcenter/download-market-data/): German grid load, wind and solar generation, residual load and day-ahead prices.
- [Borderstep / Bitkom](https://www.borderstep.de/projekte/rechenzentren-in-deutschland/): estimates of data-centre electricity consumption and future demand in Germany.
- [Eurostat](https://ec.europa.eu/eurostat/databrowser/view/isoc_env_ict_nrg/default/table): annual data-centre electricity consumption.

SMARD does not report data-centre demand separately. Annual consumption estimates are therefore used to construct hourly demand profiles for the scheduling analysis.

## Model

The analysis has three parts.

First, hourly SMARD data are used to examine the relationship between day-ahead prices, residual load, grid load and renewable generation.

Second, annual data-centre consumption estimates are distributed across the hourly calendar. Flat and diurnal profiles are considered. The profiles preserve annual energy consumption but represent assumed operating patterns rather than observed facility load.

Third, workload shifting is formulated as a linear optimisation problem. Workload can be moved from an earlier hour to a cheaper hour, subject to a maximum delay, a limit on flexible demand and available receiving capacity.

The price-forecasting component compares historical benchmarks with Ridge regression and Histogram Gradient Boosting. Forecasts use historical prices and calendar variables, with an assumed issue time of 11:00 on the day before delivery.

## Assumptions

| Assumption | Treatment |
|---|---|
| Annual data-centre demand | Published estimates; not measured by SMARD |
| Hourly demand profile | Flat and diurnal alternatives, normalised to preserve annual demand |
| Flexible workload | 5–30% of modelled hourly demand in sensitivity analysis |
| Workload deadline | 2, 4, 8 or 12 hours |
| Receiving capacity | 5–30% above baseline hourly demand |
| Scheduling period | Same local calendar day |
| Electricity prices | Published day-ahead prices; price feedback is not modelled |

The annual demand baseline follows Borderstep/Bitkom estimates. The workload assumptions are varied because German facility-level measurements are not available.

The use of workload deadlines and deferrable jobs is supported by trace-based studies of data-centre workloads, including [Cao et al. (2022)](https://doi.org/10.1016/j.apenergy.2022.119665) and [Caprara et al. (2026)](https://doi.org/10.1016/j.ijepes.2026.111940). These studies support the existence of deferrable workloads, but do not establish that the same flexibility shares apply to the German data-centre fleet.

## Research questions

**1. Why construct hourly data-centre demand profiles instead of using SMARD directly?**

SMARD reports total German electricity-system load and generation, not data-centre consumption. Published data-centre estimates are annual values. An hourly representation is needed for the scheduling analysis, so annual consumption is distributed over the SMARD hourly calendar while preserving annual energy. The profile shape is an assumption and is tested through alternative profiles.

**2. What is the objective of the workload optimisation model?**

The objective is to maximise the reduction in modelled day-ahead price exposure:

\[
\max \sum_{i,j}(p_i-p_j)x_{ij}
\]

Here, \(x_{ij}\) is the workload shifted from hour \(i\) to hour \(j\), and \(p_i\) and \(p_j\) are the corresponding day-ahead prices. The model is subject to release-hour limits, receiving-hour capacity and workload deadlines. Only strictly cheaper receiving hours on the same day are eligible.

**3. Why use Ridge regression and Histogram Gradient Boosting?**

Ridge regression provides a regularised linear benchmark. Histogram Gradient Boosting can capture nonlinear relationships between lagged prices and calendar variables. Comparing the two tests whether a more flexible model improves forecasts over a linear specification and historical benchmarks.

**4. Why does better forecasting not necessarily improve workload scheduling?**

Forecast accuracy measures prediction error, whereas scheduling depends on the relative ranking of prices across eligible hours. A forecast can have a lower MAE but still select the wrong hours for shifting. Deadlines, flexible workload and receiving capacity also restrict which moves are possible. Forecasts are therefore evaluated through the realised prices of the schedules they produce.

## Results

The main results for 2024–2025 are:

- The correlation between hourly day-ahead prices and residual load was 0.79 in 2024 and 0.88 in 2025.
- In the 2025 out-of-sample forecast, Histogram Gradient Boosting achieved an MAE of €22.97/MWh. Ridge regression achieved an RMSE of €33.92/MWh.
- In the reference scheduling case, Ridge-based scheduling reduced modelled price exposure by 1.70% relative to the no-shift case.
- Across 64 operating combinations, Ridge produced the lowest realised weighted price among the four forecast-based strategies in 61 cases.

The scheduling results depend on the constructed demand profiles and assumed flexibility constraints. They are not estimates of actual facility savings. The model does not include local network constraints, workload dependencies or price feedback.

Further results and implementation details are provided in [the methodology and results document](docs/research/project_methodology_and_results.md).

## Repository structure

```text
data/
    raw/
    processed/
    reference/
docs/
    data_audit/
    literature/
    modeling/
    research/
src/
    data/
    analysis/
tests/
outputs/
    figures/
    tables/
```

## References

- Brown, T., Hörsch, J. and Schlachtberger, D. (2018). [PyPSA: Python for Power System Analysis](https://doi.org/10.5334/jors.188). *Journal of Open Research Software*, 6(1).
- Cao et al. (2022). [Data-driven flexibility assessment for internet data center towards periodic batch workloads](https://doi.org/10.1016/j.apenergy.2022.119665). *Applied Energy*.
- Caprara et al. (2026). [Data center workload flexibility for power system demand response: Evidence from Alibaba traces](https://doi.org/10.1016/j.ijepes.2026.111940). *International Journal of Electrical Power & Energy Systems*.
- Hintemann, R., Hinterholzer, S. and San Juan Sosa, D. (2026). [Rechenzentren in Deutschland: Aktuelle Marktentwicklungen – Stand 2026](https://www.borderstep.de/publikation/hintemann-r-hinterholzer-s-san-juan-sosa-d-2026-rechenzentren-in-deutschland-aktuelle-marktentwicklungen-stand-2026-berlin-bitkom/). Borderstep / Bitkom.
- [SMARD electricity market data](https://www.smard.de/en/downloadcenter/download-market-data/).
- [Eurostat, Data centres' electricity consumption](https://ec.europa.eu/eurostat/databrowser/view/isoc_env_ict_nrg/default/table).
