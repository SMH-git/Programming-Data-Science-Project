# Tests for montecarlo.py: price ratios, drift removal, simulated paths and the summary numbers.
import math

import numpy as np
import pytest
from config import CFG
from inputs import load_prices
from montecarlo import price_ratios, remove_drift, simulate_paths, summarise, typical_ratio


@pytest.fixture()
def prices(cfg):
    return load_prices(cfg["prices_path"])


def simulate(prices, N=1000, seed=42, detrend=True):
    return simulate_paths(prices, N, seed, detrend, CFG["gas_start"], CFG["elec_start"])


def test_shape_seed_and_positive(prices):
    g1, e1 = simulate(prices, seed=42)
    g2, e2 = simulate(prices, seed=42)
    assert g1.shape == (1000, 12) == e1.shape
    assert (g1 == g2).all()                                 # same seed, same paths
    assert (g1 > 0).all()                                   # prices stay positive


def test_detrended_median_stays_near_start(prices):
    g, _ = simulate(prices, N=3000)
    assert abs(np.median(g[:, -1]) / CFG["gas_start"] - 1) < 0.1


def test_twelve_changes_and_drift(prices):
    ratios = price_ratios(prices["gas_usd_mmbtu"])
    assert len(ratios) == 12                                # April is blank, so 12 changes, not 14
    assert typical_ratio(ratios) - 1 == pytest.approx(0.0159, abs=0.0005)   # about +1.6% a month


def test_remove_drift_makes_the_average_ratio_one():
    assert typical_ratio(remove_drift([1.1, 1.2, 0.9, 1.3])) == pytest.approx(1.0)


def test_price_ratios_skip_missing_months():
    assert price_ratios([10.0, 20.0, math.nan, 30.0, 15.0]) == [2.0, 0.5]


def test_constant_history_gives_identical_paths(prices):
    flat = prices.assign(gas_usd_mmbtu=10.0)
    g, _ = simulate(flat, N=100, seed=1)
    assert np.allclose(g, g[0])                             # every year is the same
    assert np.allclose(g[0], CFG["gas_start"])              # no change, so it stays at the start


def test_clear_error_without_electricity(prices):
    with pytest.raises(ValueError):
        simulate(prices.assign(elec_usd_kwh=np.nan))


def test_summarise_known_numbers():
    Z = np.array([[100.0] * 12, [-50.0] * 12])
    running = np.array([[True] * 12, [False] * 6 + [True] * 6])
    out = summarise(Z, running)
    assert out["mean_profit"] == pytest.approx((1200 - 600) / 2)
    assert out["mean_shut_months"] == pytest.approx(3.0)
    assert out["p10_profit"] <= out["mean_profit"] <= out["p90_profit"]


def test_sampling_error_of_a_probability_is_small():
    assert (0.5 * 0.5 / 10_000) ** 0.5 * 100 <= 0.5         # percentage points at N = 10,000
