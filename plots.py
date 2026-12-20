# plots.py: draws the six figures from the results of the model and of sensitivity.py.
# Each plot_ function takes arrays or a table and returns a matplotlib figure, and save() writes
# it into figures/. main.py calls them after the model and the sensitivity runs.
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")                 # draw to files, no window needed
import matplotlib.pyplot as plt


def plot_price_fan(gas, history=None, g_star=None):
    """Simulated gas prices (10th to 90th percentile and median); real history if given."""
    p10, p50, p90 = np.percentile(gas, [10, 50, 90], axis=0)
    fig, ax = plt.subplots(figsize=(8, 4))
    start = len(history) - 1 if history is not None else 0
    x = list(range(start, start + 13)) if history is not None else list(range(1, 13))
    if history is not None:
        ax.plot(range(len(history)), history, "o-", color="black", label="real RLNG price")
        p10, p50, p90 = [np.r_[history[-1], p] for p in (p10, p50, p90)]
    ax.fill_between(x, p10, p90, alpha=0.25, label="simulated 10th to 90th percentile")
    ax.plot(x, p50, color="tab:blue", label="simulated median")
    if g_star is not None:
        ax.axhline(g_star, color="red", ls="--", label=f"shut-down price ${g_star:.1f}")
    ax.set(xlabel="Months with a gas price (counted from Sep 2025)", ylabel="RLNG price ($/MMBtu)",
           title="Gas price: real history and simulated years")
    ax.legend(fontsize=8)
    return fig


def plot_real_months(month_table):
    """Profit or loss in each real month."""
    fig, ax = plt.subplots(figsize=(7, 4))
    z = month_table["monthly_profit"] / 1e6
    ax.bar(month_table["month"], z, color=["green" if v > 0 else "red" for v in z])
    ax.axhline(0, color="black")
    ax.set(ylabel="Profit (million $)", title="Plant profit in each real month")
    return fig


def plot_profit_hist(Z, Z_no_rule=None):
    fig, ax = plt.subplots(figsize=(7, 4))
    if Z_no_rule is not None:
        ax.hist(Z_no_rule.sum(axis=1) / 1e6, bins=60, alpha=0.5, label="never shuts down")
    ax.hist(Z.sum(axis=1) / 1e6, bins=60, alpha=0.5, label="shuts down when u < 0")
    ax.axvline(0, color="black")
    ax.set(xlabel="Annual operating profit (million $)", ylabel="Simulated years",
           title="Yearly profit")
    ax.legend()
    return fig


def plot_h2_effect(sweep):
    """Left: mean profit with the 10th to 90th percentile band. Right: months shut."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    ax1.plot(sweep["c_H"], sweep["mean_profit"] / 1e6, "o-", label="mean")
    ax1.fill_between(sweep["c_H"], sweep["p10_profit"] / 1e6, sweep["p90_profit"] / 1e6,
                     alpha=0.25, label="10th to 90th percentile")
    ax1.axhline(0, color="black", lw=1)
    ax1.set(title="Yearly profit", xlabel="Hydrogen price ($ per kg)", ylabel="million $")
    ax1.legend(fontsize=8)
    ax2.plot(sweep["c_H"], sweep["mean_shut_months"], "s-", color="tab:orange")
    ax2.set(title="Months shut down per year", xlabel="Hydrogen price ($ per kg)", ylabel="months")
    return fig


def plot_shutdown_probability(sweep):
    """How likely it is that the plant shuts at least one month in the year, as the hydrogen price changes."""
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(sweep["c_H"], sweep["p_shutdown"], "o-", color="tab:red")
    ax.set(ylim=(0, 1.05), xlabel="Hydrogen price ($ per kg)",
           ylabel="Probability of at least one shut month",
           title="Shutdown risk against hydrogen price")
    return fig


def plot_tornado(table, scale=1e6, xlabel="Mean yearly profit (million $)",
                 title="Which input moves the mean profit most"):
    """Tornado chart: one bar per input, from the base result to the result at its low and high value.
    The tables from sensitivity.py are already sorted by size of swing. For the shutdown-probability
    table use scale=1 and a different xlabel."""
    rows = table.sort_values("abs_swing")              # biggest swing ends up at the top
    base = rows["base_result"].iloc[0] / scale
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for y, (_, r) in enumerate(rows.iterrows()):
        ax.barh(y, r["result_at_low"] / scale - base, left=base, color="tab:blue")
        ax.barh(y, r["result_at_high"] / scale - base, left=base, color="tab:orange")
        right = max(r["result_at_low"], r["result_at_high"], r["base_result"]) / scale
        ax.text(right, y, f"  swing {r['abs_swing'] / scale:.2g}", va="center", fontsize=8)   # a tiny bar still gets its number
    ax.axvline(base, color="black", lw=1)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{r['input']}\n{r['low_input']} (blue) to {r['high_input']} (orange)"
                        for _, r in rows.iterrows()], fontsize=8)
    ax.margins(x=0.1)                                  # room for the swing labels
    ax.set(xlabel=xlabel, title=title)
    return fig


def save(fig, name):
    os.makedirs("figures", exist_ok=True)      # create the folder if it is missing
    fig.tight_layout()
    fig.savefig(f"figures/{name}.png", dpi=200)
