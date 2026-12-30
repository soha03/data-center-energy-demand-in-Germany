# Server power: definition audit and model implications

**Status:** Evidence review completed; the 443 W parameter remains unresolved for annual-energy calculation.

## 1. What the BMWK report actually states

The BMWK-commissioned report states that the total number of servers in Germany increased from 1.9 million in 2010 to 2.4 million in 2024. Over the same period, average power consumption per server increased from 223 W to 443 W, averaged across all server types. The report says its model draws on IT-hardware sales, typical service lives, power consumption by equipment type, surveys, market statistics and technical data for sold hardware systems (BMWK, 2025, printed p. 40).

The cited passage does **not** define 443 W as:
- rated/nameplate power;
- maximum measured power;
- operational power at a specified workload;
- idle power; or
- annual-average power draw over all operating states.

These quantities are not interchangeable. The parameter must not be used in an annual energy equation until its meaning is verified in the underlying methodological material or clarified by the source authors.

## 2. What the Borderstep model description adds

Borderstep's current public description says the structural model distinguishes data centres by size and equipment, including server types, storage systems and network infrastructure. It distinguishes cloud, edge and traditional facilities, accounts for server age structure and power consumption of different server types in different operating states, and models building infrastructure such as cooling, power supply and UPS.

This confirms that a single server-count × average-wattage calculation omits important dimensions of the actual Borderstep model. The public description does not, however, provide the full equations or the detailed parameter table needed to reproduce it.

## 3. Why the distinction matters

Annual server electricity requires annual-average power:

\[
E_{IT,t} = N_t \times P_{annual\ average,t} \times H_t
\]

If the available power value is rated or maximum power, a workload/operating-state adjustment is required first. For conventional servers, a possible structure is:

\[
P_{avg,t} = P_{idle,t} + U_t(P_{max,t}-P_{idle,t})
\]

This is a generic modelling relationship, not an equation confirmed for the 443 W Borderstep parameter. For equipment with distinct operational and idle states, a state-weighted formulation may be more appropriate.

The 2024 Lawrence Berkeley National Laboratory report explicitly distinguishes rated, maximum, operational, idle and annual-average server power. It explains that rated power is not the same as actual draw and defines annual-average power by considering the time spent in different operating states. This is useful methodological guidance, but it is a US study and does not establish the definition of Borderstep's German 443 W value.

## 4. Conditional arithmetic check, not an estimate

If, and only if, 443 W is annual-average power across the 2.4 million server stock, then for leap year 2024:

- Server IT electricity: approximately 9.34 TWh.
- No facility total is calculated: applying PUE 1.46 to server-only IT electricity would use an incomplete denominator.

These values are a conditional arithmetic check. They are **not** validated estimates of total German data-centre electricity. They exclude storage and network equipment and may not share the same population boundary as the reported PUE. The BMWK report's headline consumption includes data centres and smaller IT installations together.

The report separately cites an estimate of approximately 17.5 TWh of IT electricity in 2024 from Stobbe et al. (2024). This is a useful cross-check only after confirming that the server-stock and power parameters cover compatible equipment and populations.

## 5. Model decision

For now:
1. Keep the arithmetic function as a transparent calculation utility.
2. Do not feed 443 W into a central scenario or present the result as an empirical estimate.
3. Label any calculation using 443 W as conditional on annual-average power interpretation.
4. Do not apply a second utilisation multiplier if the input is already annual-average power.
5. If 443 W is a rated or operating-state value, build an explicit power-state model using idle power, maximum/operational power and utilisation or state durations.
6. Add storage and network IT electricity before applying PUE to estimate facility electricity.
7. Keep PUE application separate and verify that the PUE population boundary matches the complete IT-energy population.

## 6. Next evidence needed

- Inspect the underlying Borderstep publications cited in the BMWK report, especially Hintemann & Hinterholzer (2023) and Stobbe et al. (2015).
- Locate the original source for the 2024 server power assumptions and determine the exact metric represented by 443 W.
- Obtain the server-type mix and age distribution, plus the associated operating-state assumptions.
- Check whether PUE 1.46 applies to the same equipment population represented by the server count.
- Only then decide whether a server stock model can be calibrated or whether the project should use a different published IT-capacity pathway.

## References

- BMWK (2025), *Stand und Entwicklung des Rechenzentrumsstandorts Deutschland*, printed pp. 40–42.
- Borderstep Institute, “Zahlen aus der Welt der Rechenzentren,” public model description.
- Hintemann, R. & Hinterholzer, S. (2023), *Rechenzentren 2022*, reporting 17.9 TWh total electricity and just under 12 TWh for IT components.
- Lawrence Berkeley National Laboratory (2024), *2024 United States Data Center Energy Usage Report*, section “Server Power Draw,” pp. 17–19.

## Source links

- BMWK report: https://www.bundeswirtschaftsministerium.de/Redaktion/DE/Publikationen/Technologie/stand-und-entwicklung-des-rechenzentrumsstandorts-deutschland.pdf?__blob=publicationFile&v=10
- Borderstep model description: https://www.borderstep.de/facts-and-figures/zahlen-aus-der-welt-der-rechenzentren/
- Borderstep 2022 report: https://www.borderstep.de/wp-content/uploads/2023/08/Borderstep_Rechenzentren2022_final.pdf
- LBNL report: https://eta-publications.lbl.gov/sites/default/files/2024-12/lbnl-2024-united-states-data-center-energy-usage-report.pdf
