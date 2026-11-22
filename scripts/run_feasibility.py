"""Transition feasibility test.
Usage: python scripts/run_feasibility.py [--datasets dkasc sg1] [--thresholds absolute|percentile|sensitivity|dkasc-locked]
Default: dkasc-locked (the main protocol). 'sensitivity' repeats the absolute test for every pair in config.SENSITIVITY_THRESHOLDS.
'dkasc-locked' takes the percentile thresholds of the DKASC training split and applies them unchanged to every
dataset, so no threshold is fitted on, or chosen after looking at, State Grid."""
import argparse

import pandas as pd
from _common import DATASETS, dkasc_locked_thresholds, inputs_for, load_prepared, write_manifest

from pvtr import config
from pvtr.experiments import run_feasibility

ap = argparse.ArgumentParser()
ap.add_argument("--datasets", nargs="+", default=DATASETS)
ap.add_argument("--thresholds", choices=["absolute", "percentile", "sensitivity", "dkasc-locked"], default="dkasc-locked")
ap.add_argument("--out", default=None)
a = ap.parse_args()
if a.thresholds == "sensitivity":
    settings = [("absolute", v) for v in config.SENSITIVITY_THRESHOLDS]
elif a.thresholds == "dkasc-locked":
    settings = [("absolute", dkasc_locked_thresholds())]
    print("DKASC training percentiles locked: %.4f / %.4f" % settings[0][1])
else:
    settings = [(a.thresholds, None)]
res = []
for mode, values in settings:
    for n in a.datasets:
        d = load_prepared(n, mode, values)
        print(f"{n}: capacity {d.attrs['capacity']:.3f}, thresholds {d.attrs['lo']:.4f}/{d.attrs['hi']:.4f}, "
              f"power values masked {d.attrs['n_power_masked']}", flush=True)
        r = run_feasibility(d, n)
        label = "dkasc-locked" if a.thresholds == "dkasc-locked" else mode
        r.insert(1, "thresholds", f"{label} {d.attrs['lo']:.3f}/{d.attrs['hi']:.3f}")
        res.append(r)
out = pd.concat(res)
pd.set_option("display.width", 250)
print(out.round(3).to_string(index=False))
out_path = a.out or f"results/feasibility_{a.thresholds.replace('-', '_')}.csv"
out.round(4).to_csv(out_path, index=False)
print("provenance:", write_manifest(out_path, inputs_for(a.datasets, a.thresholds),
                                    {"thresholds": a.thresholds, "datasets": a.datasets}))
