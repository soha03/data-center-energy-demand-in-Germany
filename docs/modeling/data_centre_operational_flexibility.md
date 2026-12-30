# Operational workload flexibility

## Purpose
This stage replaces perfect-foresight price sorting with an illustrative operational scheduling model. A share of each hour's synthetic data-centre demand is treated as deferrable work, subject to a finite deadline and receiving-hour power cap.

## Forecast
The forecast for each local clock hour is the mean day-ahead price observed at that same hour over the preceding seven days. The current observation is added to history only after its forecast is calculated. The first seven observations for each hour have no forecast and are not treated as flexible. This is a simple benchmark, not a production-quality price forecast.

## Scheduling
Each hour creates a deferrable job equal to the selected share of synthetic baseline load. The job may be moved to a later hour, no more than 2, 4, 8 or 12 hours after release, and within the same local calendar day. Candidate hours are ranked by forecast price. Each receiving hour has headroom equal to 5%, 10%, 20% or 30% of its baseline profile load. Work that cannot be accommodated by its deadline executes at release. The model tests flat, moderate and pronounced diurnal profiles and flexible shares of 5%, 10%, 20% and 30%.

## Run and output
Run `python src/analysis/data_centre_operational_flexibility.py`. Output: `outputs/tables/data_centre_operational_flexibility.csv`.

## Limitations
Annual Borderstep estimates include smaller IT installations and are allocated to synthetic hourly profiles. The seven-day same-hour forecast is deliberately simple and may perform poorly during price-regime changes. Jobs are divisible; the model omits ramping costs, minimum service levels, computing-performance penalties, cooling, storage, workload heterogeneity and location-specific network limits. Headroom is an analyst-selected per-hour power cap, not a measured site connection or grid constraint. Prices are held fixed, so the weighted-price metric is exposure, not causal market impact or actual bill savings.
