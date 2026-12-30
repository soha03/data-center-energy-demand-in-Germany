# Research protocol

**Project:** Data Centre Energy Demand in Germany  
**Version:** 0.1  
**Status:** Initial protocol, subject to revision after the source audit

## 1. Research objective

The project will investigate the development of electricity demand associated with data centres in Germany and examine how alternative demand trajectories could affect the operation of the electricity system.

The analysis will focus on the electricity requirements of digital infrastructure, including the possible expansion of AI-related computing. The available evidence will be assessed to determine what can be quantified reliably at national and system level.

## 2. Research questions

1. What do official statistics and published bottom-up estimates indicate about the historical development of data-centre electricity consumption in Germany?
2. Which factors drive the estimates and projections, including IT capacity, server deployment, utilisation, equipment efficiency and facility overhead?
3. How do alternative data-centre demand scenarios affect aggregate load and residual load in Germany?
4. How dependent are system-level results on assumptions about hourly demand profiles?
5. What changes in system outcomes arise under explicitly specified workload-flexibility assumptions?

The fifth question is conditional on finding defensible evidence for the operational flexibility of data-centre workloads.

## 3. Unit of analysis and system boundary

The principal geographical unit is Germany. The study distinguishes:

- Electricity consumption attributed to data-centre activities in official statistics.
- Broader estimates that combine data centres with smaller IT installations.
- Public-grid electricity-system variables.
- Modelled demand profiles and scenario outputs constructed for this project.

These categories will not be merged unless a documented reconciliation method is available. The project will also distinguish IT electricity demand from total facility electricity demand where a source provides that separation.

## 4. Empirical design

### 4.1 Historical demand baseline

The first empirical task is to retrieve and inspect Eurostat's annual data-centre electricity-consumption series for Germany. The series will be checked for missing values, estimated or confidential observations, revisions, definitions and coverage.

The German government-commissioned Borderstep study will be reviewed independently. Its estimates for data centres and smaller IT installations will be recorded under the report's combined definition. The source's bottom-up modelling assumptions will be extracted and evaluated.

A comparison between the sources will be made only after assessing their category definitions and system boundaries.

### 4.2 Electricity-system baseline

SMARD data will be used to characterise the German public electricity system. The first extraction should be deliberately small and include a limited period for the following candidate variables:

- Actual electricity consumption / grid load.
- Generation from wind and solar.
- Other generation categories where relevant to residual-load construction.
- Day-ahead prices, subject to a separate definition and quality check.

Each variable will have a data dictionary entry. The entry will specify its source, unit, frequency, geographical area, timestamp convention, definition and known limitations.

### 4.3 Demand scenario model

The scenario model will be developed after the historical baseline and source review. It may represent annual demand using a transparent decomposition of:

- Installed IT capacity or equipment stock.
- Average utilisation.
- Electricity consumption per unit of IT capacity.
- Facility overhead, including PUE where the source provides it.
- Technology and workload composition where supported by evidence.

The exact functional form and parameters remain open pending source review. Assumptions will be traceable to published material or explicitly labelled as analyst-selected sensitivity parameters.

Scenarios will be presented as conditional trajectories. No scenario will be described as a forecast unless its construction and evidential basis justify that term.

### 4.4 Temporal load representation

Annual demand figures do not identify the timing of electricity consumption. To assess system effects, the project may construct hourly or quarter-hourly load profiles.

Any temporal disaggregation will be documented as a modelling assumption. Candidate profiles may include a relatively flat load, utilisation-driven profiles and profiles with a specified flexible component. The model will preserve annual energy totals when converting annual demand to interval demand.

The project will assess whether available evidence supports the chosen profile shapes and will test alternative profiles in sensitivity analysis.

### 4.5 System impact measures

Subject to data availability and sound definitions, the analysis may examine:

- Annual electricity demand relative to the system baseline.
- Peak grid load and changes in peak timing.
- Residual load, calculated with a clearly stated generation boundary.
- Coincidence between modelled data-centre load and wind/solar generation.
- Descriptive relationships with day-ahead prices.

Price correlations will be interpreted descriptively unless an identification strategy supports causal claims.

### 4.6 Flexibility extension

A possible optimisation extension will represent a shiftable share of digital workloads subject to energy conservation, time windows, service-delay constraints and operational limits. These parameters require literature support or explicit scenario treatment.

The optimisation formulation will be published only after the relevant workload assumptions are made clear. The project will not treat the full data-centre load as shiftable.

## 5. Validation and uncertainty

The codebase will include checks for:

- Unit consistency and valid conversions.
- Duplicate or missing time intervals.
- Daylight-saving transitions and time-zone handling.
- Negative or implausible values.
- Annual energy preservation after temporal disaggregation.
- Consistency between calculated aggregates and source totals.
- Sensitivity to uncertain parameters and alternative profile shapes.

Where independent benchmarks are available, model outputs will be compared against them. Differences will be explained rather than calibrated away without justification.

## 6. Reporting standards

Every output will identify:

- The source and data vintage.
- The period and geographical coverage.
- Whether values are observed, officially reported, estimated, projected or modelled.
- The unit and temporal resolution.
- Any transformations and assumptions.
- Relevant limitations and uncertainty.

Figures will use labels that preserve these distinctions. Tables will include source notes. Reproducible scripts will generate analysis outputs from documented inputs.

## 7. Immediate work sequence

1. Complete the source register and extract the original definitions.
2. Retrieve the Eurostat German annual series and inspect its observation flags.
3. Extract the methodological assumptions and relevant tables from the Borderstep report.
4. Download a short SMARD sample and validate its structure.
5. Write data dictionaries and validation tests.
6. Construct the historical baseline.
7. Only then specify the scenario model and temporal load profiles.
