# Globally optimised operational workload flexibility

## Purpose
This model replaces sequential greedy allocation with a global linear programme. It jointly allocates all eligible flexible workload across the year, subject to release-hour workload limits, receiving-hour headroom, deadlines and local-day boundaries.

## Decision variables and objective
Let x(i,j) be MWh of workload released in hour i and executed in later hour j. A variable exists only if j is within the selected delay window, is on the same local calendar day, and has a strictly lower published day-ahead price.

The objective is to maximise total day-ahead cost reduction:

maximise sum(i,j) [price(i) - price(j)] x(i,j).

## Constraints
For each release hour i, total shifted workload cannot exceed the flexible share of baseline load in that hour:

sum(j) x(i,j) <= flex_share * base_load(i).

For each receiving hour j, incoming workload cannot exceed the selected headroom above its baseline:

sum(i) x(i,j) <= headroom * base_load(j).

All decision variables are non-negative. Work not shifted executes in its release hour, so total annual energy is conserved. The model permits divisible jobs and assumes no workload can cross the local calendar-day boundary.

## Interpretation
This is a global allocation benchmark under perfect knowledge of published delivery-day prices. It should weakly dominate a feasible greedy allocation on the stated price objective because it optimises all release-to-receiver assignments jointly. It is not a forecast and does not model price feedback from the additional demand.

The eligible deferrable-energy denominator is the sum of flexible release-hour demand for release hours with at least one cheaper eligible future hour. It is not total flexible demand. The scheduled share is therefore conditional on price and deadline eligibility.

## Run
Install dependencies with `python -m pip install -r requirements.txt`, then run:

```bash
python src/analysis/data_centre_operational_flexibility_optimised.py
```

Output: `outputs/tables/data_centre_operational_flexibility_optimised.csv`.

The solver uses `scipy.optimize.linprog(method="highs")`. The output is separate from the existing greedy-scheduler output so the two methods can be compared without overwriting prior results.

## Limitations
Annual Borderstep demand estimates include smaller IT installations and are allocated to synthetic hourly profiles. Flexible shares, diurnal profiles and receiver headroom are analyst-selected. Jobs are divisible and do not have heterogeneous service-level requirements. The model omits ramping, cooling, storage, network location, workload migration costs, compute-performance penalties and price feedback. Prices are held fixed; the objective measures exposure to historical day-ahead prices, not causal market impact or actual bill savings. The model assumes the published delivery-day price vector is available before delivery starts.
