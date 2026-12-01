"""Score the learning-rate sensitivity of decision 20 (docs/kararlar.md) on the DKASC validation split, after every
run of scripts/run_lr_check.py is finished. Usage: python scripts/score_lr_check.py

Nothing is chosen here and no test forecast is opened: only val_predictions.npz is read. For the eight standalone
deep models at the three learning rates (1e-3: the main runs in results/deep/dkasc/; 3e-4 and 3e-3: the runs of
decision 20 in results/deep/dkasc-lr3e-4/ and dkasc-lr3e-3/), on the common validation rows of
scripts/score_validation.py, per horizon and subset: nRMSE and nMAE of each seed's forecast and their mean over the
seeds (the per-seed mean, as in the paper's tables).
Summary, per horizon, on the transition windows (decision 20, fixed before any run): for each model the nRMSE at
each learning rate, the learning rate with the lowest one and its difference from 1e-3 (percentage points; negative:
the other rate is better); the rank correlation (Spearman and Kendall tau-b) between the order of the eight models at
1e-3 and their order at each model's best rate, and at each other rate. Descriptive only: no test, no threshold.

Every run must pass pvtr.deep.runner.run_status, have been made on the windows rebuilt here ('data sha256'), and
have the whole training configuration of decision 20 (pvtr.deep.train.TrainConfig with its seed and learning rate);
the runs of decision 20 must have been trained on the GPU type of the main runs (summary 'gpu'; inspection 38, E1).
The test forecasts these runs wrote (without labels) are neither read nor scored.
Outputs: results/lr_check_scores.csv and results/lr_check_summary.json (+ records)."""
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import inputs_for, load_protocol  # noqa: E402
from pvtr import scoring  # noqa: E402
from pvtr.deep import lr_check as lc  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import data_fingerprint, run_status  # noqa: E402
from pvtr.deep.train import TrainConfig  # noqa: E402
from pvtr.provenance import ROOT, rel_path, write_manifest  # noqa: E402

DEEP = ROOT / "results" / "deep"
OUT_SCORES = ROOT / "results" / "lr_check_scores.csv"
OUT_SUMMARY = ROOT / "results" / "lr_check_summary.json"
SUMMARY_SUBSET = "transition window"
SUMMARY_HORIZONS = ("1 h", "4 h")


def folders() -> dict:
    """{learning rate: folder under results/deep}; 1e-3 is the main DKASC folder."""
    return {lc.REFERENCE_LR: DEEP / lc.SOURCE, **{lr: DEEP / lc.dataset_name(t) for t, lr in lc.LRS.items()}}


def check_run(run: Path, lr: float, seed: int, fingerprint: str) -> dict:
    """The run's summary, after the checks of the module docstring."""
    ok, why = run_status(run)
    if not ok:
        raise SystemExit(f"{rel_path(run)} is not a verified run: {why}")
    summ = json.loads((run / "summary.json").read_text(encoding="utf-8"))
    want = TrainConfig(lr=lr, seed=int(seed)).as_dict()
    if summ.get("train config") != want:
        raise SystemExit(f"{rel_path(run)}: train config {summ.get('train config')} is not {want} (decision 20)")
    if summ.get("data sha256") != fingerprint:
        raise SystemExit(f"{rel_path(run)} was trained on other windows")
    return summ


def check_hardware(records: list) -> None:
    """records: dicts with 'learning rate' and 'gpu'. Every run of another learning rate must have used a GPU type of
    the main runs (1e-3)."""
    ref = {r["gpu"] for r in records if r["learning rate"] == lc.REFERENCE_LR}
    other = {r["gpu"] for r in records if r["learning rate"] != lc.REFERENCE_LR}
    if not ref or not other <= ref:
        raise SystemExit(f"decision 20 runs on {sorted(map(str, other))}, the main runs on {sorted(map(str, ref))}")


def ranks(values) -> np.ndarray:
    """Ranks 1..n (ties get their mean rank)."""
    v = np.asarray(values, dtype=float)
    order = np.argsort(v, kind="mergesort")
    r = np.empty(len(v))
    r[order] = np.arange(1, len(v) + 1)
    for x in np.unique(v):
        r[v == x] = r[v == x].mean()
    return r


def spearman(a, b) -> float:
    ra, rb = ranks(a), ranks(b)
    return float(np.corrcoef(ra, rb)[0, 1])


def kendall_tau_b(a, b) -> float:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    conc = disc = ties_a = ties_b = 0
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            da, db = np.sign(a[i] - a[j]), np.sign(b[i] - b[j])
            if da == 0 and db == 0:
                continue
            if da == 0:
                ties_a += 1
            elif db == 0:
                ties_b += 1
            elif da == db:
                conc += 1
            else:
                disc += 1
    den = np.sqrt((conc + disc + ties_a) * (conc + disc + ties_b))
    return float((conc - disc) / den) if den else float("nan")


def summarize(table: pd.DataFrame) -> dict:
    """table: one row per (horizon, model, lr) with 'nRMSE %' = the per-seed mean on the transition windows."""
    out = {}
    lrs = sorted(table["learning rate"].unique())
    for hn, g in table.groupby("horizon", sort=False):
        piv = g.pivot(index="model", columns="learning rate", values="nRMSE %").loc[list(lc.models()), lrs]
        best_lr = piv.idxmin(axis=1)
        best = piv.min(axis=1)
        ref = piv[lc.REFERENCE_LR]
        per_model = {m: {"nRMSE % by learning rate": {f"{lr:g}": round(float(piv.loc[m, lr]), 4) for lr in lrs},
                         "best learning rate": float(best_lr[m]),
                         "best minus 1e-3 (pp)": round(float(best[m] - ref[m]), 4)} for m in piv.index}
        corr = {"at each model's best rate": {"Spearman": spearman(ref, best), "Kendall tau-b": kendall_tau_b(ref, best)}}
        for lr in lrs:
            if lr != lc.REFERENCE_LR:
                corr[f"at {lr:g}"] = {"Spearman": spearman(ref, piv[lr]), "Kendall tau-b": kendall_tau_b(ref, piv[lr])}
        out[hn] = {"models": per_model,
                   "order at 1e-3": list(ref.sort_values().index),
                   "order at each model's best rate": list(best.sort_values().index),
                   "rank correlation with the order at 1e-3": corr,
                   "largest gain of another rate over 1e-3 (pp)": round(float((best - ref).min()), 4)}
    return out


def main() -> int:
    df = load_protocol(lc.SOURCE, "dkasc-locked")
    data = windows.build(df)
    data = dataclasses.replace(data, index=data.index.as_unit("ns"))  # as scripts/score_validation.py
    fingerprint = data_fingerprint(data)
    common = scoring.common_rows(data, scoring.window_observed(df), "val")
    base = scoring.baseline_forecasts(df)
    inputs = list(inputs_for([lc.SOURCE], "dkasc-locked"))
    rows, epochs = [], []
    for lr, folder in folders().items():
        for m in lc.models():
            per_seed = {}
            for s in lc.SEEDS:
                run = folder / m / f"seed{s}"
                summ = check_run(run, lr, s, fingerprint)
                epochs.append({"model": m, "learning rate": lr, "seed": s, "best epoch": summ.get("best epoch"),
                               "epochs run": summ.get("epochs run"), "gpu": summ.get("gpu"),
                               "runs sharing the GPU": summ.get("runs sharing the GPU")})
                with np.load(run / "val_predictions.npz", allow_pickle=False) as z:
                    per_seed[s] = scoring.on_axis(z["row"], z["forecast"], len(df))
                inputs.append((f"validation forecasts {folder.name}/{m}/seed{s}", run / "val_predictions.npz"))
            for j, hn in enumerate(windows.HORIZON_NAMES):
                for subset in ("all daytime", "transition window"):
                    idx = common[hn][subset]
                    yref = scoring.on_rows(base["smart persistence"], idx, j, "smart persistence")
                    for s, f in per_seed.items():
                        sc = scoring.score_rows(data, idx, j, scoring.on_rows(f, idx, j, f"{m} lr {lr:g} seed {s}"),
                                                yref)
                        rows.append({"horizon": hn, "subset": subset, "n": int(len(idx)), "model": m,
                                     "learning rate": lr, "seed": s, "nRMSE %": sc["nRMSE %"], "nMAE %": sc["nMAE %"]})
    check_hardware(epochs)
    res = pd.DataFrame(rows)
    mean = (res.groupby(["horizon", "subset", "n", "model", "learning rate"], sort=False)[["nRMSE %", "nMAE %"]]
            .mean().reset_index().assign(seed="mean of seeds"))
    out = pd.concat([res, mean], ignore_index=True)
    out.to_csv(OUT_SCORES, index=False)
    trans = mean[(mean["subset"] == SUMMARY_SUBSET) & mean["horizon"].isin(SUMMARY_HORIZONS)]
    summary = {"split": "val", "subset": SUMMARY_SUBSET, "statistic": "mean of the per-seed nRMSE (%)",
               "reference learning rate": lc.REFERENCE_LR, "learning rates": sorted({lc.REFERENCE_LR, *lc.LRS.values()}),
               "horizons": summarize(trans), "epochs": epochs,
               "note": "descriptive; validation split only; the test forecasts of these runs are not scored"}
    OUT_SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    settings = {"split": "val", "learning rates": summary["learning rates"], "seeds": list(lc.SEEDS)}
    print("provenance:", write_manifest(OUT_SCORES, inputs, settings))
    print("provenance:", write_manifest(OUT_SUMMARY, inputs, settings))
    for hn, h in summary["horizons"].items():
        c = h["rank correlation with the order at 1e-3"]["at each model's best rate"]
        print(f"{hn}: largest gain over 1e-3 {h['largest gain of another rate over 1e-3 (pp)']:+.2f} pp; "
              f"rank correlation at the best rates: Spearman {c['Spearman']:.2f}, Kendall {c['Kendall tau-b']:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
