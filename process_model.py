# process_model.py: the gas use q_g in config.py comes from gas_needed() below
# Gas needed per kg of hydrogen, from a mass balance and a heat balance.
# Overall reaction, which needs heat: CH4 + 2 H2O -> CO2 + 4 H2

H2_MOL_PER_KG = 496.0          # 1000 g / 2.016 g per mol
MJ_PER_MMBTU = 1055.056
CO2_KG_PER_MOL = 0.04401

# Heats of combustion and reaction, from NIST Chemistry WebBook formation enthalpies at 25 C
# (CH4 -74.873, H2O(g) -241.826, H2O(l) -285.830, CO -110.527, CO2 -393.522 kJ/mol; H2 is 0).
CH4_HHV_MJ_PER_MOL = 0.8903    # CH4 + 2 O2 -> CO2 + 2 H2O(l): 890.3 kJ/mol
CO_HHV_MJ_PER_MOL = 0.2830     # CO + 1/2 O2 -> CO2: 283.0 kJ/mol
H2_HHV_MJ_PER_MOL = 0.2858     # H2 + 1/2 O2 -> H2O(l): 285.8 kJ/mol
REFORMING_MJ_PER_MOL = 0.20617   # CH4 + H2O -> CO + 3 H2, Hess's law: +206.17 kJ/mol
SHIFT_MJ_PER_MOL = 0.04117       # CO + H2O -> CO2 + H2, Hess's law: -41.17 kJ/mol (heat given back)

# Heat capacities and water data. Two checks on them. For steam, GRI-Mech 3.0 data give 38.2 J/mol/K
# averaged over 373 to 1123 K, and both the NIST fit and GRI-Mech give 38.9 over 500 to 1123 K.
# Taking liquid water from 25 C to steam at 850 C needs 74.9 kJ/mol with the constants below, against
# 75.2 kJ/mol from NIST formation enthalpies (vaporisation 44.00 kJ/mol at 25 C) plus the sensible
# heat above.
CH4_CP = 57.3                  # J/mol/K, mean from 25 to 850 C (NIST Shomate fit, 298 to 1300 K)
STEAM_CP = 38.1                # J/mol/K, mean from 100 to 850 C. NIST gives 38.9 from 500 K to 1123 K and
                               # 35.22 at 500 K; with 33 to 35.22 below 500 K the mean is 37.9 to 38.3
WATER_CP_KJ = 0.0754           # kJ/mol/K liquid water, 25 to 100 C (NIST: about 75.4 at 298 K, 76.0 at 373 K)
WATER_VAP_KJ = 40.66           # kJ/mol heat of vaporisation at 100 C (Wikipedia water data page: 40.68)


def gas_needed(conv=0.81, recov=0.88, y=0.92, steam_ratio=3.0,
               furnace_eff=0.82, heat_recovered=0.28):
    """Natural gas per kg of hydrogen (MMBtu/kg) = gas fed + gas burned.
    Returns a dictionary with every step, so each one can be printed and checked.

    Inputs and where they come from (see the numbered sources below):
      conv 0.81            share of methane that reacts. From the PSA off-gas composition in [1]:
                           (CO2 + CO) / (CO2 + CO + CH4) = (55 + 3) / (55 + 3 + 14). NETL [2] says
                           "more than 77 percent" converted in the reformer.
      recov 0.88           share of the hydrogen the PSA unit keeps. From [1]: of every 229 mol H2
                           made per 100 mol off-gas, 27 leave in the off-gas, so (229 - 27) / 229.
                           Other sources: 85% [2], and 90% in [3], which calls 75 to 85% reasonable for
                           capital cost.
      y 0.92               share of the CO that is shifted to H2. [1] states 92%. Others: 90% [3], 97.2% [2].
      steam_ratio 3.0      mol steam per mol methane. [4] calls about 3.0 the conventional value
                           and 2.5 the lowest in use. NETL [2] runs at 2.56.
      furnace_eff 0.82     share of the fuel's energy (higher heating value) that reaches the process.
                           [5] gives 90 to 93% overall thermal efficiency on a lower-heating-value basis.
                           Methane's heating values are 1010.0 and 909.4 Btu/scf [3], a ratio of 1.11,
                           so 0.915 / 1.11 = 0.82. [5] is a weak source (no title or authors shown).
      heat_recovered 0.28  share of the feed and steam heating taken from hot process gas. No source
                           gives it. We set it so the model's total gas use lands close to the plant
                           totals in [1]: 159.6 MJ per kg H2 on a lower-heating-value basis, which is
                           159.6 x 1.11 / 1055.056 = 0.168 MMBtu/kg, and in [2]: 0.175 (3,712 GJ/h of
                           gas for 44,369 lb/h of H2). Both totals also include gas burned to make
                           exported steam, which this model leaves out, so 0.28 is a fitted constant,
                           not a measured share. Values from 0.0 to 0.7 give q_g from 0.184 down to
                           0.150 MMBtu/kg.
    Reaction heats: Hess's law on the NIST formation enthalpies above gives +206.17 and -41.17 kJ/mol,
      the two steps of the overall +165.00 kJ/mol quoted in the proposal (reference [12]).
    Heat capacities and water data: the constants at the top of this file.

    Sources:
      [1] Spath and Mann (2001), NREL/TP-570-27637, Life Cycle Assessment of Hydrogen Production via
          Natural Gas Steam Reforming. Shift 92% and off-gas composition: section 2.0, p. 4.
          Gas to the plant: Table 6, p. 13.
      [2] NETL (2022), Comparison of Commercial, State-of-the-Art, Fossil-Based Hydrogen Production
          Technologies, Case 1 (SMR without capture): sections 3.3.4, 3.3.5.1, 3.4.1;
          Exhibits ES-2 and 3-11.
      [3] J. Jechura, Colorado School of Mines, CBEN472 lecture slides, Hydrogen from Natural Gas via
          Steam Methane Reforming: slides 3 and 8.
      [4] US patent 8,303,929, Process for producing a hydrogen-containing product gas, background.
      [5] Hydrogen reformer furnace report, University of Utah digital collection, item 10806, p. 7.
      [6] NIST Chemistry WebBook, NIST-JANAF tables (Chase, 1998): methane, water, CO, CO2.
      We opened [1], [2] and [3] on 16 December 2026 and found the quoted figures. We opened [4] only
      for its steam-to-carbon statement. The page numbers came from an automated reader, so check
      them against the files.
    Checks made with our own calculations (not from a source):
      Equilibrium of CH4 + H2O at 870 C and 2.8 MPa (Cantera 3.2, GRI-Mech 3.0 thermodynamic data):
      methane conversion 0.777 at steam-to-carbon 2.56 and 0.82 at 3.0, so conv 0.81 is an
      equilibrium value and agrees with the "more than 77 percent" in [2]. Water-gas shift
      equilibrium on that gas gives CO conversion 0.90 at 300 C, 0.95 at 250 C and 0.97 at 220 C,
      consistent with 92% in [1] and up to 97.2% in [2]. Steam mean heat capacity 373 to 1123 K from
      the same data is 38.2 J/mol/K. Methane mean heat capacity 298 to 1123 K from the NIST Shomate
      fit is 57.3 J/mol/K.
      For comparison only, US EIA AEO2026 Hydrogen Market Module, Table 2, gives 0.18 MMBtu/kg, which
      includes heat and power."""
    # Step 1 - mass balance: mol CH4 fed per kg H2 (1 kg H2 = 496 mol)
    # each CH4 that reacts gives (3 + y) H2; only conv of it reacts, and only recov of the H2 is kept
    ch4 = H2_MOL_PER_KG / (recov * conv * (3 + y))               # mol CH4 fed
    steam = steam_ratio * ch4                                     # mol water

    # Step 2 - heat the furnace must supply (MJ)
    # y of the CO is shifted, and that step gives back 41 kJ per mol
    reaction = conv * ch4 * (REFORMING_MJ_PER_MOL - SHIFT_MJ_PER_MOL * y)       # MJ
    boil = steam * (WATER_CP_KJ * 75 + WATER_VAP_KJ) / 1000       # water 25->100 C, then boil
    warm = (ch4 * CH4_CP * 825 + steam * STEAM_CP * 750) / 1e6    # gases up to 850 C (average Cp)
    heat = reaction + (1 - heat_recovered) * (boil + warm)

    # Step 3 - the leftover PSA "tail gas" is burned first; we buy only what is missing
    fuel_needed = heat / furnace_eff                              # MJ
    tail_gas = ((1 - conv) * ch4 * CH4_HHV_MJ_PER_MOL             # unreacted CH4
                + (1 - y) * conv * ch4 * CO_HHV_MJ_PER_MOL        # unshifted CO
                + (1 - recov) * conv * ch4 * (3 + y) * H2_HHV_MJ_PER_MOL)   # H2 lost in PSA
    fuel_bought = max(0.0, fuel_needed - tail_gas)

    # Step 4 - add it up
    feed_mmbtu = ch4 * CH4_HHV_MJ_PER_MOL / MJ_PER_MMBTU
    q_gas = feed_mmbtu + fuel_bought / MJ_PER_MMBTU
    co2 = (ch4 + fuel_bought / CH4_HHV_MJ_PER_MOL) * CO2_KG_PER_MOL   # kg CO2, all carbon -> CO2
    return {"ch4_mol": ch4, "reaction_MJ": reaction, "heat_MJ": heat,
            "fuel_needed_MJ": fuel_needed, "tail_gas_MJ": tail_gas,
            "fuel_bought_MJ": fuel_bought, "feed_mmbtu": feed_mmbtu,
            "q_g": q_gas, "co2_kg": co2}
