from margin_model import run_case
from sensitivity import sweep_cH


def test_risk_never_rises_with_hydrogen_value(cfg):
    sw = sweep_cH({**cfg, "N": 1500})
    shut, mean = list(sw["mean_shut_months"]), list(sw["mean_profit"])
    assert all(shut[i] >= shut[i + 1] for i in range(len(shut) - 1))     # shutdowns fall
    assert all(mean[i] <= mean[i + 1] for i in range(len(mean) - 1))     # profit rises


def test_sweep_covers_two_to_four_dollars(cfg):
    sw = sweep_cH({**cfg, "N": 200})
    assert sw["c_H"].iloc[0] == 2.0 and sw["c_H"].iloc[-1] == 4.0
    assert {"c_H", "mean_profit", "p10_profit", "p90_profit", "mean_shut_months"} <= set(sw.columns)


def test_same_seed_same_answer(cfg):
    c = {**cfg, "N": 300}
    assert run_case(c)["mean_profit"] == run_case(c)["mean_profit"]
