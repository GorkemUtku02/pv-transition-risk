"""Validation scores of Chronos-2 zero-shot (decision 8) on the common rows (rule 2.1), with the columns of
results/validation_scores.csv; forecast tag 'single' (one deterministic forecast, no seeds).
Usage: python scripts/score_chronos.py [--datasets dkasc sg1 sg2 sg6]

Reads results/deep/<dataset>/chronos2/seed0 (scripts/run_chronos.py, on Kaggle), which must pass
pvtr.deep.runner.run_status and have the 'data sha256' of the windows rebuilt here, as in scripts/score_validation.py.
Writes results/validation_scores_chronos.csv (+ .meta.json) at full precision. No test forecast is opened."""
import argparse
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from _common import DATASETS, inputs_for, load_protocol  # noqa: E402
from pvtr import scoring  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import data_fingerprint, run_status  # noqa: E402
from pvtr.provenance import ROOT, write_manifest  # noqa: E402

MODEL = "Chronos-2"  # the name in pvtr.scoring.RIVAL_POOL
RUN = "chronos2"  # the run folder name
OUT = ROOT / "results" / "validation_scores_chronos.csv"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", default=list(DATASETS), choices=DATASETS)
    a = ap.parse_args()
    out_rows, inputs = [], []
    for ds in a.datasets:
        df = load_protocol(ds, "dkasc-locked")
        data = windows.build(df)
        data = dataclasses.replace(data, index=data.index.as_unit("ns"))  # as in score_validation.py
        common = scoring.common_rows(data, scoring.window_observed(df), "val")
        inputs += [(role, p) for role, p in inputs_for([ds], "dkasc-locked") if (role, p) not in inputs]
        run = ROOT / "results" / "deep" / ds / RUN / "seed0"
        ok, why = run_status(run)
        if not ok:
            raise SystemExit(f"{run.relative_to(ROOT)} is not a verified run: {why}")
        seen = json.loads((run / "summary.json").read_text(encoding="utf-8"))["data sha256"]
        if seen != data_fingerprint(data):
            raise SystemExit(f"{run.relative_to(ROOT)} was made on other windows")
        with np.load(run / "val_predictions.npz", allow_pickle=False) as z:
            fc = scoring.on_axis(z["row"], z["forecast"], len(df))
        inputs.append((f"forecasts {ds}/{RUN}/seed0", run / "val_predictions.npz"))
        sp = scoring.baseline_forecasts(df)["smart persistence"]
        for j, hn in enumerate(windows.HORIZON_NAMES):
            for subset in scoring.SUBSETS:
                rows = common[hn][subset]
                yref = scoring.on_rows(sp, rows, j, "smart persistence")
                yhat = scoring.on_rows(fc, rows, j, f"{ds}/{RUN}")
                out_rows.append({"dataset": ds, "horizon": hn, "subset": subset, "n": int(len(rows)), "model": MODEL,
                                 "forecast": "single", **scoring.score_rows(data, rows, j, yhat, yref)})
    res = pd.DataFrame(out_rows)
    res.to_csv(OUT, index=False)  # full precision
    print("provenance:", write_manifest(OUT, inputs, {"split": "val", "datasets": a.datasets}))
    tw = res[res["subset"] == "transition window"]
    for _, r in tw.iterrows():
        print(f"{r['dataset']} {r['horizon']} transition nRMSE % Chronos-2: {r['nRMSE %']:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
