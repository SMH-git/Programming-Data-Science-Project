import numpy as np
import pytest
from inputs import to_usd
from margin_model import breakeven_gas, monthly_profit, run_case, unit_margin


def test_hand_check(hand_cfg):
    e = to_usd(27.00 + 2.37)
    u = unit_margin(np.array([[16.9839]]), np.array([[e]]), hand_cfg)
    assert u[0, 0] == pytest.approx(-0.731, abs=0.001)         # plant should shut
    assert breakeven_gas(e, hand_cfg) == pytest.approx(12.41, abs=0.01)
    Z, running = monthly_profit(np.full((1, 12), 16.9839), np.full((1, 12), e), hand_cfg)
    assert not running.any() and (Z == -hand_cfg["F"]).all()


def test_sign_flips_at_breakeven(hand_cfg):
    e = to_usd(27.00 + 2.37)
    g_star = breakeven_gas(e, hand_cfg)
    assert unit_margin(g_star - 0.01, e, hand_cfg) > 0 > unit_margin(g_star + 0.01, e, hand_cfg)


@pytest.mark.parametrize("g", [8.0, 16.9839])
def test_rules_agree_at_constant_prices(hand_cfg, g):
    e = to_usd(27.00 + 2.37)
    G, E = np.full((5, 12), g), np.full((5, 12), e)
    c = {**hand_cfg, "gas_start": g, "elec_start": e}     # month 1 starts from the same constant
    assert np.allclose(monthly_profit(G, E, c, "A")[0], monthly_profit(G, E, c, "B")[0])


def test_run_case_shapes_and_repeatability(cfg):
    a, b = run_case(cfg), run_case(cfg)
    assert a["Z"].shape == (cfg["N"], 12) == a["running"].shape
    assert a["mean_profit"] == b["mean_profit"]
