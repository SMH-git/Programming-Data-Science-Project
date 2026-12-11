# sensitivity.py (Member 5)
import numpy as np
import pandas as pd
from margin_model import run_case

def sweep_cH(cfg, values=np.arange(2.0, 4.01, 0.25)):
    """Shutdown risk and profit as the hydrogen value rises. Same seed every time."""
    rows = []
    for c in values:
        r = run_case({**cfg, "c_H": float(c)})
        rows.append({"c_H": float(c), "p_shutdown": r["p_any_shutdown"],
                     "mean_shut_months": r["mean_shut_months"], "mean_profit": r["mean_profit"]})
    return pd.DataFrame(rows)

# name: (low, high, reason)  - every range needs a written reason
RANGES = {
    "q_g":       (0.138, 0.17, "feed-only value at y=1 (Plan) to EIA's 0.17"),
    "gas_start": (10.41, 23.70, "lowest and highest 2026 SNGPL price in our data"),
    "F":         (45_000, 181_000, "low and base fixed-cost cases in the Plan"),
}

def tornado(cfg, ranges=RANGES, output="mean_profit"):
    """Change one input at a time, keep the rest, sort by size of swing."""
    rows = []
    for key, (lo, hi, why) in ranges.items():
        out_lo = run_case({**cfg, key: lo})[output]
        out_hi = run_case({**cfg, key: hi})[output]
        rows.append({"input": key, "low": lo, "high": hi, "out_low": out_lo,
                     "out_high": out_hi, "swing": abs(out_hi - out_lo), "why": why})
    return pd.DataFrame(rows).sort_values("swing", ascending=False)

def scenarios(cfg):
    """Compare named cases using the same seed."""
    cases = {"base": {}, "rule A": {"rule": "A"}, "drift kept": {"detrend": False},
             "stress $23.70": {"gas_start": 23.70}}
    rows = [{"case": n, **{k: run_case({**cfg, **c})[k]
             for k in ("mean_profit", "mean_shut_months", "p_any_shutdown")}}
            for n, c in cases.items()]
    return pd.DataFrame(rows)
