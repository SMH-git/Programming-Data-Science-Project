# margin_model.py (Member 3)
import numpy as np
from inputs import load_prices
from montecarlo import simulate_paths, summarise

def unit_margin(gas, elec, cfg):
    """u = c_H - q_g*g - q_e*e   ($ per kg)."""
    return cfg["c_H"] - cfg["q_g"] * gas - cfg["q_e"] * elec

def breakeven_gas(elec, cfg):
    """Gas price ($/MMBtu) at which u = 0."""
    return (cfg["c_H"] - cfg["q_e"] * elec) / cfg["q_g"]

def run_flags(gas, elec, cfg, rule="B"):
    """True where the plant runs. Rule A looks at this month, rule B at last month's price."""
    if rule == "A":
        return unit_margin(gas, elec, cfg) >= 0
    first_g = np.full((gas.shape[0], 1), cfg["gas_start"])
    first_e = np.full((gas.shape[0], 1), cfg["elec_start"])
    gas_prev = np.hstack([first_g, gas[:, :-1]])          # shift right by one month
    elec_prev = np.hstack([first_e, elec[:, :-1]])
    return unit_margin(gas_prev, elec_prev, cfg) >= 0

def monthly_profit(gas, elec, cfg, rule="B"):
    """Return Z (profit per month) and running flags, both shape (N, 12)."""
    u = unit_margin(gas, elec, cfg)                       # profit uses the ACTUAL price
    running = run_flags(gas, elec, cfg, rule)
    Z = np.where(running, cfg["m"] * u - cfg["F"], -cfg["F"])
    return Z, running

def run_case(cfg):
    """One full run. Everyone else calls this."""
    prices = load_prices(cfg["prices_path"], cfg["fx"])
    gas, elec = simulate_paths(prices, cfg["N"], cfg["seed"], cfg["detrend"], cfg["gas_start"])
    Z, running = monthly_profit(gas, elec, cfg, cfg["rule"])
    out = summarise(Z, running, cfg)
    Z_always = cfg["m"] * unit_margin(gas, elec, cfg) - cfg["F"]       # no shutdown rule
    out["mean_profit_no_rule"] = Z_always.sum(axis=1).mean()
    out.update({"gas": gas, "Z": Z, "running": running, "Z_no_rule": Z_always})
    return out
