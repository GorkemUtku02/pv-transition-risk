"""Exploratory: does combining two models lower the error of each of them? (decision 11, addendum of 27 Nov 2026)
Usage: python scripts/pairwise_hybrids.py [--B 10000]   ->  results/exploratory_pairwise.json (+ record)

Made after the DKASC test split was opened; every number is exploratory. The family of comparisons was fixed in
docs/kararlar.md before this script was run, and nothing in it is chosen from the test results:
  hybrids: the three equal-weight pairwise averages of the stand-alone experts (xLSTM+Mamba, xLSTM+TimeXer,
           Mamba+TimeXer) and the three two-branch TRG-Nets with the lambda on file (results/selection/lambda.json);
  each hybrid against each of its two components (the stand-alone experts), at 1 h and 4 h: 6 x 2 x 2 = 24.
Each comparison uses decision 9's statistics (superiority on the transition windows, guard on all daytime) on the
common rows of the main test. Holm's correction is applied over all 24 comparisons at once. A difference is called
significant only if the percentile bound is below 0 and the Holm-adjusted basic p-value is below 0.05 (decision 11).
The forecasts are built exactly as in scripts/score_test_split.py (same functions, same rows)."""
import argparse
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import score_test_split as sts  # noqa: E402
from _common import inputs_for, load_protocol  # noqa: E402
from score_validation import SEEDS  # noqa: E402

from pvtr import config, scoring, stats  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import data_fingerprint  # noqa: E402
from pvtr.deep.trg_rules import model_name  # noqa: E402
from pvtr.provenance import ROOT, write_manifest  # noqa: E402

OUT = ROOT / "results" / "exploratory_pairwise.json"
EXPERTS = ("xlstm", "mamba", "timexer")


def hybrids(lam: float) -> dict:
    """{hybrid name: (component, component)}: the three averages and the three two-branch TRG-Nets."""
    out = {"+".join(p): p for p in scoring.PAIRS}
    out.update({model_name(lam, branches=p): p for p in scoring.PAIRS})
    return out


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
    lam = choice["lambda"]
    family = hybrids(lam)

    fc = {m: sts.with_seed_mean(sts.test_forecasts_of(sts.DEEP, m, n, fp)) for m in EXPERTS}
    for p in scoring.PAIRS:
        fc["+".join(p)] = scoring.pair_average(fc, p)
    for name, p in family.items():
        if name.startswith("trgnet-"):
            fc[name] = sts.with_seed_mean(sts.test_forecasts_of(sts.DEEP, name, n, fp))
    for m in [*EXPERTS, *(k for k in family if k.startswith("trgnet-"))]:
        for s in SEEDS:
            inputs.append((f"test forecasts dkasc/{m}/seed{s}", sts.DEEP / m / f"seed{s}" / "test_forecasts.npz"))
    inputs += [(f"choice {f}", sts.SEL / f) for f in ("lambda.json", "version.json", "rival.json")]

    res = {}
    for hn in config.RISK_HORIZONS:
        j = windows.HORIZON_NAMES.index(hn)
        for hyb, comps in family.items():
            for c in comps:
                res[f"{hn} | {hyb} vs {c}"] = sts.compare(fc[hyb], fc[c], data, common_test, j, hn, a.B,
                                                          stats.RNG_SEED)
    adj = stats.holm({k: r["superiority"]["p"] for k, r in res.items()})
    for k, r in res.items():
        s = r["superiority"]
        s["p (Holm, all 24)"] = adj[k]
        s["significant (both)"] = bool(s["H0 rejected"] and adj[k] < 0.05)
    out = {"exploratory": True, "made after the test split was opened": True, "lambda": lam, "B": a.B,
           "rng seed": stats.RNG_SEED, "hybrids": {k: list(v) for k, v in family.items()},
           "Holm": "over all 24 comparisons", "comparisons": res}
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("provenance:", write_manifest(OUT, inputs, {"B": a.B, "exploratory": True}))
    for k, r in res.items():
        s = r["superiority"]
        print(f"{k}: {s['A']:.2f} vs {s['B']:.2f}, difference {s['difference']:+.2f}, upper bound "
              f"{s['upper bound of difference']:+.2f}, p (Holm) {s['p (Holm, all 24)']:.4f}, "
              f"significant {s['significant (both)']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
