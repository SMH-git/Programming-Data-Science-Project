# config.py: every constant lives here, with its unit noted in the comment.
# The other modules import CFG from this file instead of hard-coding numbers.
CFG = {
    "c_H": 3.0,             # $/kg hydrogen value: our own judgment. Headline case; the sweep runs $2 to $4
    "q_g": 0.1681,          # MMBtu/kg  from process_model.gas_needed() with its default assumptions (HHV).
                            # heat_recovered (0.28) is a fitted assumption, see the process_model docstring
    "q_e": 0.13,            # kWh/kg    US EIA AEO2026 Hydrogen Market Module, Table 2 (SMR)
    "m": 410_625,           # kg per running month  (15,000 x 365/12 x 0.90)
    "F": 181_000,           # $ per month fixed cost: EIA $0.11/kg scaled up to our small plant (rough)
    "fx": 276,              # Rs per USD  (SBP customer rates, 2 Dec 2026)
    "gas_start": 16.9839,   # $/MMBtu, November 2026 notified price
    "elec_start": 0.1066,   # $/kWh, October 2026: (27.00 + 2.4155) / 276
    "N": 10_000,            # simulated years
    "seed": 42,             # fixed so results repeat
    "detrend": True,        # remove the average monthly price rise from the bootstrap
    "prices_path": "data/prices.csv",
}
