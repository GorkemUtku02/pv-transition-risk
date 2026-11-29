"""Exploratory (decision 16, 29 Nov 2026): does the ranking of the forecasters depend on the error measure?
Usage: python scripts/metric_robustness.py   ->  results/exploratory_metric.json (+ record)

Made after the test splits were scored; every number is exploratory and descriptive (no test of significance).
Only results/test_scores.csv is read: no forecast is opened again, nothing is chosen. For every forecaster of
Table T1 except the Oracle (the 29 models of the model confidence set, results/exploratory_mcs.json), on the DKASC
test split, at 1 h and 4 h, on the transition windows and on all daytime rows:
  the mean over seed indices of the per-seed nRMSE, nMAE and nMBE (one forecast for models without seeds), the
  rank of every model under nRMSE and under nMAE (1 = lowest error), and the Spearman rank correlation of the two
  rankings. The primary metric stays nRMSE (decision 2)."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr.provenance import ROOT, write_manifest  # noqa: E402

RES = ROOT / "results"
SCORES = RES / "test_scores.csv"
MCS = RES / "exploratory_mcs.json"
OUT = RES / "exploratory_metric.json"
HZ = ("1 h", "4 h")
SUBSETS = ("transition window", "all daytime")
METRICS = ("nRMSE %", "nMAE %", "nMBE %")


def per_seed_mean(scores: pd.DataFrame) -> pd.DataFrame:
    """Mean over the per-seed rows ('seed 0', 'seed 1', ...) of each model and cell; 'single' rows as they are.
    The seed-mean forecast ('seed mean') is not used (decision 13)."""
    keys = ["dataset", "horizon", "subset", "model"]
    seeds = scores[scores["forecast"].str.fullmatch(r"seed \d+")]
    m = seeds.groupby(keys, as_index=False)[list(METRICS)].mean()
    single = scores[scores["forecast"] == "single"][keys + list(METRICS)]
    out = pd.concat([m, single], ignore_index=True)
    if out.duplicated(keys).any():
        raise ValueError("a model has both per-seed and single rows in one cell")
    return out


def ranks(v: pd.Series) -> pd.Series:
    """1 = lowest value; ties share the mean rank."""
    return v.rank(method="average")


def spearman(a: pd.Series, b: pd.Series) -> float:
    """Spearman rank correlation = Pearson correlation of the ranks (ties: mean ranks)."""
    ra, rb = ranks(a).to_numpy(), ranks(b.reindex(a.index)).to_numpy()
    return float(np.corrcoef(ra, rb)[0, 1])


def cell(s: pd.DataFrame) -> dict:
    """One horizon and subset: the values and ranks of every model, the rank correlation and the leaders."""
    s = s.set_index("model")
    r_rmse, r_mae = ranks(s["nRMSE %"]), ranks(s["nMAE %"])
    models = {m: {"nRMSE %": float(s.at[m, "nRMSE %"]), "nMAE %": float(s.at[m, "nMAE %"]),
                  "nMBE %": float(s.at[m, "nMBE %"]), "rank by nRMSE": float(r_rmse[m]),
                  "rank by nMAE": float(r_mae[m])} for m in s.index}
    return {"number of models": int(len(s)), "Spearman rank correlation (nRMSE vs nMAE)":
            spearman(s["nRMSE %"], s["nMAE %"]),
            "lowest nRMSE": s["nRMSE %"].idxmin(), "lowest nMAE": s["nMAE %"].idxmin(),
            "models": dict(sorted(models.items(), key=lambda kv: kv[1]["nRMSE %"]))}


def main() -> int:
    scores = pd.read_csv(SCORES)
    names = json.loads(MCS.read_text(encoding="utf-8"))["models"]
    s = per_seed_mean(scores[scores["dataset"] == "dkasc"])
    missing = set(names) - set(s["model"])
    if missing:
        raise SystemExit(f"models of the model confidence set missing in {SCORES.name}: {sorted(missing)}")
    s = s[s["model"].isin(names)]
    res = {}
    for hn in HZ:
        res[hn] = {sub: cell(s[(s["horizon"] == hn) & (s["subset"] == sub)]) for sub in SUBSETS}
    out = {"exploratory": True, "made after the test splits were scored": True, "decision": 16,
           "source": SCORES.name, "models": sorted(names), "quantity": "mean of the per-seed values",
           "horizons": res}
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("provenance:", write_manifest(OUT, [("test scores", SCORES), ("model set (model confidence set)", MCS)],
                                        {"exploratory": True, "decision": 16}))
    for hn in HZ:
        for sub in SUBSETS:
            c = res[hn][sub]
            print(f"{hn}, {sub}: Spearman {c['Spearman rank correlation (nRMSE vs nMAE)']:.2f}; lowest nRMSE "
                  f"{c['lowest nRMSE']}, lowest nMAE {c['lowest nMAE']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
