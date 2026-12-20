# margin_model.py: the economics, and the centre of the project. It takes q_g (process_model.py) and the
# simulated prices (montecarlo.py) and works out the margin per kg of hydrogen, the gas price where the
# plant should shut, and the yearly profit with the run-or-shut rule. sensitivity.py, plots.py and
# main.py all use its results.
#
#   u = c_H - q_g*g - q_e*e
#   c_H = hydrogen value ($/kg)
#   q_g = gas per kg of hydrogen (MMBtu/kg), g = gas price ($/MMBtu)
#   q_e = electricity per kg of hydrogen (kWh/kg), e = electricity price ($/kWh)
# If u is positive, every kg sold makes money. If u is negative, every kg loses money,
# so the plant is better off shut and paying only the fixed cost F.
import numpy as np
import pandas as pd

from inputs import load_prices
from montecarlo import simulate_paths, summarise


def unit_margin(gas, elec, cfg):
    """Margin per kg ($/kg). Works for single prices and for arrays."""
    return cfg["c_H"] - cfg["q_g"] * gas - cfg["q_e"] * elec


def breakeven_gas(elec, cfg):
    """Gas price ($/MMBtu) where u = 0. The plant shuts above it."""
    return (cfg["c_H"] - cfg["q_e"] * elec) / cfg["q_g"]


def monthly_profit(gas, elec, cfg):
    """Profit in one month when the prices are known."""
    u = unit_margin(gas, elec, cfg)
    # Running: m kg sold at margin u, minus F. Shut: only F is paid.
    return cfg["m"] * u - cfg["F"] if u >= 0 else -cfg["F"]


def run_years(gas_paths, elec_paths, cfg, can_shut=True):
    """Monthly profit Z and running flags for every simulated year, both of shape (N, 12).

    The plant decides on last month's price (month 1 uses the latest real price) and runs
    if that margin was not negative. It earns its profit at this month's price.
    With can_shut=False it never shuts, which shows what the shutdown rule is worth."""
    u = unit_margin(gas_paths, elec_paths, cfg)

    # Last month's margin, lined up with each month: shift u one column to the right and
    # put the margin at the latest real prices in the first column.
    u_start = unit_margin(cfg["gas_start"], cfg["elec_start"], cfg)
    u_last_month = np.column_stack([np.full(len(u), u_start), u[:, :-1]])

    running = u_last_month >= 0 if can_shut else np.ones(u.shape, dtype=bool)

    # A running month can still lose money: the decision used last month's price,
    # the profit uses this month's. A shut month always costs exactly F.
    Z = np.where(running, cfg["m"] * u - cfg["F"], -cfg["F"])
    return Z, running


def real_months(prices, cfg, last=6):
    """RUN or SHUT, and the profit, for each of the last real months."""
    elec = cfg["elec_start"]                     # electricity held at the latest real value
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
    """Read the price table and simulate the price paths. Returns prices, gas, elec."""
    prices = load_prices(cfg["prices_path"], cfg["fx"])
    gas, elec = simulate_paths(prices, cfg["N"], cfg["seed"], cfg["detrend"],
                               cfg["gas_start"], cfg["elec_start"])
    return prices, gas, elec


def run_case(cfg, paths=None, with_no_rule=True):
    """One full run. Pass paths=(gas, elec) to reuse the same simulated prices.
    Reusing them in the hydrogen price sweep means any difference comes from the hydrogen
    price and not from different random prices."""
    gas, elec = paths if paths is not None else build_paths(cfg)[1:]

    Z, running = run_years(gas, elec, cfg)
    out = {**summarise(Z, running), "gas": gas, "Z": Z, "running": running}

    if with_no_rule:
        # Same prices, but the plant never shuts. Shows what the shutdown rule is worth.
        Z_no_rule, _ = run_years(gas, elec, cfg, can_shut=False)
        out["mean_profit_no_rule"] = Z_no_rule.sum(axis=1).mean()
        out["Z_no_rule"] = Z_no_rule
    return out
