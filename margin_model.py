# margin_model.py: margin per kg, break-even gas price and the monthly run-or-shut profit
import numpy as np
import pandas as pd

from inputs import load_prices
from montecarlo import simulate_paths, summarise


def unit_margin(gas, elec, cfg):
    """u = c_H - q_g*g - q_e*e   ($ per kg)."""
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
    n_years = len(gas_paths)
    Z = np.zeros((n_years, 12))
    running = np.ones((n_years, 12), dtype=bool)
    for year in range(n_years):
        g_before, e_before = cfg["gas_start"], cfg["elec_start"]
        for month in range(12):
            g, e = gas_paths[year, month], elec_paths[year, month]
            if can_shut and unit_margin(g_before, e_before, cfg) < 0:
                running[year, month] = False
                Z[year, month] = -cfg["F"]                       # shut: only pay F
            else:
                Z[year, month] = cfg["m"] * unit_margin(g, e, cfg) - cfg["F"]
            g_before, e_before = g, e
    return Z, running


def real_months(prices, cfg, last=6):
    """RUN or SHUT, and the profit, for each of the last real months (prices known in advance)."""
    rows = []
    real = prices.dropna(subset=["gas_usd_mmbtu"]).tail(last)
    for month, g in zip(real["month"], real["gas_usd_mmbtu"]):
        u = unit_margin(g, cfg["elec_start"], cfg)
        rows.append({"month": month.strftime("%b %Y"), "gas_price": g,
                     "gas_cost_per_kg": cfg["q_g"] * g, "u_margin_per_kg": u,
                     "decision": "RUN" if u >= 0 else "SHUT",
                     "monthly_profit": monthly_profit(g, cfg["elec_start"], cfg)})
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
    if paths is None:
        _, gas, elec = build_paths(cfg)
    else:
        gas, elec = paths
    Z, running = run_years(gas, elec, cfg)
    out = summarise(Z, running)
    out.update({"gas": gas, "Z": Z, "running": running})
    if with_no_rule:
        Z_no_rule, _ = run_years(gas, elec, cfg, can_shut=False)
        out["mean_profit_no_rule"] = Z_no_rule.sum(axis=1).mean()
        out["Z_no_rule"] = Z_no_rule
    return out
