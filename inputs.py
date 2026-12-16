# inputs.py: converts currency, checks the price table and builds or loads data/prices.csv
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

def build_prices(gas_csv, nepra_csv, out="prices.csv"):
    """Joins the gas table and the NEPRA table on the month of consumption."""
    gas = pd.read_csv(gas_csv, parse_dates=["month"]).rename(
        columns={"usd_per_mmbtu": "rlng_transmission_usd"})
    nepra = pd.read_csv(nepra_csv, parse_dates=["month"])   # month, energy_charge_rs, fca_rs
    nepra = nepra.rename(columns={"source_url": "nepra_source_url"})   # keeps the gas link in source_url
    merged = gas.merge(nepra, on="month", how="left")
    merged.to_csv(out, index=False)
    return merged

def make_demo_prices(out, gas_csv="data/rlng_sngpl_transmission.csv"):
    """For demos only: the gas prices plus a flat dummy electricity charge (Rs 27.00 + Rs 2.37).
    It lets the pipeline run without the NEPRA figures, so nothing computed from this
    table counts as a result."""
    gas = pd.read_csv(gas_csv, parse_dates=["month"]).rename(
        columns={"usd_per_mmbtu": "rlng_transmission_usd"})
    gas["energy_charge_rs"] = 27.00
    gas["fca_rs"] = 2.37
    gas.to_csv(out, index=False)
    return out
