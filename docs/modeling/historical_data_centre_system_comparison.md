# Historical data-centre demand and electricity-system comparison

## Purpose

This analysis compares published German data-centre electricity-demand estimates with observed annual electricity-system totals retrieved from SMARD. It provides a scale comparison, not a causal estimate of data-centre effects on prices or residual load.

## Historical comparison

The 2024 and 2025 data-centre demand values used here are 20.0 TWh and 21.3 TWh, respectively, from the Bitkom/Borderstep 2025 report. They cover data centres and smaller IT installations together. SMARD grid load is total German system load. The populations are therefore not identical, and the resulting shares must be interpreted as approximate scale indicators.

SMARD annual totals supplied by the local retrieval and validation run:

| Indicator | 2024 | 2025 |
|---|---:|---:|
| Grid load | 465.503 TWh | 465.818 TWh |
| Offshore wind | 25.667 TWh | 26.195 TWh |
| Onshore wind | 112.560 TWh | 106.768 TWh |
| Solar | 63.148 TWh | 73.784 TWh |
| Residual load | 264.127 TWh | 259.071 TWh |
| Mean day-ahead price | 78.512 EUR/MWh | 89.322 EUR/MWh |

The analysis script calculates the data-centre-demand-to-grid-load ratio and the combined wind-and-solar generation share. It preserves the annual price mean as descriptive context only.

## Forward scenario anchors

The 2026 Bitkom/Borderstep study reports 23.2 TWh for 2026, with scenario anchors of 35 TWh (trend) and 38 TWh (accelerated expansion) in 2030, and 56 TWh (trend) and 69 TWh (accelerated expansion) in 2035.

No future German grid-load forecast is included in this project at this stage. The script therefore reports future data-centre demand anchors but deliberately does not calculate future grid-load shares.

## Interpretation limits

1. Borderstep's data-centre-plus-smaller-IT population does not exactly match the SMARD system boundary.
2. Annual totals cannot establish hourly coincidence between data-centre demand and renewable generation.
3. Annual mean electricity prices cannot identify a causal data-centre price effect.
4. Future demand anchors are published scenarios, not observed values. No future grid-load denominator is supplied.
5. The comparison does not imply that all Borderstep demand is incremental to the SMARD grid-load series; it is a component-scale comparison.

## Reproducibility

After running the SMARD retrieval and validation scripts, execute:

`python src/analysis/system_comparison.py`

The script writes:
- `outputs/tables/historical_data_centre_system_comparison.csv`
- `outputs/tables/future_data_centre_scenario_scale.csv`
