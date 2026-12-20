# Tests for plots.py: every figure has labelled axes, and the figures draw from the real model results and tables.
import os

import pandas as pd

import plots
from margin_model import build_paths, real_months, run_case

RESULTS = os.path.join(os.path.dirname(__file__), "..", "results")


def read_table(name):
    return pd.read_csv(os.path.join(RESULTS, name))


def read_sweep():
    return read_table("sweep_cH.csv").rename(
        columns={"c_H_usd_per_kg": "c_H", "mean_shutdown_months": "mean_shut_months"})


def check_labels(fig):
    for ax in fig.axes:
        assert ax.get_xlabel() or ax.get_ylabel()
        assert ax.get_title() or ax.get_ylabel()


def test_figures_have_labels(cfg, tmp_path, monkeypatch):
    cfg = {**cfg, "N": 300}                           # a small run is enough to draw from
    prices, gas, elec = build_paths(cfg)
    out = run_case(cfg, paths=(gas, elec))
    months = real_months(prices, cfg)
    sweep = read_sweep()
    figs = (plots.plot_price_fan(gas, prices["gas_usd_mmbtu"].dropna().tolist(), 19.0),
            plots.plot_price_fan(gas),
            plots.plot_real_months(months),
            plots.plot_profit_hist(out["Z"], out["Z_no_rule"]),
            plots.plot_h2_effect(sweep),
            plots.plot_shutdown_probability(sweep),
            plots.plot_tornado(read_table("tornado_mean_profit.csv")))
    for fig in figs:
        check_labels(fig)
    monkeypatch.chdir(tmp_path)                       # save() writes into ./figures
    plots.save(figs[0], "test_fan")
    assert (tmp_path / "figures" / "test_fan.png").exists()


def test_tornado_has_one_bar_pair_per_input():
    table = read_table("tornado_mean_profit.csv")
    fig = plots.plot_tornado(table)
    assert len(fig.axes[0].get_yticklabels()) == len(table)
    assert len(fig.axes[0].patches) == 2 * len(table)    # a low bar and a high bar each


def test_tornado_of_shutdown_probability_is_labelled():
    shut = read_table("tornado_p_shutdown.csv")
    fig = plots.plot_tornado(shut, scale=1, xlabel="Probability of at least one shut month")
    check_labels(fig)
