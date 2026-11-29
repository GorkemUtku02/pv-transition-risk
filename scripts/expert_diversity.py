"""Exploratory (decision 16, 29 Nov 2026): how different are the errors of the three experts?
Usage: python scripts/expert_diversity.py   ->  results/exploratory_diversity.json (+ record)

Made after the test splits were scored; every number is exploratory and descriptive. For the stand-alone xLSTM,
Mamba and TimeXer runs on DKASC, on the transition windows of the common rows (rule 2.1) of the validation and the
test split, at 1 h and 4 h, seed index by seed index (the k-th seed of every expert together):
  * the Pearson correlation of the forecast errors of each pair of experts;
  * the share of rows on which all three errors have the same sign (all over- or all under-forecast);
  * the nRMSE of each expert, and of a hindsight selector that takes, on every row, the expert whose forecast turned
    out closest to the realised power. The selector uses the realised value: it is not a forecaster, only an upper
    bound for any rule that chooses one expert per row.
Reported: the mean over the seed indices (and the per-seed values). The forecasts are read as in
scripts/score_validation.py (validation) and scripts/score_test_split.py (test, through the selection gate)."""
import dataclasses
import itertools
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import score_test_split as sts  # noqa: E402
from _common import inputs_for, load_protocol  # noqa: E402
from score_validation import SEEDS, deep_forecasts  # noqa: E402

from pvtr import config, scoring  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import data_fingerprint  # noqa: E402
from pvtr.provenance import ROOT, write_manifest  # noqa: E402

OUT = ROOT / "results" / "exploratory_diversity.json"
EXPERTS = ("xlstm", "mamba", "timexer")


def nrmse(err: np.ndarray) -> float:
    """nRMSE in % of capacity of per-unit errors."""
    return float(100.0 * np.sqrt(np.mean(np.square(err))))


def pair_correlations(errors: dict) -> dict:
    """{'a vs b': Pearson correlation of the errors of a and b} for every pair, in the order of `errors`."""
    return {f"{a} vs {b}": float(np.corrcoef(errors[a], errors[b])[0, 1])
            for a, b in itertools.combinations(errors, 2)}


def same_sign_share(errors: dict) -> float:
    """Share of rows on which every error is > 0, or every error is < 0."""
    e = np.stack(list(errors.values()))
    return float(np.mean(np.all(e > 0, axis=0) | np.all(e < 0, axis=0)))


def hindsight_error(errors: dict) -> np.ndarray:
    """Per row, the error of the expert whose error is smallest in absolute value (uses the realised value)."""
    e = np.stack(list(errors.values()))
    return e[np.argmin(np.abs(e), axis=0), np.arange(e.shape[1])]


def one_seed(fc: dict, y: np.ndarray, rows: np.ndarray, j: int, tag: str) -> dict:
    errors = {m: scoring.on_rows(fc[m][tag], rows, j, f"{m} {tag}") - y for m in EXPERTS}
    return {"error correlation": pair_correlations(errors), "share of rows with the same sign":
            same_sign_share(errors), "nRMSE %": {m: nrmse(e) for m, e in errors.items()},
            "hindsight best expert nRMSE %": nrmse(hindsight_error(errors))}


def summarise(per_seed: dict) -> dict:
    """Mean over seed indices of every number of one_seed (nested dictionaries)."""
    first = next(iter(per_seed.values()))

    def mean(path):
        vals = []
        for r in per_seed.values():
            v = r
            for k in path:
                v = v[k]
            vals.append(v)
        return float(np.mean(vals))

    out = {}
    for k, v in first.items():
        out[k] = {kk: mean((k, kk)) for kk in v} if isinstance(v, dict) else mean((k,))
    nr = out["nRMSE %"]
    best = min(nr, key=nr.get)
    out["best single expert"] = best
    out["hindsight gain over the best single expert, % of its nRMSE"] = \
        100.0 * (1.0 - out["hindsight best expert nRMSE %"] / nr[best])
    out["mean error correlation"] = float(np.mean(list(out["error correlation"].values())))
    return out


def main() -> int:
    df = load_protocol("dkasc", "dkasc-locked")
    data = windows.build(df)
    data = dataclasses.replace(data, index=data.index.as_unit("ns"))  # as in score_validation.py
    fp, n = data_fingerprint(data), len(df)
    observed = scoring.window_observed(df)
    common = {"validation": scoring.common_rows(data, observed, "val"),
              "test": scoring.common_rows(data, observed, "test")}
    base = scoring.baseline_forecasts(df)
    inputs = list(inputs_for(["dkasc"], "dkasc-locked"))
    sts.recheck_choices(df, data, fp, inputs, common["validation"], base["smart persistence"])  # selection gate
    fc = {"validation": {m: deep_forecasts("dkasc", m, fp, inputs, n) for m in EXPERTS},
          "test": {m: sts.test_forecasts_of(sts.DEEP, m, n, fp) for m in EXPERTS}}
    for m in EXPERTS:
        for s in SEEDS:
            inputs.append((f"test forecasts dkasc/{m}/seed{s}", sts.DEEP / m / f"seed{s}" / "test_forecasts.npz"))
    res = {}
    for split in ("validation", "test"):
        res[split] = {}
        for hn in config.RISK_HORIZONS:
            j = windows.HORIZON_NAMES.index(hn)
            rows = common[split][hn]["transition window"]
            y = data.target[rows, j]
            per_seed = {f"seed {s}": one_seed(fc[split], y, rows, j, f"seed {s}") for s in SEEDS}
            res[split][hn] = {"rows": int(len(rows)), **summarise(per_seed), "per seed": per_seed}
    out = {"exploratory": True, "made after the test splits were scored": True, "decision": 16,
           "experts": list(EXPERTS), "subset": "transition window", "splits": res}
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("provenance:", write_manifest(OUT, inputs, {"exploratory": True, "decision": 16}))
    for split in res:
        for hn, r in res[split].items():
            print(f"{split}, {hn}: mean error correlation {r['mean error correlation']:.3f}, same sign "
                  f"{r['share of rows with the same sign']:.1%}, best expert {r['best single expert']} "
                  f"{r['nRMSE %'][r['best single expert']]:.2f}, hindsight {r['hindsight best expert nRMSE %']:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
