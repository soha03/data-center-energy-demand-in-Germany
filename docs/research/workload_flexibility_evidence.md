# Empirical evidence on data-centre workload flexibility

**Purpose.** This note reviews evidence relevant to calibrating the temporal workload-shifting model for Germany. It distinguishes observed or trace-based findings from scenario assumptions. The available studies do not provide a representative estimate for the German data-centre fleet.

## 1. Main evidence

### Caprara et al. (2026): Alibaba cluster traces

Caprara, A., Yu, Y., Teng, F., Junyent-Ferré, A., Bullich-Massagué, E. and Aragüés-Peñalba, M. (2026). “Data center workload flexibility for power system demand response: Evidence from Alibaba traces.” *International Journal of Electrical Power & Energy Systems*, 178, 111940. https://doi.org/10.1016/j.ijepes.2026.111940

- Uses the Alibaba Cluster Trace dataset, with more than one million tasks.
- Classifies tasks using observed queuing latency and estimates GPU-side power by task group.
- Finds that more than 20% of estimated GPU-side power is attributable to tasks with deferrable latency.
- The LAD-Flex strategy defers non-critical tasks while accounting for task duration, latency thresholds and the flexibility-window constraints.
- In a one-week case study, the strategy defers up to 22% of load during favourable flexibility windows.
- The paper distinguishes short-running tasks from long-running tasks. Its short-notice scenarios focus on short-running tasks; long-running tasks may need day-ahead scheduling or longer-term programmes.
- Modelled market cases use different operational conditions: a baseline case with 60-minute notification and a 3-hour window; an mFRR case with 15-minute notification and a 1-hour window; and an intraday case with 3-hour notification and a 4-hour window.
- The paper notes that its task-level classification does not fully represent dependencies within multi-task jobs. Its case study is based on an estimated GPU power model, not measured facility-wide power traces.

**Relevance.** This is the strongest recent trace-based quantitative evidence identified so far. Its 20% figure refers to estimated GPU-side power associated with tasks having deferrable latency, not 20% of total facility electricity demand. Its 22% result is a maximum observed in selected flexibility windows, not a continuous annual flexibility rate or a guaranteed dispatch quantity.

### Cao et al. (2022): periodic batch workloads

Cao, Y. et al. (2022). “Data-driven flexibility assessment for internet data center towards periodic batch workloads.” *Applied Energy*, 324, 119665. https://doi.org/10.1016/j.apenergy.2022.119665

- Uses a real production workload trace from a major cloud provider.
- Identifies periodic jobs, extracts operational patterns, maps workload execution to power consumption and quantifies flexibility.
- Explicitly incorporates periodic job arrivals and job dependencies to avoid infeasible schedules.
- Distinguishes interactive workloads, which have low latency tolerance, from batch workloads with more flexible execution times.
- The article's introduction reports literature-based workload composition estimates, but these should not be treated as a measured universal composition for German data centres.

**Relevance.** The method is important for improving the current aggregate model: workload arrivals, recurrence and dependencies matter. A generic hourly flexible-load share cannot represent all these operational features.

### Öko-Institut / IEA 4E EDNA (2026): system and operational constraints

Öko-Institut, *Data Centres and Flexibility* (1 July 2026), study for IEA 4E EDNA. https://www.iea-4e.org/edna/publications/data-centres-and-flexibility/

The report assesses market-serving, grid-serving and system-serving flexibility. It distinguishes workload flexibility, supporting infrastructure and additional flexibility assets. It concludes that useful potential exists, but deployment is constrained by operational and economic barriers that differ by data-centre type.

**Relevance.** Workload shifting should be modelled separately from UPS, batteries, backup generation and cooling adjustments. These mechanisms have different response times, energy limits and operational constraints.

### International Energy Agency (2026): grid integration

International Energy Agency (2026). *Powering Artificial Intelligence: Strategies for integrating data centres into electricity systems*. https://www.iea.org/files/cd360a30-aaef-43cd-84e6-a125c3a0bc67/PoweringArtificialIntelligence.pdf

The IEA identifies on-site batteries, UPS systems and backup generation as ways to reduce grid reliance during system stress. It also notes that some non-critical cooling loads can be adjusted for short periods and that selected IT workloads can be shifted temporally or geographically.

**Relevance.** The present model concerns temporal workload shifting only. It should not be interpreted as total data-centre demand-response potential.

## 2. Implications for the Germany model

The current optimisation model applies a flexible share directly to the entire modelled hourly data-centre load. This is a useful first-order scenario representation, but the trace-based evidence does not justify interpreting that share as a measured fraction of total German facility demand.

In particular:

1. **Separate facility load from flexible IT load.** The model should distinguish total facility demand, IT demand, GPU demand where relevant, and the share of each component associated with eligible jobs. PUE or an explicit facility-overhead relationship is needed before translating IT-side flexibility into grid-meter demand.
2. **Use workload eligibility, not a universal flexibility percentage.** A task should be eligible only if its latency or deadline permits deferral and its expected execution duration fits the available window.
3. **Represent duration and deadlines.** A task that can wait for 30 minutes is not equivalent to a batch job that can be moved several hours. Long-running jobs may require day-ahead scheduling rather than short-notice deferral.
4. **Account for arrivals and dependencies.** Periodic arrivals, job dependencies and task completion requirements can reduce the feasible shift relative to an unconstrained aggregate model.
5. **Keep flexibility mechanisms separate.** Cooling, UPS, batteries and backup generation should be separate model modules, not added to the workload-flexibility parameter.
6. **Keep market horizons distinct.** The Alibaba-trace study's short-notice windows (1–4 hours) do not validate the current model's full set of 2–12-hour day-ahead deadlines. The latter can remain scenario cases, but should be labelled as such.

## 3. Recommended calibration strategy

Until German operator-level workload traces or facility telemetry are available, do not claim a single empirically calibrated German flexibility percentage.

For the next model version:

- Retain 5%, 10% and 20% as transparent sensitivity cases for the *eligible IT workload share*, with 20% treated as an evidence-informed upper benchmark from the Alibaba GPU-trace study, not a German fleet estimate.
- Keep 30% only as a stress-test case, clearly labelled as an assumption beyond the directly identified trace-based benchmark.
- Add a separate parameter for the IT share of facility electricity demand and, if possible, a GPU share of IT demand. Do not equate GPU-side eligible power with whole-facility load.
- Use deadline classes rather than one universal deadline: short-notice windows of 1–4 hours can be linked to the 2026 trace-based study; longer day-ahead windows should be tested separately and described as a different scheduling regime.
- Report both the share of eligible workload successfully shifted and the reduction in facility-meter demand. These are different quantities.
- Include a rebound check: deferred jobs must be executed later, and the resulting receiver-hour demand must remain within the assumed headroom.

## 4. What is not yet established

The reviewed sources do not establish:
- the proportion of German data-centre electricity demand attributable to deferrable jobs;
- a representative German distribution of task deadlines or queueing latency;
- the share of German facilities with workload orchestration that permits cross-hour shifting;
- typical site-specific receiving headroom or connection limits;
- whether the Alibaba trace results generalise to German colocation, enterprise, cloud and AI facilities.

These are evidence gaps, not values to fill with convenient assumptions. The current model should remain a scenario analysis until these parameters can be supported by German operator data or a clearly justified transferability argument.

## 5. Next empirical work

The next step is to construct a workload taxonomy and parameter register. For each workload class, record its service sensitivity, interruptibility, typical execution duration, deadline or latency tolerance, and whether it is likely to be represented in the available trace studies. Then map only eligible IT-side energy into the hourly German price series. This would make the model more realistic without pretending that national hourly electricity data reveal the internal operation of data centres.
