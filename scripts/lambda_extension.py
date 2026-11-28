"""Exploratory: TRG-Net with a larger risk-loss weight lambda (decision 12, 28 Nov 2026).
Usage: python scripts/lambda_extension.py [--B 10000]   ->  results/exploratory_lambda.json (+ record)

Made after both test splits were scored; every number is exploratory and nothing here changes the main choice
(results/selection/lambda.json, lambda = 0.1) or the main test (results/test_inference.json).
  validation: decision 5's rule (mean of the 1 h and 4 h transition-window nRMSE of the seed-mean forecast on the
              common validation rows, exact tie to the smaller lambda) applied to the extended grid
              LAMBDAS + EXTRA_LAMBDAS (pvtr/deep/trg_extra.py); reported, not used to choose anything. Also, for
              description only, the mean of the per-seed transition-window nRMSE of every lambda and of the two
              comparators on the same rows (the quantity of the test tables);
  test:       each lambda of EXTRA_LAMBDAS against the comparator of the main claim (results/selection/rival.json) at
              1 h and 4 h with decision 9's statistics on the common test rows: 2 x 2 = 4 comparisons, Holm over the 4,
              decision 11's rule (percentile bound below 0 and Holm-adjusted basic p below 0.05). The other lambdas
              (LAMBDAS and the no-BCE control lambda = 0) are scored against the same comparator for description
              only; they are not in the family.
The forecasts are built exactly as in scripts/score_test_split.py (same functions, same rows). Every run used is
checked with pvtr.deep.runner.run_status (record, code and output hashes) before its test forecasts are read.
Fingerprints: the runs of decision 12 were trained on the project computer with pandas 3.1.1, whose time index is in
microseconds; every other run (Kaggle) has a nanosecond index. Both fingerprints are computed here from one and the
same window object, changing only the unit of its index, and each run must match the one of its own environment."""
import argparse
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import score_test_split as sts  # noqa: E402
from _common import inputs_for, load_protocol  # noqa: E402
from score_validation import SEEDS, deep_forecasts  # noqa: E402

from pvtr import config, scoring, stats  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import data_fingerprint, run_status  # noqa: E402
from pvtr.deep.trg_extra import EXTRA_LAMBDAS  # noqa: E402
from pvtr.deep.trg_rules import LAMBDAS, model_name  # noqa: E402
from pvtr.provenance import ROOT, write_manifest  # noqa: E402

OUT = ROOT / "results" / "exploratory_lambda.json"


def extended_ranking(scores: dict) -> list:
    """Decision 5's rule on any grid: [(lambda, mean of the 1 h and 4 h scores)], best first, exact tie to the
    smaller lambda."""
    crit = {lam: (s["1 h"] + s["4 h"]) / 2 for lam, s in scores.items()}
    return [(lam, crit[lam]) for lam in sorted(crit, key=lambda lam: (crit[lam], lam))]


def family(extra=None) -> list:
    """The comparisons of decision 12 that enter Holm: (horizon, lambda), lambda from EXTRA_LAMBDAS."""
    return [(hn, lam) for hn in config.RISK_HORIZONS for lam in (EXTRA_LAMBDAS if extra is None else extra)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--B", type=int, default=stats.B_DEFAULT)
    a = ap.parse_args()
    df = load_protocol("dkasc", "dkasc-locked")
    data = windows.build(df)
    data = dataclasses.replace(data, index=data.index.as_unit("ns"))  # as in score_validation.py
    fp, n = data_fingerprint(data), len(df)
    fp_us = data_fingerprint(dataclasses.replace(data, index=data.index.as_unit("us")))  # same windows, index in us
    run_fp = {model_name(lam): fp_us for lam in EXTRA_LAMBDAS}  # decision 12's runs (project computer, pandas 3.1.1)
    observed = scoring.window_observed(df)
    common_val, common_test = scoring.common_rows(data, observed, "val"), scoring.common_rows(data, observed, "test")
    base = scoring.baseline_forecasts(df)
    sp = base["smart persistence"]
    inputs = list(inputs_for(["dkasc"], "dkasc-locked"))
    choice = sts.recheck_choices(df, data, fp, inputs, common_val, sp)

    # validation: decision 5's rule on the extended grid (reported only); deep_forecasts checks run_status
    grid = [*LAMBDAS, *EXTRA_LAMBDAS]
    used = ("xlstm", "mamba", *(model_name(lam) for lam in (*grid, 0)))
    vfc = {m: deep_forecasts("dkasc", m, run_fp.get(m, fp), inputs, n) for m in used}
    vfc["xlstm+mamba"] = scoring.pair_average(vfc, ("xlstm", "mamba"))

    def val_nrmse(m, tag, hn):
        j = windows.HORIZON_NAMES.index(hn)
        rows = common_val[hn]["transition window"]
        yhat = scoring.on_rows(vfc[m][tag], rows, j, f"dkasc/{m} {tag}")
        yref = scoring.on_rows(sp, rows, j, "smart persistence")
        return float(scoring.score_rows(data, rows, j, yhat, yref)["nRMSE %"])

    val = {lam: {hn: val_nrmse(model_name(lam), "seed mean", hn) for hn in config.RISK_HORIZONS} for lam in grid}
    ranking = extended_ranking(val)
    val_per_seed = {m: {hn: float(np.mean([val_nrmse(m, f"seed {s}", hn) for s in SEEDS]))
                        for hn in config.RISK_HORIZONS}
                    for m in ("xlstm", "xlstm+mamba", *(model_name(lam) for lam in (*grid, 0)))}

    # test: every run is verified first, then the forecasts are built as in scripts/score_test_split.py
    for m in used:
        for s in SEEDS:
            ok, why = run_status(sts.DEEP / m / f"seed{s}")
            if not ok:
                raise SystemExit(f"dkasc/{m}/seed{s} is not a verified run: {why}")
    fc = {m: sts.with_seed_mean(sts.test_forecasts_of(sts.DEEP, m, n, run_fp.get(m, fp))) for m in ("xlstm", "mamba")}
    fc["xlstm+mamba"] = scoring.pair_average(fc, ("xlstm", "mamba"))
    for lam in (*grid, 0):
        m = model_name(lam)
        fc[m] = sts.with_seed_mean(sts.test_forecasts_of(sts.DEEP, m, n, run_fp.get(m, fp)))
    for m in ("xlstm", "mamba", *(model_name(lam) for lam in (*grid, 0))):
        for s in SEEDS:
            inputs.append((f"test forecasts dkasc/{m}/seed{s}", sts.DEEP / m / f"seed{s}" / "test_forecasts.npz"))
    inputs += [(f"choice {f}", sts.SEL / f) for f in ("lambda.json", "version.json", "rival.json")]

    res = {}
    for hn in config.RISK_HORIZONS:
        j = windows.HORIZON_NAMES.index(hn)
        comp = choice["comparator"][hn.replace(" ", "")]
        if comp not in fc:
            raise SystemExit(f"the comparator at {hn} is {comp!r}; this script builds only xlstm and xlstm+mamba")
        for lam in (*grid, 0):
            r = sts.compare(fc[model_name(lam)], fc[comp], data, common_test, j, hn, a.B, stats.RNG_SEED)
            r["comparator"] = comp
            r["in the family of decision 12"] = (hn, lam) in family()
            res[f"{hn} | lambda {lam:g} vs {comp}"] = r
    fam = {k: r for k, r in res.items() if r["in the family of decision 12"]}
    adj = stats.holm({k: r["superiority"]["p"] for k, r in fam.items()})
    for k, r in fam.items():
        s = r["superiority"]
        s["p (Holm, the 4 of decision 12)"] = adj[k]
        s["significant (both)"] = bool(s["H0 rejected"] and adj[k] < 0.05)
    out = {"exploratory": True, "made after the test splits were scored": True, "decision": 12,
           "main lambda (unchanged)": choice["lambda"], "B": a.B, "rng seed": stats.RNG_SEED,
           "data fingerprints": {"time index in ns (Kaggle runs)": fp,
                                 "time index in us (decision 12's runs, pandas 3.1.1)": fp_us,
                                 "note": "both computed from the same window object; only the index unit differs"},
           "validation (decision 5's rule on the extended grid, reported only)": {
               "transition nRMSE % by lambda": {f"{lam:g}": v for lam, v in val.items()},
               "ranking": [[lam, c] for lam, c in ranking], "best on the extended grid": ranking[0][0]},
           "validation, mean of the per-seed transition nRMSE % (descriptive)": val_per_seed,
           "runs verified with run_status before the test forecasts were read": [
               f"dkasc/{m}/seed{s}" for m in used for s in SEEDS],
           "family": [f"{hn} | lambda {lam:g}" for hn, lam in family()], "Holm": "over the 4 comparisons of the family",
           "comparisons": res}
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("provenance:", write_manifest(OUT, inputs, {"B": a.B, "exploratory": True, "decision": 12}))
    print("validation ranking (decision 5's rule, extended grid):",
          ", ".join(f"{lam:g}: {c:.3f}" for lam, c in ranking))
    for k, r in res.items():
        s = r["superiority"]
        extra = (f", p (Holm) {s['p (Holm, the 4 of decision 12)']:.4f}, significant {s['significant (both)']}"
                 if r["in the family of decision 12"] else " (descriptive)")
        print(f"{k}: {s['A']:.2f} vs {s['B']:.2f}, difference {s['difference']:+.2f}, upper bound "
              f"{s['upper bound of difference']:+.2f}, guard {r['guard']['upper bound of ratio']:.3f}{extra}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
