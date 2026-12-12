"""The single-file version must give the same answer as the modules, on the same data."""
import re
import shutil
import subprocess
import sys

import pandas as pd

from config import CFG
from margin_model import run_case

# NEPRA fuel adjustments (Rs/kWh) typed into the single-file version: April to September 2026
FCA = {"2026-04": 1.1900, "2026-05": 0.3364, "2026-06": 0.7503,
       "2026-07": 2.0581, "2026-08": 1.1086, "2026-09": 2.3673}


def test_single_file_version_matches_the_modules(tmp_path):
    # the single-file version, run in an empty folder (it writes data/, results/, figures/ there)
    shutil.copy("smr_hydrogen_montecarlo_V5.py", tmp_path)
    out = subprocess.run([sys.executable, "smr_hydrogen_montecarlo_V5.py"], cwd=tmp_path,
                         capture_output=True, text=True, check=True).stdout
    mean = float(re.search(r"earns \$([+-][\d.]+) million", out).group(1))
    shut = float(re.search(r"shuts down ([\d.]+) months", out).group(1))

    # the modules, with the same gas prices and the same electricity months
    gas = pd.read_csv("data/rlng_sngpl_transmission.csv", parse_dates=["month"]).rename(
        columns={"usd_per_mmbtu": "rlng_transmission_usd"})
    keys = gas["month"].dt.strftime("%Y-%m")
    gas["energy_charge_rs"] = [27.0 if k in FCA else float("nan") for k in keys]
    gas["fca_rs"] = [FCA.get(k, float("nan")) for k in keys]
    path = str(tmp_path / "same_data.csv")
    gas.to_csv(path, index=False)
    result = run_case({**CFG, "prices_path": path}, with_no_rule=False)

    assert abs(result["mean_profit"] / 1e6 - mean) < 0.01
    assert abs(result["mean_shut_months"] - shut) < 0.06
