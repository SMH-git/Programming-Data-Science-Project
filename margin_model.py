# margin_model.py: margin per kg, break-even gas price and the monthly run-or-shut profit
import numpy as np
import pandas as pd

from inputs import load_prices
from montecarlo import simulate_paths, summarise


def unit_margin(gas, elec, cfg):
    """u = c_H - q_g*g - q_e*e   ($ per kg). Works for single prices and for arrays."""
    return cfg["c_H"] - cfg["q_g"] * gas - cfg["q_e"] * elec


def breakeven_gas(elec, cfg):
    """Gas price ($/MMBtu) at which u = 0. The plant shuts above it."""
    return (cfg["c_H"] - cfg["q_e"] * elec) / cfg["q_g"]


def monthly_profit(gas, elec, cfg):
    """Profit in one month when the prices are known."""
    u = unit_margin(gas, elec, cfg)
    return cfg["m"] * u - cfg["F"] if u >= 0 else -cfg["F"]      # shut month: only pay F


def run_years(gas_paths, elec_paths, cfg, can_shut=True):
    """Returns monthly profit Z and running flags for every simulated year, both of shape (N, 12).
    The plant decides on last month's price (in month 1, the latest real price) and runs
    if that margin wasn't negative. It earns its profit at this month's actual price.
    With can_shut=False it never shuts down, which shows what the shutdown rule is worth."""
    u = unit_margin(gas_paths, elec_paths, cfg)                  # margin in each month
    u_start = unit_margin(cfg["gas_start"], cfg["elec_start"], cfg)
    u_last_month = np.column_stack([np.full(len(u), u_start), u[:, :-1]])
    running = u_last_month >= 0 if can_shut else np.ones(u.shape, dtype=bool)
    Z = np.where(running, cfg["m"] * u - cfg["F"], -cfg["F"])    # shut month: only pay F
    return Z, running


def real_months(prices, cfg, last=6):
    """RUN or SHUT, and the profit, for each of the last real months (prices known in advance)."""
    elec = cfg["elec_start"]
    real = prices.dropna(subset=["gas_usd_mmbtu"]).tail(last)
    rows = []
    for month, gas in zip(real["month"], real["gas_usd_mmbtu"]):
        u = unit_margin(gas, elec, cfg)
        rows.append({"month": month.strftime("%b %Y"), "gas_price": gas,
                     "gas_cost_per_kg": cfg["q_g"] * gas, "u_margin_per_kg": u,
                     "decision": "RUN" if u >= 0 else "SHUT",
                     "monthly_profit": monthly_profit(gas, elec, cfg)})
    return pd.DataFrame(rows)


def build_paths(cfg):
    """Reads the price table and simulates the price paths. Returns prices, gas, elec."""
    prices = load_prices(cfg["prices_path"], cfg["fx"])
    gas, elec = simulate_paths(prices, cfg["N"], cfg["seed"], cfg["detrend"],
                               cfg["gas_start"], cfg["elec_start"])
    return prices, gas, elec


def run_case(cfg, paths=None, with_no_rule=True):
    """One full run, used by the other modules. With paths=(gas, elec) it reuses the same
    simulated prices, as the hydrogen price sweep does."""
    gas, elec = paths if paths is not None else build_paths(cfg)[1:]
    Z, running = run_years(gas, elec, cfg)
    out = {**summarise(Z, running), "gas": gas, "Z": Z, "running": running}
    if with_no_rule:
        Z_no_rule, _ = run_years(gas, elec, cfg, can_shut=False)
        out["mean_profit_no_rule"] = Z_no_rule.sum(axis=1).mean()
        out["Z_no_rule"] = Z_no_rule
    return out
