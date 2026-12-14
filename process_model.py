# process_model.py
# Gas needed per kg of hydrogen, from a mass balance and a heat balance.
# Overall reaction, which needs heat: CH4 + 2 H2O -> CO2 + 4 H2

H2_MOL_PER_KG = 496.0          # 1000 g / 2.016 g per mol
CH4_HHV_MJ_PER_MOL = 0.8903    # 890.3 kJ/mol, higher heating value of methane
MJ_PER_MMBTU = 1055.056
CO2_KG_PER_MOL = 0.04401


def gas_needed(conv=0.84, recov=0.90, y=0.70, steam_ratio=3.0,
               furnace_eff=0.88, heat_recovered=0.5):
    """Natural gas per kg of hydrogen (MMBtu/kg) = gas fed + gas burned.
    Returns a dictionary with every step, so each one can be printed and checked.

    Assumptions (set by the arguments):
      conv 0.84, recov 0.90, y 0.70, steam_ratio 3 and furnace_eff 0.88 are typical values.
      heat_recovered 0.5 is a guess: the share of the feed and steam heating duty that comes
        back from hot process gas. q_g depends on it.
      The average heat capacities 57.7 and 38.1 J/mol/K in Step 2 have no source yet.
        They stay placeholders until sourced values (for example from the NIST
        Chemistry WebBook) replace them, with the source named here.
    Sources: the reaction heats +206 and -41 kJ/mol are the two steps of the overall +165
      kJ/mol quoted in the proposal (reference [12]); methane HHV is 890.3 kJ/mol."""
    # Step 1 - mass balance: mol CH4 fed per kg H2 (1 kg H2 = 496 mol)
    # each CH4 that reacts gives (3 + y) H2; only conv of it reacts, and only recov of the H2 is kept
    ch4 = H2_MOL_PER_KG / (recov * conv * (3 + y))               # mol CH4 fed
    steam = steam_ratio * ch4                                     # mol water

    # Step 2 - heat the furnace must supply (MJ)
    # y of the CO is shifted, and that step gives back 41 kJ per mol
    reaction = conv * ch4 * (0.206 - 0.041 * y)                   # MJ
    boil = steam * (0.0754 * 75 + 40.66) / 1000                   # water 25->100 C, then boil
    warm = (ch4 * 57.7 * 825 + steam * 38.1 * 750) / 1e6          # gases up to 850 C (average Cp)
    heat = reaction + (1 - heat_recovered) * (boil + warm)

    # Step 3 - the leftover PSA "tail gas" is burned first; we buy only what is missing
    fuel_needed = heat / furnace_eff                              # MJ
    tail_gas = ((1 - conv) * ch4 * CH4_HHV_MJ_PER_MOL             # unreacted CH4
                + (1 - y) * conv * ch4 * 0.2830                   # unshifted CO
                + (1 - recov) * conv * ch4 * (3 + y) * 0.2858)    # H2 lost in PSA
    fuel_bought = max(0.0, fuel_needed - tail_gas)

    # Step 4 - add it up
    feed_mmbtu = ch4 * CH4_HHV_MJ_PER_MOL / MJ_PER_MMBTU
    q_gas = feed_mmbtu + fuel_bought / MJ_PER_MMBTU
    co2 = (ch4 + fuel_bought / CH4_HHV_MJ_PER_MOL) * CO2_KG_PER_MOL   # kg CO2, all carbon -> CO2
    return {"ch4_mol": ch4, "reaction_MJ": reaction, "heat_MJ": heat,
            "fuel_needed_MJ": fuel_needed, "tail_gas_MJ": tail_gas,
            "fuel_bought_MJ": fuel_bought, "feed_mmbtu": feed_mmbtu,
            "q_g": q_gas, "co2_kg": co2}
