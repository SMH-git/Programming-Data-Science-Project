# Data

| File | Status | Owner |
|---|---|---|
| `rlng_sngpl_transmission.csv` | **Draft.** SNGPL transmission RLNG price in $/MMBtu, Sep 2025 to Nov 2026, with a source link per row. Most links are news or secondary sites, so every row still has to be checked against OGRA's own notification. April 2026 is blank on purpose: OGRA lists no notification for it. | Member 1 - Muhammad Sanaullah |
| `nepra_b3.csv` | **Empty template.** Fill `energy_charge_rs`, `fca_rs` and `source_url` for each month from NEPRA. Key the fuel charge adjustment (FCA) to the **month of consumption**, not the billing month (it is billed about two months later). | Member 1 - Muhammad Sanaullah |
| `prices.csv` | **Not created yet.** Member 1 builds it with `inputs.build_prices("data/rlng_sngpl_transmission.csv", "data/nepra_b3.csv", "data/prices.csv")`. Everything else reads this file. | Member 1 - Muhammad Sanaullah |

Rules for every row: a working source link, no guessed values, April 2026 left blank.

Electricity base case (see the README): B-3 average energy rate, Rs 27.00 from 11 February 2026 and Rs 31 before that. Record the peak (Rs 35.68) and off-peak (Rs 23.67) rates in case the range is needed.

**What the simulation needs.** It takes the month-to-month changes of the gas series and of the electricity series separately, so a month with a gas price but no electricity figure is still used for gas. Months where either neighbour is missing are skipped. Without any electricity figures the simulation stops with a clear message.

**Leads for the NEPRA table (NOT verified, no links yet).** The single-file version (`smr_hydrogen_montecarlo_V5.py`) types in these fuel adjustments for the month of consumption, Rs per kWh: Apr 2026 1.1900, May 0.3364, Jun 0.7503, Jul 2.0581, Aug 1.1086, Sep 2.3673. Its comments name Business Recorder (April, September) and pakera.pk (May to August) as the sources. October and November were not yet decided. Member 1 should find and check the original NEPRA decisions and add the links before any of these go into `nepra_b3.csv`. The months from September 2025 to March 2026 are still missing.

To test the pipeline before the real data exists, run `python main.py --demo`. It uses the draft gas prices and a flat dummy electricity charge, and its numbers are not results.
