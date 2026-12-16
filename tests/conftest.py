"""Shared test setup: puts the repository root on the import path and provides the demo-price
and hand-check settings fixtures. Run the tests from the repository root with `python -m pytest`."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from config import CFG          # noqa: E402
from inputs import make_demo_prices  # noqa: E402


@pytest.fixture(scope="session")
def demo_csv(tmp_path_factory):
    """Gas prices and a dummy electricity charge. For tests only."""
    return make_demo_prices(str(tmp_path_factory.mktemp("data") / "demo_prices.csv"))


@pytest.fixture()
def cfg(demo_csv):
    return {**CFG, "prices_path": demo_csv}


@pytest.fixture()
def hand_cfg():
    """The worked hand check: c_H = $2, q_g = 0.16, q_e = 0.13."""
    return {**CFG, "c_H": 2.0, "q_g": 0.16, "q_e": 0.13}
