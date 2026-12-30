# Data source register

**Project:** Data Centre Energy Demand in Germany  
**Register status:** Initial source screening, 30 December 2026

This register records what each source can support and the checks required before it enters the analysis. It is intentionally conservative: data with different statistical boundaries must remain separate until comparability has been established.

## 1. Eurostat: data-centre electricity consumption

- **Dataset:** [Data centres' electricity consumption](https://ec.europa.eu/eurostat/databrowser/view/isoc_env_ict_nrg/default/table)
- **Online code:** `isoc_env_ict_nrg`
- **Underlying source dataset:** `nrg_d_serq_n`
- **Indicator:** Final energy electricity consumption of data-centre activities.
- **Coverage shown by the dataset page:** Annual, 2020–2024.
- **Unit displayed in the table:** GWh.
- **Collection basis:** Data supplied by national authorities responsible for energy statistics.
- **Relevant classification:** NACE Rev. 2, data-centre activities.
- **Flags:** The dataset includes unavailable values, estimated observations (`e`) and confidential values (`C`).

### Checks before analysis

1. Retrieve the full Germany series, preserving observation flags.
2. Check missing or confidential years and whether 2024 is reported or estimated.
3. Inspect the underlying `nrg_d_serq_n` dimensions and metadata.
4. Record the statistical definition and any revisions.
5. Convert units only in a documented processing step.

**Interpretation:** This is the primary official statistical series identified so far for annual data-centre electricity consumption. It should not be assumed to cover every small or embedded IT installation.

## 2. German data-centre landscape study (2025)

- **Report:** *Stand und Entwicklung des Rechenzentrumsstandorts Deutschland*.
- **Commissioning institution:** German Federal Ministry for Economic Affairs and Climate Action (BMWK).
- **Date:** 17 January 2025.
- **URL:** [Report PDF](https://www.bundeswirtschaftsministerium.de/Redaktion/DE/Publikationen/Technologie/stand-und-entwicklung-des-rechenzentrumsstandorts-deutschland.pdf?__blob=publicationFile&v=10)
- **Relevant material:** Chapter 2, especially the modelling description and electricity-consumption estimates; Chapter 5 for forward-looking assumptions.

### Modelling description identified in the report

The report describes a Borderstep model of the German data-centre landscape. Its electricity-consumption calculations use sales of IT hardware, including servers, storage systems and network equipment. The model assigns typical lifetimes and electricity consumption to different equipment types and includes facility overhead through PUE assumptions. The report states that assumptions draw on surveys, market statistics and technical information about hardware.

The report estimates electricity demand for **data centres and smaller IT installations together**. It reports approximately 20 TWh for 2024 and projects around 31 TWh for 2030 under its stated assumptions. These values must retain that combined category label when cited.

### Checks before modelling

1. Extract the exact definitions of data-centre size classes and smaller IT installations.
2. Record whether electricity figures include IT equipment and facility infrastructure.
3. Extract the historical model inputs and assumptions for server shipments, lifetimes, power draw and PUE.
4. Record the treatment of cloud, edge and traditional facilities.
5. Identify which forecast assumptions are taken from external scenarios and which are model assumptions.
6. Do not use the report's combined series as if it were directly equivalent to Eurostat's data-centre activity indicator.

**Interpretation:** This report is a key source for the German market structure and for understanding a bottom-up estimation method. Its estimates are model outputs, not direct metering of all facilities.

## 3. SMARD: German electricity-system data

- **Download portal:** [SMARD market data](https://www.smard.de/en/downloadcenter/download-market-data/)
- **Data-use documentation:** [SMARD data use](https://www.smard.de/en/datennutzung)
- **Potential variables:** Grid load, realised electricity generation by technology, day-ahead market prices, physical flows and other market/system variables.
- **Temporal resolution:** Depends on the variable and period; quarter-hourly and hourly data are available for relevant series.
- **Licence:** SMARD states that market data downloaded from the platform are available under CC BY 4.0 with attribution to Bundesnetzagentur | SMARD.de.

### Important definition

SMARD's electricity-consumption measure is grid load: electricity taken from the public grid. It does not represent every form of electricity consumption in Germany, including all generation consumed within industrial or closed distribution networks. It is not a data-centre consumption series.

### Checks before analysis

1. Download a limited sample for each proposed variable before retrieving the full period.
2. Record the selected bidding zone, time resolution, date range and download timestamp.
3. Verify units and whether interval values represent energy or average power.
4. Inspect timestamps for daylight-saving changes, missing intervals and duplicates.
5. Read the relevant SMARD definition for each series.
6. Check whether any series includes estimated values or later revisions.

## 4. International Energy Agency: Energy and AI (2025)

- **Report:** [Energy and AI](https://www.iea.org/reports/energy-and-ai)
- **Publication date:** 10 April 2025.
- **Licence:** CC BY 4.0.
- **Methodological feature:** Bottom-up modelling of data-centre electricity demand, with IT equipment shipments as a central driver. The report considers servers, storage systems and network equipment and discusses accelerated servers associated with AI.

### Potential use

Use the report to understand international demand drivers and scenario construction. Its assumptions can inform sensitivity ranges where relevant to Germany, subject to differences in geography, technology mix and market structure.

**Caution:** IEA global or regional estimates should not be scaled mechanically to Germany without a defensible allocation method.

## Source boundary summary

| Source | Primary quantity | Status | Main caveat |
|---|---|---|---|
| Eurostat | Annual final electricity consumption of data-centre activities | Official statistical indicator; observations may carry flags | Statistical activity boundary and national reporting practices |
| BMWK / Borderstep study | Electricity demand of data centres and smaller IT installations | Model-based estimate and projection | Broader combined category and multiple technical assumptions |
| SMARD | Public-grid load and electricity-system variables | System time-series data | Grid load is not total German electricity consumption and contains no direct data-centre disaggregation |
| IEA | International data-centre and AI electricity-demand scenarios | Model-based international analysis | Global/regional boundaries and scenario assumptions |

## Primary references

1. Eurostat, `isoc_env_ict_nrg`, *Data centres' electricity consumption*. https://ec.europa.eu/eurostat/databrowser/view/isoc_env_ict_nrg/default/table
2. Bundesministerium für Wirtschaft und Klimaschutz (2025), *Stand und Entwicklung des Rechenzentrumsstandorts Deutschland*. https://www.bundeswirtschaftsministerium.de/Redaktion/DE/Publikationen/Technologie/stand-und-entwicklung-des-rechenzentrumsstandorts-deutschland.pdf?__blob=publicationFile&v=10
3. Bundesnetzagentur, SMARD, *Download market data*. https://www.smard.de/en/downloadcenter/download-market-data/
4. Bundesnetzagentur, SMARD, *Data use*. https://www.smard.de/en/datennutzung
5. International Energy Agency (2025), *Energy and AI*. https://www.iea.org/reports/energy-and-ai
