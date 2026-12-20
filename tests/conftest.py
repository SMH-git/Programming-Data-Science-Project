"""Shared setup for every test file in tests/: puts the repository root on the import path and gives the
tests the real settings and price table. Run all tests from the repository root with `python -m pytest`."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from config import CFG          # noqa: E402


@pytest.fixture()
def cfg():
    """The real settings, which read data/prices.csv."""
    return dict(CFG)


@pytest.fixture()
def hand_cfg():
    """The worked hand check: c_H = $2, q_g = 0.16, q_e = 0.13."""
    return {**CFG, "c_H": 2.0, "q_g": 0.16, "q_e": 0.13}
