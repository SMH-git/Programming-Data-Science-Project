# inputs.py: the project's data entry point. Reads data/prices.csv, checks it and converts rupees to dollars.
# Its price table is what montecarlo.py resamples, and what the notebook shows as the real months.
import pandas as pd


def to_usd(rs, rate=276):
    return rs / rate


def check_prices(df):
    """Stop with an error if the table breaks one of our rules."""
    gas = df["rlng_transmission_usd"]
    assert df["month"].is_monotonic_increasing, "months must be in order"
    assert gas.isna().sum() <= 1, "only April 2026 may be blank"
    assert (gas.dropna() > 0).all(), "prices must be positive"
    assert df.loc[gas.notna(), "source_url"].notna().all(), "every price needs a source link"


def load_prices(path, fx=276):
    """Read prices.csv. Returns month, gas price ($/MMBtu) and electricity price ($/kWh)."""
    df = pd.read_csv(path, parse_dates=["month"]).sort_values("month")
    check_prices(df)
    df["gas_usd_mmbtu"] = df["rlng_transmission_usd"]
    df["elec_usd_kwh"] = to_usd(df["energy_charge_rs"] + df["fca_rs"], fx)
    return df[["month", "gas_usd_mmbtu", "elec_usd_kwh"]].reset_index(drop=True)
