"""Transition feasibility test.
Usage: python scripts/run_feasibility.py [--datasets dkasc sg1] [--thresholds absolute|percentile|sensitivity]
'sensitivity' repeats the absolute test for every pair in config.SENSITIVITY_THRESHOLDS."""
import argparse

import pandas as pd
from _common import DATASETS, load_prepared

from pvtr import config
from pvtr.experiments import run_feasibility

ap = argparse.ArgumentParser()
ap.add_argument("--datasets", nargs="+", default=DATASETS)
ap.add_argument("--thresholds", choices=["absolute", "percentile", "sensitivity"], default="absolute")
ap.add_argument("--out", default=None)
a = ap.parse_args()
settings = ([("absolute", v) for v in config.SENSITIVITY_THRESHOLDS] if a.thresholds == "sensitivity"
            else [(a.thresholds, None)])
res = []
for mode, values in settings:
    for n in a.datasets:
        d = load_prepared(n, mode, values)
        print(f"{n}: capacity {d.attrs['capacity']:.3f}, thresholds {d.attrs['lo']:.4f}/{d.attrs['hi']:.4f}, "
              f"power values masked {d.attrs['n_power_masked']}", flush=True)
        r = run_feasibility(d, n)
        r.insert(1, "thresholds", f"{mode} {d.attrs['lo']:.3f}/{d.attrs['hi']:.3f}")
        res.append(r)
out = pd.concat(res)
pd.set_option("display.width", 250)
print(out.round(3).to_string(index=False))
out.round(4).to_csv(a.out or f"results/feasibility_{a.thresholds}.csv", index=False)
