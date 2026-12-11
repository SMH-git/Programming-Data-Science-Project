# config.py - every constant lives here, with its unit in the comment
CFG = {
    "c_H": 3.0,             # $/kg hydrogen value: headline case; the sweep runs $2 to $4
    "q_g": 0.16,            # MMBtu/kg  proposal's typical value; replace with Member 2's result
    "q_e": 0.13,            # kWh/kg
    "m": 410_625,           # kg per running month  (15,000 x 365/12 x 0.90)
    "F": 181_000,           # $ per month fixed cost (rough; low case 45,000)
    "fx": 276,              # Rs per USD
    "gas_start": 16.9839,   # $/MMBtu, November 2026 notified price
    "elec_start": 0.1064,   # $/kWh, (27.00 + 2.37) / 276
    "N": 10_000,            # simulated years
    "seed": 42,             # fixed so results repeat
    "rule": "B",            # "A" perfect information, "B" decide on last notified price
    "detrend": True,        # remove average monthly drift from the bootstrap
    "prices_path": "data/prices.csv",
}
