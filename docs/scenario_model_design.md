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

Two alternative formulations are possible. They must not be mixed without a clear mapping between their inputs.

### 3.1 Equipment-stock formulation

If equipment counts and annual-average power by equipment class and age are available:

\[
E_{IT,t} = \sum_{k}\sum_{a} N_{k,a,t}\,P^{avg}_{k,a,t}\,H_t
\]

where:
- \(k\): equipment class (server, storage, network, etc.);
- \(a\): equipment age or vintage;
- \(N_{k,a,t}\): number of units of class \(k\) and age \(a\) operating in year \(t\);
- \(P^{avg}_{k,a,t}\): annual-average power per unit in watts;
- \(H_t\): hours in the year.

The result is converted from Wh to TWh. If power data are rated or maximum power rather than annual-average power, a separately documented operating-state/load-factor model is required before calculating energy.

Equipment stocks can be reconstructed from shipments and survival assumptions:

\[
N_{k,a,t}=Shipments_{k,t-a}\times Survival_k(a)
\]

This cohort approach requires shipment data and defensible class-specific survival assumptions. The Borderstep 2024 paper provides a useful global server-stock method, but does not supply the German equipment-class shipment series needed to implement this equation directly.

### 3.2 Installed-capacity formulation

If the available input is installed maximum IT connection capacity in MW, annual IT electricity can be approximated as:

\[
E_{IT,t}=C^{max}_{IT,t}\times LF_t\times H_t
\]

where \(LF_t\) is the annual-average load factor relative to the defined maximum IT capacity. If capacity and load factor are already reported as an annual-average MW value, do not apply a second utilisation adjustment.

Facility electricity is then:

\[
E_{facility,t}=E_{IT,t}\times PUE_t
\]

PUE applies to the complete IT load, not to the server component alone. The capacity-based equation should only be used if the capacity measure and load factor refer to the same population and boundary.

### 3.3 Avoiding double counting

The previous draft used separate utilisation and power-adjustment factors without a sufficiently clear distinction. That risks applying two adjustments to the same rated-to-average power conversion. The revised design uses one load factor unless the two factors are explicitly defined as independent and empirically supported.

The equipment-stock and capacity formulations are alternative ways to estimate IT energy. They should be cross-checked where possible, not added together.

A simpler growth-rate model may be used as a transparent sensitivity benchmark:

\[
E_t = E_{t-1}\times(1+g_s)
\]

where \(g_s\) is the annual growth assumption for scenario \(s\). The growth rates will be selected from published evidence or labelled explicitly as analyst-selected sensitivity parameters. They will not be fitted to the three Eurostat observations.

## 4. Scenario definitions

The project will initially consider three conditional scenarios:

- **Low-growth:** slower expansion of installed IT capacity and/or stronger improvements in energy efficiency.
- **Central:** continuation of a documented reference pathway from an appropriate published source.
- **High-growth:** faster capacity expansion, potentially reflecting greater AI-related computing demand, with efficiency assumptions stated separately.

Each scenario must specify, for every year:

- Capacity or equipment-stock assumption.
- One clearly defined annual-average load factor, if using installed capacity.
- IT equipment power or efficiency assumption, if using equipment stocks.
- PUE / facility overhead assumption, applied to complete IT energy.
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
3. Review the [Borderstep 2024 server-stock paper](literature/borderstep_server_stock_2024.md), which documents shipment-based stock estimation and useful-life uncertainty.
3. Identify the report's underlying references and assess their accessibility.
4. Build a parameter register with units, definitions, source references and evidence status. Do not treat rated, maximum, operational and annual-average power as interchangeable.
5. Choose a consistent model formulation based on available inputs.
6. Set scenario parameters and justify each value.
7. Implement calculations with unit tests and annual-energy checks.
8. Compare scenario outputs with the published Borderstep benchmark while retaining its broader system boundary.

No numerical low-, central- or high-growth parameter values are set in this specification. They will be selected after the source review.
