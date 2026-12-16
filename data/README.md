# Data

| File | What it holds |
|---|---|
| `rlng_sngpl_transmission.csv` | SNGPL transmission RLNG price in $/MMBtu for each month from Sep 2025 to Nov 2026, with a source link on each row. Eight of the fourteen priced rows link to ogra.org.pk. The other six link to news or aggregator pages and have not been checked against OGRA's own notification yet. The June and July 2026 rows share one OGRA link. April 2026 is blank on purpose, because OGRA lists no notification for it. |
| `nepra_b3.csv` | The NEPRA B-3 energy charge (`energy_charge_rs`) and fuel charge adjustment (`fca_rs`) for each month, both in Rs/kWh, with a source link. The adjustment is keyed to the month of consumption, not the billing month, since it is billed about two months later. Eight of the fourteen adjustments link to NEPRA's own decisions, the rest to news or aggregator pages. |
| `prices.csv` | The two tables above joined on the month by `inputs.build_prices`. It is the file every other module reads. The month is written as `2025-09`. |

Every row follows three rules: a source link, no guessed values, and April 2026 gas left blank.

## What the tables contain

The energy charge is Rs 31.00 from Sep 2025 to Jan 2026 and Rs 27.00 from Mar 2026 to Nov 2026. The tariff changed on 11 February 2026, so the February 2026 energy charge is blank and the month has no electricity price. The November 2026 fuel adjustment is blank too, so November has no electricity price either. The base-case electricity price is the B-3 average energy rate (see the main README). The peak rate (Rs 35.68) and off-peak rate (Rs 23.67) are recorded in case the range is needed.

Electricity in $/kWh is (energy charge + adjustment) / 276, the exchange rate in `config.py`. The adjustment can be negative, as it is for Sep to Nov 2025 and Mar 2026.

## What the simulation takes from it

It takes the month-to-month changes of the gas series and the electricity series separately. A change counts only when both of its months have a price. That gives 12 gas changes and 11 electricity changes. The February gap also removes the step in the energy charge from Rs 31 to Rs 27, so that step is not resampled as a price change. If there are no electricity figures at all, the simulation stops with a clear message.

## Still open

- Six gas rows (Oct 2025, Jan, Feb, Mar, May and Aug 2026) link to secondary pages. On 16 December 2026 five of the six values were compared with other news reports of OGRA's notifications and agree: Oct 2025 11.4381 (Tribune, Profit, ProPakistani, The News), Jan 2026 10.4136 (Profit, Tribune), Feb 2026 10.4686 and Mar 2026 12.4913 (ProPakistani, TechJuice, Profit), May 2026 15.6237 (Dunya News). The August 2026 transmission price 17.488 was not found in any report. Reports give the SNGPL distribution price for August as 19.0276, which is consistent with it (distribution/transmission was 1.088 in June and 1.090 in July). These checks do not replace the links: each row still needs OGRA's own notification, and the OGRA PDF opened for this check (`download/12855`) has no machine-readable text, so it has to be read by eye.
- Six fuel adjustments (Sep 2025, Jan, May, Jun and Aug 2026, and Feb 2026) link to news or aggregator pages.
- The November 2026 row of `nepra_b3.csv` links to a tariff decision with 11-02-2026 in its file name, not to an adjustment decision. The November adjustment is still to be found.
- The February 2026 energy charge needs a decision: Rs 31 applied up to 10 February and Rs 27 from 11 February.

## Demo mode

`python main.py --demo` runs the pipeline on the gas table with a flat dummy electricity charge (Rs 27.00 + Rs 2.37). It is a quick check that the code runs, and its numbers are not results. `python main.py` uses `prices.csv`.
