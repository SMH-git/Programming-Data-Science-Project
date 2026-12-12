# sensitivity.py (Member 5)
import pandas as pd

from margin_model import build_paths, run_case

H2_PRICES = [2.00, 2.25, 2.50, 2.75, 3.00, 3.25, 3.50, 3.75, 4.00]    # $/kg


def sweep_cH(cfg, values=H2_PRICES):
    """Profit and shutdown months as the hydrogen value rises. The SAME simulated prices
    are used for every value, so only the hydrogen price changes."""
    _, gas, elec = build_paths(cfg)
    rows = []
    for c in values:
        r = run_case({**cfg, "c_H": float(c)}, paths=(gas, elec), with_no_rule=False)
        rows.append({"c_H": float(c), "mean_profit": r["mean_profit"],
                     "p10_profit": r["p10_profit"], "p90_profit": r["p90_profit"],
                     "mean_shut_months": r["mean_shut_months"]})
    return pd.DataFrame(rows)
