"""
CHE-226 Programming and Data Science - Semester Project (Fall 2026)
NUST SCME, Chemical Engineering, CHE-18A

Monte Carlo Assessment of Operating Margin and Shutdown Risk for a Steam
Methane Reforming (SMR) Hydrogen Plant under Pakistani RLNG and Electricity Prices

VERSION 5 = version 4, shortened and written with plain loops, lists and dictionaries.

THE IDEA
    Every month the plant asks: does 1 kg of hydrogen sell for more than the
    gas and electricity needed to make it?
        margin per kg  u = c_H - q_g * gas_price - q_e * elec_price
    If u is negative the plant shuts for that month (it still pays fixed cost F).
    We simulate 10,000 possible years of 12 months. Prices move from month to month
    by changes picked at random from the real month-to-month changes (a bootstrap),
    starting from the latest real price. The plant decides each month on LAST month's
    price (the one already announced), but earns its profit at THIS month's price.

HOW TO RUN
    pip install numpy pandas matplotlib
    python smr_hydrogen_montecarlo_V5.py

WHERE THE OUTPUT GOES (folders are created next to this file)
    data/      the input prices as CSV files
    results/   tables of results as CSV files (open in Excel)
    figures/   the graphs as PNG pictures
"""

import os
import random
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")                     # save graphs to files, no pop-up window
import matplotlib.pyplot as plt

# Folders for the output, created next to this .py file
# (in a notebook there is no __file__, so use the current folder instead)
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
DATA_DIR = os.path.join(HERE, "data")
RESULTS_DIR = os.path.join(HERE, "results")
FIG_DIR = os.path.join(HERE, "figures")
for folder in (DATA_DIR, RESULTS_DIR, FIG_DIR):
    os.makedirs(folder, exist_ok=True)


def heading(title):
    """Print a clear heading above each module's output."""
    print("\n" + "=" * 70)
    print(" " + title)
    print("=" * 70)


# =============================================================================
#  MODULE 0 - SETTINGS (every fixed number in one place)           [Member 3]
# =============================================================================

c_H = 3.00          # $ per kg      price we can sell hydrogen for. OUR JUDGEMENT (the sweep runs
                    #               $2 to $4); US price was $2.65/kg in Q1 2026 (Expert Market
                    #               Research, a commercial source)
q_e = 0.13          # kWh per kg    electricity needed. US EIA, AEO2026 Hydrogen Market Module
                    #               assumptions, Table 2, SMR column
m = 410_625         # kg per month  15,000 kg/day x 365/12 days x 90% uptime (plant size is our
                    #               choice; 90% is the EIA SMR capacity factor, Table 1)
F = 181_000         # $ per month   fixed cost. EIA gives $0.11/kg (excluding fuel) for a 483,024
                    #               kg/day plant (Table 1). We scaled it up for our much smaller
                    #               plant: $181,000 is about $0.44 per kg of running output.
FX = 276.0          # Rs per US$    State Bank of Pakistan customer rates, 2 Dec 2026
N = 10_000          # number of simulated years
SEED = 42           # fixed seed, so every run gives the same answer
DETREND = True      # True: remove the average price rise from the changes (see Module 4)


# =============================================================================
#  MODULE 1 - DATA: real prices                                    [Member 1]
# =============================================================================

# RLNG gas price, SNGPL transmission, US$ per MMBtu (OGRA notifications).
# Same values as data/rlng_sngpl_transmission.csv in the group repository (source link per
# row there). Still to be checked against OGRA's own notifications.
# April 2026 has no notified price, so it is left out.
gas = {"Sep 2025": 11.2365, "Oct 2025": 11.4381, "Nov 2025": 11.4305, "Dec 2025": 10.9186,
       "Jan 2026": 10.4136, "Feb 2026": 10.4686, "Mar 2026": 12.4913,
       "May 2026": 15.6237, "Jun 2026": 17.9394, "Jul 2026": 23.7020,
       "Aug 2026": 17.4880, "Sep 2026": 13.9927, "Oct 2026": 15.9357, "Nov 2026": 16.9839}

# Electricity, NEPRA industrial B-3 tariff, Rs per kWh
# = energy charge Rs 27.00 (Dawn, Feb 2026) + monthly fuel charge adjustment (FCA)
# FCA is listed by the month of consumption. Apr and Sep: Business Recorder;
# May-Aug: pakera.pk (NEPRA decisions). October and November were not decided yet.
ENERGY_CHARGE = 27.00
fca = {"Apr 2026": 1.1900, "May 2026": 0.3364, "Jun 2026": 0.7503,
       "Jul 2026": 2.0581, "Aug 2026": 1.1086, "Sep 2026": 2.3673}

gas_prices = list(gas.values())                                     # $/MMBtu
elec_rs = [ENERGY_CHARGE + f for f in fca.values()]                 # Rs/kWh
elec_prices = [rs / FX for rs in elec_rs]                           # $/kWh

# Save the inputs as CSV files, then read the gas file back (file input/output)
gas_file = os.path.join(DATA_DIR, "gas_prices.csv")
elec_file = os.path.join(DATA_DIR, "electricity_prices.csv")
pd.DataFrame({"month": list(gas), "gas_usd_per_mmbtu": gas_prices}).to_csv(gas_file, index=False)
pd.DataFrame({"month": list(fca), "energy_charge_rs": ENERGY_CHARGE, "fca_rs": list(fca.values()),
              "total_rs_per_kwh": elec_rs, "usd_per_kwh": elec_prices}).to_csv(elec_file, index=False)
try:
    gas_prices = pd.read_csv(gas_file)["gas_usd_per_mmbtu"].tolist()
except FileNotFoundError:
    print("gas_prices.csv not found - using the numbers typed above")

GAS_START = gas_prices[-1]       # latest gas price (Nov 2026): the simulation starts here
ELEC_START = elec_prices[-1]     # latest electricity price (Sep 2026 consumption month)


def price_ratios(prices, months):
    """Month-to-month price ratio (this month / last month), e.g. 1.05 = 5% rise.
    April 2026 has no price, so the ratio from March into May is left out."""
    ratios = []
    for i in range(1, len(prices)):
        if months[i] == "May 2026" and months[i - 1] == "Mar 2026":
            continue
        ratios.append(prices[i] / prices[i - 1])
    return ratios


def typical_ratio(ratios):
    """The average ratio (geometric mean: multiply them all, take the n-th root)."""
    product = 1.0
    for r in ratios:
        product *= r
    return product ** (1 / len(ratios))


gas_ratios = price_ratios(gas_prices, list(gas))                    # 12 ratios
elec_ratios = price_ratios(elec_prices, list(fca))                  # 5 ratios
gas_drift = typical_ratio(gas_ratios)

heading("MODULE 1 - INPUT DATA")
print("Gas (RLNG, SNGPL transmission), %d months:" % len(gas))
for month, g in zip(gas, gas_prices):
    print(f"   {month}:  ${g:6.2f} per MMBtu")
print(f"   average ${np.mean(gas_prices):.2f},  lowest ${min(gas_prices):.2f},  highest ${max(gas_prices):.2f}")
print(f"   {len(gas_ratios)} monthly changes; they average {(gas_drift - 1) * 100:+.2f}% per month "
      f"(about x{gas_drift ** 12:.2f} a year)")
print("\nElectricity (B-3 industrial = Rs 27.00 + fuel adjustment):")
for (month, f), rs, usd in zip(fca.items(), elec_rs, elec_prices):
    print(f"   {month}:  Rs 27.00 + Rs {f:.2f} = Rs {rs:.2f} per kWh  = ${usd:.4f} per kWh")
print(f"   {len(elec_ratios)} monthly changes available")


# =============================================================================
#  MODULE 2 - PROCESS: how much gas does 1 kg of hydrogen need?    [Member 2]
#  Reaction: CH4 + 2 H2O -> CO2 + 4 H2   (overall, needs heat)
# =============================================================================

def gas_needed(conv=0.84, recov=0.90, y=0.70, steam_ratio=3.0,
               furnace_eff=0.88, heat_recovered=0.5):
    """Natural gas per kg of hydrogen (MMBtu/kg) = gas fed + gas burned.
    Returns a dictionary with every step, so it can be printed and checked.

    ASSUMPTIONS (change them here):
      conv 0.84, recov 0.90, y 0.70, steam_ratio 3, furnace_eff 0.88 are typical values.
      heat_recovered 0.5 is a guess: the share of the feed and steam heating duty that is
        recovered from hot process gas. q_g depends on it (see the printout below).
      The average heat capacities 57.7 and 38.1 J/mol/K in Step 2 are NOT yet sourced.
        Member 2: replace them with values from a source (for example the NIST
        Chemistry WebBook) and list the source here.
    SOURCES: reaction heats +206 and -41 kJ/mol are the two steps of the overall +165
      kJ/mol quoted in the proposal (reference [12]); methane HHV 890.3 kJ/mol."""
    # Step 1 - mass balance: mol CH4 fed per kg H2 (1 kg H2 = 496 mol)
    # each CH4 that reacts gives (3 + y) H2; only conv reacts, only recov is kept
    ch4 = 496.0 / (recov * conv * (3 + y))                       # mol CH4 fed
    steam = steam_ratio * ch4                                     # mol water

    # Step 2 - heat the furnace must supply (MJ)
    # y of the CO is shifted, and that step gives back 41 kJ per mol
    reaction = conv * ch4 * (0.206 - 0.041 * y)                   # MJ
    boil = steam * (0.0754 * 75 + 40.66) / 1000                   # water 25->100 C, then boil
    warm = (ch4 * 57.7 * 825 + steam * 38.1 * 750) / 1e6          # gases up to 850 C (average Cp)
    heat = reaction + (1 - heat_recovered) * (boil + warm)

    # Step 3 - the leftover PSA "tail gas" is burned first, buy only what is missing
    fuel_needed = heat / furnace_eff                              # MJ
    tail_gas = ((1 - conv) * ch4 * 0.8903                         # unreacted CH4
                + (1 - y) * conv * ch4 * 0.2830                   # unshifted CO
                + (1 - recov) * conv * ch4 * (3 + y) * 0.2858)    # H2 lost in PSA
    fuel_bought = max(0.0, fuel_needed - tail_gas)

    # Step 4 - add it up: methane HHV = 0.8903 MJ/mol, 1 MMBtu = 1055.056 MJ
    feed_mmbtu = ch4 * 0.8903 / 1055.056
    q_gas = feed_mmbtu + fuel_bought / 1055.056
    co2 = (ch4 + fuel_bought / 0.8903) * 0.04401                  # kg CO2, all carbon -> CO2
    return {"ch4_mol": ch4, "reaction_MJ": reaction, "heat_MJ": heat,
            "fuel_needed_MJ": fuel_needed, "tail_gas_MJ": tail_gas,
            "fuel_bought_MJ": fuel_bought, "feed_mmbtu": feed_mmbtu,
            "q_g": q_gas, "co2_kg": co2}


process = gas_needed()
q_g = process["q_g"]

heading("MODULE 2 - PROCESS MODEL (per 1 kg of hydrogen)")
print(f"Step 1  methane fed ..................... {process['ch4_mol']:.1f} mol")
print(f"Step 2  reaction heat ................... {process['reaction_MJ']:.1f} MJ")
print(f"        total heat the furnace must give  {process['heat_MJ']:.1f} MJ")
print(f"Step 3  fuel burned (88% efficiency) .... {process['fuel_needed_MJ']:.1f} MJ")
print(f"        of which free tail gas .......... {process['tail_gas_MJ']:.1f} MJ")
print(f"        extra gas bought for fuel ....... {process['fuel_bought_MJ']:.1f} MJ")
print(f"Step 4  gas needed q_g .................. {q_g:.4f} MMBtu per kg")
print(f"        CO2 released .................... {process['co2_kg']:.2f} kg per kg H2")
print("\nHow much q_g depends on the guessed heat recovery:")
for hr in (0.3, 0.5, 0.7):
    print(f"   heat recovered {hr:.0%}  ->  q_g = {gas_needed(heat_recovered=hr)['q_g']:.4f} MMBtu/kg")
print(f"Comparison: proposal assumed 0.16 ({(q_g / 0.16 - 1) * 100:+.1f}%); US EIA (AEO2026) uses "
      f"0.18 ({(q_g / 0.18 - 1) * 100:+.1f}%),")
print("   but the EIA figure includes feedstock, heat AND power, and our q_e covers power separately.")


# =============================================================================
#  MODULE 3 - MONEY: margin, run-or-shut rule, monthly profit      [Member 3]
# =============================================================================

def margin_per_kg(gas_price, elec_price, price_H2=c_H, q_gas=q_g):
    """u = $ earned per kg of hydrogen before fixed costs."""
    return price_H2 - q_gas * gas_price - q_e * elec_price


def breakeven_gas(elec_price, price_H2=c_H, q_gas=q_g):
    """Gas price at which the margin is exactly zero (shut above this)."""
    return (price_H2 - q_e * elec_price) / q_gas


def monthly_profit(gas_price, elec_price, price_H2=c_H):
    """Profit in one month if the plant runs and the price is known."""
    u = margin_per_kg(gas_price, elec_price, price_H2)
    return m * u - F if u >= 0 else -F             # shut month: only pay F


# The decision and profit for each of the last 6 real months (price known in advance)
rows = []
for month, g in list(gas.items())[-6:]:
    u = margin_per_kg(g, ELEC_START)
    rows.append({"month": month, "gas_price": g, "gas_cost_per_kg": q_g * g,
                 "elec_cost_per_kg": q_e * ELEC_START, "u_margin_per_kg": u,
                 "decision": "RUN" if u >= 0 else "SHUT",
                 "monthly_profit": monthly_profit(g, ELEC_START)})
month_table = pd.DataFrame(rows)
month_table.to_csv(os.path.join(RESULTS_DIR, "margin_each_month.csv"), index=False)

heading("MODULE 3 - MARGIN u FOR EACH REAL MONTH (H2 price $%.2f/kg)" % c_H)
print("month     gas $/MMBtu  gas cost/kg  elec cost/kg   u ($/kg)  decision  profit ($)")
for r in rows:
    print(f"{r['month']}   {r['gas_price']:8.2f}    {r['gas_cost_per_kg']:9.3f}    "
          f"{r['elec_cost_per_kg']:9.4f}    {r['u_margin_per_kg']:8.3f}   {r['decision']:5s}  "
          f"{r['monthly_profit']:12,.0f}")
g_star = breakeven_gas(ELEC_START)
print(f"\nShut-down gas price g* (u = 0) ......... ${g_star:.2f} per MMBtu")
print(f"Hydrogen price where the latest month breaks even (u = 0): "
      f"${q_g * GAS_START + q_e * ELEC_START:.2f} per kg")


# =============================================================================
#  MODULE 4 - MONTE CARLO: 10,000 random years                     [Member 4]
# =============================================================================
# Method (a bootstrap): start at the latest real price. Each month, multiply the price by
# a ratio picked at random from the real month-to-month ratios. A price can never go
# negative, and it is free to move outside the range seen so far.
# DETREND: the real gas ratios average a rise (see Module 1). Left in, every simulated
# year would drift upwards. With DETREND = True each ratio is divided by the average ratio,
# so prices wander around the latest price. To see the rising-drift case, set
# DETREND = False and run again.
# Electricity has only a few ratios and they are picked separately from the gas ones (the
# real months do not line up). Electricity is under 1% of the cost per kg, so this hardly
# matters.

def remove_drift(ratios):
    """Divide every ratio by the average ratio."""
    typical = typical_ratio(ratios)
    return [r / typical for r in ratios]


def make_paths(gas_r, elec_r):
    """Simulate N years of 12 monthly prices. Returns two arrays of shape (N, 12)."""
    random.seed(SEED)
    gas_paths = np.zeros((N, 12))
    elec_paths = np.zeros((N, 12))
    for year in range(N):
        g, e = GAS_START, ELEC_START
        for month in range(12):
            g = g * random.choice(gas_r)
            e = e * random.choice(elec_r)
            gas_paths[year, month] = g
            elec_paths[year, month] = e
    return gas_paths, elec_paths


def run_years(gas_paths, elec_paths, price_H2=c_H, can_shut=True):
    """Monthly profit Z and running flags for every simulated year, shape (N, 12).
    The plant decides on LAST month's price (the price at the start of month 1 is the latest
    real price): it runs if that margin was positive. It earns its profit at THIS month's
    actual price. can_shut=False means it never shuts down (to see what the rule is worth)."""
    Z = np.zeros((N, 12))
    running = np.ones((N, 12), dtype=bool)
    for year in range(N):
        g_before, e_before = GAS_START, ELEC_START
        for month in range(12):
            g, e = gas_paths[year, month], elec_paths[year, month]
            if can_shut and margin_per_kg(g_before, e_before, price_H2) < 0:
                running[year, month] = False
                Z[year, month] = -F                                  # shut: only pay F
            else:
                Z[year, month] = m * margin_per_kg(g, e, price_H2) - F
            g_before, e_before = g, e
    return Z, running


def summarise(Z, running):
    """The numbers we report: mean, 10th and 90th percentile of yearly profit, months shut."""
    yearly = Z.sum(axis=1)                                           # $ per simulated year
    return {"mean_profit_musd": yearly.mean() / 1e6,
            "p10_profit_musd": np.percentile(yearly, 10) / 1e6,
            "p90_profit_musd": np.percentile(yearly, 90) / 1e6,
            "mean_shut_months": (12 - running.sum(axis=1)).mean()}


if DETREND:
    gas_paths, elec_paths = make_paths(remove_drift(gas_ratios), remove_drift(elec_ratios))
else:
    gas_paths, elec_paths = make_paths(gas_ratios, elec_ratios)

Z, running = run_years(gas_paths, elec_paths)                        # base case
yearly = Z.sum(axis=1)
Z_never, running_never = run_years(gas_paths, elec_paths, can_shut=False)
yearly_never = Z_never.sum(axis=1)
base = summarise(Z, running)
never = summarise(Z_never, running_never)

heading("MODULE 4 - MONTE CARLO SIMULATION (%s years x 12 months)" % f"{N:,}")
print("First 3 simulated years (gas price each month, $/MMBtu):")
for i in range(3):
    print(f"   year {i + 1}: " + " ".join(f"{p:5.1f}" for p in gas_paths[i])
          + f"   -> year profit ${yearly[i] / 1e6:+.2f} M")
last = gas_paths[:, -1]
print(f"\nGas price in month 12 over all years: 10th percentile ${np.percentile(last, 10):.2f}, "
      f"median ${np.median(last):.2f}, 90th percentile ${np.percentile(last, 90):.2f}")

cases = pd.DataFrame({"Base case (plant shuts when u < 0)": base, "Never shuts down": never}).T
cases.to_csv(os.path.join(RESULTS_DIR, "cases.csv"), index_label="case")
pd.DataFrame({"year_profit_usd": yearly, "shut_months": 12 - running.sum(axis=1)}).to_csv(
    os.path.join(RESULTS_DIR, "simulated_years.csv"), index_label="year")

heading("RESULTS FOR c_H = $%.2f per kg" % c_H)
print(f"{'case':38s}{'mean $M':>9s}{'P10':>8s}{'P90':>8s}{'months shut':>13s}")
for name, r in cases.iterrows():
    print(f"{name:38s}{r['mean_profit_musd']:+9.2f}{r['p10_profit_musd']:+8.2f}"
          f"{r['p90_profit_musd']:+8.2f}{r['mean_shut_months']:13.2f}")
print("\n(mean, P10 and P90 = yearly operating profit in million $; months shut = per year)")


# =============================================================================
#  MODULE 5 - WHAT IF: change the hydrogen price                   [Member 5]
# =============================================================================

h2_prices = [2.00, 2.25, 2.50, 2.75, 3.00, 3.25, 3.50, 3.75, 4.00]
sweep_rows = []
for p in h2_prices:
    Zp, runp = run_years(gas_paths, elec_paths, price_H2=p)          # same prices every time
    r = summarise(Zp, runp)
    sweep_rows.append({"h2_price": p, "mean_profit_musd": r["mean_profit_musd"],
                       "p10_profit_musd": r["p10_profit_musd"],
                       "p90_profit_musd": r["p90_profit_musd"],
                       "mean_shut_months": r["mean_shut_months"]})
sweep = pd.DataFrame(sweep_rows)
sweep.to_csv(os.path.join(RESULTS_DIR, "hydrogen_price_sweep.csv"), index=False)

heading("MODULE 5 - WHAT IF THE HYDROGEN PRICE CHANGES?")
print("H2 price   mean yearly profit      P10        P90     months shut per year")
for _, r in sweep.iterrows():
    print(f"  ${r['h2_price']:.2f}      ${r['mean_profit_musd']:+6.2f} M     {r['p10_profit_musd']:+6.2f}    "
          f"{r['p90_profit_musd']:+6.2f}          {r['mean_shut_months']:5.2f}")


# =============================================================================
#  MODULE 6 - GRAPHS (simple line and bar charts)                  [Member 6]
# =============================================================================

def save(fig, name):
    """Save one graph into the figures folder and return its full path."""
    path = os.path.join(FIG_DIR, name)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


saved = []

# Graph 1: real gas prices, then the simulated range for the next 12 months
fig, ax = plt.subplots(figsize=(8, 4))
x_real = list(range(len(gas_prices)))
x_sim = list(range(len(gas_prices) - 1, len(gas_prices) + 12))
low = [GAS_START] + list(np.percentile(gas_paths, 10, axis=0))
mid = [GAS_START] + list(np.percentile(gas_paths, 50, axis=0))
high = [GAS_START] + list(np.percentile(gas_paths, 90, axis=0))
ax.plot(x_real, gas_prices, "o-", color="black", label="real RLNG price")
ax.fill_between(x_sim, low, high, alpha=0.25, label="simulated 10th to 90th percentile")
ax.plot(x_sim, mid, color="tab:blue", label="simulated median")
ax.axhline(g_star, color="red", ls="--", label=f"shut-down price ${g_star:.1f}")
ax.set(title="Gas price: real history and 10,000 simulated years", ylabel="$ per MMBtu",
       xlabel="months (April 2026 has no notified price)")
ax.legend(fontsize=8)
saved.append(save(fig, "1_gas_prices_and_simulation.png"))

# Graph 2: profit or loss in each real month
fig, ax = plt.subplots(figsize=(7, 4))
z = month_table["monthly_profit"] / 1e6
ax.bar(month_table["month"], z, color=["green" if v > 0 else "red" for v in z])
ax.axhline(0, color="black")
ax.set(title="Plant profit in each real month (H2 $%.2f/kg)" % c_H, ylabel="million $")
saved.append(save(fig, "2_profit_each_month.png"))

# Graph 3: yearly profit with and without the shutdown rule
fig, ax = plt.subplots(figsize=(7, 4))
ax.hist(yearly_never / 1e6, bins=60, alpha=0.5, label="never shuts down")
ax.hist(yearly / 1e6, bins=60, alpha=0.5, label="shuts down when u < 0")
ax.axvline(0, color="black")
ax.set(title="Yearly profit, 10,000 simulated years", xlabel="million $ per year", ylabel="number of years")
ax.legend()
saved.append(save(fig, "3_yearly_profit.png"))

# Graph 4: effect of the hydrogen price (profit and shutdown months)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
ax1.plot(sweep["h2_price"], sweep["mean_profit_musd"], "o-", label="mean")
ax1.fill_between(sweep["h2_price"], sweep["p10_profit_musd"], sweep["p90_profit_musd"],
                 alpha=0.25, label="10th to 90th percentile")
ax1.axhline(0, color="black", lw=1)
ax1.set(title="Yearly profit", xlabel="Hydrogen price ($ per kg)", ylabel="million $")
ax1.legend(fontsize=8)
ax2.plot(sweep["h2_price"], sweep["mean_shut_months"], "s-", color="tab:orange")
ax2.set(title="Months shut down per year", xlabel="Hydrogen price ($ per kg)", ylabel="months")
saved.append(save(fig, "4_effect_of_h2_price.png"))

heading("MODULE 6 - FILES SAVED")
for folder in (DATA_DIR, RESULTS_DIR, FIG_DIR):
    print(f"{folder}")
    for name in sorted(os.listdir(folder)):
        print(f"   {name}")


# =============================================================================
#  MODULE 7 - CHECKS (compare with hand calculations)              [everyone]
# =============================================================================

def check(number, passed, text):
    """Print whether one check passed."""
    print(f"Check {number} {'PASSED' if passed else 'FAILED'}: {text}")


heading("MODULE 7 - CHECKS")
# Check 1: Project Plan hand calculation (q_g = 0.16, c_H = $2, gas $16.98)
e_hand = (27.00 + 2.37) / 276                                    # 0.1064 $/kWh
u_hand = margin_per_kg(16.9839, e_hand, 2.0, 0.16)
check(1, abs(u_hand - (-0.731)) < 0.001, f"hand calculation u = -0.731 $/kg (code gives {u_hand:.3f})")

# Check 2: the margin changes sign at the break-even gas price
check(2, margin_per_kg(g_star - 0.01, ELEC_START) > 0 > margin_per_kg(g_star + 0.01, ELEC_START),
      f"margin is positive below and negative above g* = ${g_star:.2f}")

# Check 3: with no price changes every simulated year is the same and equals the hand value
gp, ep = make_paths([1.0], [1.0])
Zc, _ = run_years(gp, ep)
u0 = margin_per_kg(GAS_START, ELEC_START)
expected = m * u0 - F if u0 >= 0 else -F
check(3, np.allclose(Zc, expected), f"with constant prices every month earns ${expected:,.0f}, as by hand")

# Check 4: a higher hydrogen price never raises the months shut or lowers the mean profit
shut = list(sweep["mean_shut_months"])
mean_p = list(sweep["mean_profit_musd"])
check(4, all(shut[i] >= shut[i + 1] for i in range(len(shut) - 1))
      and all(mean_p[i] <= mean_p[i + 1] for i in range(len(mean_p) - 1)),
      "months shut fall and mean profit rises as the hydrogen price rises")

# Check 5: sampling error with N = 10,000
se_prob = (0.5 * 0.5 / N) ** 0.5 * 100                           # worst case, percentage points
se_mean = yearly.std() / N ** 0.5 / 1e6
check(5, se_prob <= 0.5, f"a probability has at most {se_prob:.2f} percentage points of sampling error; "
      f"the mean yearly profit is known to about +/- ${se_mean:.2f} M")

# Check 6: gas use is close to the proposal and to US EIA (differences shown in Module 2)
check(6, abs(q_g / 0.16 - 1) < 0.10 and abs(q_g / 0.18 - 1) < 0.20,
      f"q_g = {q_g:.4f} is within 10% of the proposal (0.16) and 20% of US EIA (0.18)")


# =============================================================================
#  SUMMARY - what it all means                                      [everyone]
# =============================================================================

cost_per_kg = q_g * GAS_START + q_e * ELEC_START

heading("SUMMARY")
print(f"Making 1 kg of hydrogen at the latest prices (gas Nov 2026, electricity Sep 2026) costs ${cost_per_kg:.2f}")
print(f"(gas ${q_g * GAS_START:.2f} + electricity ${q_e * ELEC_START:.2f}); it sells for ${c_H:.2f}.")
print(f"The plant should shut down in any month when gas costs more than ${g_star:.2f} per MMBtu.")
print()
print("Over 10,000 simulated years the plant:")
print(f"   - earns ${base['mean_profit_musd']:+.2f} million a year on average "
      f"(10th to 90th percentile ${base['p10_profit_musd']:+.2f} to ${base['p90_profit_musd']:+.2f} million),")
print(f"   - shuts down {base['mean_shut_months']:.1f} months a year on average.")
print(f"The shutdown rule is worth ${base['mean_profit_musd'] - never['mean_profit_musd']:+.2f} million a year "
      f"compared with never shutting down.")
print()
print("LIMITS: the prices come from only 12 real monthly changes, so the spread is rough and is not a")
print("forecast. If gas keeps rising as it did (set DETREND = False), the average turns worse. The plant")
print("is a representative 15 t/day, not a specific plant. The hydrogen value is our judgement. q_g")
print("depends on the guessed heat recovery. Electricity changes are picked separately from gas changes.")
print("April 2026 has no notified gas price.")
print(f"\nGraphs are in: {FIG_DIR}")
print(f"Tables are in: {RESULTS_DIR}")
