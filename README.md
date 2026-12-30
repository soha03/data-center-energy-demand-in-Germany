# Data Centre Energy Demand in Germany

## Project overview

This project examines the electricity demand associated with data centres in Germany and its implications for the electricity system. It focuses on the growth of digital infrastructure, the possible contribution of AI-related workloads, and the temporal characteristics of electricity demand.

The empirical work combines published estimates of data-centre electricity consumption with public electricity-system data. Scenario analysis and constrained workload scheduling are used to examine possible implications for system load, renewable generation and electricity-market conditions.

The repository contains validated 2024–2025 hourly SMARD workflows, historical system diagnostics, forecast benchmarks and exploratory demand and flexibility scenarios. Demand profiles and flexibility parameters remain analyst-selected; they are not observed facility-level demand.

## Research questions

The initial research questions are:

1. How has electricity consumption associated with data centres in Germany evolved, according to available statistical and industry estimates?
2. What assumptions about digital infrastructure, server deployment, utilisation and energy efficiency explain published projections of future demand?
3. How could alternative data-centre demand trajectories affect German electricity-system load through 2030?
4. How sensitive are system-level results to assumptions about the hourly demand profile and the flexibility of selected digital workloads?
5. Under what conditions could flexible data-centre workloads respond to renewable generation availability or electricity-market prices?

The questions will be refined following the literature review and the assessment of available data. AI-related demand will be treated carefully: most public sources report total data-centre demand, while a separate, directly observed time series for AI electricity consumption is generally unavailable.

## Scope

- **Geography:** Germany.
- **Primary subject:** Electricity demand from data centres and associated digital infrastructure.
- **Time horizon:** Historical analysis based on available observations and estimates, followed by scenarios to 2030. A longer horizon may be considered if source coverage and assumptions support it.
- **Temporal resolution:** Annual for the data-centre demand baseline; hourly or quarter-hourly for electricity-system data where available.
- **System outcomes under consideration:** Total grid load, peak load, residual load, renewable-generation alignment and, subject to data suitability, day-ahead prices.
- **Potential extension:** Spatial concentration of data-centre capacity, conditional on obtaining sufficiently documented regional data.

This is a Germany-focused case study of digital electricity demand. Electricity-market variables provide the system context for the analysis.

## Data sources

The following sources form the initial data inventory. Their definitions and limitations will be documented before any series are combined.

| Source | Intended use | Measurement status and limitations |
|---|---|---|
| [Eurostat: Data centres' electricity consumption (isoc_env_ict_nrg)](https://ec.europa.eu/eurostat/databrowser/view/isoc_env_ict_nrg/default/table) | Annual national data-centre electricity consumption; cross-checking the German baseline and its European context. | Annual data for 2020–2024, in GWh. The indicator is based on national energy statistics. Availability, observation flags and country-specific values must be checked before use. |
| [Borderstep / Bitkom study (2026)](https://www.borderstep.de/publikation/hintemann-r-hinterholzer-s-san-juan-sosa-d-2026-rechenzentren-in-deutschland-aktuelle-marktentwicklungen-stand-2026-berlin-bitkom/) | Updated estimates, capacity indicators and demand projections for Germany. | The study reports data-centre demand together with smaller IT installations. Its categories and system boundary must be retained when citing or using its figures. |
| [SMARD market data download](https://www.smard.de/en/downloadcenter/download-market-data/) | German electricity-system context: grid load, generation by source, market data and related variables. | Public system-level data, available at several temporal resolutions. SMARD grid load is electricity taken from the grid; it is not a measurement of data-centre demand. Data coverage and resolution vary by variable. |
| [SMARD data-use conditions](https://www.smard.de/en/datennutzung) | Licensing and attribution. | Market data are made available under CC BY 4.0, subject to source attribution and the platform's stated conditions. |
| [International Energy Agency: Energy and AI](https://www.iea.org/reports/energy-and-ai) | International context and scenario assumptions concerning AI, data centres and electricity demand. | Global and regional analysis. Figures will be used with their stated geographic scope, scenario definitions and modelling assumptions. |
| [European Commission JRC](https://joint-research-centre.ec.europa.eu/) | Additional technical and regulatory evidence on data-centre energy performance, where relevant. | Specific reports and indicators will be added to the source register after review. |

### Data categories and interpretation

The analysis will distinguish four types of information:

1. **Observed or officially reported system data:** for example, SMARD electricity-system time series.
2. **Official statistical indicators:** for example, Eurostat's annual data-centre electricity-consumption series. Observation flags and revisions will be retained.
3. **Published estimates:** model-based estimates such as those reported by Borderstep. These will be labelled as estimates and interpreted according to their stated system boundaries.
4. **Scenario outputs:** values calculated in this project from explicit assumptions. They will be labelled as modelled scenarios and they are not measurements or official forecasts.

Annual data-centre estimates will not be treated as hourly measurements. Any conversion to an hourly or quarter-hourly profile will be an explicit modelling step, with the profile assumptions and uncertainty documented.

## Methodological approach

The work will proceed in stages.

### 1. Literature and source review

Review academic and institutional work on data-centre electricity demand, AI workloads, server utilisation, hardware efficiency, cooling, power usage effectiveness (PUE), workload scheduling and electricity-system integration.

For each quantitative source, record its publication date, reference year, geographic coverage, definition of a data centre, inclusion of smaller IT installations, treatment of cloud services, estimation method and forecast assumptions.

### 2. Data audit and historical baseline

Retrieve the relevant Eurostat series and published German estimates. Inspect units, annual coverage, missing values, observation flags, revisions and category definitions. Compare the sources only where their boundaries are sufficiently compatible.

SMARD data will be collected separately to describe the German electricity system. Variable definitions, timestamps, time zones, daylight-saving transitions, temporal resolution and missing intervals will be checked.

### 3. Demand scenarios

Develop a transparent set of demand scenarios using documented assumptions. Candidate drivers include installed IT capacity, utilisation, server efficiency, facility overhead and the composition of workloads.

The baseline and scenario assumptions will be linked to published evidence wherever possible. Sensitivity analysis will identify which assumptions account for the largest differences in projected demand. The scenario design will be revised if the source audit shows that some parameters cannot be supported.

### 4. Temporal representation and system analysis

Where annual demand scenarios are translated into hourly or quarter-hourly profiles, the project will state how the profiles are constructed and what they represent. Alternative profiles may reflect different utilisation patterns and degrees of workload flexibility.

The resulting modelled demand profiles can then be compared with SMARD system data. Potential metrics include changes in grid load, peak demand, residual load and coincidence with renewable generation. Price analysis will be undertaken only after checking whether the data and identification strategy support the intended interpretation.

### 5. Flexibility analysis

The initial evidence review is documented in [Empirical evidence on data-centre workload flexibility](docs/research/workload_flexibility_evidence.md). It distinguishes trace-based evidence on eligible GPU workloads from total facility electricity demand and identifies the remaining German calibration gaps.

The repository includes a constrained workload-shifting model. Its outputs are conditional scenarios because the share of flexible workloads, delay tolerances and receiving headroom are not measured for the German data-centre fleet.

Any optimisation model will state its objective function, constraints, units and assumptions. Results should be interpreted as conditional model outcomes.


## Repository structure

```text
data-center-energy-demand-in-Germany/
├── data/
│   ├── raw/              # Downloaded source data (not committed)
│   ├── interim/          # Intermediate files
│   ├── processed/        # Analysis-ready local data (not committed)
│   └── reference/        # Small, documented reference datasets
├── docs/
│   ├── data_audit/       # Source definitions and data-quality reviews
│   ├── literature/       # Literature and methodology notes
│   ├── modeling/         # Model designs, assumptions and results
│   └── research/         # Consolidated methodology and evidence
├── src/
│   ├── data/             # Retrieval and validation
│   ├── scenarios/        # Baseline scenario calculations
│   └── analysis/         # System, forecasting and optimisation analysis
├── outputs/
│   ├── figures/          # Generated research figures (not committed)
│   └── tables/           # Generated analysis tables (not committed)
├── tests/                # Unit and data-validation tests
├── requirements.txt
└── README.md
```

Large raw datasets and generated outputs are excluded from version control. Retrieval scripts, documented methods, tests and small reference datasets are versioned. The licence for each source dataset must be respected independently of the licence applied to project code.

## Current status

The consolidated [project methodology, results and interpretation](docs/research/project_methodology_and_results.md) provides the current research narrative, reported results, reference scenario and limitations. The [workload-flexibility evidence review](docs/research/workload_flexibility_evidence.md) documents the basis and limits of the operational assumptions.

**Current stage: historical system analysis, day-ahead price forecasting and scenario-based workload optimisation.**

Completed:
- [x] Initial research protocol, source register and scenario-model design.
- [x] Eurostat and SMARD retrieval scripts.
- [x] Initial literature review of the Borderstep modelling approach.
- [x] Server-power interpretation audit.
- [x] Review of the Borderstep 2023 energy balance and model architecture.
- [x] Reference-data CSV for the 2022 aggregate energy balance, with a reconciliation test.
- [x] Initial server-energy calculation utility, explicitly conditional on an annual-average power input.

Completed modelling components:
- [x] SMARD hourly system data validation for 2024–2025, including coverage, units and residual-load checks.
- [x] Annual data-centre demand comparison against German electricity-system totals.
- [x] Hourly price, residual-load and renewable-generation diagnostics.
- [x] Flat and diurnal hourly data-centre demand profiles, with sensitivity analysis.
- [x] Capacity-constrained daily flexibility scenarios.
- [x] Operational day-ahead scheduling prototype with finite workload deadlines and receiving-hour power limits, using published delivery-day prices available before delivery.
- [x] Forecast evaluation code comparing hourly persistence, previous-day same-hour and trailing same-hour mean benchmarks.
- [x] Rolling-origin day-ahead price forecasting experiment with Ridge regression and histogram-based gradient boosting, using a pre-auction information set and 2025 out-of-sample evaluation design.
- [x] Monthly and high-price-hour forecast diagnostics.
- [x] Forecast-driven workload scheduling evaluation against realised prices, with published-price perfect information retained as an ex-post benchmark.
- [x] Sensitivity analysis across four flexibility shares, four receiver-headroom limits and four workload deadlines for all five scheduling strategies.

Remaining research tasks:
- [ ] Strengthen the data-centre demand baseline and reconcile source boundaries.
- [ ] Validate the hourly profile assumptions against facility-level or workload-level evidence.
- [x] Run and interpret the forecast benchmark evaluation on the full SMARD hourly panel.
- [ ] Calibrate operational flexibility, deadline and power-cap parameters using empirical evidence.
- [x] Compare global optimisation with the sequential greedy scheduler on the same scenario grid; retain the global LP as the main optimisation benchmark.
- [ ] Add spatial/network constraints if sufficiently documented regional data become available.

The 2022 aggregate Borderstep balance is recorded as 17.9 TWh total, 11.8 TWh for IT components and 6.1 TWh for facility infrastructure. These are source-reported estimates, not measurements collected by this project. The server-only calculation is not a calibrated estimate and must not be used as one.

Key audit documents:
- [Borderstep 2023 methodology review](docs/data_audit/borderstep_2023_methodology_review.md)
- [Borderstep 2024 server-stock paper review](docs/literature/borderstep_server_stock_2024.md)
- [Server-power interpretation audit](docs/data_audit/server_power_interpretation.md)
- [2022 reference energy balance](data/reference/borderstep_2022_energy_balance.csv)

The hourly data-centre profiles and flexibility results are exploratory scenarios and are not treated as observed demand or calibrated forecasts. The operational schedulers use published day-ahead prices, assumed available before the delivery day. The separate forecast evaluation includes a one-step-ahead benchmark and a rolling-origin ML experiment. The ML experiment forecasts 2025 day-ahead prices from historical prices and calendar features using an assumed 11:00 D-1 issue time. The separate [forecast-driven workload scheduling evaluation](docs/modeling/forecast_driven_workload_scheduling.md) tests whether forecast-based schedules reduce realised price exposure under the moderate reference scenario. The follow-on [scheduling sensitivity analysis](docs/modeling/forecast_driven_workload_scheduling.md#operating-constraint-sensitivity-analysis) tests all five strategies across 64 combinations of flexibility share, receiver headroom and workload deadline. Published prices are retained as an ex-post perfect-information benchmark. The greedy and global linear-programming implementations write separate outputs. The global model maximises modelled day-ahead price-exposure reduction across eligible release-to-receiver assignments subject to release limits, receiver headroom, deadlines and local-day boundaries. Its flexibility, deadline and receiving-capacity parameters are analyst-selected. The moderate profile with 10% flexible share, 10% receiving headroom and a four-hour deadline is the presentation reference scenario, not an empirically calibrated German operating point. Run `python src/analysis/data_centre_operational_flexibility_optimised.py` to generate `outputs/tables/data_centre_operational_flexibility_optimised.csv`.

## References and source links

- Bundesministerium für Wirtschaft und Klimaschutz (2025), *Stand und Entwicklung des Rechenzentrumsstandorts Deutschland*.
- Eurostat, *Data centres' electricity consumption*, dataset code `isoc_env_ict_nrg`; source dataset `nrg_d_serq_n`.
- International Energy Agency (2025), *Energy and AI*.
- Bundesnetzagentur, SMARD electricity market data and data-use documentation.

Full bibliographic details, page references and access dates will be added to the source register as each source is reviewed.


## Machine-learning forecasting experiment

The repository includes a rolling-origin day-ahead price forecasting experiment. It compares historical same-hour benchmarks with Ridge regression and histogram-based gradient boosting. Forecast features use only prices from delivery days before the target day and calendar variables; realised target-day system conditions are excluded. The initial training period is 2024 and the out-of-sample evaluation year is 2025, with monthly model re-estimation.

Run `python src/analysis/day_ahead_price_ml_forecasting.py` to generate hourly forecasts and a metrics summary. The modelling design and information-set assumptions are documented in [the ML forecasting note](docs/modeling/day_ahead_price_ml_forecasting.md). Forecast accuracy is evaluated separately from operational value; forecast-driven scheduling is evaluated against realised prices.


Run the forecast and scheduling experiments in sequence:

```bash
python src/analysis/day_ahead_price_ml_forecasting.py
python src/analysis/forecast_driven_workload_scheduling.py
python src/analysis/forecast_driven_scheduling_sensitivity.py
```

The forecasting script writes full-year, monthly and high-price-hour diagnostics. The reference scheduling script compares four forecast-driven schedules against a published-price perfect-information benchmark. The sensitivity script evaluates all five strategies over the operating-constraint grid using realised 2025 prices.

Generate five reproducible, institutional report-style figures after running the corresponding analysis scripts. The design uses a restrained palette, white backgrounds, direct labels, light gridlines and source notes:

`python src/analysis/generate_research_figures.py`

The script writes figures to `outputs/figures/`: hourly price correlations, prices by residual-load quartile, forecast accuracy, scheduling sensitivity to flexible share, and the price-exposure versus peak-load trade-off.
