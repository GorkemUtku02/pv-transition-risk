"""Exploratory comparisons on the DKASC test split, made AFTER the test split was opened (26 Nov 2026).
Usage: python scripts/exploratory_comparisons.py [--B 10000]   ->  results/exploratory_test.json (+ record)

None of this was planned before the test split was opened; every number here is exploratory and is reported as such
(decision 11). The questions: do hybrid models beat single models and the strong simple methods, and how much room
did routing leave? To keep the test split from choosing what is compared, the "best hybrid" and the "best single
model" are chosen on the VALIDATION split with rule 2.2 (pvtr.scoring.select_rival on the three validation score
files, as scripts/select_rivals.py), per horizon, from fixed pools:
  hybrids: the three equal-weight pairs and the six combinations of decision 7;
  single models: the eight deep models of the registry and LightGBM.
TRG-Net is the version on file. Comparisons, per horizon (1 h, 4 h), each with decision 9's statistics (superiority
on the transition windows, the guard on all daytime) and Holm across the comparisons of a horizon:
  best hybrid vs best single model; best hybrid vs smart persistence; best hybrid vs Chronos-2;
  TRG-Net vs best single model; TRG-Net vs smart persistence; TRG-Net vs Chronos-2; TRG-Net vs LightGBM;
  Oracle (gate given the true labels) vs TRG-Net.
The forecasts are built exactly as in scripts/score_test_split.py (same functions, same rows)."""
import argparse
import dataclasses
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import score_test_split as sts  # noqa: E402
from _common import inputs_for, load_protocol  # noqa: E402
from score_validation import SEEDS, deep_forecasts  # noqa: E402
from select_rivals import SCORE_FILES, with_single_as_mean  # noqa: E402

from pvtr import combiners as cb  # noqa: E402
from pvtr import config, scoring, stats  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.experts import all_models  # noqa: E402
from pvtr.deep.runner import data_fingerprint  # noqa: E402
from pvtr.deep.trg_rules import model_name  # noqa: E402
from pvtr.provenance import ROOT, write_manifest  # noqa: E402

OUT = ROOT / "results" / "exploratory_test.json"
HYBRID_POOL = [*("+".join(p) for p in scoring.PAIRS), *cb.COMBINERS]
SINGLE_POOL = [*all_models(), "LightGBM"]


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
    oracle = model_name(lam, oracle=True)

    val_scores = with_single_as_mean(pd.concat([pd.read_csv(ROOT / "results" / f) for f in SCORE_FILES],
                                               ignore_index=True))
    picks = {hn: {"best hybrid": scoring.select_rival(val_scores, HYBRID_POOL, hn),
                  "best single model": scoring.select_rival(val_scores, SINGLE_POOL, hn)}
             for hn in config.RISK_HORIZONS}

    fc = {}
    for m in all_models():
        fc[m] = sts.with_seed_mean(sts.test_forecasts_of(sts.DEEP, m, n, fp))
    for name in (trg, oracle):
        fc[name] = sts.with_seed_mean(sts.test_forecasts_of(sts.DEEP, name, n, fp))
    fc["Chronos-2"] = {"single": sts.test_forecasts_of(sts.DEEP, "chronos2", n, fp, seeds=(0,))["seed 0"]}
    for p in scoring.PAIRS:
        fc["+".join(p)] = scoring.pair_average(fc, p)
    fc["smart persistence"] = {"single": base["smart persistence"]}
    fc["LightGBM"] = sts.with_seed_mean(sts.lightgbm_test(df))
    experts_val = {m: deep_forecasts("dkasc", m, fp, inputs, n) for m in cb.EXPERTS}
    comb = sts.combiner_test_forecasts(df, data, common_val, common_test, experts_val,
                                       {m: fc[m] for m in cb.EXPERTS}, base["smart persistence"])
    for c in cb.COMBINERS:
        fc[c] = sts.with_seed_mean(comb[c])
    for name in [*all_models(), trg, oracle, "chronos2"]:
        for s in (SEEDS if name != "chronos2" else (0,)):
            inputs.append((f"test forecasts dkasc/{name}/seed{s}", sts.DEEP / name / f"seed{s}" / "test_forecasts.npz"))
    inputs += [(f"choice {f}", sts.SEL / f) for f in ("lambda.json", "version.json", "rival.json")]
    inputs += [(f"validation scores {f}", ROOT / "results" / f) for f in SCORE_FILES]

    out = {"exploratory": True, "made after the test split was opened": True, "B": a.B, "rng seed": stats.RNG_SEED,
           "pools": {"hybrids": HYBRID_POOL, "single models": SINGLE_POOL}, "TRG-Net": trg, "Oracle": oracle,
           "horizons": {}}
    for hn in config.RISK_HORIZONS:
        j = windows.HORIZON_NAMES.index(hn)
        hyb, sgl = picks[hn]["best hybrid"]["rival"], picks[hn]["best single model"]["rival"]
        pairs = {f"best hybrid ({hyb}) vs best single model ({sgl})": (hyb, sgl),
                 f"best hybrid ({hyb}) vs smart persistence": (hyb, "smart persistence"),
                 f"best hybrid ({hyb}) vs Chronos-2": (hyb, "Chronos-2"),
                 f"TRG-Net vs best single model ({sgl})": (trg, sgl),
                 "TRG-Net vs smart persistence": (trg, "smart persistence"),
                 "TRG-Net vs Chronos-2": (trg, "Chronos-2"),
                 "TRG-Net vs LightGBM": (trg, "LightGBM"),
                 "Oracle vs TRG-Net": (oracle, trg)}
        res = {k: sts.compare(fc[x], fc[y], data, common_test, j, hn, a.B, stats.RNG_SEED)
               for k, (x, y) in pairs.items()}
        adj = stats.holm({k: r["superiority"]["p"] for k, r in res.items()})
        for k in res:
            res[k]["superiority"]["p (Holm, within this horizon)"] = adj[k]
        out["horizons"][hn] = {"chosen on validation": {k: {"model": v["rival"],
                                                            "validation transition nRMSE %": v["transition nRMSE %"]}
                                                        for k, v in picks[hn].items()},
                               "comparisons": res}
        print(hn, "best hybrid (validation):", hyb, "| best single model (validation):", sgl, flush=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("provenance:", write_manifest(OUT, inputs, {"B": a.B, "exploratory": True}))
    for hn, h in out["horizons"].items():
        for k, r in h["comparisons"].items():
            s = r["superiority"]
            print(f"{hn} {k}: {s['A']:.2f} vs {s['B']:.2f}, difference {s['difference']:+.2f}, upper bound "
                  f"{s['upper bound of difference']:+.2f}, p (Holm) {s['p (Holm, within this horizon)']:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
