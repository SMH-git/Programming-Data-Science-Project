import numpy as np
import pytest
from inputs import load_prices
from montecarlo import simulate_paths


@pytest.fixture()
def prices(demo_csv):
    return load_prices(demo_csv)


def test_shape_seed_and_positive(prices):
    g1, e1 = simulate_paths(prices, 10_000, seed=42)
    g2, e2 = simulate_paths(prices, 10_000, seed=42)
    assert g1.shape == (10_000, 12) == e1.shape
    assert (g1 == g2).all()                                 # same seed, same paths
    assert (g1 > 0).all()                                   # prices stay positive


def test_detrended_median_stays_near_start(prices):
    g, _ = simulate_paths(prices, 10_000, seed=42)
    assert abs(np.median(g[:, -1]) / 16.9839 - 1) < 0.1


def test_twelve_changes_and_drift(prices):
    gas = prices["gas_usd_mmbtu"].to_numpy(float)
    r = np.diff(np.log(gas))
    r = r[~np.isnan(r)]
    assert len(r) == 12                                     # April blank, so 12 changes, not ~14
    assert r.mean() == pytest.approx(0.0158, abs=0.0005)    # about +1.58% a month


def test_constant_history_gives_identical_paths(prices):
    flat = prices.assign(gas_usd_mmbtu=10.0)
    g, e = simulate_paths(flat, 100, seed=1)
    assert np.allclose(g, g[0]) and np.allclose(e, e[0])


def test_clear_error_without_electricity(prices):
    with pytest.raises(ValueError):
        simulate_paths(prices.assign(elec_usd_kwh=np.nan))
