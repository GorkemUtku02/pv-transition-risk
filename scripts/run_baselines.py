"""Forecasting baselines. Usage: python scripts/run_baselines.py [--datasets dkasc sg1]"""
import argparse

import pandas as pd
from _common import DATASETS, load_prepared

from pvtr.experiments import run_baselines

ap = argparse.ArgumentParser()
ap.add_argument("--datasets", nargs="+", default=DATASETS)
ap.add_argument("--out", default="results/baselines.csv")
a = ap.parse_args()
res = []
for n in a.datasets:
    d = load_prepared(n)
    print(f"{n}: capacity {d.attrs['capacity']:.3f}, power values masked {d.attrs['n_power_masked']}", flush=True)
    res.append(run_baselines(d, n))
out = pd.concat(res)
out.round(4).to_csv(a.out, index=False)
key = out[out["subset"].isin(["all daytime", "transition window", "no transition"]) & (out["model"] == "LightGBM")]
pd.set_option("display.width", 250)
print(key.pivot_table(index=["dataset", "subset"], columns="horizon", values="nRMSE %").round(2))
