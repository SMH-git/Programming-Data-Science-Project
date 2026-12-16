# Tests for inputs.py: currency conversion and reading the price table.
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


def test_build_prices_keeps_both_links(tmp_path):
    import pandas as pd
    from inputs import build_prices
    nepra = tmp_path / "nepra.csv"
    pd.DataFrame({"month": ["2025-09", "2025-10"], "energy_charge_rs": [31.0, 31.0],
                  "fca_rs": [1.0, 1.5], "source_url": ["http://a", "http://b"]}).to_csv(nepra, index=False)
    out = tmp_path / "prices.csv"
    build_prices("data/rlng_sngpl_transmission.csv", nepra, out)
    df = load_prices(out)
    assert df["elec_usd_kwh"].notna().sum() == 2          # only the two months with a NEPRA row
