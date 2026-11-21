"""Transition feasibility test. Usage: python scripts/run_feasibility.py [--datasets dkasc sg1] [--thresholds absolute|percentile]"""
import argparse

import pandas as pd
from _common import DATASETS, load_prepared

from pvtr.experiments import run_feasibility

ap = argparse.ArgumentParser()
ap.add_argument("--datasets", nargs="+", default=DATASETS)
ap.add_argument("--thresholds", choices=["absolute", "percentile"], default="absolute")
ap.add_argument("--out", default=None)
a = ap.parse_args()
res = []
for n in a.datasets:
    d = load_prepared(n, a.thresholds)
    print(f"{n}: capacity {d.attrs['capacity']:.3f}, thresholds {d.attrs['lo']:.4f}/{d.attrs['hi']:.4f}", flush=True)
    res.append(run_feasibility(d, n))
out = pd.concat(res)
pd.set_option("display.width", 250)
print(out.round(3).to_string(index=False))
out.round(4).to_csv(a.out or f"results/feasibility_{a.thresholds}.csv", index=False)
