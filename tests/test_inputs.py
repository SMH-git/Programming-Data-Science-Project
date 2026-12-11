import pytest
from inputs import check_prices, load_prices, to_usd


def test_to_usd_hand_check():
    assert to_usd(27.00 + 2.37) == pytest.approx(0.1064, abs=1e-4)   # (27.00 + 2.37) / 276


def test_load_prices_demo(demo_csv):
    df = load_prices(demo_csv)
    assert df["gas_usd_mmbtu"].isna().sum() == 1          # only April 2026 is blank
    assert (df["elec_usd_kwh"] > 0).all()
    assert len(df) == 15                                  # Sep 2025 to Nov 2026


def test_check_prices_rejects_a_missing_link(demo_csv):
    import pandas as pd
    df = pd.read_csv(demo_csv, parse_dates=["month"])
    df.loc[0, "source_url"] = None
    with pytest.raises(AssertionError):
        check_prices(df)
