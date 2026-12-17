# montecarlo.py: turns the real price ratios into simulated 12-month price paths
# How it works (a bootstrap): start at the latest real price, then each month multiply it by
# a ratio picked at random from the real month-to-month ratios. A price can never go negative
# this way.
# Detrending: the real gas ratios average out to a rise, and if we left that in, every
# simulated year would drift upwards. With detrend=True we divide each ratio by the average
# ratio, so prices wander around the latest price instead. We pick gas and electricity ratios
# separately, because the electricity table covers fewer months and the real months don't
# line up. N, the seed, detrend and the start prices are passed in from config.py.
import math
import random

import numpy as np


def price_ratios(prices):
    """Month-to-month ratios (this month / last month) of a price series, e.g. 1.05 = 5% rise.
    A ratio is skipped when either month has no price (April 2026 for gas)."""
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
    """Divides every ratio by the average ratio."""
    typical = typical_ratio(ratios)
    return [r / typical for r in ratios]


def simulate_paths(prices, N=10_000, seed=42, detrend=True, gas_start=16.9839, elec_start=0.1066):
    """Returns gas and electricity arrays, each of shape (N, 12)."""
    gas_r = price_ratios(prices["gas_usd_mmbtu"])
    elec_r = price_ratios(prices["elec_usd_kwh"])
    if not gas_r or not elec_r:
        raise ValueError("Not enough prices to work out monthly changes. The gas and electricity "
                         "columns of data/prices.csv each need two consecutive months (see "
                         "data/README.md). main.py --demo uses dummy electricity data instead.")
    if detrend:
        gas_r, elec_r = remove_drift(gas_r), remove_drift(elec_r)
    rng = random.Random(seed)                      # same seed, same paths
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
    """The numbers we report: mean, 10th and 90th percentile of yearly profit, months shut.
    Z and running both have shape (N, 12)."""
    yearly = Z.sum(axis=1)                                   # $ per simulated year
    shut_months = 12 - running.sum(axis=1)                   # months shut in each year
    return {"mean_profit": yearly.mean(),
            "p10_profit": np.percentile(yearly, 10),
            "p90_profit": np.percentile(yearly, 90),
            "mean_shut_months": shut_months.mean()}
