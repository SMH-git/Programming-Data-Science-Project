# montecarlo.py (Member 4)
import numpy as np

def simulate_paths(prices, N=10_000, seed=42, detrend=True, gas_start=16.9839):
    """Return gas and electricity arrays, each of shape (N, 12)."""
    gas = prices["gas_usd_mmbtu"].to_numpy(float)
    elec = prices["elec_usd_kwh"].to_numpy(float)
    r = np.diff(np.log(gas))                 # monthly log changes; NaN around April
    ok = ~np.isnan(r) & ~np.isnan(elec[1:])  # keep complete pairs only
    r, e = r[ok], elec[1:][ok]               # e = electricity in the month each change ends
    if len(r) == 0:
        raise ValueError("No complete (gas, electricity) price pairs. Fill in the electricity "
                         "columns of data/prices.csv (Member 1), or use main.py --demo.")
    if detrend:
        r = r - r.mean()                     # remove average drift
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(r), size=(N, 12))          # which past change to reuse
    gas_paths = gas_start * np.exp(np.cumsum(r[idx], axis=1))
    elec_paths = e[idx]                                   # same index keeps the pairing
    return gas_paths, elec_paths

def summarise(Z, running, cfg):
    """Headline numbers from profit array Z and running flags, both (N, 12)."""
    P = Z.sum(axis=1)                                     # annual profit per simulated year
    shut = (~running).sum(axis=1)                         # shut months per year
    p_any = (shut > 0).mean()
    return {
        "mean_profit": P.mean(), "p10_profit": np.percentile(P, 10),
        "p90_profit": np.percentile(P, 90),
        "mean_margin": P.mean() / (12 * cfg["m"] * cfg["c_H"]),
        "mean_shut_months": shut.mean(), "p_any_shutdown": p_any,
        "se_p_any_shutdown": np.sqrt(p_any * (1 - p_any) / len(P)),
    }
