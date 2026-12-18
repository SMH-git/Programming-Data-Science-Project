# tests/test_sensitivity.py: checks for sensitivity.py (Member 5)
# Run from the repo root:  python -m pytest tests/test_sensitivity.py
import copy

import numpy as np
import pandas as pd

import sensitivity as s
from config import CFG


def test_shutdown_probability_never_rises_with_hydrogen_value():
    p = s.sweep_cH()["p_shutdown"].to_numpy()
    assert np.all(np.diff(p) <= 1e-12)


def test_mean_shutdown_months_never_rise_with_hydrogen_value():
    m = s.sweep_cH()["mean_shutdown_months"].to_numpy()
    assert np.all(np.diff(m) <= 1e-12)


def test_same_seed_gives_identical_numbers():
    assert s.evaluate(c_H=2.5) == s.evaluate(c_H=2.5)


def test_base_config_is_not_modified():
    before = copy.deepcopy(CFG)
    s.evaluate(c_H=3.7, q_g=0.15)
    s.evaluate(elec_scale=1.3, fx=288)
    assert CFG == before


def test_unknown_setting_raises_error():
    try:
        s.evaluate(not_a_setting=1)
    except KeyError:
        return
    raise AssertionError("a typo in a setting name should raise KeyError")


def test_fixed_cost_changes_profit_but_not_shutdown_probability():
    lo, hi = s.evaluate(F=45_000), s.evaluate(F=181_000)
    assert lo["p_shutdown"] == hi["p_shutdown"]
    assert lo["mean_profit"] > hi["mean_profit"]


def test_perfect_information_is_never_worse_than_late_notification():
    r = s.evaluate(extras=True, c_H=2.5)
    assert r["mean_profit_rule_A"] >= r["mean_profit"] - 1e-6
    assert r["cost_of_late_notice"] >= -1e-6


def test_cheap_system_gas_means_no_shutdowns_at_base_hydrogen_value():
    r = s.evaluate(fixed_gas=2300 / CFG["fx"])
    assert r["p_shutdown"] == 0


def test_tornado_is_sorted_labelled_and_has_reasons():
    df = s.tornado("mean_profit")
    assert (df["abs_swing"].diff().dropna() <= 1e-9).all()
    assert (df["output_measured"] == "mean_profit").all()
    assert df["reason"].str.len().min() > 0


def test_tornado_on_shutdown_probability_gives_zero_swing_for_fixed_cost():
    df = s.tornado("p_shutdown")
    assert df[df["input"].str.startswith("Fixed cost")].iloc[0]["swing"] == 0


def test_save_tables_writes_all_csvs(tmp_path):
    s.save_tables(outdir=str(tmp_path))
    for name in ["sweep_cH.csv", "tornado_mean_profit.csv",
                 "tornado_p_shutdown.csv", "scenarios.csv"]:
        assert not pd.read_csv(tmp_path / name).empty


def test_sweep_has_p10_and_p90_for_the_figure():
    sw = s.sweep_cH([3.0])
    assert {"p10_profit", "p90_profit"} <= set(sw.columns)
    assert sw["p10_profit"].iloc[0] <= sw["mean_profit"].iloc[0] <= sw["p90_profit"].iloc[0]
