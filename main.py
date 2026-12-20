"""main.py: the one command that runs the whole project, from the price table to the figures.
It reads data/prices.csv, simulates the prices, runs the plant model, prints the headline numbers,
saves the tables to results/ and draws the six figures to figures/.

    python main.py        reads data/prices.csv (see data/README.md)
"""
import os

import pandas as pd

import plots
from config import CFG
from margin_model import breakeven_gas, build_paths, real_months, run_case
from sensitivity import save_tables


def main():
    cfg = dict(CFG)
    if not os.path.exists(cfg["prices_path"]):
        raise SystemExit(f"{cfg['prices_path']} not found. Run main.py from the repository folder. "
                         "The price tables are described in data/README.md.")

    prices, gas, elec = build_paths(cfg)
    out = run_case(cfg, paths=(gas, elec))
    table = real_months(prices, cfg)
    g_star = breakeven_gas(cfg["elec_start"], cfg)
    cost = cfg["q_g"] * cfg["gas_start"] + cfg["q_e"] * cfg["elec_start"]

    print(f"Cost of 1 kg of hydrogen at the latest prices: ${cost:.2f}; it sells for ${cfg['c_H']:.2f}")
    print(f"Shut-down gas price g*: ${g_star:.2f} per MMBtu")
    print(f"Hydrogen price where the latest month breaks even: ${cost:.2f} per kg\n")
    print(f"{cfg['N']:,} simulated years at c_H = ${cfg['c_H']:.2f} per kg (million $ per year):")
    print(f"   mean {out['mean_profit'] / 1e6:+.2f}   P10 {out['p10_profit'] / 1e6:+.2f}"
          f"   P90 {out['p90_profit'] / 1e6:+.2f}   months shut {out['mean_shut_months']:.2f}")
    print(f"   never shutting down: mean {out['mean_profit_no_rule'] / 1e6:+.2f}\n")

    # sensitivity.py runs the hydrogen price sweep, the tornado and the scenarios and saves its four tables.
    # plots.py uses shorter column names for the sweep, so we rename them here.
    tables = save_tables()
    sweep = tables["sweep_cH.csv"].rename(
        columns={"c_H_usd_per_kg": "c_H", "mean_shutdown_months": "mean_shut_months"})
    print("\nHydrogen price sweep (million $ per year):")
    for _, r in sweep.iterrows():
        print(f"   ${r['c_H']:.2f}   mean {r['mean_profit'] / 1e6:+6.2f}   P10 {r['p10_profit'] / 1e6:+6.2f}"
              f"   P90 {r['p90_profit'] / 1e6:+6.2f}   months shut {r['mean_shut_months']:5.2f}")

    os.makedirs("results", exist_ok=True)
    pd.DataFrame([{k: out[k] for k in ("mean_profit", "p10_profit", "p90_profit",
                                       "mean_shut_months", "mean_profit_no_rule")}]).to_csv(
        "results/headline.csv", index=False)
    table.to_csv("results/margin_each_month.csv", index=False)

    history = prices["gas_usd_mmbtu"].dropna().tolist()
    plots.save(plots.plot_price_fan(gas, history, g_star), "1_gas_prices_and_simulation")
    plots.save(plots.plot_real_months(table), "2_profit_each_month")
    plots.save(plots.plot_profit_hist(out["Z"], out["Z_no_rule"]), "3_yearly_profit")
    plots.save(plots.plot_h2_effect(sweep), "4_effect_of_h2_price")
    plots.save(plots.plot_shutdown_probability(sweep), "5_shutdown_probability")
    plots.save(plots.plot_tornado(tables["tornado_mean_profit.csv"]), "6_tornado_mean_profit")
    print("\nSaved tables to results/ and figures to figures/")


if __name__ == "__main__":
    main()
