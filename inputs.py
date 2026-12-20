# inputs.py: converts currency, checks the price table and loads data/prices.csv
import pandas as pd

def to_usd(rs, rate=276):
    """Converts rupees to US dollars."""
    return rs / rate

def check_prices(df):
    """Stops with an error if the table breaks one of our rules."""
    gas = df["rlng_transmission_usd"]
    assert df["month"].is_monotonic_increasing, "months must be in order"
    assert gas.isna().sum() <= 1, "only April 2026 may be blank"
    assert (gas.dropna() > 0).all(), "prices must be positive"
    has_price = gas.notna()
    assert df.loc[has_price, "source_url"].notna().all(), "every price needs a source link"

def load_prices(path, fx=276):
    """Reads prices.csv and returns month, gas $/MMBtu, electricity $/kWh."""
    df = pd.read_csv(path, parse_dates=["month"]).sort_values("month")
    check_prices(df)
    df["gas_usd_mmbtu"] = df["rlng_transmission_usd"]
    df["elec_usd_kwh"] = to_usd(df["energy_charge_rs"] + df["fca_rs"], fx)
    return df[["month", "gas_usd_mmbtu", "elec_usd_kwh"]].reset_index(drop=True)
