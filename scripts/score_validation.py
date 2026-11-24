"""Validation scores of every standalone model on the common rows (pvtr/scoring.py): the validation side of RQ1, and
the numbers the strongest rival is chosen from (rule 2.2, pvtr.scoring.select_rival). The choice itself is made, and
written down, once the whole pool is scored: the combination rivals (B1a, B1b, B2, static ensemble) and Chronos-2
come with the TRG-Net package.
Usage: python scripts/score_validation.py [--datasets dkasc sg1 sg2 sg6]

Writes results/validation_scores.csv (+ .meta.json): dataset, horizon, subset, n, model, forecast ('seed mean',
'seed k' or 'single'), nRMSE %, nMAE %, nMBE %, MSE (pu^2), R2, skill vs SP %, at full precision (the rival choice
sorts on them; round only for presentation).
Models: the eight deep models (results/deep, seeds 0-2); the equal-weight averages of each pair of the three experts
(decision 4: xlstm+mamba, xlstm+timexer, mamba+timexer; seed by seed, and of the two seed-mean forecasts); LightGBM
(seeds 0-2, refitted here exactly as in phase 1 with random_state = seed), persistence and smart persistence.
Chronos-2 and the trained combinations (B1a, B1b, B2, static ensemble) are scored when they exist.
Checks before scoring: every deep run passes pvtr.deep.runner.run_status, and the windows rebuilt here from the raw
data have the 'data sha256' of every run, so the runs and the scoring saw the same windows (this shows the windows
are identical, not that the data or the code are right). The fingerprint is taken with
the time index in nanoseconds: pandas 2 (Kaggle) keeps timestamps in nanoseconds, pandas 3 in microseconds, and the
index is part of the fingerprint; with the same unit every array matched bit for bit (checked 24 Nov 2026). The raw
data files and every val_predictions.npz used are recorded as inputs.
Note: the deep models stop early on validation loss and LightGBM stops early on validation error, so validation
scores of both are somewhat optimistic; the test split is scored once, later (rule 2.2)."""
import argparse
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from _common import DATASETS, inputs_for, load_protocol  # noqa: E402
from pvtr import features, models, scoring  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.experts import all_models  # noqa: E402
from pvtr.deep.runner import data_fingerprint, run_status  # noqa: E402
from pvtr.experiments import power_target  # noqa: E402
from pvtr.provenance import ROOT, write_manifest  # noqa: E402

SEEDS = (0, 1, 2)
OUT = ROOT / "results" / "validation_scores.csv"


def deep_forecasts(ds: str, model: str, fingerprint: str, inputs: list, length: int) -> dict:
    per_seed = {}
    for s in SEEDS:
        run = ROOT / "results" / "deep" / ds / model / f"seed{s}"
        ok, why = run_status(run)
        if not ok:
            raise SystemExit(f"{run.relative_to(ROOT)} is not a verified run: {why}")
        seen = json.loads((run / "summary.json").read_text(encoding="utf-8"))["data sha256"]
        if seen != fingerprint:
            raise SystemExit(f"{run.relative_to(ROOT)} was trained on other windows "
                             f"({seen[:12]} != {fingerprint[:12]})")
        with np.load(run / "val_predictions.npz", allow_pickle=False) as z:
            per_seed[s] = scoring.on_axis(z["row"], z["forecast"], length)
        inputs.append((f"forecasts {ds}/{model}/seed{s}", run / "val_predictions.npz"))
    return {"seed mean": scoring.seed_mean(per_seed), **{f"seed {s}": per_seed[s] for s in SEEDS}}


def lightgbm_forecasts(df: pd.DataFrame) -> dict:
    """Validation forecasts of the phase 1 LightGBM baseline, one model per horizon and seed: {tag: (T, H)}."""
    tr, va = (df["split"] == "train"), (df["split"] == "val")
    per_seed = {}
    for s in SEEDS:
        arr = np.full((len(df), len(windows.HORIZON_STEPS)), np.nan)
        for j, h in enumerate(windows.HORIZON_STEPS):
            y = power_target(df, h)
            pred = models.fit_predict_regressor(features.forecast_features(df, h), y, tr, va, va,
                                                random_state=s).clip(lower=0)
            arr[df.index.get_indexer(pred.index), j] = pred.to_numpy()
        per_seed[s] = arr
    return {"seed mean": scoring.seed_mean(per_seed), **{f"seed {s}": per_seed[s] for s in SEEDS}}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", default=list(DATASETS), choices=DATASETS)
    a = ap.parse_args()
    out_rows, inputs = [], []
    for ds in a.datasets:
        df = load_protocol(ds, "dkasc-locked")
        data = windows.build(df)
        data = dataclasses.replace(data, index=data.index.as_unit("ns"))  # same unit as on Kaggle (pandas 2)
        fingerprint = data_fingerprint(data)
        common = scoring.common_rows(data, scoring.window_observed(df), "val")
        inputs += [(role, p) for role, p in inputs_for([ds], "dkasc-locked") if (role, p) not in inputs]
        fc = {m: deep_forecasts(ds, m, fingerprint, inputs, len(df)) for m in all_models()}
        for pair in scoring.PAIRS:
            fc["+".join(pair)] = scoring.pair_average(fc, pair)
        fc["LightGBM"] = lightgbm_forecasts(df)
        base = scoring.baseline_forecasts(df)
        fc["persistence"] = {"single": base["persistence"]}
        fc["smart persistence"] = {"single": base["smart persistence"]}
        for j, hn in enumerate(windows.HORIZON_NAMES):
            for subset in scoring.SUBSETS:
                rows = common[hn][subset]
                yref = scoring.on_rows(base["smart persistence"], rows, j, "smart persistence")
                for model, tags in fc.items():
                    for tag, f in tags.items():
                        yhat = scoring.on_rows(f, rows, j, f"{ds}/{model}/{tag}")
                        out_rows.append({"dataset": ds, "horizon": hn, "subset": subset, "n": int(len(rows)),
                                         "model": model, "forecast": tag,
                                         **scoring.score_rows(data, rows, j, yhat, yref)})
        print(f"{ds}: scored on {', '.join(str(len(common[h]['all daytime'])) for h in windows.HORIZON_NAMES)} "
              f"validation rows ({', '.join(windows.HORIZON_NAMES)}), "
              f"{', '.join(str(len(common[h]['transition window'])) for h in windows.HORIZON_NAMES)} in transition "
              f"windows", flush=True)
    res = pd.DataFrame(out_rows)
    res.to_csv(OUT, index=False)  # full precision
    print("provenance:", write_manifest(OUT, inputs, {"split": "val", "datasets": a.datasets, "seeds": list(SEEDS)}))
    mean = res[res["forecast"].isin(["seed mean", "single"])]
    for (ds, hn), g in mean[mean["subset"] == "transition window"].groupby(["dataset", "horizon"], sort=False):
        order = g.sort_values("nRMSE %")
        print(f"{ds} {hn} transition nRMSE %: " + ", ".join(f"{m} {v:.2f}" for m, v in
                                                            zip(order["model"], order["nRMSE %"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
