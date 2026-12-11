"""Run the whole pipeline once and print the headline numbers.

    python main.py           uses data/prices.csv (built by Member 1)
    python main.py --demo    uses draft gas prices plus a DUMMY electricity charge
                             (for testing the pipeline; the numbers are not results)
"""
import argparse
import os

from config import CFG
from inputs import make_demo_prices
from margin_model import run_case

KEYS = ("mean_profit", "p10_profit", "p90_profit", "mean_margin",
        "mean_shut_months", "p_any_shutdown", "se_p_any_shutdown", "mean_profit_no_rule")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--demo", action="store_true", help="use dummy electricity data")
    args = parser.parse_args()

    cfg = dict(CFG)
    if args.demo:
        os.makedirs("results", exist_ok=True)
        cfg["prices_path"] = make_demo_prices("results/demo_prices.csv")
        print("DEMO MODE: dummy electricity table. These numbers are NOT results.\n")
    elif not os.path.exists(cfg["prices_path"]):
        raise SystemExit(f"{cfg['prices_path']} not found. Member 1 builds it "
                         "(see data/README.md). To test the pipeline now, run: python main.py --demo")

    out = run_case(cfg)
    for k in KEYS:
        print(f"{k:22s} {out[k]:,.4f}")


if __name__ == "__main__":
    main()
