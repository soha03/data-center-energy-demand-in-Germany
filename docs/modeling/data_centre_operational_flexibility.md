# Operational workload flexibility

## Purpose
This stage replaces perfect-foresight price sorting with an illustrative operational scheduling model. A share of each hour's synthetic data-centre demand is treated as deferrable work, subject to a finite deadline and receiving-hour power cap.

## Scheduling information
The model uses the published day-ahead price for each delivery hour. For Germany/Luxembourg, the day-ahead auction closes on the preceding day and results are published before delivery. The model therefore assumes an operator schedules the delivery day's flexible workloads after the day-ahead results are available. This is not a forecast and does not use future price observations unavailable at the scheduling decision time. The separate forecast benchmark evaluation is documented in `day_ahead_price_forecast_evaluation.md`.

## Scheduling
Each hour creates a deferrable job equal to the selected share of synthetic baseline load. The job may be moved to a later hour, no more than 2, 4, 8 or 12 hours after release, and within the same local calendar day. Only future hours with a strictly lower published day-ahead price than the release hour are eligible; eligible hours are ranked from lowest to highest price. If no cheaper hour exists within the deadline, the job executes at release. Prices are assumed known before the delivery day begins. Each receiving hour has headroom equal to 5%, 10%, 20% or 30% of its baseline profile load. Work that cannot be accommodated by its deadline executes at release. The model tests flat, moderate and pronounced diurnal profiles and flexible shares of 5%, 10%, 20% and 30%.

## Run and output
Run `python src/analysis/data_centre_operational_flexibility.py`. Output: `outputs/tables/data_centre_operational_flexibility.csv`.

## Limitations
Annual Borderstep estimates include smaller IT installations and are allocated to synthetic hourly profiles. The separate seven-day same-hour forecast benchmark performs poorly relative to hourly persistence in the 2024–2025 backtest; it is not used by this operational scheduler. Jobs are divisible; the model omits ramping costs, minimum service levels, computing-performance penalties, cooling, storage, workload heterogeneity and location-specific network limits. Headroom is an analyst-selected per-hour power cap, not a measured site connection or grid constraint. Prices are held fixed, so the weighted-price metric is exposure, not causal market impact or actual bill savings.
