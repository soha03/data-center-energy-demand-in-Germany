# Equipment-stock calculation: first implementation

**Status:** Implemented calculation component; not a calibrated forecast.

## 1. Why start with servers?

The BMWK-commissioned Borderstep report provides two server-stock and average-power reference points: 1.9 million servers at 223 W in 2010 and 2.4 million at 443 W in 2024. It also reports average PUE values of 1.80 and 1.46 respectively. These inputs allow a transparent server-only diagnostic calculation.

## 2. Calculation

For year \(t\), server IT electricity is calculated as:

\[
E^{server,IT}_t = N_t \times \bar P_t \times H_t
\]

where \(N_t\) is the number of servers, \(\bar P_t\) is average server power in watts, and \(H_t\) is the number of hours in the year. The result is converted from Wh to TWh.

PUE must be applied to **total IT electricity** (servers, storage, network and other included IT equipment), not to the server component alone. The code therefore does not convert this server-only result into facility electricity. A facility estimate requires a complete and boundary-consistent IT-energy total.

The implementation accounts for leap years.

## 3. Important interpretation

**Critical qualification:** the BMWK report describes 443 W as average power consumption per server, averaged across server types, but the cited passage does not define whether this is annual-average operating draw, a representative operating-state value, or another power metric. The calculation below is conditional on interpreting 443 W as annual-average draw. That interpretation is not yet verified. If it is a rated/nameplate value, the calculation overstates annual energy unless utilisation and operating states are modelled separately.

Using the 2024 leap-year duration of 8,784 hours, the arithmetic gives approximately 9.34 TWh of server IT electricity, conditional on 443 W being annual-average power. This is **not** a validated estimate. No facility total is calculated from this server-only component. The output is a **server-only diagnostic**, not total data-centre electricity consumption. It excludes storage, network equipment, other IT systems and smaller IT installations, and it does not represent a complete facility population model. It must not be calibrated to the broad Borderstep total by silently adding an unexplained residual.

## 4. Why this is not yet a 2030 scenario

The two reported server-stock observations are insufficient to establish a reliable annual growth path, and the 2024 average power cannot simply be held constant or extrapolated without an explicit assumption. The code therefore provides calculations from supplied inputs rather than generating a forecast.

## 5. Next data requirements

- Verify the precise definition of average server power in the BMWK report and its cited methodology.
- Obtain annual or vintage-specific server stock and power assumptions where publicly documented.
- Identify storage and network equipment treatment.
- Clarify whether the reported PUE applies to the same equipment and facility boundary as the server-stock inputs. Do not apply it to server-only electricity as though servers represented all IT load.
- Record evidence status and source location for every input before constructing scenarios.
