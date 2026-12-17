# margin_model.py: margin per kg, break-even gas price and the monthly run-or-shut profit
#
# This is the economic heart of the project. Everything here comes down to one number,
# the margin per kg of hydrogen:  u = c_H - q_g*g - q_e*e
#   c_H = hydrogen selling price ($/kg)
#   q_g = gas used per kg of hydrogen (MMBtu/kg)   g = gas price ($/MMBtu)
#   q_e = electricity used per kg (kWh/kg)         e = electricity price ($/kWh)
# If u is positive the plant makes money on every kg it sells. If u is negative, every kg
# loses money, so the plant is better off shut and paying only the fixed cost F.
#
# In the pipeline: montecarlo.py supplies the simulated prices, this file turns them into
# monthly profit with the run-or-shut rule, and main.py and sensitivity.py call it.
import numpy as np
import pandas as pd

from inputs import load_prices
from montecarlo import simulate_paths, summarise


def unit_margin(gas, elec, cfg):
    """u = c_H - q_g*g - q_e*e   ($ per kg). Works for single prices and for arrays."""
    # No loops needed: numpy applies this to a whole table of simulated prices in one go.
    return cfg["c_H"] - cfg["q_g"] * gas - cfg["q_e"] * elec


def breakeven_gas(elec, cfg):
    """Gas price ($/MMBtu) at which u = 0. The plant shuts above it."""
    # Set u = 0 in the formula above and solve for g.
    return (cfg["c_H"] - cfg["q_e"] * elec) / cfg["q_g"]


def monthly_profit(gas, elec, cfg):
    """Profit in one month when the prices are known."""
    u = unit_margin(gas, elec, cfg)
    # Running: m kg sold at margin u, minus the fixed cost F. Shut: we only pay F.
    return cfg["m"] * u - cfg["F"] if u >= 0 else -cfg["F"]


def run_years(gas_paths, elec_paths, cfg, can_shut=True):
    """Returns monthly profit Z and running flags for every simulated year, both of shape (N, 12).
    The plant decides on last month's price (in month 1, the latest real price) and runs
    if that margin wasn't negative. It earns its profit at this month's actual price.
    With can_shut=False it never shuts down, which shows what the shutdown rule is worth."""
    # Margin in every month of every simulated year, all at once.
    u = unit_margin(gas_paths, elec_paths, cfg)

    # The plant can't see this month's price when it decides, only last month's. So we line
    # up "last month's margin" next to each month: shift u one column to the right, and
    # fill the first column (month 1) with the margin at the latest real prices.
    u_start = unit_margin(cfg["gas_start"], cfg["elec_start"], cfg)
    u_last_month = np.column_stack([np.full(len(u), u_start), u[:, :-1]])

    # Run whenever last month's margin was zero or better. The no-rule case just runs always.
    running = u_last_month >= 0 if can_shut else np.ones(u.shape, dtype=bool)

    # A running month can still lose money, because the decision used last month's price
    # but the profit uses this month's. A shut month always costs exactly F.
    Z = np.where(running, cfg["m"] * u - cfg["F"], -cfg["F"])
    return Z, running


def real_months(prices, cfg, last=6):
    """RUN or SHUT, and the profit, for each of the last real months (prices known in advance)."""
    # Electricity is held at the latest real value for every row, since this table is only
    # meant as a quick look at what recent gas prices would have done to the plant.
    elec = cfg["elec_start"]

    # Keep only months where we actually have a gas price (some are blank on purpose).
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
    # Same seed gives the same paths every time, so results are repeatable.
    gas, elec = simulate_paths(prices, cfg["N"], cfg["seed"], cfg["detrend"],
                               cfg["gas_start"], cfg["elec_start"])
    return prices, gas, elec


def run_case(cfg, paths=None, with_no_rule=True):
    """One full run, used by the other modules. With paths=(gas, elec) it reuses the same
    simulated prices, as the hydrogen price sweep does."""
    # Reusing the paths matters for the sweep: if each hydrogen price got fresh random
    # prices, we couldn't tell a real effect from simulation noise.
    gas, elec = paths if paths is not None else build_paths(cfg)[1:]

    Z, running = run_years(gas, elec, cfg)
    out = {**summarise(Z, running), "gas": gas, "Z": Z, "running": running}

    if with_no_rule:
        # Same prices, but the plant is never allowed to shut. Comparing the two means
        # shows what the shutdown rule is actually worth.
        Z_no_rule, _ = run_years(gas, elec, cfg, can_shut=False)
        out["mean_profit_no_rule"] = Z_no_rule.sum(axis=1).mean()
        out["Z_no_rule"] = Z_no_rule
    return out
