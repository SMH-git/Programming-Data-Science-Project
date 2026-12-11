import math

from process_model import CH4_HHV_MJ_PER_MOL, MJ_PER_MMBTU, ch4_feed_mol, gas_use


def test_feed_per_kg_h2():
    assert math.isclose(ch4_feed_mol(y=0.7), 177.3, abs_tol=0.1)
    assert math.isclose(ch4_feed_mol(y=1.0), 164.0, abs_tol=0.1)


def test_ideal_floor():
    assert math.isclose(124 * CH4_HHV_MJ_PER_MOL / MJ_PER_MMBTU, 0.105, abs_tol=0.001)


def test_tail_gas_covers_furnace():
    # DEMO numbers: if the tail gas covers the furnace, nothing extra is bought
    out = gas_use(duty_MJ=20, tail_MJ=54)
    assert out["bought_MJ"] == 0.0
    assert math.isclose(out["q_g"], out["feed_mmbtu"])
