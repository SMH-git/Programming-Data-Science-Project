# Data

| File | Status | Owner |
|---|---|---|
| `rlng_sngpl_transmission.csv` | **Draft.** SNGPL transmission RLNG price in $/MMBtu, Sep 2025 to Nov 2026, with a source link per row. Most links are news or secondary sites, so every row still has to be checked against OGRA's own notification. April 2026 is blank on purpose: OGRA lists no notification for it. | Member 1 - Muhammad Sanaullah |
| `nepra_b3.csv` | **Empty template.** Fill `energy_charge_rs`, `fca_rs` and `source_url` for each month from NEPRA. Key the fuel charge adjustment (FCA) to the **month of consumption**, not the billing month (it is billed about two months later). | Member 1 - Muhammad Sanaullah |
| `prices.csv` | **Not created yet.** Member 1 builds it with `inputs.build_prices("data/rlng_sngpl_transmission.csv", "data/nepra_b3.csv", "data/prices.csv")`. Everything else reads this file. | Member 1 - Muhammad Sanaullah |

Rules for every row: a working source link, no guessed values, April 2026 left blank.

Electricity base case (see the README): B-3 average energy rate, Rs 27.00 from 11 February 2026 and Rs 31 before that. Record the peak (Rs 35.68) and off-peak (Rs 23.67) rates for the sensitivity range.

To test the pipeline before the real data exists, run `python main.py --demo`. It uses the draft gas prices and a flat dummy electricity charge, and its numbers are not results.
