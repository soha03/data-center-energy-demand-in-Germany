# Borderstep source parameter register

**Source:** *Stand und Entwicklung des Rechenzentrumsstandorts Deutschland*, commissioned by BMWK, 17 January 2025.  
**Relevant section:** Chapter 2, section 2.2.1, printed pages 39–41 (PDF pages 40–42 depending on viewer pagination).  
**Status:** Source extraction; parameters are not yet transferred into the project's own calibrated model.

## 1. Model description reported by the study

The study estimates electricity consumption using the Borderstep model of the German data-centre landscape. The model uses sales volumes for IT hardware, including servers, storage systems and network equipment. Typical service lives and electricity consumption are assigned to different equipment types. The report says its assumptions draw on surveys, market statistics and technical data for sold hardware systems.

The report cites the following earlier methodological work for the Borderstep model:

- Fichter & Hintemann (2014)
- Stobbe et al. (2015)
- Hintemann & Hinterholzer (2023)

The full bibliographic details and model documentation should be retrieved before attempting to reproduce the model.

## 2. Quantitative inputs and benchmarks

| Indicator | Reference year | Reported value | Interpretation / use |
|---|---:|---:|---|
| Servers in Germany | 2010 | 1.9 million | Equipment-stock benchmark |
| Servers in Germany | 2024 | 2.4 million | Equipment-stock benchmark |
| Average server power | 2010 | 223 W | Average across server types, as reported |
| Average server power | 2024 | 443 W | Average across server types, as reported |
| Average PUE | 2010 | 1.80 | Combined data-centre and smaller IT-installation category |
| Average PUE | 2024 | 1.46 | Combined data-centre and smaller IT-installation category |
| Electricity consumption | 2024 | approx. 20 TWh/year | Estimate for data centres and smaller IT installations together |
| Electricity consumption | 2030 | approx. 31 TWh/year | Published projection for the same combined category |
| PUE with EnEfG projection | 2030 | 1.25 | Current report projection |
| PUE without EnEfG counterfactual | 2030 | 1.35 | Counterfactual assumption in the report |
| EnEfG-associated demand difference | 2030 | 2.5 TWh/year lower | Report's estimated difference between policy and counterfactual cases |

These are source-reported estimates and assumptions. They are not measurements collected by this project.

## 3. Interpretation and limitations

1. **System boundary:** the headline Borderstep electricity values cover data centres and smaller IT installations together. They cannot be treated as equivalent to Eurostat's data-centre activity series without a reconciliation.
2. **Equipment power:** average server power increased from 223 W to 443 W between 2010 and 2024. The report does not imply that this alone determines total electricity demand; equipment stock, operating lifetime, utilisation and facility overhead also matter.
3. **PUE:** the reported average improved from 1.80 to 1.46. The report attributes the projected improvement to efficiency developments and the EnEfG framework, including effects on new colocation and existing facilities.
4. **Capacity assumption:** the EnEfG counterfactual assumes that the law does not alter data-centre siting intentions or the development of data-centre capacity. This is a simplifying assumption, not an observed outcome.
5. **Forecast uncertainty:** the report explicitly describes the consumption figures as estimates because the model relies on numerous assumptions. It identifies substantial uncertainty in projections beyond 2030, including AI technology, data-centre concepts, investment decisions, chip technology and electricity connection capacity.

## 4. Implications for this project

The report provides a useful benchmark and a description of a bottom-up modelling approach. It does not provide enough information in the reviewed pages to reproduce the full model. In particular, the reviewed text does not provide a complete annual equipment-stock series, equipment-specific power curves, utilisation rates, retirement schedules or the full calculation procedure.

The project should therefore:

- Keep the 20 TWh (2024) and 31 TWh (2030) figures as a separate broad-boundary benchmark.
- Use the server-stock, average-power and PUE figures as source parameters for interpretation and sensitivity design, not as a complete input set for a replicated model.
- Retrieve and review the underlying Borderstep publications before deciding whether a faithful bottom-up replication is feasible.
- Build the project's own scenario model only from parameters with explicit definitions, units, years and source references.
- Avoid using the 31 TWh benchmark as the central scenario for the narrower Eurostat category without a documented boundary adjustment.

## 5. Immediate research tasks

1. Obtain the cited Borderstep methodological publications and identify which describe the current model structure.
2. Extract any available annual IT capacity, server stock, equipment lifetime and utilisation assumptions.
3. Determine whether the report's PUE assumptions can be separated by facility type or vintage.
4. Create an evidence-based parameter table before selecting scenario values.

## Source location

BMWK-commissioned report, Chapter 2, section 2.2.1, printed pages 39–41. The model description, server counts, average server power and PUE values are on page 40. The EnEfG PUE counterfactual and its capacity assumption are on page 41.


## 6. Additional 2022 benchmark from the Borderstep 2023 report

A review of *Rechenzentren 2022* adds an aggregate energy balance for 2022:

| Indicator | 2022 value | Population / definition |
|---|---:|---|
| Total electricity | 17.9 TWh | Data centres and smaller IT installations |
| IT components | 11.8 TWh | Servers, storage and network |
| Facility infrastructure | 6.1 TWh | Cooling, UPS and other infrastructure |
| Average PUE | 1.52 | Data centres and smaller IT installations |
| Average PUE | 1.55 | Data centres above 40 kW IT connection capacity |

The energy balance reconciles at the reported precision: 11.8 + 6.1 = 17.9 TWh. The implied PUE from the rounded totals is 1.517, consistent with 1.52.

**Do not use 1.52 and 1.55 interchangeably.** The populations differ. The Bitkom 2023 study defines a data centre threshold of at least 10 racks or more than 40 kW IT connection capacity, while the combined energy analysis also includes smaller IT installations.

## 7. Additional methodological evidence

The 2023 report describes an annually updated structural model that tracks size classes, server performance classes, storage and network systems, cloud/edge/traditional categories, server age and operating states, and facility infrastructure.

The Bitkom 2023 update reports that maximum device power assumptions are used to estimate installed IT connection capacity from equipment quantities. This is a capacity estimate, not annual electricity. Annual energy needs annual-average power or a documented operating-state/load-factor model.

The 2023 update used purchased server-sales data, literature review, an online expert survey (54 respondents, including 35 operators), the Borderstep model, market information from Techconsult, IDC and EITO, and scientific literature/manufacturer information.

See [Borderstep 2023 methodology review](borderstep_2023_methodology_review.md) for detailed scope, evidence and model implications.
