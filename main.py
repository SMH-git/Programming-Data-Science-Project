"""Runs the whole pipeline, prints the headline numbers, and saves the tables to results/ and the figures to figures/.

    python main.py           uses data/prices.csv (see data/README.md)
    python main.py --demo    uses the gas prices and a dummy electricity charge.
                             It only tests the pipeline. It saves nothing, and its
                             numbers are not results.
"""
import argparse
import os

import pandas as pd

import plots
from config import CFG
from inputs import make_demo_prices
from margin_model import breakeven_gas, build_paths, real_months, run_case
from sensitivity import save_tables

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--demo", action="store_true", help="use dummy electricity data")
    args = parser.parse_args()

    cfg = dict(CFG)
    if args.demo:
        os.makedirs("results", exist_ok=True)
        cfg["prices_path"] = make_demo_prices("results/demo_prices.csv")
        print("Demo mode: dummy electricity table. These numbers are not results.\n")
    elif not os.path.exists(cfg["prices_path"]):
        raise SystemExit(f"{cfg['prices_path']} not found. It is built from the two tables described in "
                         "data/README.md. The pipeline runs without it with: python main.py --demo")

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
    if args.demo:
        print("Hydrogen price sweep and sensitivity tables: skipped in demo mode (they read data/prices.csv)")
        return
    # Member 5's module runs the sweep, the tornado and the scenarios and saves its four tables.
    # plots.py uses shorter column names for the sweep, so it is renamed for the figures.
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
