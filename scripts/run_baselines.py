"""Forecasting baselines.
Usage: python scripts/run_baselines.py [--datasets dkasc sg1] [--thresholds dkasc-locked|percentile|absolute]
The regime thresholds only define the per-regime and transition-window subsets. Default: dkasc-locked (main),
written to results/baselines_dkasc_locked.csv; 'absolute' writes results/baselines.csv."""
import argparse

import pandas as pd
from _common import DATASETS, PROTOCOLS, inputs_for, load_protocol, write_manifest

from pvtr.experiments import run_baselines

ap = argparse.ArgumentParser()
ap.add_argument("--datasets", nargs="+", default=DATASETS)
ap.add_argument("--thresholds", choices=PROTOCOLS, default="dkasc-locked")
ap.add_argument("--out", default=None)
a = ap.parse_args()
out_path = a.out or ("results/baselines.csv" if a.thresholds == "absolute"
                     else f"results/baselines_{a.thresholds.replace('-', '_')}.csv")
res = []
for n in a.datasets:
    d = load_protocol(n, a.thresholds)
    print(f"{n}: capacity {d.attrs['capacity']:.3f}, thresholds {d.attrs['lo']:.4f}/{d.attrs['hi']:.4f}, "
          f"power values masked {d.attrs['n_power_masked']}", flush=True)
    r = run_baselines(d, n)
    r.insert(1, "thresholds", f"{a.thresholds} {d.attrs['lo']:.3f}/{d.attrs['hi']:.3f}")
    res.append(r)
out = pd.concat(res)
out.round(4).to_csv(out_path, index=False)
print("provenance:", write_manifest(out_path, inputs_for(a.datasets, a.thresholds),
                                    {"thresholds": a.thresholds, "datasets": a.datasets}))
key = out[out["subset"].isin(["all daytime", "transition window", "no transition"]) & (out["model"] == "LightGBM")]
pd.set_option("display.width", 250)
print(key.pivot_table(index=["dataset", "subset"], columns="horizon", values="nRMSE %").round(2))
