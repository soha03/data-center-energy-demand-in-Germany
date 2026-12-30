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
