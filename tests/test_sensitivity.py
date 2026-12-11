import numpy as np
from margin_model import run_case
from sensitivity import scenarios, sweep_cH, tornado


def test_risk_never_rises_with_hydrogen_value(cfg):
    sw = sweep_cH({**cfg, "N": 2000})
    assert (np.diff(sw["p_shutdown"]) <= 1e-12).all()


def test_same_seed_same_answer(cfg):
    assert run_case(cfg)["mean_profit"] == run_case(cfg)["mean_profit"]


def test_tables_have_expected_columns(cfg):
    c = {**cfg, "N": 500}
    assert {"input", "low", "high", "swing", "why"} <= set(tornado(c).columns)
    assert len(scenarios(c)) == 4
