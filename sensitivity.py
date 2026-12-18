# sensitivity.py: hydrogen-value sweep, tornado tables and scenario runs (Member 5)
#
# Question answered here: how does shutdown risk change as hydrogen value rises, and
# which input matters most?
#
# Every case copies the base CFG, changes ONE thing, and calls margin_model.run_case().
# The random seed is never changed, so every case sees the same random price draws and
# differences between cases come from the input we changed, not from simulation noise.
# The base CFG in config.py is never modified.
#
# Tables written to results/ for Member 6 (plain CSV, ready to plot):
#   sweep_cH.csv             P(shutdown), shutdown months and profit against hydrogen value
#   tornado_mean_profit.csv  swing in mean annual profit for each input ($)
#   tornado_p_shutdown.csv   swing in P(at least one shutdown month) for each input
#   scenarios.csv            named scenarios (system gas, drift kept, stress price, ...)
import copy
import os

import numpy as np
import pandas as pd

from config import CFG
from margin_model import build_paths, run_case, unit_margin

OUTDIR = "results"

# Settings that change the simulated price paths themselves. If a case changes one of
# these, the paths must be rebuilt (with the SAME seed). Otherwise the base paths are reused.
PATH_KEYS = {"fx", "gas_start", "elec_start", "detrend", "N", "seed", "prices_path"}

_cache = {}


def base_paths():
    """Gas and electricity paths for the unchanged base CFG, built once and reused."""
    if "paths" not in _cache:
        _cache["paths"] = tuple(build_paths(CFG)[1:])
    return _cache["paths"]


def make_cfg(**changes):
    """A COPY of CFG with the given settings changed. A typo in a name raises an error."""
    unknown = set(changes) - set(CFG)
    if unknown:
        raise KeyError(f"Not in config.py: {sorted(unknown)}")
    cfg = copy.deepcopy(CFG)
    cfg.update(changes)
    return cfg


def profit_rule_A(gas, elec, cfg):
    """Rule A, perfect information: the plant sees THIS month's price before deciding.
    It runs when u >= 0 and shuts otherwise, so a running month never loses on margin."""
    u = unit_margin(gas, elec, cfg)
    return np.where(u >= 0, cfg["m"] * u - cfg["F"], -cfg["F"])


def evaluate(elec_scale=1.0, fixed_gas=None, extras=False, **changes):
    """Run one case and return a flat dict of results.

    changes     : any CFG settings to change, e.g. c_H=2.5 or q_g=0.15
    elec_scale  : multiply every electricity price by this factor (electricity price range)
    fixed_gas   : hold gas at this constant $/MMBtu in every month (system-gas case)
    extras      : also compute rule A profit and the no-shutdown-rule profit
    """
    cfg = make_cfg(**changes)
    rebuild = bool(set(changes) & PATH_KEYS) or elec_scale != 1.0 or fixed_gas is not None

    if rebuild:
        # Same seed in cfg, so the random draws are identical to the base case.
        gas, elec = build_paths(cfg)[1:]
    else:
        gas, elec = base_paths()

    if elec_scale != 1.0:
        elec = elec * elec_scale
        cfg["elec_start"] = cfg["elec_start"] * elec_scale   # month-1 decision uses it too
    if fixed_gas is not None:
        gas = np.full_like(gas, fixed_gas)
        cfg["gas_start"] = fixed_gas

    out = run_case(cfg, paths=(gas, elec), with_no_rule=extras)
    Z, shut = out["Z"], ~out["running"]
    annual = Z.sum(axis=1)

    res = {
        "p_shutdown": float(shut.any(axis=1).mean()),          # P(at least one shut month)
        "mean_shutdown_months": float(shut.sum(axis=1).mean()),
        "mean_profit": float(annual.mean()),                   # $ per year, with shutdown rule
        "p10_profit": float(out["p10_profit"]),                # $ per year, bad-year level
        "p90_profit": float(out["p90_profit"]),                # $ per year, good-year level
        "mean_margin": float(annual.mean() / (12 * cfg["m"] * cfg["c_H"])),
    }
    if extras:
        res["mean_profit_rule_A"] = float(profit_rule_A(gas, elec, cfg).sum(axis=1).mean())
        res["mean_profit_no_shutdown"] = float(out["mean_profit_no_rule"])
        res["cost_of_late_notice"] = res["mean_profit_rule_A"] - res["mean_profit"]
    return res


# ---------------------------------------------------------------------------
# Step 1: hydrogen-value sweep
# ---------------------------------------------------------------------------
def sweep_cH(cH_values=None):
    """P(shutdown), mean shutdown months and mean profit at each hydrogen value."""
    if cH_values is None:
        cH_values = np.round(np.linspace(2.0, 4.0, 21), 2)      # $0.10 steps
    rows = []
    for cH in cH_values:
        r = evaluate(extras=True, c_H=float(cH))
        rows.append({"c_H_usd_per_kg": float(cH), **r})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Steps 2-3: tornado
# ---------------------------------------------------------------------------
def default_ranges():
    """(input, low label, high label, low settings, high settings, reason)."""
    qg, qe = CFG["q_g"], CFG["q_e"]
    e0, fx0 = CFG["elec_start"], CFG["fx"]
    return [
        ("q_g gas use (MMBtu/kg)", f"{qg * 0.9:.3f}", f"{qg * 1.1:.3f}",
         dict(q_g=qg * 0.9), dict(q_g=qg * 1.1),
         "Base -10% / +10%. PLACEHOLDER: replace with Member 2's q_g sensitivity table. "
         "For reference, EIA implies about 0.141 and 0.17 MMBtu/kg."),
        ("q_e electricity use (kWh/kg)", f"{qe * 0.75:.3f}", f"{qe * 1.25:.3f}",
         dict(q_e=qe * 0.75), dict(q_e=qe * 1.25),
         "Base -25% / +25%. Our assumption: the EIA value 0.13 kWh/kg has no published spread."),
        ("Gas price start (USD/MMBtu)", "10.41", "23.70",
         dict(gas_start=10.41), dict(gas_start=23.70),
         "Observed SNGPL transmission range in 2026: January $10.41 to July $23.70. "
         "Moves the starting price; all simulated paths scale with it."),
        ("Electricity price (Rs/kWh)", "23.67", "35.68",
         dict(elec_scale=23.67 / 27.00), dict(elec_scale=35.68 / 27.00),
         "NEPRA B-3 off-peak Rs 23.67 and peak Rs 35.68 against the Rs 27.00 average. "
         "Applied as a scale factor on the whole electricity price (fuel adjustment included)."),
        ("Exchange rate (Rs/USD)", "276", "288",
         dict(fx=276, elec_start=e0), dict(fx=288, elec_start=e0 * fx0 / 288),
         "SBP customer rate Rs 276 against the one-year forward Rs 287.20 (4 Dec 2026). "
         "Gas is priced in dollars, so this only changes the rupee electricity price."),
        ("Fixed cost F (USD/month)", "45,000", "181,000",
         dict(F=45_000), dict(F=181_000),
         "Low: $0.11/kg linear scaling. High (base): 0.6-power scaling from the EIA reference plant. "
         "Both rough. F changes profit but never the run-or-shut decision."),
    ]


def tornado(output="mean_profit", ranges=None):
    """One-at-a-time sensitivity of ONE output, sorted by size of swing (largest first).
    swing = result at high input - result at low input.
    output is 'mean_profit' (USD/year) or 'p_shutdown' (probability)."""
    if output not in ("mean_profit", "p_shutdown", "mean_shutdown_months", "mean_margin"):
        raise ValueError("output must be mean_profit, p_shutdown, mean_shutdown_months or mean_margin")
    ranges = default_ranges() if ranges is None else ranges
    base = evaluate()[output]

    rows = []
    for name, low_label, high_label, low_set, high_set, reason in ranges:
        lo = evaluate(**low_set)[output]
        hi = evaluate(**high_set)[output]
        rows.append({
            "input": name, "low_input": low_label, "high_input": high_label,
            "output_measured": output, "base_result": base,
            "result_at_low": lo, "result_at_high": hi,
            "swing": hi - lo, "abs_swing": abs(hi - lo), "reason": reason,
        })
    df = pd.DataFrame(rows).sort_values("abs_swing", ascending=False)
    return df.reset_index(drop=True)


# ---------------------------------------------------------------------------
# Step 4: scenarios
# ---------------------------------------------------------------------------
def scenarios():
    """Named scenarios. Each row has rule B results (the base decision rule) plus the rule A
    profit and the no-shutdown profit, so rule A against B appears for every scenario.
    cost_of_late_notice = rule A profit - rule B profit."""
    system_gas_usd = 2300.0 / CFG["fx"]          # Rs 2,300/MMBtu at the base exchange rate
    cases = [
        ("Base case (transmission gas, drift removed)", {}, ""),
        ("System gas Rs 2,300/MMBtu (held constant)", {"fixed_gas": system_gas_usd},
         f"${system_gas_usd:.2f}/MMBtu at Rs {CFG['fx']}/USD"),
        ("Drift kept (raw bootstrap)", {"detrend": False},
         "Raw changes average about +1.6% per month, so prices trend upward"),
        ("Stress: July-level gas $23.70", {"gas_start": 23.70},
         "Starting price set to the July 2026 transmission price"),
    ]
    rows = []
    for label, changes, note in cases:
        rows.append({"scenario": label, "note": note, **evaluate(extras=True, **changes)})

    # Needs a distribution-stage gas price series, which the current price table
    # does not feed into the simulation. Recorded so the gap is visible, not hidden.
    rows.append({"scenario": "Distribution-stage gas",
                 "note": "NOT RUN: needs a distribution-stage price series from Member 1/4"})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Save everything for Member 6
# ---------------------------------------------------------------------------
def save_tables(outdir=OUTDIR):
    os.makedirs(outdir, exist_ok=True)
    tables = {
        "sweep_cH.csv": sweep_cH(),
        "tornado_mean_profit.csv": tornado("mean_profit"),
        "tornado_p_shutdown.csv": tornado("p_shutdown"),
        "scenarios.csv": scenarios(),
    }
    for name, df in tables.items():
        path = os.path.join(outdir, name)
        df.to_csv(path, index=False)
        print(f"saved {path} ({len(df)} rows)")
    return tables


if __name__ == "__main__":
    save_tables()
