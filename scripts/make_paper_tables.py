"""Tables for the paper, read from the result files only (nothing is computed again, nothing is chosen).
Usage: python scripts/make_paper_tables.py   ->  results/paper/tables/*.csv and results/paper/tables.md (+ records)

T1  DKASC test: every model, nRMSE % of the seed-mean forecast, transition windows and all daytime, 1 h and 4 h
    (results/test_scores.csv).
T2  DKASC test, the planned tests (decision 9): TRG-Net against the comparator (day and 3-day blocks, Diebold-Mariano),
    the no-BCE control, the strongest rival, each component (Holm) (results/test_inference.json).
T3  The risk head as a transition classifier on the test split, next to the LightGBM classifier (test_inference.json).
T4  Transfer, descriptive: nRMSE % of the seed-mean forecast on the transition windows, per station
    (results/transfer_scores.csv).
T5  Transfer, TRG-Net against the comparator and the no-BCE control per station (results/transfer_inference.json).
T6  DKASC test, the contribution of DHI (with against without, transfer_inference.json).
T7  Exploratory comparisons made after the test split was opened (results/exploratory_test.json), marked as such.
T8  Exploratory: each two-model hybrid against each of its two components (results/exploratory_pairwise.json).
T9  Exploratory (decision 12): TRG-Net at every lambda against the comparator of the main claim
    (results/exploratory_lambda.json); Holm over the 4 comparisons of lambda 0.3 and 1.0.
T10 Exploratory (decision 14): the model confidence set of every forecaster, 1 h and 4 h, days and 3-day blocks
    (results/exploratory_mcs.json)."""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr.provenance import ROOT, write_manifest  # noqa: E402

RES = ROOT / "results"
OUT = RES / "paper" / "tables"
HZ = ("1 h", "4 h")
SUBSETS = ("transition window", "all daytime")


def per_seed_mean(scores: pd.DataFrame) -> pd.DataFrame:
    """One row per model and cell: the mean of its per-seed scores (the quantity of the planned tests, decision 9),
    or the single forecast of a model without seeds. The seed-mean forecast (an ensemble of the three seeds) is not
    used in the tables: showing both made the same model appear with two values (28 Nov 2026)."""
    keys = ["dataset", "horizon", "subset", "model"]
    seeds = scores[scores["forecast"].str.fullmatch(r"seed \d+")]
    num = [c for c in scores.columns if c not in keys + ["forecast"]]
    m = seeds.groupby(keys, as_index=False)[num].mean()
    m["forecast"] = "mean of the per-seed values"
    return pd.concat([m, scores[scores["forecast"] == "single"]], ignore_index=True)


def t1(scores):
    s = per_seed_mean(scores)
    s = s[s["horizon"].isin(HZ) & s["subset"].isin(SUBSETS)]
    t = s.pivot_table(index="model", columns=["subset", "horizon"], values="nRMSE %")
    t = t[[(sub, h) for sub in SUBSETS for h in HZ]]
    t.columns = [f"{sub}, {h}" for sub, h in t.columns]
    return t.sort_values("transition window, 1 h").round(2).reset_index()


def sup_row(label, horizon, r, extra=None):
    s = r["superiority"] if "superiority" in r else r
    g = r.get("guard", {})
    lo, hi = s.get("difference 95% interval", [None, None])
    row = {"horizon": horizon, "comparison": label, "A": s["A"], "B": s["B"], "difference": s["difference"],
           "relative reduction %": s["relative reduction %"],
           "upper bound of difference": s["upper bound of difference"],
           "95% interval low": lo, "95% interval high": hi, "p": s["p"],
           "superior (bound < 0)": bool(s["H0 rejected"]),
           "guard: upper bound of ratio": g.get("upper bound of ratio"), "guard passes": g.get("passes")}
    row.update(extra or {})
    return row


def t2(inf):
    rows = []
    for hn in HZ:
        h = inf["horizons"][hn]
        rows.append(sup_row(f"TRG-Net vs comparator ({h['comparator']}), days", hn, h["main"]))
        rows.append(sup_row(f"TRG-Net vs comparator ({h['comparator']}), 3-day blocks", hn, h["main, 3-day blocks"]))
        rows.append(sup_row("TRG-Net vs no-BCE control", hn, h["against the no-BCE control"]))
        rows.append(sup_row(f"TRG-Net vs strongest rival ({h['rival']})", hn, h["against the strongest rival"]))
        for comp, r in h["against each component"].items():
            rows.append(sup_row(f"TRG-Net vs component {comp}", hn, r,
                                {"p (Holm)": (r["superiority"] if "superiority" in r else r).get("p (Holm)")}))
    t = pd.DataFrame(rows)
    dm = [{"horizon": hn, "loss differential": k, "DM statistic": v["statistic"],
           "p (TRG-Net better)": v["p (A better)"], "lags": v["lags"], "n": v["n"]}
          for hn in HZ for k, v in inf["horizons"][hn]["Diebold-Mariano"].items()]
    return t, pd.DataFrame(dm)


def t3(inf):
    return pd.DataFrame([{"horizon": hn, "classifier": k, **v} for hn in HZ
                         for k, v in inf["horizons"][hn]["risk head (test)"].items()])


def t4(scores):
    s = per_seed_mean(scores)
    s = s[s["horizon"].isin(HZ) & (s["subset"] == "transition window")]
    t = s.pivot_table(index="model", columns=["dataset", "horizon"], values="nRMSE %")
    t.columns = [f"{d}, {h}" for d, h in t.columns]
    return t.round(2).reset_index()


def t5(tinf):
    rows = []
    for key in ("dkasc", "sg1-transfer", "sg2-transfer", "sg6-transfer"):
        c = tinf[key]["comparisons (DHI-free)" if key == "dkasc" else "comparisons"]
        for hn in HZ:
            v = c[hn]
            name = "DKASC (DHI-free models)" if key == "dkasc" else key
            rows.append(sup_row(f"{name}: TRG-Net vs comparator ({v['comparator (DHI-free)']})", hn,
                                v["against the comparator"]))
            rows.append(sup_row(f"{name}: TRG-Net vs no-BCE control", hn, v["against the no-BCE control"]))
    return pd.DataFrame(rows)


def t6(tinf):
    dhi = tinf["dkasc"]["contribution of DHI (with against without)"]
    return pd.DataFrame([sup_row(f"{m}: with DHI vs without", hn, r) for hn in HZ for m, r in dhi[hn].items()])


ORACLE_NOTE = ("diagnostic, retrospective comparison: the Oracle gate is given the true transition labels, so it "
               "is not a forecaster usable at forecast time")


def t7(ex):
    """Exploratory comparisons. 'superior (both)': the percentile bound is below 0 AND the Holm-adjusted basic
    bootstrap p is below 0.05 (decision 11's reporting rule for exploratory results, set after the results were seen;
    inspections 24 and 25)."""
    rows = []
    for hn in HZ:
        for k, r in ex["horizons"][hn]["comparisons"].items():
            holm = r["superiority"]["p (Holm, within this horizon)"]
            rows.append(sup_row(k, hn, r, {"p (Holm, within this horizon)": holm,
                                           "share of replicates with difference >= 0":
                                               r["superiority"]["share of replicates with difference >= 0"],
                                           "superior (both)": bool(r["superiority"]["H0 rejected"] and holm < 0.05),
                                           "exploratory": True,
                                           "note": ORACLE_NOTE if k.startswith("Oracle") else ""}))
    return pd.DataFrame(rows)


def t8(pw):
    """Each two-model hybrid against each of its components; Holm over all 24 (decision 11, addendum)."""
    rows = []
    for k, r in pw["comparisons"].items():
        hn, comp = k.split(" | ")
        rows.append(sup_row(comp, hn, r, {"p (Holm, all 24)": r["superiority"]["p (Holm, all 24)"],
                                          "share of replicates with difference >= 0":
                                              r["superiority"]["share of replicates with difference >= 0"],
                                          "superior (both)": r["superiority"]["significant (both)"],
                                          "exploratory": True}))
    return pd.DataFrame(rows)


def t9(lx):
    """TRG-Net at every lambda against the comparator of the main claim (decision 12). Only lambda 0.3 and 1.0 are in
    the family (Holm over 4); the other rows are descriptive. Validation: seed-mean forecast, as decision 5."""
    val = lx["validation (decision 5's rule on the extended grid, reported only)"]["transition nRMSE % by lambda"]
    rows = []
    for k, r in lx["comparisons"].items():
        hn, rest = k.split(" | ")
        lam = rest.split()[1]
        s, fam = r["superiority"], r["in the family of decision 12"]
        rows.append(sup_row(f"lambda {lam} vs {r['comparator']}", hn, r, {
            "lambda": lam, "validation transition nRMSE % (seed-mean forecast)": val.get(lam, {}).get(hn),
            "in the family": fam, "p (Holm, the 4 of decision 12)": s.get("p (Holm, the 4 of decision 12)"),
            "superior (both)": s.get("significant (both)") if fam else None, "exploratory": True}))
    return pd.DataFrame(rows)


def t10(mx):
    """MCS p-value and membership of every forecaster (decision 14), per horizon and bootstrap."""
    rows = []
    for hn, h in mx["horizons"].items():
        for boot in [k for k in h if isinstance(h[k], dict)]:
            r = h[boot]
            for m, v in r["nRMSE % (mean of the per-seed values)"].items():
                rows.append({"horizon": hn, "bootstrap": boot, "model": m, "nRMSE %": v,
                             "MCS p-value": r["MCS p-value"][m], "in the MCS (alpha 0.10)": m in r["in the MCS"],
                             "exploratory": True})
    return pd.DataFrame(rows).sort_values(["horizon", "bootstrap", "nRMSE %"]).reset_index(drop=True)


def to_markdown(t: pd.DataFrame) -> str:
    """A plain Markdown table (no extra package); floats of size 1 or more to 2 decimals, smaller ones to 3
    significant digits (p-values, AUCs)."""
    def cell(v):
        if isinstance(v, float):
            return "" if pd.isna(v) else f"{v:.2f}" if abs(v) >= 1 else f"{v:.3g}"
        return str(v)
    lines = ["| " + " | ".join(map(str, t.columns)) + " |", "|" + "---|" * len(t.columns)]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in t.itertuples(index=False)]
    return "\n".join(lines)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    src = {"test scores": RES / "test_scores.csv", "test inference": RES / "test_inference.json",
           "transfer scores": RES / "transfer_scores.csv", "transfer inference": RES / "transfer_inference.json",
           "exploratory": RES / "exploratory_test.json", "pairwise": RES / "exploratory_pairwise.json",
           "lambda": RES / "exploratory_lambda.json", "mcs": RES / "exploratory_mcs.json"}
    test_scores, tr_scores = pd.read_csv(src["test scores"]), pd.read_csv(src["transfer scores"])
    inf, tinf, ex, pw, lx, mx = (json.loads(src[k].read_text(encoding="utf-8"))
                                 for k in ("test inference", "transfer inference", "exploratory", "pairwise", "lambda",
                                           "mcs"))
    t2a, t2b = t2(inf)
    tables = {"T1_dkasc_test_scores": (t1(test_scores), "DKASC test: nRMSE % of the seed-mean forecast"),
              "T2_dkasc_test_planned_tests": (t2a, "DKASC test: planned tests (decision 9)"),
              "T2b_dkasc_test_diebold_mariano": (t2b, "DKASC test: Diebold-Mariano, TRG-Net vs comparator"),
              "T3_risk_head_classification": (t3(inf), "DKASC test: risk head as a transition classifier"),
              "T4_transfer_scores": (t4(tr_scores), "Transfer: transition-window nRMSE % of the seed-mean forecast"),
              "T5_transfer_tests": (t5(tinf), "Transfer: TRG-Net vs comparator and no-BCE control (descriptive)"),
              "T6_dhi_contribution": (t6(tinf), "DKASC test: contribution of DHI (descriptive)"),
              "T7_exploratory": (t7(ex), "EXPLORATORY, made after the test split was opened"),
              "T8_pairwise_hybrids": (t8(pw), "EXPLORATORY: each two-model hybrid against each of its components"),
              "T9_lambda_extension": (t9(lx), "EXPLORATORY (decision 12): TRG-Net at every lambda"),
              "T10_model_confidence_set": (t10(mx), "EXPLORATORY (decision 14): model confidence set")}
    inputs = list(src.items())
    md = ["# Tables (generated by scripts/make_paper_tables.py; do not edit by hand)", ""]
    for name, (t, title) in tables.items():
        path = OUT / f"{name}.csv"
        t.to_csv(path, index=False)
        write_manifest(path, inputs, {"table": name})
        md += [f"## {name}: {title}", "", to_markdown(t), ""]
    (RES / "paper" / "tables.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("provenance:", write_manifest(RES / "paper" / "tables.md", inputs, {"tables": list(tables)}))
    print(f"{len(tables)} tables written to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
