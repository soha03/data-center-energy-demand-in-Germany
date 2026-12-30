# First baseline calculations

**Status:** Initial descriptive calculations, not a calibrated demand model.

## Data structure

The source observations are recorded in [germany_baseline_observations.csv](../../data/reference/germany_baseline_observations.csv). Each record retains its source, year, indicator, unit, population boundary and evidence status. Published estimates and projections are not relabelled as measured data.

## Calculations implemented

The script [baseline_analysis.py](../../src/scenarios/baseline_analysis.py) performs two limited calculations:

1. Same-year descriptive comparisons between the Eurostat data-centre activity series and the broader Borderstep estimates for 2022 and 2024. The difference is not interpreted as an undercount or measurement error because the populations and reporting boundaries are not established as equivalent.
2. Reconciliation of the 2022 Borderstep energy balance: 11.8 TWh of IT electricity plus 6.1 TWh of facility infrastructure equals 17.9 TWh total. The implied PUE is 17.9 / 11.8 = 1.517, consistent with the reported rounded PUE of 1.52.

## What the initial calculations show

The 2022 same-year values are both 17.9 TWh after unit conversion. This numerical agreement does not prove that the two sources measure the same population. In 2024, the recorded Eurostat value and the approximate Borderstep estimate are both 20 TWh, again without proving boundary equivalence.

The Borderstep energy balance is internally consistent at the reported precision. This is a useful check on the source transcription, not an independent validation of the underlying estimate.

## What is not calculated yet

- No annual growth rate is estimated from the short Eurostat series.
- No annual server energy is calculated from the 443 W figure because its power definition is unclear.
- No facility demand is inferred from server-only electricity.
- No low, central or high scenario is calibrated.
- No data-centre hourly profile is inferred from SMARD grid load.

## Reproduction

From the repository root:

```bash
python -m src.scenarios.baseline_analysis
python -m pytest -q
```

The script writes outputs/tables/baseline_comparison.csv.
