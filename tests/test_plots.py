# Tests for plots.py: every figure has labelled axes, and the figures also draw from the real tables.
import os

import pandas as pd

import plots

RESULTS = os.path.join(os.path.dirname(__file__), "..", "results")


def check_labels(fig):
    for ax in fig.axes:
        assert ax.get_xlabel() or ax.get_ylabel()
        assert ax.get_title() or ax.get_ylabel()


def test_figures_have_labels(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)                       # save() writes into ./figures
    fake = plots.fake_results()
    figs = (plots.plot_price_fan(fake["gas"], [11.0, 12.0, 13.0], 19.0),
            plots.plot_price_fan(fake["gas"]),
            plots.plot_real_months(fake["months"]),
            plots.plot_profit_hist(fake["Z"], fake["Z_no_rule"]),
            plots.plot_h2_effect(fake["sweep"]),
            plots.plot_shutdown_probability(fake["sweep"]),
            plots.plot_tornado(fake["tornado"]))
    for fig in figs:
        check_labels(fig)
    plots.save(figs[0], "test_fan")
    assert (tmp_path / "figures" / "test_fan.png").exists()


def test_tornado_has_one_bar_pair_per_input():
    fake = plots.fake_results()
    fig = plots.plot_tornado(fake["tornado"])
    assert len(fig.axes[0].get_yticklabels()) == len(fake["tornado"])
    assert len(fig.axes[0].patches) == 2 * len(fake["tornado"])    # a low bar and a high bar each


def test_figures_draw_from_the_real_results_tables():
    sweep = pd.read_csv(os.path.join(RESULTS, "sweep_cH.csv")).rename(
        columns={"c_H_usd_per_kg": "c_H", "mean_shutdown_months": "mean_shut_months"})
    tornado = pd.read_csv(os.path.join(RESULTS, "tornado_mean_profit.csv"))
    shut = pd.read_csv(os.path.join(RESULTS, "tornado_p_shutdown.csv"))
    for fig in (plots.plot_h2_effect(sweep), plots.plot_shutdown_probability(sweep),
                plots.plot_tornado(tornado),
                plots.plot_tornado(shut, scale=1, xlabel="Probability of at least one shut month")):
        check_labels(fig)
