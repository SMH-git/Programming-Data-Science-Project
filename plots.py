# plots.py (Member 6)
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")                 # draw to files, no window needed
import matplotlib.pyplot as plt

def fake_results(N=2000, seed=0):
    """Made-up arrays of the right shape, so plotting can start on day one."""
    rng = np.random.default_rng(seed)
    gas = 17 * np.exp(np.cumsum(rng.normal(0, 0.12, (N, 12)), axis=1))
    Z = rng.normal(2e6, 3e6, (N, 12)) / 12
    return {"gas": gas, "Z": Z, "running": rng.random((N, 12)) > 0.2}

def plot_price_fan(gas):
    months = np.arange(1, 13)
    p10, p50, p90 = np.percentile(gas, [10, 50, 90], axis=0)
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.fill_between(months, p10, p90, alpha=0.3, label="P10 to P90")
    ax.plot(months, p50, label="Median")
    ax.set(xlabel="Month of simulated year", ylabel="RLNG price ($/MMBtu)",
           title="Simulated gas price paths")
    ax.legend()
    return fig

def plot_profit_hist(Z, Z_no_rule=None):
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.hist(Z.sum(axis=1) / 1e6, bins=50, alpha=0.6, label="With shutdown rule")
    if Z_no_rule is not None:
        ax.hist(Z_no_rule.sum(axis=1) / 1e6, bins=50, alpha=0.6, label="Always run")
    ax.set(xlabel="Annual operating profit (million $)", ylabel="Simulated years",
           title="Annual profit")
    ax.legend()
    return fig

def plot_shutdown_months(running):
    shut = (~running).sum(axis=1)
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.bar(range(13), np.bincount(shut, minlength=13) / len(shut))
    ax.set(xlabel="Shut months in a year", ylabel="Share of simulated years",
           title="Shutdown months")
    return fig

def plot_tornado(df):
    df = df.sort_values("swing")
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.barh(df["input"], df["swing"] / 1e6)
    ax.set(xlabel="Swing in mean annual profit (million $)", title="Tornado")
    return fig

def save(fig, name):
    os.makedirs("figures", exist_ok=True)      # create the folder if it is missing
    fig.tight_layout()
    fig.savefig(f"figures/{name}.png", dpi=200)
