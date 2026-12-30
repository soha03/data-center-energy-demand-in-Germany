# Globally optimised operational workload flexibility

## Purpose

This model is a constrained scenario exercise for shifting an aggregate share of synthetic data-centre demand between hours. It replaces sequential greedy allocation with a global linear programme. It is not a measured representation of a German facility or a job-level cloud scheduler.

## Reference scenario and sensitivity analysis

For consistent presentation, use the moderate diurnal profile, 10% flexible share, 10% receiving headroom and four-hour maximum delay as the reference scenario. This is a transparent middle-of-range modelling case, not an empirically calibrated German operating point.

The full sensitivity grid retains:
- flat, moderate and pronounced hourly demand profiles;
- 5%, 10%, 20% and 30% flexible shares;
- 5%, 10%, 20% and 30% receiving headroom;
- 2, 4, 8 and 12-hour maximum delays.

The 30% flexible-share case is an upper stress scenario. No scenario parameter should be described as a measured fleet-wide German value.

## Decision variables and objective

Let x(i,j) be MWh of workload released in hour i and executed in later hour j. A variable exists only if j is within the selected delay window, is on the same local calendar day, and has a strictly lower published day-ahead price.

The objective is to maximise total day-ahead price-exposure reduction:

maximise sum(i,j) [price(i) - price(j)] x(i,j).

## Constraints

For each release hour i, total shifted workload cannot exceed the flexible share of baseline load in that hour:

sum(j) x(i,j) <= flex_share * base_load(i).

For each receiving hour j, incoming workload cannot exceed the selected headroom above its baseline:

sum(i) x(i,j) <= headroom * base_load(j).

All decision variables are non-negative. Work not shifted executes in its release hour, so total annual energy is conserved. The model permits divisible jobs and assumes no workload can cross the local calendar-day boundary.

## Scheduling information

The model uses published delivery-day day-ahead prices, assumed available before the delivery day begins. It is therefore a day-ahead scheduling scenario, not a forecast-based scheduler. The separate forecast evaluation is a one-step-ahead benchmark diagnostic and is not an input to this optimisation.

## Interpretation

The global LP jointly allocates all eligible release-to-receiver assignments to maximise the stated price-exposure reduction. It is a useful benchmark against the sequential greedy scheduler because it optimises all assignments jointly under the same basic release and receiving constraints.

The eligible deferrable-energy denominator is the sum of flexible release-hour demand for release hours with at least one cheaper eligible future hour. It is not total flexible demand. The scheduled share is therefore conditional on price and deadline eligibility.

The load-weighted day-ahead price is an exposure indicator. It is not an estimate of actual operator bill savings, because contracts, hedging, balancing charges, operating costs and price feedback are not represented.

## Run

Install dependencies with `python -m pip install -r requirements.txt`, then run:

```bash
python src/analysis/data_centre_operational_flexibility_optimised.py
```

Output: `outputs/tables/data_centre_operational_flexibility_optimised.csv`.

The solver uses `scipy.optimize.linprog(method="highs")`. The output is separate from the existing greedy-scheduler output so the two methods can be compared without overwriting prior results.

## Limitations

Annual Borderstep demand estimates include smaller IT installations and are allocated to synthetic hourly profiles. Flexible shares, diurnal profiles and receiver headroom are analyst-selected. Jobs are divisible and do not have heterogeneous service-level requirements. The model omits ramping, cooling, storage, network location, workload migration costs, compute-performance penalties, task dependencies and price feedback. Headroom is an assumed per-hour power cap, not a measured site connection or grid constraint. Prices are held fixed. Results are conditional scenario outcomes, not causal market impacts or observed operational flexibility.
