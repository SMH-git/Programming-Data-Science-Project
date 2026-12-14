import math

from process_model import CH4_HHV_MJ_PER_MOL, MJ_PER_MMBTU, gas_needed


def test_feed_per_kg_h2():
    assert math.isclose(gas_needed(y=0.7)["ch4_mol"], 177.3, abs_tol=0.1)
    assert math.isclose(gas_needed(y=1.0)["ch4_mol"], 164.0, abs_tol=0.1)


def test_ideal_floor():
    assert math.isclose(124 * CH4_HHV_MJ_PER_MOL / MJ_PER_MMBTU, 0.105, abs_tol=0.001)


def test_gas_use_is_close_to_published_values():
    q_g = gas_needed()["q_g"]
    assert abs(q_g / 0.16 - 1) < 0.10          # the proposal's typical value
    assert abs(q_g / 0.18 - 1) < 0.20          # US EIA, which also counts heat and power


def test_more_heat_recovery_means_less_gas():
    assert gas_needed(heat_recovered=0.3)["q_g"] > gas_needed(heat_recovered=0.7)["q_g"]


def test_tail_gas_covers_furnace_when_heat_is_small():
    out = gas_needed(heat_recovered=1.0)       # demo case: all feed and steam heat recovered
    assert out["fuel_bought_MJ"] == 0.0
    assert math.isclose(out["q_g"], out["feed_mmbtu"])


def test_config_matches_the_process_model():
    from config import CFG
    assert math.isclose(CFG["q_g"], gas_needed()["q_g"], abs_tol=0.0005)
