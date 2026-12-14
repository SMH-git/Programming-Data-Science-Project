# Data

| File | Status |
|---|---|
| `rlng_sngpl_transmission.csv` | Draft. SNGPL transmission RLNG price in $/MMBtu, Sep 2025 to Nov 2026, with a source link on each row. Most links point to news or secondary sites, so every row still needs checking against OGRA's own notification. April 2026 is blank on purpose, because OGRA lists no notification for it. |
| `nepra_b3.csv` | Empty template. For each month, fill in `energy_charge_rs`, `fca_rs` and `source_url` from NEPRA. Key the fuel charge adjustment (FCA) to the month of consumption, not the billing month, since it is billed about two months later. |
| `prices.csv` | Not created yet. Build it with `inputs.build_prices("data/rlng_sngpl_transmission.csv", "data/nepra_b3.csv", "data/prices.csv")`. Everything else reads this file. |

Rules for every row: a working source link, no guessed values, and April 2026 left blank.

The electricity base case (see the main README) is the B-3 average energy rate: Rs 27.00 from 11 February 2026 and Rs 31 before that. Also record the peak rate (Rs 35.68) and off-peak rate (Rs 23.67) in case we need the range.

## What the simulation needs

It takes the month-to-month changes of the gas series and the electricity series separately. A month with a gas price but no electricity figure still counts for gas. Months where either neighbour is missing are skipped. If there are no electricity figures at all, the simulation stops with a clear message.

## Leads for the NEPRA table

These are not verified and have no links yet. They are fuel adjustments for the month of consumption, in Rs per kWh: Apr 2026 1.1900, May 0.3364, Jun 0.7503, Jul 2.0581, Aug 1.1086, Sep 2.3673. April and September come from Business Recorder, May to August from pakera.pk. Find the original NEPRA decisions and add their links before any of these go into `nepra_b3.csv`. September 2025 to March 2026 are still missing.

## Trying the pipeline first

Run `python main.py --demo` before the real data exists. It uses the draft gas prices and a flat dummy electricity charge, so its numbers are not results.
