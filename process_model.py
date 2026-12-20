# process_model.py: the chemical engineering behind the economics. Works out the gas needed per kg of
# hydrogen (mass balance and heat balance), which is the q_g in config.py that margin_model.py uses. Sources and reasons for the numbers: references.txt.
# Overall reaction (needs heat): CH4 + 2 H2O -> CO2 + 4 H2

H2_MOL_PER_KG = 496.0          # 1000 g / 2.016 g per mol
MJ_PER_MMBTU = 1055.056
CO2_KG_PER_MOL = 0.04401

# Heats of combustion (higher heating value) and reaction, MJ/mol. From NIST data (ref 6).
CH4_HHV_MJ_PER_MOL = 0.8903    # CH4 + 2 O2 -> CO2 + 2 H2O(l)
CO_HHV_MJ_PER_MOL = 0.2830     # CO + 1/2 O2 -> CO2
H2_HHV_MJ_PER_MOL = 0.2858     # H2 + 1/2 O2 -> H2O(l)
REFORMING_MJ_PER_MOL = 0.20617   # CH4 + H2O -> CO + 3 H2 (takes in heat)
SHIFT_MJ_PER_MOL = 0.04117       # CO + H2O -> CO2 + H2 (gives heat back)

# Heat capacities and water data (ref 6)
CH4_CP = 57.3                  # J/mol/K, mean from 25 to 850 C
STEAM_CP = 38.1                # J/mol/K, mean from 100 to 850 C
WATER_CP_KJ = 0.0754           # kJ/mol/K, liquid water from 25 to 100 C
WATER_VAP_KJ = 40.66           # kJ/mol, heat of vaporisation at 100 C


def gas_needed(conv=0.81, recov=0.88, y=0.92, steam_ratio=3.0,
               furnace_eff=0.82, heat_recovered=0.28):
    """Natural gas per kg of hydrogen (MMBtu/kg) = gas fed to the reformer + gas burned in the furnace.
    Returns a dictionary with every step, so each one can be printed and checked.

    conv            share of the methane that reacts (refs 1, 2)
    recov           share of the hydrogen the PSA unit keeps (refs 1, 2, 3)
    y               share of the CO that is shifted to H2 (refs 1, 2, 3)
    steam_ratio     mol steam per mol methane (refs 2, 4)
    furnace_eff     share of the fuel's energy that reaches the process, higher heating value (refs 3, 5)
    heat_recovered  share of the feed and steam heating taken from hot process gas.
                    No source gives it. We fitted it (see references.txt, Part 2)."""
    # Step 1, mass balance: mol CH4 fed per kg H2.
    # Each CH4 that reacts gives (3 + y) H2, only conv of the CH4 reacts, and only recov of the H2 is kept.
    ch4 = H2_MOL_PER_KG / (recov * conv * (3 + y))
    steam = steam_ratio * ch4                                     # mol water

    # Step 2, heat the furnace must supply (MJ).
    # A shifted CO gives back 41 kJ per mol, so the shift is subtracted.
    reaction = conv * ch4 * (REFORMING_MJ_PER_MOL - SHIFT_MJ_PER_MOL * y)
    boil = steam * (WATER_CP_KJ * 75 + WATER_VAP_KJ) / 1000       # water from 25 to 100 C, then boil it
    warm = (ch4 * CH4_CP * 825 + steam * STEAM_CP * 750) / 1e6    # gases up to 850 C
    heat = reaction + (1 - heat_recovered) * (boil + warm)

    # Step 3, fuel. The PSA tail gas is burned first, and we buy only what is missing.
    fuel_needed = heat / furnace_eff
    tail_gas = ((1 - conv) * ch4 * CH4_HHV_MJ_PER_MOL             # unreacted CH4
                + (1 - y) * conv * ch4 * CO_HHV_MJ_PER_MOL        # unshifted CO
                + (1 - recov) * conv * ch4 * (3 + y) * H2_HHV_MJ_PER_MOL)   # H2 lost in the PSA unit
    fuel_bought = max(0.0, fuel_needed - tail_gas)

    # Step 4, add it up.
    feed_mmbtu = ch4 * CH4_HHV_MJ_PER_MOL / MJ_PER_MMBTU
    q_gas = feed_mmbtu + fuel_bought / MJ_PER_MMBTU
    co2 = (ch4 + fuel_bought / CH4_HHV_MJ_PER_MOL) * CO2_KG_PER_MOL   # kg CO2, all the carbon ends up as CO2
    return {"ch4_mol": ch4, "reaction_MJ": reaction, "heat_MJ": heat,
            "fuel_needed_MJ": fuel_needed, "tail_gas_MJ": tail_gas,
            "fuel_bought_MJ": fuel_bought, "feed_mmbtu": feed_mmbtu,
            "q_g": q_gas, "co2_kg": co2}
