"""Exploratory (decision 14, 28 Nov 2026): the model confidence set of the DKASC test split.
Usage: python scripts/model_confidence_set.py [--B 10000]   ->  results/exploratory_mcs.json (+ record)

Made after the test splits were scored; every number is exploratory. The set of models and the procedure were fixed
in docs/kararlar.md (decision 14) before this script was run:
  models:   every forecaster of Table T1 (results/test_scores.csv) except the Oracle, which sees the future label (29);
  rows:     the transition windows of the common test rows, 1 h and 4 h separately;
  loss:     the mean over seed indices of the per-seed nRMSE (the value of the tables); one forecast for models
            without seeds;
  method:   pvtr/mcs.py: the T_max elimination of Hansen, Lunde & Nason (2011) on this loss with decision 9's
            bootstrap (an adaptation): days with replacement and the same seed index for every model (main); 3-day
            moving blocks; days with an independent seed index per model (sensitivity checks; inspection 30, E2).
            B = 10 000, RNG 20261121, alpha = 0.10 (this study's choice for an exploratory analysis).
The forecasts are built exactly as in scripts/score_test_split.py (same functions and rows), every run through the
selection gate (run_status). Before any test forecast is read, the set of models to be built must equal the
forecasters of results/test_scores.csv minus the Oracle (inspection 30, K1-K2); after building, each model's point
loss must equal its value there."""
import argparse
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import score_test_split as sts  # noqa: E402
from _common import inputs_for, load_protocol  # noqa: E402
from score_validation import SEEDS, deep_forecasts  # noqa: E402

from pvtr import combiners as cb  # noqa: E402
from pvtr import config, mcs, scoring, stats  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.experts import all_models  # noqa: E402
from pvtr.deep.runner import data_fingerprint  # noqa: E402
from pvtr.deep.trg_rules import model_name  # noqa: E402
from pvtr.provenance import ROOT, write_manifest  # noqa: E402

OUT = ROOT / "results" / "exploratory_mcs.json"
SCORES = ROOT / "results" / "test_scores.csv"
ALPHA = 0.10
VARIANTS = {"days": dict(block=1, paired_seeds=True), "3-day blocks": dict(block=3, paired_seeds=True),
            "days, independent seed indices": dict(block=1, paired_seeds=False)}


def planned_models(trg_runs: list) -> list:
    """The names this script builds, in the order of scripts/score_test_split.py."""
    return [*all_models(), *trg_runs, "Chronos-2", *("+".join(p) for p in scoring.PAIRS), "smart persistence",
            "persistence", "LightGBM", *cb.COMBINERS]


def check_model_set(names: list, scores: pd.DataFrame, oracle: str) -> None:
    """The models of the analysis must be exactly the forecasters of Table T1 (test_scores.csv) minus the Oracle."""
    expected = set(scores["model"]) - {oracle}
    got = set(names)
    if len(names) != len(got) or got != expected:
        raise SystemExit(f"model set differs from {SCORES.name} minus the Oracle: missing {sorted(expected - got)}, "
                         f"extra {sorted(got - expected)}, duplicates {len(names) - len(got)}")


def check_against_table(point: dict, scores: pd.DataFrame, hn: str, tol: float = 1e-6) -> None:
    """Each model's point loss must equal the mean of its per-seed nRMSE (or its single nRMSE) in test_scores.csv."""
    s = scores[(scores["horizon"] == hn) & (scores["subset"] == "transition window")]
    for m, v in point.items():
        r = s[s["model"] == m]
        per = r[r["forecast"].str.fullmatch(r"seed \d+")]["nRMSE %"]
        ref = per.mean() if len(per) else r[r["forecast"] == "single"]["nRMSE %"].iloc[0]
        if abs(ref - v) > tol:
            raise SystemExit(f"{hn}, {m}: {v:.6f} here but {ref:.6f} in {SCORES.name}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--B", type=int, default=stats.B_DEFAULT)
    a = ap.parse_args()
    df = load_protocol("dkasc", "dkasc-locked")
    data = windows.build(df)
    data = dataclasses.replace(data, index=data.index.as_unit("ns"))  # as in score_validation.py
    fp, n = data_fingerprint(data), len(df)
    observed = scoring.window_observed(df)
    common_val, common_test = scoring.common_rows(data, observed, "val"), scoring.common_rows(data, observed, "test")
    base = scoring.baseline_forecasts(df)
    inputs = list(inputs_for(["dkasc"], "dkasc-locked"))
    choice = sts.recheck_choices(df, data, fp, inputs, common_val, base["smart persistence"])
    trg, lam = choice["TRG-Net"], choice["lambda"]

    # every forecaster of Table T1 except the Oracle, built as in scripts/score_test_split.py; the set is checked
    # against test_scores.csv before any test forecast is read
    trg_runs = sorted({trg, model_name(0, branches=sts._branches(trg)), *sts._other_versions(lam), *sts._controls(lam)})
    scores = pd.read_csv(SCORES)
    check_model_set(planned_models(trg_runs), scores, model_name(lam, oracle=True))
    fc = {}
    for m in [*all_models(), *trg_runs]:
        fc[m] = sts.with_seed_mean(sts.test_forecasts_of(sts.DEEP, m, n, fp))
    fc["Chronos-2"] = {"single": sts.test_forecasts_of(sts.DEEP, "chronos2", n, fp, seeds=(0,))["seed 0"]}
    for p in scoring.PAIRS:
        fc["+".join(p)] = scoring.pair_average(fc, p)
    fc["smart persistence"] = {"single": base["smart persistence"]}
    fc["persistence"] = {"single": base["persistence"]}
    fc["LightGBM"] = sts.with_seed_mean(sts.lightgbm_test(df))
    experts_val = {m: deep_forecasts("dkasc", m, fp, inputs, n) for m in cb.EXPERTS}
    comb = sts.combiner_test_forecasts(df, data, common_val, common_test, experts_val,
                                       {m: fc[m] for m in cb.EXPERTS}, base["smart persistence"])
    for c in cb.COMBINERS:
        fc[c] = sts.with_seed_mean(comb[c])
    for name in [*all_models(), *trg_runs, "chronos2"]:
        for s in (SEEDS if name != "chronos2" else (0,)):
            inputs.append((f"test forecasts dkasc/{name}/seed{s}", sts.DEEP / name / f"seed{s}" / "test_forecasts.npz"))
    inputs += [(f"choice {f}", sts.SEL / f) for f in ("lambda.json", "version.json", "rival.json")]
    inputs.append(("test scores (check of the model set and the point losses)", SCORES))
    check_model_set(list(fc), scores, model_name(lam, oracle=True))

    res = {}
    for hn in config.RISK_HORIZONS:
        j = windows.HORIZON_NAMES.index(hn)
        rows = common_test[hn]["transition window"]
        day, D = sts.day_numbers(data.index, rows)
        sse = {}
        for m, f in fc.items():
            sse[m], nd = stats.day_sums(sts.err2_matrix(f, data, rows, j), day, D)
        res[hn] = {"rows": int(len(rows)), "number of days": int(D)}
        for label, kw in VARIANTS.items():
            point, boot = mcs.replicates(sse, nd, a.B, np.random.default_rng(stats.RNG_SEED), **kw)
            check_against_table(point, scores, hn)
            res[hn][label] = mcs.mcs(point, boot, ALPHA)
    out = {"exploratory": True, "made after the test splits were scored": True, "decision": 14, "alpha": ALPHA,
           "B": a.B, "rng seed": stats.RNG_SEED, "models": sorted(fc), "number of models": len(fc),
           "left out": {model_name(lam, oracle=True): "the Oracle sees the future regime label"},
           "subset": "transition window", "horizons": res}
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("provenance:", write_manifest(OUT, inputs, {"B": a.B, "exploratory": True, "decision": 14}))
    for hn, r in res.items():
        for label in VARIANTS:
            m = r[label]
            print(f"{hn}, {label}: {len(m['in the MCS'])} of {len(fc)} models in the {1 - ALPHA:.0%} MCS: "
                  + ", ".join(f"{x} ({m['MCS p-value'][x]:.3f})" for x in m["in the MCS"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
