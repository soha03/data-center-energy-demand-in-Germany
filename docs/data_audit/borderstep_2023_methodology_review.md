# Borderstep 2023 methodology review

**Source:** Hintemann, R. & Hinterholzer, S. (2023), *Rechenzentren 2022: Steigender Energie- und Ressourcenbedarf der Rechenzentrumsbranche*. Borderstep Institut.  
**Related source:** Hintemann, R., Hinterholzer, S. & Seibel, H. (2023), *Rechenzentren in Deutschland: Aktuelle Marktentwicklungen – Update 2023*. Bitkom / Borderstep.  
**Status:** Public methodology review. This is not a full replication of the proprietary/extended Borderstep model.

## 1. Scope and statistical boundary

The 2023 Borderstep publication defines data centres broadly as enclosed spatial units containing IT components and supporting infrastructure. Examples range from server racks and server rooms to parts of buildings and entire buildings. Smaller IT installations that centrally provide computing and storage services are also included in the energy-demand system.

The Bitkom market study uses a narrower threshold when distinguishing a formal data centre from a small IT installation: at least 10 racks or IT connection capacity above 40 kW. However, its market analysis often includes smaller IT installations and labels the combined boundary explicitly.

**Implication:** the Borderstep total of 17.9 TWh in 2022 is not limited to large commercial data centres. Comparisons with datasets that cover only a particular NACE activity, facility threshold or metered site population require boundary reconciliation.

## 2. Model structure disclosed publicly

The 2023 Borderstep report describes an annually updated structural model of the German and European data-centre landscape. Publicly disclosed features include:

- data-centre size classes;
- server, storage and network equipment stocks;
- different server performance classes;
- cloud, edge and traditional data-centre categories;
- server age structure;
- energy consumption of server types in different operating states;
- facility infrastructure, including cooling, power supply and UPS.

The 2023 Bitkom study adds that the model tracks installed quantities of servers, storage and network systems. Maximum device power assumptions are used to estimate IT connection capacity. This is a **capacity** calculation, not by itself an annual electricity calculation.

The model's 2022 demand estimate used a mix of:
- literature and source review;
- purchased server-sales data for Germany and worldwide;
- an online expert survey with 54 participants, including 35 data-centre operators;
- the Borderstep structural model;
- market information from Techconsult, IDC and EITO;
- scientific literature and manufacturer information for server, storage and network electricity consumption and data-centre efficiency technologies.

The public documents disclose architecture and data sources, but not all underlying purchased datasets, equipment-level coefficients, full equations or annual stock/retirement tables. Exact replication is therefore not currently possible from these publications alone.

## 3. Reported 2022 energy balance

The 2023 Borderstep report gives the following 2022 values:

| Component | 2022 electricity | Evidence |
|---|---:|---|
| Total data-centre and small-IT electricity | 17.9 TWh | Explicit reported value |
| IT components: servers, storage and network | 11.8 TWh | Explicit reported value, rounded |
| Facility infrastructure: cooling, UPS and other | 6.1 TWh | Explicit reported value, rounded |
| Average PUE, data centres and small IT installations | 1.52 | Explicit reported value |
| Average PUE, data centres above 40 kW | 1.55 | Bitkom study's reported value |

The rounded balance is internally consistent: 11.8 + 6.1 = 17.9 TWh. The implied PUE from the rounded totals is 17.9 / 11.8 ≈ 1.517, consistent with the reported 1.52.

**Do not mix the PUE values 1.52 and 1.55.** They refer to different stated populations. The former covers data centres and small IT installations; the latter refers to data centres above 40 kW.

The 2023 study also reports that IT-component electricity more than doubled from 2010 to 2022, while infrastructure electricity rose more moderately from 4.6 to 6.1 TWh. These are aggregate trends, not equipment-specific server/storage/network time series.

## 4. Capacity is not energy

The Bitkom study states that installed IT connection capacity is estimated from equipment counts and assumptions about maximum power draw. It defines IT connection capacity as the maximum power draw of the hardware actually installed.

This should not be confused with annual energy:

\[
E_{annual} = \int_0^{8760h} P(t)\,dt
\]

or, for a simplified annual-average representation:

\[
E_{annual} = P_{annual\ average} \times H
\]

Maximum connected power can support grid-capacity and peak-demand analysis. Annual energy requires operating-state or annual-average power assumptions. Converting installed maximum power directly into TWh without an explicit load factor or operating-state model would be a methodological error.

## 5. What can be reproduced now?

The public evidence supports a transparent **top-level accounting structure**:

\[
E_{facility} = E_{servers} + E_{storage} + E_{network} + E_{cooling/UPS/other}
\]

and the aggregate identity:

\[
PUE = \frac{E_{facility}}{E_{servers}+E_{storage}+E_{network}}
\]

For 2022, the reported aggregate totals can be used as a validation benchmark. They do not provide enough information to split all annual energy components by equipment class and year with precision.

The project's first server-stock calculation remains a conditional arithmetic diagnostic. The 443 W parameter in the 2025 BMWK report must be defined before it can be used as annual-average power. The 2023 Bitkom study's use of maximum device power for installed IT connection capacity does not resolve the definition of the 443 W annual-power parameter in the later report.

## 6. Model design decision

The next implementation should be built in two separate layers:

**Layer A: annual energy accounting**
- server IT electricity;
- storage IT electricity;
- network IT electricity;
- total IT electricity;
- facility overhead;
- total facility electricity and PUE.

**Layer B: capacity and load profile**
- installed IT connection capacity;
- peak or maximum demand;
- utilisation / operating-state assumptions;
- hourly or sub-hourly profiles, clearly marked as measured or simulated.

Do not infer Layer A directly from Layer B without a documented relationship between maximum capacity and annual load.

## 7. Research gaps and next actions

1. Retrieve the detailed 2022 Bitkom baseline study and the 2023 update's underlying data tables, particularly server stock, IT connection capacity and equipment-class information.
2. Review the 2024 Borderstep server-stock paper cited in the 2024 Bitkom study.
3. Identify the exact source and definition of the 443 W figure in the 2025 BMWK report.
4. Extract equipment-specific annual energy or operating-state assumptions for storage and network systems.
5. Establish whether the project's primary target is the broad Borderstep boundary or the narrower Eurostat data-centre activity boundary. Keep both only if they are explicitly reconciled.
6. Build a benchmark test against the 2022 aggregate balance before adding projections.

## Sources

- Hintemann, R. & Hinterholzer, S. (2023), *Rechenzentren 2022*. https://www.borderstep.de/wp-content/uploads/2023/08/Borderstep_Rechenzentren2022_final.pdf
- Hintemann, R., Hinterholzer, S. & Seibel, H. (2023), *Rechenzentren in Deutschland: Aktuelle Marktentwicklungen – Update 2023*. https://www.bitkom.org/sites/main/files/2023-05/BitkomStudieRechenzentreninDeutschland2023.pdf
- BMWK (2025), *Stand und Entwicklung des Rechenzentrumsstandorts Deutschland*. https://www.bundeswirtschaftsministerium.de/Redaktion/DE/Publikationen/Technologie/stand-und-entwicklung-des-rechenzentrumsstandorts-deutschland.pdf?__blob=publicationFile&v=10
