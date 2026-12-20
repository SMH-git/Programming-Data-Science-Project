# config.py: every setting of the project in one place (prices file, plant size, costs, hydrogen value, seed).
# The model, the simulation, the sensitivity runs, the figures and the notebook all read CFG,
# so a number changed here changes the whole project.
# Where each number comes from: references.txt (the "ref" numbers below).
CFG = {
    "c_H": 3.0,             # $/kg, hydrogen value. Our own choice; the sweep runs $2 to $4
    "q_g": 0.1681,          # MMBtu/kg, gas per kg of hydrogen. Output of process_model.gas_needed()
    "q_e": 0.13,            # kWh/kg, electricity per kg of hydrogen (ref 7)
    "m": 410_625,           # kg per running month: 15,000 kg/day x 365/12 x 0.90
    "F": 181_000,           # $/month fixed cost, scaled up from EIA's $0.11/kg (ref 7). Rough
    "fx": 276,              # Rs per USD (ref 8)
    "gas_start": 16.9839,   # $/MMBtu, November 2026 price
    "elec_start": 0.1066,   # $/kWh, October 2026: (27.00 + 2.4155) / 276
    "N": 10_000,            # simulated years
    "seed": 42,             # fixed so the results repeat
    "detrend": True,        # remove the average monthly price rise from the simulation
    "prices_path": "data/prices.csv",
}
