# Tests for process_model.py: gas needed per kg of hydrogen, checked by hand and against Hess's law.
import math

from process_model import (CH4_HHV_MJ_PER_MOL, CO_HHV_MJ_PER_MOL, H2_HHV_MJ_PER_MOL,
                           MJ_PER_MMBTU, REFORMING_MJ_PER_MOL, SHIFT_MJ_PER_MOL, gas_needed)

# NIST formation enthalpies at 25 C, kJ/mol
DHF = {"CH4": -74.873, "H2O(g)": -241.826, "H2O(l)": -285.830, "CO": -110.527,
       "CO2": -393.522, "H2": 0.0}


def test_feed_per_kg_h2():
    # hand check of the formula with conv 0.84 and recov 0.90
    assert math.isclose(gas_needed(conv=0.84, recov=0.90, y=0.7)["ch4_mol"], 177.3, abs_tol=0.1)
    assert math.isclose(gas_needed(conv=0.84, recov=0.90, y=1.0)["ch4_mol"], 164.0, abs_tol=0.1)


def test_ideal_floor():
    assert math.isclose(124 * CH4_HHV_MJ_PER_MOL / MJ_PER_MMBTU, 0.105, abs_tol=0.001)


def test_gas_use_is_close_to_published_values():
    q_g = gas_needed()["q_g"]
    assert abs(q_g / 0.16 - 1) < 0.10          # the proposal's typical value
    assert abs(q_g / 0.18 - 1) < 0.20          # US EIA, which also counts heat and power
    assert abs(q_g / 0.168 - 1) < 0.03         # NREL: 159.6 MJ/kg on a lower-heating-value basis
    assert abs(q_g / 0.1748 - 1) < 0.05        # NETL Case 1: 3,712 GJ/h for 44,369 lb/h of H2


def test_inputs_follow_the_nrel_off_gas_composition():
    co2, h2, ch4, co = 55, 27, 14, 3           # mol% of the PSA off-gas
    conv = (co2 + co) / (co2 + co + ch4)
    h2_made = 3 * (co2 + co) + co2
    recov = (h2_made - h2) / h2_made
    defaults = gas_needed.__defaults__          # conv, recov, y, steam_ratio, furnace_eff, heat_recovered
    assert math.isclose(defaults[0], conv, abs_tol=0.005)
    assert math.isclose(defaults[1], recov, abs_tol=0.005)


def test_reaction_heats_follow_hess_law():
    reforming = DHF["CO"] + 3 * DHF["H2"] - DHF["CH4"] - DHF["H2O(g)"]
    shift = DHF["CO2"] + DHF["H2"] - DHF["CO"] - DHF["H2O(g)"]
    assert math.isclose(REFORMING_MJ_PER_MOL * 1000, reforming, abs_tol=0.01)
    assert math.isclose(SHIFT_MJ_PER_MOL * 1000, -shift, abs_tol=0.01)
    assert math.isclose(reforming + shift, 165.0, abs_tol=0.1)       # the overall +165 kJ/mol


def test_heating_values_follow_formation_enthalpies():
    ch4 = DHF["CH4"] - DHF["CO2"] - 2 * DHF["H2O(l)"]                # kJ/mol released
    co = DHF["CO"] - DHF["CO2"]
    h2 = -DHF["H2O(l)"]
    assert math.isclose(CH4_HHV_MJ_PER_MOL * 1000, ch4, abs_tol=0.1)
    assert math.isclose(CO_HHV_MJ_PER_MOL * 1000, co, abs_tol=0.1)
    assert math.isclose(H2_HHV_MJ_PER_MOL * 1000, h2, abs_tol=0.1)


def test_more_heat_recovery_means_less_gas():
    assert gas_needed(heat_recovered=0.2)["q_g"] > gas_needed(heat_recovered=0.4)["q_g"]


def test_tail_gas_covers_furnace_when_heat_is_small():
    out = gas_needed(heat_recovered=1.0)       # extreme case: all feed and steam heat recovered
    assert out["fuel_bought_MJ"] == 0.0
    assert math.isclose(out["q_g"], out["feed_mmbtu"])


def test_config_matches_the_process_model():
    from config import CFG
    assert math.isclose(CFG["q_g"], gas_needed()["q_g"], abs_tol=0.0005)
