# Demand scenario model: design specification

**Project:** Data Centre Energy Demand in Germany  
**Version:** 0.1  
**Status:** Model specification; numerical scenario parameters not yet calibrated

## 1. Purpose

This document specifies a transparent annual electricity-demand scenario model for Germany through 2030. The model will quantify conditional demand paths and their sensitivity to assumptions. It will not present scenario outputs as official forecasts.

The model will maintain separate statistical boundaries:

1. **Data-centre activity boundary:** Eurostat dataset nrg_d_serq_n, with three available German observations for 2022–2024 in the retrieved series.
2. **Broader digital-infrastructure boundary:** Borderstep/BMWK estimates for data centres and smaller IT installations together.

The two series must not be joined or treated as interchangeable without a documented reconciliation.

## 2. Baseline treatment

### 2.1 Eurostat series

The retrieved values are 17.9 TWh (2022), 18.0 TWh (2023) and 20.0 TWh (2024). The 2020 and 2021 observations are unavailable.

These observations will be retained as reported. They provide a short descriptive baseline only. They are insufficient to estimate a reliable time-series trend.

Before using them in calculations, confirm the unit against the live Eurostat metadata and document the statistical coverage of the DATAC activity category.

### 2.2 Borderstep/BMWK benchmark

The 2025 BMWK-commissioned report gives an estimated 2024 electricity consumption of approximately 20 TWh and a 2030 projection of approximately 31 TWh for data centres and smaller IT installations together.

This is a separate, broader system boundary. The 31 TWh value will be retained as a published benchmark, not automatically used as the central scenario for the Eurostat category.

The report's model uses hardware sales, equipment lifetimes and electricity consumption assumptions for servers, storage and network equipment. Its PUE assumptions and policy comparison can inform sensitivity analysis, with the original definitions retained.

## 3. Proposed model structure

The preferred model is a bottom-up annual demand decomposition, subject to availability of defensible input data:

E_facility,t = C_IT,t × u_t × p_IT,t × H_t × PUE_t

where:

- E_facility,t: annual facility electricity consumption (MWh/year);
- C_IT,t: installed IT capacity (MW);
- u_t: average utilisation (dimensionless);
- p_IT,t: adjustment factor for average IT power relative to rated capacity (dimensionless; definition to be fixed from source data);
- H_t: actual hours in year t, accounting for leap years;
- PUE_t: power usage effectiveness.

This formulation will only be implemented once the capacity and utilisation variables are defined consistently. If the available sources report equipment stock and average power per server instead of installed IT capacity, an equipment-stock formulation will be specified and documented.

A simpler growth-rate model may be used as a transparent sensitivity benchmark:

E_t = E_(t-1) × (1 + g_s)

where g_s is the annual growth assumption for scenario s. The growth rates will be selected from published evidence or labelled explicitly as analyst-selected sensitivity parameters. They will not be fitted to the three Eurostat observations.

## 4. Scenario definitions

The project will initially consider three conditional scenarios:

- **Low-growth:** slower expansion of installed IT capacity and/or stronger improvements in energy efficiency.
- **Central:** continuation of a documented reference pathway from an appropriate published source.
- **High-growth:** faster capacity expansion, potentially reflecting greater AI-related computing demand, with efficiency assumptions stated separately.

Each scenario must specify, for every year:

- Capacity or equipment-stock assumption.
- Utilisation assumption.
- IT equipment efficiency assumption.
- PUE / facility overhead assumption.
- Workload composition assumption, if quantified.
- Evidence source and page/table reference.
- Whether the value is observed, reported, estimated or analyst-selected.

AI demand will not be added as an arbitrary percentage on top of total data-centre demand. It will be represented only where a source provides a defensible workload or capacity pathway, or through clearly labelled sensitivity parameters.

## 5. Sensitivity analysis

Sensitivity analysis will examine the effect of changing one parameter at a time before combining uncertainties. Priority parameters are:

1. Installed capacity growth.
2. Average utilisation.
3. IT equipment electricity intensity / efficiency.
4. PUE.
5. The share and growth of AI-related workloads, where evidence supports a distinct parameter.

The analysis will report parameter ranges, their evidence basis and the resulting demand range. Uncertainty in the baseline and differences in statistical boundary will be reported separately from scenario uncertainty.

## 6. Connection to electricity-system data

Annual scenario totals may later be converted into hourly or quarter-hourly profiles. Temporal disaggregation will preserve annual energy totals and will be labelled as simulated.

SMARD grid load and generation data will be used as system context. They do not identify data-centre consumption. Any comparison between simulated data-centre profiles and SMARD data will state the assumed profile and will avoid treating system-level correlations as causal effects.

## 7. Implementation sequence

1. Verify Eurostat units and category definitions.
2. Extract the Borderstep model inputs, definitions and relevant tables from the BMWK report. The 443 W average server-power figure is not yet defined sufficiently to support annual-energy calculations; see [server power interpretation audit](data_audit/server_power_interpretation.md).
3. Identify the report's underlying references and assess their accessibility.
4. Build a parameter register with units, definitions, source references and evidence status. Do not treat rated, maximum, operational and annual-average power as interchangeable.
5. Choose a consistent model formulation based on available inputs.
6. Set scenario parameters and justify each value.
7. Implement calculations with unit tests and annual-energy checks.
8. Compare scenario outputs with the published Borderstep benchmark while retaining its broader system boundary.

No numerical low-, central- or high-growth parameter values are set in this specification. They will be selected after the source review.
