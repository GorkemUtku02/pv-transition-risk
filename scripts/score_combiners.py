"""Validation forecasts and scores of the combinations of frozen experts (decision 7, pvtr/combiners.py): static
ensemble, B1a, B1b, B2, C and C-ramp, seed by seed and their seed mean, out-of-fold on the validation split.
Usage: python scripts/score_combiners.py [--datasets dkasc sg1 sg2 sg6]

Writes, at full precision:
* results/validation_scores_combiners.csv (+ .meta.json): the columns of results/validation_scores.csv, on the same
  common rows (rule 2.1), so the two files together score the whole component pool of decision 4;
* results/combiners/<dataset>.json (+ .meta.json): thresholds, and for each horizon, combination and seed what was
  learned in each fold and on the whole validation split (the state used for the test split later).
Checks as in scripts/score_validation.py: every expert run passes run_status and was trained on the windows rebuilt
here. No test forecast is opened."""
import argparse
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import DATASETS, inputs_for, load_protocol  # noqa: E402
from score_validation import SEEDS, deep_forecasts  # noqa: E402

from pvtr import combiners as cb  # noqa: E402
from pvtr import config, scoring  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import data_fingerprint  # noqa: E402
from pvtr.provenance import ROOT, write_manifest  # noqa: E402

OUT = ROOT / "results" / "validation_scores_combiners.csv"
STATE_DIR = ROOT / "results" / "combiners"


def side_on_rows(side: dict, rows: np.ndarray) -> dict:
    out = {k: (v.to_numpy(dtype=float)[rows] if isinstance(v, (pd.Series, pd.DataFrame)) else v)
           for k, v in side.items() if k != "thresholds"}
    out["b1a gate"] = out["b1a gate"].astype(bool)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", default=list(DATASETS), choices=DATASETS)
    a = ap.parse_args()
    out_rows, inputs = [], []
    for ds in a.datasets:
        df = load_protocol(ds, "dkasc-locked")
        data = windows.build(df)
        data = dataclasses.replace(data, index=data.index.as_unit("ns"))  # as in score_validation.py
        fingerprint = data_fingerprint(data)
        common = scoring.common_rows(data, scoring.window_observed(df), "val")
        ds_inputs = list(inputs_for([ds], "dkasc-locked"))
        experts = {m: deep_forecasts(ds, m, fingerprint, ds_inputs, len(df)) for m in cb.EXPERTS}
        inputs += [x for x in ds_inputs if x not in inputs]
        base = scoring.baseline_forecasts(df)
        fc = {c: {f"seed {s}": np.full((len(df), len(windows.HORIZON_STEPS)), np.nan) for s in SEEDS}
              for c in cb.COMBINERS}
        state = {"dataset": ds, "folds": cb.N_FOLDS, "horizons": {}}
        for j, (hn, h) in enumerate(zip(windows.HORIZON_NAMES, windows.HORIZON_STEPS)):
            rows = common[hn]["all daytime"]
            y = data.target[rows, j]
            sp = scoring.on_rows(base["smart persistence"], rows, j, "smart persistence")
            side_all = cb.side_information(df, h, risk=hn in config.RISK_HORIZONS)
            side = side_on_rows(side_all, rows)
            fold = cb.folds(data.index, rows)
            hstate = {"thresholds": side_all["thresholds"], "rows": int(len(rows)),
                      "rows per fold": np.bincount(fold).tolist(), "combinations": {}}
            for c in cb.COMBINERS:
                hstate["combinations"][c] = {}
                for s in SEEDS:
                    E = np.column_stack([scoring.on_rows(experts[m][f"seed {s}"], rows, j, f"{ds}/{m}/seed {s}")
                                         for m in cb.EXPERTS])
                    oof, per_fold = cb.cross_fit(c, E, y, sp, side, fold, s)
                    fc[c][f"seed {s}"][rows, j] = oof
                    full = cb.state_summary(cb.fit(c, E, y, sp, side, s))
                    hstate["combinations"][c][f"seed {s}"] = {"folds": per_fold, "whole validation": full}
            state["horizons"][hn] = hstate
        for c in cb.COMBINERS:
            fc[c]["seed mean"] = scoring.seed_mean({s: fc[c][f"seed {s}"] for s in SEEDS})
        for j, hn in enumerate(windows.HORIZON_NAMES):
            for subset in scoring.SUBSETS:
                rows = common[hn][subset]
                yref = scoring.on_rows(base["smart persistence"], rows, j, "smart persistence")
                for c in cb.COMBINERS:
                    for tag in ("seed mean", *(f"seed {s}" for s in SEEDS)):
                        yhat = scoring.on_rows(fc[c][tag], rows, j, f"{ds}/{c}/{tag}")
                        out_rows.append({"dataset": ds, "horizon": hn, "subset": subset, "n": int(len(rows)),
                                         "model": c, "forecast": tag,
                                         **scoring.score_rows(data, rows, j, yhat, yref)})
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        sfile = STATE_DIR / f"{ds}.json"
        sfile.write_text(json.dumps(state, indent=1) + "\n", encoding="utf-8")
        write_manifest(sfile, ds_inputs, {"split": "val", "dataset": ds, "seeds": list(SEEDS)})
        print(f"{ds}: done", flush=True)
    res = pd.DataFrame(out_rows)
    res = res[["dataset", "horizon", "subset", "n", "model", "forecast",
               *[c for c in res.columns if c not in ("dataset", "horizon", "subset", "n", "model", "forecast")]]]
    res.to_csv(OUT, index=False)  # full precision
    print("provenance:", write_manifest(OUT, inputs, {"split": "val", "datasets": a.datasets, "seeds": list(SEEDS),
                                                      "folds": cb.N_FOLDS}))
    mean = res[res["forecast"] == "seed mean"]
    for (ds, hn), g in mean[mean["subset"] == "transition window"].groupby(["dataset", "horizon"], sort=False):
        order = g.sort_values("nRMSE %")
        print(f"{ds} {hn} transition nRMSE %: " + ", ".join(f"{m} {v:.2f}" for m, v in
                                                            zip(order["model"], order["nRMSE %"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
