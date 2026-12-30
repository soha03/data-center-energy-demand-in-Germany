# Borderstep 2024 server-stock paper: critical review

**Source:** Hintemann, R., Hinterholzer, S. & Konrat, F. (2024), *Server stock data – A basis for determining the energy and resource requirements of data centres*. Electronic Goes Green 2024+.  
**Status:** Reviewed for model architecture and uncertainty. Global results are not transferred to the German parameter set.

## 1. Research question and approach

The paper addresses a basic limitation of bottom-up data-centre models: the number of servers actually in operation is not directly observable from public statistics. It reconstructs server stocks from market shipment data and assumptions about average useful life.

The authors combine:
- a review of scientific literature on server inventories;
- seven market-analyst shipment datasets covering at least part of 2018–2024;
- 15 market-analyst server-revenue datasets;
- plausibility assessment of differences between market analysts;
- alternative useful-life assumptions.

The paper explains that hyperscale cloud providers often do not disclose procurement data. ODM servers manufactured directly for large cloud providers account for a substantial part of the market, so shipment estimates may differ depending on whether analysts capture these channels.

## 2. Useful-life assumptions

The paper reports:
- volume servers are typically used for 3–7 years;
- higher-quality mid-range and high-end servers are generally used longer;
- older studies used assumptions such as 4 or 5 years;
- the 2015 German ICT electricity-demand study assumed 5 years for volume servers and 8 years for mid-range/high-end systems;
- large cloud providers have extended server lifetimes, with examples around 5–6 years.

For its global stock estimates, the paper uses:
- lower estimate: 5-year average useful life;
- middle estimate: 5.5-year average useful life;
- upper estimate: 6-year average useful life.

These are global scenario assumptions in this paper. They are **not** verified German server lifetimes and must not be copied into the German model without additional evidence.

## 3. Global server-stock uncertainty

The paper estimates the worldwide server stock in 2024 as:

| Estimate | Global server stock, 2024 |
|---|---:|
| Lower | 63.3 million |
| Middle | 77.7 million |
| Upper | 106.7 million |

The authors regard the middle estimate as most plausible but note that actual stock could be slightly above 80 million if some analyst datasets omit sales channels.

The range is large. It demonstrates that server-stock estimates are sensitive to shipment coverage and lifetime assumptions. It is not a confidence interval in a formal statistical sense.

## 4. Implications for the German project

This paper supports the **methodological architecture** of a stock model:

\[
Stock_t = \sum_{a=0}^{A} Shipments_{t-a}\times Survival(a)
\]

where the survival function represents the probability that a server remains in operation at age \(a\).

A simple fixed-lifetime approximation could be implemented for sensitivity analysis, but a deterministic five-year replacement rule would be too crude if server types have different lifetimes or retirement patterns. A cohort model with type-specific survival assumptions is preferable if the required German shipment data can be obtained.

However, this paper does not supply a German shipment time series or German server-type stock. Its global stock estimates cannot calibrate the German model. The paper also focuses on server counts, not a complete server electricity model. It does not resolve the meaning of the 443 W parameter in the 2025 BMWK report.

## 5. Research decisions

1. Keep server-stock reconstruction as a candidate modelling approach.
2. Do not use global stock totals as German inputs.
3. Treat useful life as an uncertain parameter, potentially differentiated by server class.
4. Seek German shipment or installed-stock data before implementing a German cohort model.
5. Keep server stock and server electricity separate: the latter additionally requires power by server class and age, operating states, and a consistent annual energy boundary.
6. Treat AI/GPU servers as a potential distinct class only if market data and power evidence support a separate stock estimate.

## 6. Open data and evidence gaps

| Required input | Evidence found | Current decision |
|---|---|---|
| German annual server shipments | Not supplied by this global paper; the 2023 German study refers to purchased market data | Not available for implementation yet |
| German server stock | BMWK 2025 gives 1.9m (2010) and 2.4m (2024) aggregate points | Two benchmarks only; not a full series |
| Server lifetime | Global paper discusses 3–7 years for volume servers and 5–6 years average in its global scenarios; older German study used 5 and 8 years by class | Useful-life range for sensitivity design only, not a German calibrated input |
| Server type composition | Paper describes volume, mid-range, high-end and notes x86/ARM distinctions | German type shares still missing |
| Annual-average power by type and age | Not supplied as German parameters | Missing |
| Storage and network stocks/power | Outside this paper's server-stock focus | Missing |

## References

- Hintemann, R., Hinterholzer, S. & Konrat, F. (2024), *Server stock data – A basis for determining the energy and resource requirements of data centres*. https://www.borderstep.de/wp-content/uploads/2024/06/Server-stock-data-EGG2024.pdf
- Hintemann, R., Hinterholzer, S. & Seibel, H. (2023), *Rechenzentren in Deutschland: Aktuelle Marktentwicklungen – Update 2023*. https://www.bitkom.org/sites/main/files/2023-05/BitkomStudieRechenzentreninDeutschland2023.pdf
- Stobbe, L. et al. (2015), *Entwicklung des IKT-bedingten Strombedarfs in Deutschland*. The 2024 Borderstep paper cites this work for German server lifetime assumptions of 5 years for volume servers and 8 years for mid-range/high-end systems.
