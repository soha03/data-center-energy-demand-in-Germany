# Initial data audit

**Date:** 30 December 2026  
**Sources reviewed:** Eurostat workbook `isoc_env_ict_nrg_page_spreadsheet.xlsx`; BMWK report *Stand und Entwicklung des Rechenzentrumsstandorts Deutschland* (17 January 2025).

## 1. Eurostat workbook

The workbook contains four sheets: `Summary`, `Structure`, `Data` and `Flags`.

The selected dimensions are:

- Frequency: annual.
- Reporting country: Germany.
- Energy product: electricity.
- Activity: data-centre activities.
- Years: 2020–2024.
- Table unit: GWh.
- Extraction timestamp: 30 December 2026, 20:23:58.
- Dataset last updated: 27 July 2026, 11:00.

### Values in the Data sheet

| Year | Value (GWh) | Value (TWh) | Status in workbook |
|---:|---:|---:|---|
| 2020 | : | — | Not available |
| 2021 | : | — | Not available |
| 2022 | 17,900 | 17.9 | Numeric value |
| 2023 | 18,000 | 18.0 | Numeric value |
| 2024 | 20,000 | 20.0 | Numeric value |

The Flags sheet contains no observation flags for the German row. The special value `:` is defined in the workbook as “not available”.

### Unit metadata issue

The Summary sheet's narrative description says that the indicator is expressed in terajoules (TJ). However, the Structure and Data sheets identify the selected unit as gigawatt-hours (GWh), and the numeric values are presented under that unit.

This discrepancy must be checked against the current Eurostat dataset metadata or source dataset before the values are used in calculations. The values above are transcribed as displayed in the Data sheet; no unit conversion has been applied.

### Initial interpretation

The workbook provides three numeric annual observations for Germany, covering 2022–2024. It does not provide a complete 2020–2024 series. Three observations are insufficient for a meaningful time-series trend model or independent forecast. They can support a short descriptive comparison once the unit metadata issue is resolved.

The values should remain separate from the Borderstep series until their definitions and coverage are reconciled.

## 2. BMWK report: scope and modelling method

The report was commissioned by the German Federal Ministry for Economic Affairs and Climate Action and dated 17 January 2025. Chapter 2, section 2.2.1, describes the electricity-consumption estimate.

The report's Borderstep model is based on sales of IT hardware, including:

- Servers.
- Storage systems.
- Network equipment.

For different equipment types, the model assigns typical operating lifetimes and electricity consumption. The report states that the assumptions draw on surveys, available market statistics and technical data for sold hardware systems.

The report gives the following examples for the German data-centre landscape:

| Indicator | 2010 | 2024 |
|---|---:|---:|
| Total number of servers | 1.9 million | 2.4 million |
| Average power consumption per server | 223 W | 443 W |
| Average PUE | 1.80 | 1.46 |

These are figures reported by the study. They are not direct observations collected by this project.

The study estimates electricity consumption for data centres and smaller IT installations together. It reports approximately 20 TWh in 2024 and projects approximately 31 TWh in 2030. The report explicitly characterises its consumption figures as estimates because the model depends on multiple assumptions and actual consumption may differ.

## 3. Forecast assumptions in the report

The report attributes its 2030 demand estimate to projections of hardware sales and expansion of data-centre capacity. It also estimates the effect of the German Energy Efficiency Act (EnEfG).

For the EnEfG comparison, the report assumes that average PUE improves from 1.46 in 2024 to 1.25 in 2030 under the current projection. In the counterfactual without the law, it assumes an improvement only to 1.35. Under these assumptions, the report estimates 2030 electricity demand to be 2.5 TWh lower with the law than without it.

The report also states that the assumed introduction of the law does not change planned data-centre location decisions or the development of data-centre capacity. This is a simplifying assumption and should be recorded if the estimate is used as a benchmark.

## 4. Issues to resolve

1. **Eurostat unit:** Resolve the conflict between the Summary description (TJ) and the table unit (GWh).
2. **Statistical boundary:** Establish the precise coverage of Eurostat's “data centres activities” indicator and compare it with the Borderstep report's combined category of data centres and smaller IT installations.
3. **Observation coverage:** Confirm why Germany has no values for 2020 and 2021 in this extract.
4. **Model transparency:** Identify the underlying Borderstep publications cited in footnote 5 and assess whether their parameter definitions and calculation steps are available.
5. **AI-specific demand:** The report discusses AI as a driver of demand, but the headline electricity-consumption series is not an independently measured AI electricity series. AI-related demand must therefore be represented through documented scenarios or additional evidence.
6. **Temporal resolution:** Neither the Eurostat annual values nor the report's national annual estimates provide measured hourly data-centre load profiles.

## 5. Immediate next steps

- Verify the Eurostat unit against the official dataset metadata.
- Review the report's underlying Borderstep references and relevant capacity tables.
- Build a clean source-data table that preserves original values, units, missing-value codes and source labels.
- Keep the Eurostat and Borderstep series separate until their system boundaries have been assessed.
- Begin SMARD data collection only after the annual demand baseline and its definitions are documented.
