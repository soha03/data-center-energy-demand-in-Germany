# Capacity-constrained flexibility scenarios

## Motivation

The unconstrained flexibility model moves a selected share of load from each day's six highest-price hours to its six lowest-price hours. It can concentrate shifted demand without a receiving-capacity limit. This stage introduces a simple constraint to quantify how much shifting can be accommodated without raising receiving-hour demand beyond a specified percentage of the original diurnal profile.

## Design

The analysis uses the same annual demand totals and three diurnal patterns as the prior sensitivity analysis. It tests requested flexible shares of 5%, 10%, 20% and 30% of donor-hour load, and receiver headroom limits of 5%, 10%, 20% and 30% above the original profile in each receiving hour.

For each complete local calendar day:
1. Rank the six highest-price hours as donor hours and the six lowest-price hours as receiving hours.
2. Calculate the requested shift as the selected share of donor-hour load.
3. Calculate total receiving-hour headroom under the selected cap.
4. Move the smaller of requested shift and available headroom.
5. Reduce donor load proportionally and allocate moved energy across receiving hours without exceeding each cap.
6. Leave any unaccommodated requested shift in donor hours.

23-hour and 25-hour daylight-saving transition days are not shifted.

## Outputs

Run:

`python src/analysis/data_centre_flexibility_capacity_constraints.py`

The output is `outputs/tables/data_centre_flexibility_capacity_constraints.csv`.

The table includes requested and actually shifted energy, the share of the requested shift achieved, load-weighted day-ahead price, top-decile price-hour energy share, maximum hourly load and load factor.

## Limitations

The receiving-hour cap is an illustrative system constraint, not a measured data-centre connection limit or local distribution-network constraint. Price selection assumes perfect foresight of same-day prices. Market prices are held fixed after shifting. The model does not include workload deadlines, ramp rates, minimum service levels, energy losses, cooling constraints, or location-specific grid congestion. Results are conditional scenario comparisons, not evidence of actual flexibility or causal price effects.
