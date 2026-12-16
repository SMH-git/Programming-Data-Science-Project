# Data

| File | What it holds |
|---|---|
| `rlng_sngpl_transmission.csv` | SNGPL transmission RLNG price in $/MMBtu for each month from Sep 2025 to Nov 2026, with a source link on each row. Eight of the fourteen priced rows link to ogra.org.pk. The other six link to news or aggregator pages that we haven't yet checked against OGRA's own notification. The June and July 2026 rows share one OGRA link. April 2026 is blank on purpose, because OGRA lists no notification for it. |
| `nepra_b3.csv` | The NEPRA B-3 energy charge (`energy_charge_rs`) and fuel charge adjustment (`fca_rs`) for each month, both in Rs/kWh, with a source link. The adjustment is keyed to the month of consumption, not the billing month, because it is billed about two months later. Eight of the fourteen adjustments link to NEPRA's own decisions. The rest link to news or aggregator pages. |
| `prices.csv` | The two tables above joined on the month by `inputs.build_prices`, with electricity converted to USD per kWh at Rs 276 per USD. It is the file every other module reads. The month is written as `2025-09`. |

Every row follows three rules: it has a source link, nothing is guessed, and April 2026 gas stays blank.

## What the tables contain

The energy charge is Rs 31.00 from Sep 2025 to Jan 2026 and Rs 27.00 from Mar 2026 to Nov 2026. The tariff changed on 11 February 2026, so the February 2026 energy charge is blank and the month has no electricity price. The November 2026 fuel adjustment is blank too, so November has no electricity price either. The base-case electricity price is the B-3 average energy rate (see the main README). The peak rate (Rs 35.68) and off-peak rate (Rs 23.67) are recorded in case the range is needed.

Electricity in $/kWh is (energy charge + adjustment) / 276, the exchange rate in `config.py`. The adjustment can be negative, as it is for Sep to Nov 2025 and Mar 2026.

## What the simulation takes from it

The simulation looks at the month-to-month changes of the gas series and the electricity series separately. A change only counts when both of its months have a price, which gives 12 gas changes and 11 electricity changes. The February gap also drops the step in the energy charge from Rs 31 to Rs 27, so that step is never resampled as a price change. With no electricity figures at all, the simulation stops with a clear message.

## Source status

On 16 December 2026 the team searched again for OGRA's and NEPRA's own documents for the rows below and found nothing beyond the news and aggregator pages already linked. We keep those rows as they are and treat the search as finished. The gaps listed after the first two points remain.

- Six gas rows (Oct 2025, Jan, Feb, Mar, May and Aug 2026) link to secondary pages. On 16 December 2026 five of the six values were compared with other news reports of OGRA's notifications and agree: Oct 2025 11.4381 (Tribune, Profit, ProPakistani, The News), Jan 2026 10.4136 (Profit, Tribune), Feb 2026 10.4686 and Mar 2026 12.4913 (ProPakistani, TechJuice, Profit), May 2026 15.6237 (Dunya News). The August 2026 transmission price 17.488 was not found in any report. Reports give the SNGPL distribution price for August as 19.0276, which is consistent with it (distribution/transmission was 1.088 in June and 1.090 in July). These checks do not replace the links: none of these rows is confirmed against OGRA's own notification, and the OGRA PDF opened for this check (`download/12855`) has no machine-readable text, so it can only be read by eye.
- Six fuel adjustments (Sep 2025, Jan, May, Jun and Aug 2026, and Feb 2026) link to news or aggregator pages.
- The November 2026 row of `nepra_b3.csv` links to a tariff decision with 11-02-2026 in its file name, not to an adjustment decision. We could not find the November adjustment, so that cell stays blank. Setting it to 0 or to the October value (2.4155) moved the mean yearly profit by about 0.04 M$.
- The February 2026 energy charge is blank, because Rs 31 applied up to 10 February and Rs 27 from 11 February and we have not picked one. Using Rs 31 or Rs 27 for it moved the mean yearly profit by about 0.03 M$, and the two choices differ from each other by less than 0.001 M$.

## Demo mode

`python main.py --demo` runs the pipeline on the gas table with a flat dummy electricity charge (Rs 27.00 + Rs 2.37). It's a quick check that the code runs. Its numbers are not results. `python main.py` uses `prices.csv`.
