# process_model.py (Member 2)
H2_MOL_PER_KG = 496.0          # 1000 g / 2.016 g per mol
CH4_HHV_MJ_PER_MOL = 0.8903    # 890.3 kJ/mol, higher heating value of methane
MJ_PER_MMBTU = 1055.056
CO2_KG_PER_MOL = 0.04401

def ch4_feed_mol(conv=0.84, recov=0.90, y=0.7):
    """Moles of CH4 fed per kg of hydrogen sold.
    conv = methane conversion, recov = PSA hydrogen recovery,
    y = fraction of CO shifted (each CH4 converted gives 3 + y H2)."""
    return H2_MOL_PER_KG / (recov * conv * (3 + y))

def gas_use(duty_MJ, tail_MJ, eff=0.88, conv=0.84, recov=0.90, y=0.7):
    """q_g in MMBtu per kg H2 and CO2 in kg per kg H2.
    duty_MJ : heat the furnace must supply per kg H2 (from YOUR heat balance)
    tail_MJ : heat in the PSA tail gas per kg H2 (from YOUR mass balance)
    eff     : furnace efficiency"""
    feed_mol = ch4_feed_mol(conv, recov, y)
    feed_mmbtu = feed_mol * CH4_HHV_MJ_PER_MOL / MJ_PER_MMBTU
    fired_MJ = duty_MJ / eff                         # fuel energy needed in the furnace
    bought_MJ = max(0.0, fired_MJ - tail_MJ)         # only the shortfall is bought
    q_g = feed_mmbtu + bought_MJ / MJ_PER_MMBTU
    co2 = (feed_mol + bought_MJ / CH4_HHV_MJ_PER_MOL) * CO2_KG_PER_MOL
    return {"q_g": q_g, "feed_mmbtu": feed_mmbtu, "bought_MJ": bought_MJ, "co2_kg_per_kg": co2}
