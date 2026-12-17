# Tests for margin_model.py: margin per kg, break-even gas price and the run-or-shut rule.
# They use a small hand-checkable config (not config.py), so the numbers can be redone on paper.
import numpy as np
import pytest
from inputs import to_usd
from margin_model import breakeven_gas, monthly_profit, run_case, run_years, unit_margin


def test_hand_check(hand_cfg):
    e = to_usd(27.00 + 2.37)
    assert unit_margin(16.9839, e, hand_cfg) == pytest.approx(-0.731, abs=0.001)   # plant should shut
    assert breakeven_gas(e, hand_cfg) == pytest.approx(12.41, abs=0.01)
    assert monthly_profit(16.9839, e, hand_cfg) == -hand_cfg["F"]


def test_sign_flips_at_breakeven(hand_cfg):
    e = to_usd(27.00 + 2.37)
    g_star = breakeven_gas(e, hand_cfg)
    assert unit_margin(g_star - 0.01, e, hand_cfg) > 0 > unit_margin(g_star + 0.01, e, hand_cfg)


def test_constant_prices_give_the_hand_value_every_month(cfg):
    e = cfg["elec_start"]
    for g in (8.0, 16.9839):
        c = {**cfg, "gas_start": g}
        Z, running = run_years(np.full((5, 12), g), np.full((5, 12), e), c)
        assert np.allclose(Z, monthly_profit(g, e, c))
        assert running.all() == (unit_margin(g, e, c) >= 0)


def test_rule_uses_last_months_price(hand_cfg):
    """Month 1 runs because the start price looked good, but it earns the loss at its own price."""
    c = {**hand_cfg, "gas_start": 8.0, "elec_start": 0.1064}     # u(8.0) > 0, u(20) < 0
    gas = np.array([[20.0, 8.0] + [8.0] * 10])
    elec = np.full((1, 12), 0.1064)
    Z, running = run_years(gas, elec, c)
    assert running[0, 0]                                     # decided on the start price 8.0
    assert Z[0, 0] == pytest.approx(c["m"] * unit_margin(20.0, 0.1064, c) - c["F"])
    assert not running[0, 1]                                 # last month (20.0) was bad: shut
    assert Z[0, 1] == -c["F"]


def test_never_shutting_down_runs_every_month(hand_cfg):
    G, E = np.full((3, 12), 30.0), np.full((3, 12), 0.1064)
    Z, running = run_years(G, E, hand_cfg, can_shut=False)
    assert running.all() and (Z < -hand_cfg["F"]).all()


def test_run_case_shapes_and_repeatability(cfg):
    c = {**cfg, "N": 300}
    a, b = run_case(c), run_case(c)
    assert a["Z"].shape == (300, 12) == a["running"].shape
    assert a["mean_profit"] == b["mean_profit"]


def test_shutdown_rule_is_worth_something_when_gas_is_high(cfg):
    out = run_case({**cfg, "N": 300, "c_H": 2.0})
    assert out["mean_profit"] > out["mean_profit_no_rule"]


def test_run_years_matches_the_rule_applied_month_by_month(hand_cfg):
    """The array version must give the same answer as deciding one month at a time."""
    rng = np.random.default_rng(1)
    gas, elec = rng.uniform(5, 30, (40, 12)), rng.uniform(0.05, 0.2, (40, 12))
    Z, running = run_years(gas, elec, hand_cfg)
    for year in range(40):
        g_before, e_before = hand_cfg["gas_start"], hand_cfg["elec_start"]
        for month in range(12):
            runs = unit_margin(g_before, e_before, hand_cfg) >= 0
            u_now = unit_margin(gas[year, month], elec[year, month], hand_cfg)
            expected = hand_cfg["m"] * u_now - hand_cfg["F"] if runs else -hand_cfg["F"]   # a running month can still lose money
            assert running[year, month] == runs
            assert Z[year, month] == pytest.approx(expected)
            g_before, e_before = gas[year, month], elec[year, month]
