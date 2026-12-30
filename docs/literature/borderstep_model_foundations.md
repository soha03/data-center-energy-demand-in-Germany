# Literature review: Borderstep modelling foundations

**Project:** Data Centre Energy Demand in Germany  
**Version:** 0.1  
**Status:** Initial source assessment; full-text extraction and detailed parameter review remain in progress.

## 1. Purpose

This note identifies the methodological publications cited by the 2025 BMWK-commissioned report and assesses how each can support this project's demand model. The publications cover different statistical boundaries and should not be treated as interchangeable.

## 2. Source assessments

### 2.1 Fichter & Hintemann (2014): Beyond Energy

**Reference:** Fichter, K. & Hintemann, R. (2014). “Beyond Energy. The Quantities of Materials Present in the Equipment of Data Centers.” *Journal of Industrial Ecology*, 18(6), 846–858.

The publication develops a methodology for estimating the number of data centres across size classes and their average equipment with IT components and infrastructure, including cooling and power-supply systems. It is relevant to the structural representation of facilities and equipment stocks.

**Use in this project:** informs the facility/equipment-stock layer and the need to distinguish data-centre size classes and infrastructure from IT equipment.

**Limitation:** the publication's stated focus is material stocks and resource efficiency. It should not be treated as a complete electricity-demand model or as a source of current server power parameters without checking the full text.

Source: https://www.borderstep.de/publikation/fichter-k-hintemann-r-2014-beyond-energy-material-stocks-data-centers-taking-resource-efficiency-account-green-strategies-data-centers-journal-industrial-ecology-im-e/

### 2.2 Stobbe et al. (2015): ICT electricity demand in Germany

**Reference:** Stobbe, L., Proske, M., Zedel, H., Hintemann, R., Clausen, J. & Beucker, S. (2015). *Entwicklung des IKT-bedingten Strombedarfs in Deutschland*. Study commissioned by the German Federal Ministry for Economic Affairs and Energy. Fraunhofer IZM and Borderstep Institute.

The study examines the development of electricity demand associated with ICT in Germany through 2025. Its scope is broader than data centres and includes other ICT-related components. It is useful for understanding the wider accounting framework and how data-centre demand sits within ICT electricity consumption.

**Use in this project:** methodological context and cross-checking of the broader ICT boundary. Extract data-centre-specific results only where the report explicitly separates them.

**Limitation:** aggregate ICT totals must not be relabelled as data-centre electricity consumption.

Source: https://www.borderstep.de/publikationen/page/7/

### 2.3 Hintemann & Hinterholzer (2023): Rechenzentren 2022

**Reference:** Hintemann, R. & Hinterholzer, S. (2023). *Rechenzentren 2022. Steigender Energie- und Ressourcenbedarf der Rechenzentrumsbranche*. Berlin: Borderstep Institut.

The publication reports that German data centres consumed 17.9 billion kWh in 2022, approximately one billion kWh more than in 2021. It is a more recent data-centre-focused source and is directly relevant to the historical demand baseline.

**Use in this project:** compare the reported 2022 value with the Eurostat observation and the 2025 BMWK study, after checking the precise definitions and boundaries.

**Limitation:** the 2022 headline figure should not be assumed to have the same coverage as Eurostat's data-centre activity category. The report's detailed definitions, estimation method and tables must be reviewed.

Source: https://www.borderstep.de/publikation/hintemann-r-hinterholzer-s-2023-rechenzentren-2022-steigender-energie-und-ressourcenbedarf-der-rechenzentrumsbranche-berlin-borderstep-institut/

## 3. Structural model implications

Borderstep describes its continuing structural model as representing data centres by size class and equipment with different server types, storage systems and network infrastructure. It also distinguishes cloud, edge and traditional data centres, accounts for server age and power consumption under different operating states, and models building technology such as cooling, power supply and UPS.

This suggests a layered structure for our own model:

1. Facility population and size classes.
2. IT equipment stock by type and vintage.
3. Equipment power and operating-state assumptions.
4. Utilisation and workload composition.
5. Facility infrastructure and PUE.
6. Aggregation to annual facility electricity consumption.

This is a conceptual architecture derived from the published description. It is not a replication of Borderstep's proprietary or fully documented model.

## 4. Research gaps to resolve

- Obtain and review the full text of all three publications.
- Extract data-centre-specific series separately from wider ICT totals.
- Record each source's definition of a data centre and treatment of smaller server rooms or IT installations.
- Identify the server categories, age distributions, equipment lifetimes and operating states used in the model.
- Determine which parameters are observable from public sources and which require sensitivity assumptions.
- Compare the 2022 Borderstep estimate with the 2022 Eurostat observation without assuming equal boundaries.

## 5. Initial conclusion

The literature supports a bottom-up, equipment-stock representation of data-centre electricity demand. It also shows why a single annual growth rate is an incomplete representation: equipment mix, age, operating state, facility size and infrastructure efficiency all affect electricity consumption.

The project should first develop a documented parameter register. A numerical scenario model should follow only after the source definitions and parameter availability have been assessed.
