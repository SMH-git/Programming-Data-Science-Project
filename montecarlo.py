# montecarlo.py: the random part of the project. Simulates 12-month gas and electricity price paths by
# resampling the real monthly price changes. margin_model.py turns these paths into profit.
#
# Start at the latest real price. Each month, multiply the price by a ratio picked at random
# from the real month-to-month ratios. A price can never go negative this way.
# The real gas prices rose on average, so with detrend=True we divide every ratio by the
# average ratio. Otherwise every simulated year would drift upwards.
# Gas and electricity ratios are picked separately because the two tables cover
# different months.
import math
import random

import numpy as np


def price_ratios(prices):
    """This month's price divided by last month's (1.05 means a 5% rise). Skips blank months."""
    values = list(prices)
    ratios = []
    for i in range(1, len(values)):
        if not (math.isnan(values[i]) or math.isnan(values[i - 1])):
            ratios.append(values[i] / values[i - 1])
    return ratios


def typical_ratio(ratios):
    """The average ratio: the geometric mean (multiply them all, take the n-th root)."""
    product = 1.0
    for r in ratios:
        product *= r
    return product ** (1 / len(ratios))


def remove_drift(ratios):
    typical = typical_ratio(ratios)
    return [r / typical for r in ratios]


def simulate_paths(prices, N, seed, detrend, gas_start, elec_start):
    """Returns gas and electricity prices, each an array of shape (N, 12)."""
    gas_r = price_ratios(prices["gas_usd_mmbtu"])
    elec_r = price_ratios(prices["elec_usd_kwh"])
    if not gas_r or not elec_r:
        raise ValueError("Not enough prices to work out monthly changes. The gas and electricity "
                         "columns of data/prices.csv each need two consecutive months (see "
                         "data/README.md).")
    if detrend:
        gas_r, elec_r = remove_drift(gas_r), remove_drift(elec_r)
    rng = random.Random(seed)
    gas_paths = np.zeros((N, 12))
    elec_paths = np.zeros((N, 12))
    for year in range(N):
        g, e = gas_start, elec_start
        for month in range(12):
            g = g * rng.choice(gas_r)
            e = e * rng.choice(elec_r)
            gas_paths[year, month] = g
            elec_paths[year, month] = e
    return gas_paths, elec_paths


def summarise(Z, running):
    """Mean, P10 and P90 of yearly profit, and the average months shut. Z and running are (N, 12)."""
    yearly = Z.sum(axis=1)
    shut_months = 12 - running.sum(axis=1)
    return {"mean_profit": yearly.mean(),
            "p10_profit": np.percentile(yearly, 10),
            "p90_profit": np.percentile(yearly, 90),
            "mean_shut_months": shut_months.mean()}
