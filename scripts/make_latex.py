"""LaTeX tables and number macros for the paper, read from the result files only (nothing is computed again, nothing
is chosen). Usage: python scripts/make_latex.py   ->  paper/generated/*.tex (+ records)

Every number the paper prints comes from here: the tables are written from results/paper/tables/*.csv (themselves
written from the result files by scripts/make_paper_tables.py) and the macros in paper/generated/numbers.tex from
results/test_inference.json, results/exploratory_test.json and results/transfer_inference.json (and, decision 16,
results/exploratory_metric.json, results/exploratory_diversity.json; the phase-1 feasibility values from
results/feasibility_dkasc_locked.csv; decision 19, results/finetune_scores.csv and results/finetune_inference.json).
The text uses the macros, so no number is typed by hand."""
import json
import math
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr.provenance import ROOT, write_manifest  # noqa: E402

RES = ROOT / "results"
TAB = RES / "paper" / "tables"
OUT = ROOT / "paper" / "generated"
HZ = ("1 h", "4 h")
NAMES = {"trgnet-l0.1": "TRG-Net", "trgnet-l0": "TRG-Net, no BCE", "trgnet-oracle-l0.1": "TRG-Net, Oracle gate",
         "xlstm": "xLSTM", "mamba": "Mamba", "timexer": "TimeXer", "patchtst": "PatchTST",
         "itransformer": "iTransformer", "cnn_bilstm_att": "CNN-BiLSTM-Att", "tcn_bilstm": "TCN-BiLSTM",
         "dlinear": "DLinear", "xlstm+mamba": "xLSTM+Mamba (avg.)", "xlstm+timexer": "xLSTM+TimeXer (avg.)",
         "mamba+timexer": "Mamba+TimeXer (avg.)", "static ensemble": "Static ensemble (A)",
         "smart persistence": "Smart persistence", "persistence": "Persistence", "LightGBM": "LightGBM",
         "Chronos-2": "Chronos-2 (zero-shot)", "B1a": "B1a", "B1b": "B1b", "B2": "B2", "C": "C", "C-ramp": "C-ramp"}


def name(m: str) -> str:
    if m in NAMES:
        return NAMES[m]
    if m.startswith("trgnet-"):  # two-branch versions, e.g. trgnet-mamba+timexer-l0.1
        pair, lam = m.removeprefix("trgnet-").rsplit("-l", 1)
        pretty = "+".join(NAMES.get(p, p) for p in pair.split("+"))
        return f"TRG-Net 2-branch {pretty}{', no BCE' if lam == '0' else ''}"
    for k, v in NAMES.items():  # names inside a comparison label, e.g. 'best single model (xlstm)'
        m = m.replace(f"({k})", f"({v})")
    return m


def tex(s) -> str:
    return str(s).replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")


def f(v, d=2) -> str:
    """A number with d decimals; a negative one with a proper minus sign ($-$)."""
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "--"
    s = f"{v:.{d}f}"
    return "$-$" + s[1:] if s.startswith("-") else s


def fp(p) -> str:
    """p-values: 3 decimals, '<0.001' below that."""
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return "--"
    return r"$<$0.001" if p < 0.001 else f"{p:.3f}"


def yn(b) -> str:
    if b is None or (isinstance(b, float) and math.isnan(b)):
        return "--"
    return "yes" if bool(b) else "no"


def table(path: Path, caption: str, label: str, cols: str, header: list, rows: list, note: str = "",
          small: bool = True) -> None:
    lines = [r"\begin{table}[!htbp]", r"\centering", r"\caption{" + caption + "}", r"\label{" + label + "}"]
    if small:
        lines.append(r"\footnotesize")
    lines += [r"\begin{adjustbox}{max width=\linewidth}",
              r"\begin{tabular}{" + cols + "}", r"\toprule", " & ".join(header) + r" \\", r"\midrule"]
    for r in rows:
        lines.append(r"\midrule" if r == "MID" else " & ".join(r) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}"]
    if note:
        lines += [r"\par\smallskip\parbox{\linewidth}{\scriptsize " + note + "}"]
    lines += [r"\end{table}", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


KIND = {**{m: "deep model" for m in ("xlstm", "mamba", "timexer", "patchtst", "itransformer", "cnn_bilstm_att",
                                     "tcn_bilstm", "dlinear")},
        **{m: "average of two" for m in ("xlstm+mamba", "xlstm+timexer", "mamba+timexer")},
        "static ensemble": "fixed combination", "LightGBM": "gradient boosting", "Chronos-2": "foundation model",
        **{m: "learned combination" for m in ("B1a", "B1b", "B2", "C", "C-ramp")},
        "smart persistence": "reference", "persistence": "reference"}


def kind(m: str) -> str:
    if m.startswith("trgnet-oracle"):
        return "diagnostic"
    return "gated hybrid" if m.startswith("trgnet-") else KIND[m]


def t_scores():
    """Every forecaster (decision 14): type, transition-window and all-daytime nRMSE, MCS p-value (days)."""
    t = pd.read_csv(TAB / "T1_dkasc_test_scores.csv")
    mc = pd.read_csv(TAB / "T10_model_confidence_set.csv")
    mc = mc[mc["bootstrap"] == "days"].set_index(["horizon", "model"])
    rows = []
    for _, r in t.iterrows():
        m, cells = r["model"], [tex(name(r["model"])), kind(r["model"])]
        for hn in HZ:
            v = f(r[f"transition window, {hn}"])
            if (hn, m) in mc.index:
                row = mc.loc[(hn, m)]
                cells += [r"\textbf{" + v + "}" if row["in the MCS (alpha 0.10)"] else v, f(row["MCS p-value"], 3)]
            else:
                cells += [v, "--"]
        rows.append(cells + [f(r[c]) for c in ("all daytime, 1 h", "all daytime, 4 h")])
    table(OUT / "tab_dkasc_scores.tex",
          "DKASC test split: every forecaster, nRMSE (\\% of capacity) on the common rows, mean of the per-seed "
          "values, sorted by the 1-h transition-window value. p: model confidence set p-value (decision 14; "
          "exploratory, made after the test split had been scored; day bootstrap); bold: in the 90\\% model "
          "confidence set, i.e. "
          "not distinguishable from the best at the 10\\% level. The Oracle sees the future regime label and is not "
          "part of the set.",
          "tab:dkasc-scores", "llrrrrrr",
          [r"Model", "Type", r"\multicolumn{4}{c}{Transition windows}", r"\multicolumn{2}{c}{All daytime}"], [], "")
    lines = (OUT / "tab_dkasc_scores.tex").read_text(encoding="utf-8").splitlines()
    i = lines.index(r"\midrule")
    lines[i:i] = [r"\cmidrule(lr){3-6}\cmidrule(lr){7-8}", r" & & 1 h & p & 4 h & p & 1 h & 4 h \\"]
    j = len(lines) - 1 - lines[::-1].index(r"\bottomrule")
    lines[j:j] = [" & ".join(r) + r" \\" for r in rows]
    (OUT / "tab_dkasc_scores.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def t_planned():
    t = pd.read_csv(TAB / "T2_dkasc_test_planned_tests.csv")
    keep = ("TRG-Net vs comparator", "TRG-Net vs no-BCE control", "TRG-Net vs strongest rival")
    rows = []
    for hn in HZ:
        if rows:
            rows.append("MID")
        for _, r in t[(t["horizon"] == hn) & t["comparison"].str.startswith(keep)].iterrows():
            rows.append([hn, tex(name(r["comparison"].removeprefix("TRG-Net "))), f(r["A"]), f(r["B"]),
                         f(r["difference"]), f(r["upper bound of difference"]), fp(r["p"]),
                         yn(r["superior (bound < 0)"]), f(r["guard: upper bound of ratio"], 3), yn(r["guard passes"])])
    table(OUT / "tab_planned.tex",
          "DKASC test split, planned tests (decisions 2, 4 and 9). A = TRG-Net, B = the other model; nRMSE (\\% of "
          "capacity) on the transition windows, mean of the per-seed values; $\\Delta$ = A $-$ B (negative favours "
          "TRG-Net); upper bound: one-sided 95\\% day-bootstrap bound of $\\Delta$ (paired seeds, 10\\,000 "
          "replicates); p: one-sided basic bootstrap p-value; guard: one-sided 95\\% upper bound of the all-daytime "
          "nRMSE ratio A/B, which must stay below 1.02.",
          "tab:planned", "llrrrrrcrc",
          ["", "Comparison", "A", "B", r"$\Delta$", "Upper", "p", r"$\Delta<0$", "Guard", "Pass"], rows)


def t_components():
    t = pd.read_csv(TAB / "T2_dkasc_test_planned_tests.csv")
    rows = []
    for hn in HZ:
        if rows:
            rows.append("MID")
        for _, r in t[(t["horizon"] == hn) & t["comparison"].str.startswith("TRG-Net vs component")].iterrows():
            rows.append([hn, tex(name(r["comparison"].removeprefix("TRG-Net vs component "))), f(r["B"]),
                         f(r["difference"]), f(r["upper bound of difference"]), fp(r["p (Holm)"])])
    table(OUT / "tab_components.tex",
          "DKASC test split: TRG-Net against each member of the component pool (secondary, decision 4). nRMSE of "
          "the member on the transition windows (mean of per-seed values), $\\Delta$ = TRG-Net $-$ member, its "
          "one-sided 95\\% upper bound and the Holm-adjusted p-value within each horizon.",
          "tab:components", "llrrrr", ["", "Member", "Member nRMSE", r"$\Delta$", "Upper", "p (Holm)"], rows)


def t_exploratory():
    t = pd.read_csv(TAB / "T7_exploratory.csv")
    rows = []
    for hn in HZ:
        if rows:
            rows.append("MID")
        for _, r in t[t["horizon"] == hn].iterrows():
            rows.append([hn, tex(name(r["comparison"])), f(r["A"]), f(r["B"]), f(r["difference"]),
                         f(r["upper bound of difference"]), fp(r["p (Holm, within this horizon)"]),
                         yn(r["superior (both)"])])
    table(OUT / "tab_exploratory.tex",
          "\\textbf{Exploratory}, made after the test split was opened (decision 11). DKASC test split, transition "
          "windows. The best hybrid and the best single model are chosen on the validation split from fixed pools. "
          "$\\Delta$ = A $-$ B; upper: one-sided 95\\% bound; p (Holm): basic bootstrap p, Holm-adjusted over the "
          "eight comparisons of a horizon; `both': upper bound $<0$ and p (Holm) $<0.05$. The Oracle row is a "
          "retrospective diagnostic that uses the true labels.",
          "tab:exploratory", "llrrrrrc", ["", "Comparison (A vs B)", "A", "B", r"$\Delta$", "Upper", "p (Holm)",
                                          "Both"], rows)


def t_risk():
    t = pd.read_csv(TAB / "T3_risk_head_classification.csv")
    rows = []
    for _, r in t.iterrows():
        nm = "TRG-Net risk head" if r["classifier"].startswith("TRG-Net") else "LightGBM classifier"
        rows.append([r["horizon"], nm, f(r["ROC-AUC"], 3), f(r["PR-AUC"], 3), f(r["Brier"], 3),
                     f(r["positive rate"], 3), str(int(r["n"]))])
    table(OUT / "tab_risk.tex",
          "DKASC test split: the transition-risk outputs as classifiers of the future regime-change label. "
          "TRG-Net: probability of its seed-mean risk head; LightGBM: the stand-alone transition classifier "
          "trained on the training split.",
          "tab:risk", "llrrrrr", ["", "Classifier", "ROC-AUC", "PR-AUC", "Brier", "Positive rate", "n"], rows)


def t_transfer():
    t = pd.read_csv(TAB / "T4_transfer_scores.csv").set_index("model")
    models = ["xlstm", "mamba", "timexer", "xlstm+mamba", "xlstm+timexer", "mamba+timexer", "trgnet-l0.1",
              "trgnet-l0", "Chronos-2", "smart persistence", "persistence"]  # decision 17: no model set apart
    cols = [f"{d}, {h}" for d in ("dkasc", "sg1-transfer", "sg2-transfer", "sg6-transfer") for h in HZ]
    rows = []
    for m in models:
        rows.append([tex(name(m))] + [f(t.loc[m, c]) if (m in t.index and c in t.columns) else "--" for c in cols])
    path = OUT / "tab_transfer.tex"
    table(path, "Transfer (decision 10): transition-window nRMSE (\\% of capacity), mean of the per-seed values. "
          "Deep models trained once on DKASC without DHI and applied unchanged to State Grid stations 1, 2 and 6; "
          "DKASC column: the same DHI-free models on the DKASC test split (Chronos-2 is in "
          "Table~\\ref{tab:dkasc-scores}). Descriptive.", "tab:transfer", "l" + "r" * len(cols),
          ["Model", r"\multicolumn{2}{c}{DKASC}", r"\multicolumn{2}{c}{State Grid 1}",
           r"\multicolumn{2}{c}{State Grid 2}", r"\multicolumn{2}{c}{State Grid 6}"], [], "")
    lines = path.read_text(encoding="utf-8").splitlines()
    i = lines.index(r"\midrule")
    lines[i:i] = [r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}\cmidrule(lr){8-9}",
                  " & " + " & ".join(["1 h", "4 h"] * 4) + r" \\"]
    j = len(lines) - 1 - lines[::-1].index(r"\bottomrule")
    lines[j:j] = [" & ".join(r) + r" \\" for r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


FT_MODELS = ("xlstm", "mamba", "timexer", "trgnet-l0.1", "xlstm+mamba", "xlstm+timexer", "mamba+timexer")
FT_FAMILIES = (("zero-shot", "transferred, no station data"), ("fine-tuned, 28 days", "fine-tuned, last 28 days"),
               ("from scratch, 28 days", "from scratch, last 28 days"),
               ("from scratch, all", "from scratch, whole training split"))
FT_SITES = ("sg1", "sg2", "sg6")


def ft_primary_wins():
    """{(model, site, horizon): True if the fine-tuned model beats smart persistence (upper bound < 0, Holm p < 0.05)}."""
    inf = json.loads((RES / "finetune_inference.json").read_text(encoding="utf-8"))
    holm = inf["Holm (six station-horizon cases per comparison)"]
    out = {}
    for m in FT_MODELS:
        key = f"{m} | fine-tuned, 28 days against smart persistence"
        for ds in FT_SITES:
            for hn in HZ:
                c = inf[ds]["comparisons"][hn][key]["superiority"]
                out[(m, ds, hn)] = bool(c["upper bound of difference"] < 0 and holm[key][f"{ds} {hn}"] < 0.05)
    return out


def ft_table() -> dict:
    """{(model, family): {(site, horizon): mean of the per-seed transition-window nRMSE}}, baselines as 'single'."""
    d = pd.read_csv(RES / "finetune_scores.csv")
    d = d[(d["subset"] == "transition window") & d["horizon"].isin(HZ)]
    per = d[d["forecast"].str.match(r"seed \d")].groupby(["model", "dataset", "horizon"])["nRMSE %"].mean()
    one = d[d["forecast"] == "single"].set_index(["model", "dataset", "horizon"])["nRMSE %"]
    return {**{k: v for k, v in per.items()}, **{k: v for k, v in one.items()}}


def t_finetune():
    v, wins = ft_table(), ft_primary_wins()
    cols = [(ds, hn) for ds in FT_SITES for hn in HZ]
    rows = []
    for fam, label in FT_FAMILIES:
        if rows:
            rows.append("MID")
        for m in FT_MODELS:
            key = f"{m} | {fam}"
            if (key, "sg1", "1 h") not in v:
                continue
            cells = []
            for ds, hn in cols:
                x = f(v[(key, ds, hn)])
                cells.append(x + (r"$^{\ast}$" if fam == "fine-tuned, 28 days" and wins[(m, ds, hn)] else ""))
            rows.append([tex(name(m)), tex(label)] + cells)
    rows.append("MID")
    for m in ("Chronos-2", "smart persistence", "persistence"):
        rows.append([tex(name(m)), "--"] + [f(v[(m, ds, hn)]) for ds, hn in cols])
    path = OUT / "tab_finetune.tex"
    table(path, "\\textbf{Exploratory} (decision 19): State Grid stations, test split, transition-window nRMSE (\\% of "
          "capacity), mean of the per-seed values. Fine-tuned: the DKASC models without DHI trained further on the "
          "last 28 days of the station's training split (learning rate $10^{-4}$); from scratch: the same models "
          "trained from random weights on the same 28 days or on the whole training split (the latter reported as "
          "scores only). $^{\\ast}$: the fine-tuned model is better than smart persistence (one-sided 95\\% upper "
          "bound of $\\Delta < 0$ and Holm-adjusted p $< 0.05$ over the six station-horizon cases). Descriptive; "
          "designed after the transfer results had been seen.", "tab:finetune", "ll" + "r" * len(cols),
          ["Model", "Training", r"\multicolumn{2}{c}{State Grid 1}", r"\multicolumn{2}{c}{State Grid 2}",
           r"\multicolumn{2}{c}{State Grid 6}"], [], "")
    lines = path.read_text(encoding="utf-8").splitlines()
    i = lines.index(r"\midrule")
    lines[i:i] = [r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}\cmidrule(lr){7-8}", " & & " + " & ".join(["1 h", "4 h"] * 3)
                  + r" \\"]
    j = len(lines) - 1 - lines[::-1].index(r"\bottomrule")
    lines[j:j] = [r"\midrule" if r == "MID" else " & ".join(r) + r" \\" for r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def t_transfer_tests():
    t = pd.read_csv(TAB / "T5_transfer_tests.csv")
    rows = []
    for _, r in t.iterrows():
        site, comp = r["comparison"].split(": ", 1)
        site = {"DKASC (DHI-free models)": "DKASC", "sg1-transfer": "SG 1", "sg2-transfer": "SG 2",
                "sg6-transfer": "SG 6"}.get(site, site)
        rows.append([site, r["horizon"], tex(name(comp.removeprefix("TRG-Net "))), f(r["A"]), f(r["B"]),
                     f(r["difference"]), f(r["upper bound of difference"]), fp(r["p"]),
                     f(r["guard: upper bound of ratio"], 3)])
    table(OUT / "tab_transfer_tests.tex",
          "Transfer, descriptive (decision 10): DHI-free TRG-Net (A) against the DHI-free comparator and its no-BCE "
          "control (B), with the statistics of Table~\\ref{tab:planned}. No success criterion applies to State Grid.",
          "tab:transfer-tests", "lllrrrrrr",
          ["Site", "", "Comparison", "A", "B", r"$\Delta$", "Upper", "p", "Guard"], rows)


def t_dhi():
    t = pd.read_csv(TAB / "T6_dhi_contribution.csv")
    rows = [[r["horizon"], tex(name(r["comparison"].split(":")[0])), f(r["A"]), f(r["B"]), f(r["difference"]),
             f(r["upper bound of difference"])] for _, r in t.iterrows()]
    table(OUT / "tab_dhi.tex",
          "DKASC test split, descriptive: each model trained with DHI (A) against the same model trained without "
          "DHI (B); transition windows, mean of per-seed values.", "tab:dhi", "llrrrr",
          ["", "Model", "With DHI", "Without", r"$\Delta$", "Upper"], rows)


def t_pairwise():
    t = pd.read_csv(TAB / "T8_pairwise_hybrids.csv")
    rows = []
    for hn in HZ:
        if rows:
            rows.append("MID")
        for _, r in t[t["horizon"] == hn].iterrows():
            hyb, comp = r["comparison"].split(" vs ")
            rows.append([hn, tex(name(hyb)), tex(name(comp)), f(r["A"]), f(r["B"]), f(r["difference"]),
                         f(r["upper bound of difference"]), fp(r["p (Holm, all 24)"]), yn(r["superior (both)"])])
    table(OUT / "tab_pairwise.tex",
          "\\textbf{Exploratory} (decision 11, addendum): each two-model hybrid (A) against each of its two "
          "components alone (B), DKASC test split, transition windows; mean of per-seed nRMSE. $\\Delta$ = A $-$ B; "
          "upper: one-sided 95\\% bound; p (Holm): basic bootstrap p, Holm-adjusted over all 24 comparisons; "
          "`both': upper bound $<0$ and p (Holm) $<0.05$. The family was fixed before any of these tests was run.",
          "tab:pairwise", "lllrrrrrc", ["", "Hybrid (A)", "Component (B)", "A", "B", r"$\Delta$", "Upper",
                                        "p (Holm)", "Both"], rows)


def t_lambda():
    t = pd.read_csv(TAB / "T9_lambda_extension.csv", dtype={"lambda": str})
    order = ["0", "0.001", "0.01", "0.1", "0.3", "1"]
    label = {"0": "0 (no BCE)", "0.1": "0.1 (main)"}
    rows = []
    for hn in HZ:
        if rows:
            rows.append("MID")
        sub = t[t["horizon"] == hn].set_index("lambda")
        for lam in [x for x in order if x in sub.index]:
            r = sub.loc[lam]
            fam = bool(r["in the family"])
            comp = r["comparison"].split(" vs ")[1]
            rows.append([hn, label.get(lam, lam), f(r["validation transition nRMSE % (seed-mean forecast)"]),
                         f(r["A"]), tex(name(comp)), f(r["B"]), f(r["difference"]), f(r["upper bound of difference"]),
                         fp(r["p (Holm, the 4 of decision 12)"]) if fam else "--",
                         yn(r["superior (both)"]) if fam else "--"])
    table(OUT / "tab_lambda.tex",
          "\\textbf{Exploratory} (decision 12): TRG-Net with each risk-loss weight $\\lambda$ against the comparator "
          "of the main claim, DKASC test split, transition windows. Validation: transition-window nRMSE of the "
          "seed-mean forecast (the selection criterion of $\\lambda$); test: mean of per-seed nRMSE. Only "
          "$\\lambda$ = 0.3 and 1.0, trained after the test split had been scored, form the tested family "
          "(p: basic bootstrap, Holm-adjusted over these 4; `both': upper bound $<0$ and p $<0.05$); the other "
          "rows are descriptive.",
          "tab:lambda", "llrrlrrrrc", ["", r"$\lambda$", "Validation", "Test", "Comparator", "Comp.", r"$\Delta$",
                                       "Upper", "p (Holm)", "Both"], rows)


def t_diversity():
    """Decision 16 (exploratory): how alike the three experts' errors are, validation and test, transition windows."""
    dv = json.loads((RES / "exploratory_diversity.json").read_text(encoding="utf-8"))
    rows = []
    for split, sname in (("validation", "Validation"), ("test", "Test")):
        for hn in HZ:
            r = dv["splits"][split][hn]
            c = r["error correlation"]
            rows.append([sname, hn, str(r["rows"]), f(c["xlstm vs mamba"]), f(c["xlstm vs timexer"]),
                         f(c["mamba vs timexer"]), f(100 * r["share of rows with the same sign"], 0),
                         f"{tex(name(r['best single expert']))} {f(r['nRMSE %'][r['best single expert']])}",
                         f(r["hindsight best expert nRMSE %"])])
    table(OUT / "tab_diversity.tex",
          "How alike the errors of the three experts are on the transition windows (stand-alone runs, mean over the "
          "three seed indices; exploratory, decision 16).",
          "tab:diversity", "llrrrrrlr",
          ["Split", "Horizon", "Rows", r"$r$ xL--Ma", r"$r$ xL--TX", r"$r$ Ma--TX", r"Same sign (\%)",
           "Best expert, nRMSE", "Hindsight, nRMSE"], rows,
          note=r"$r$: Pearson correlation of the forecast errors of two experts (xL: xLSTM, Ma: Mamba, TX: TimeXer). "
               r"Same sign: share of rows on which all three experts over- or all three under-forecast. Hindsight: "
               r"on every row, the expert whose forecast turned out closest to the realised power; it uses the "
               r"realised value and is not a forecaster, only an upper bound for any rule that picks one expert per "
               r"row. nRMSE in \% of capacity.")


def t_metric():
    """Decision 16 (exploratory): every forecaster ranked by nRMSE and by nMAE (supplementary table)."""
    mt = json.loads((RES / "exploratory_metric.json").read_text(encoding="utf-8"))
    cells = {hn: mt["horizons"][hn]["transition window"]["models"] for hn in HZ}
    order = sorted(cells["1 h"], key=lambda m: cells["1 h"][m]["nRMSE %"])
    rows = []
    for m in order:
        r = [tex(name(m))]
        for hn in HZ:
            v = cells[hn][m]
            r += [f(v["nRMSE %"]), f"{v['rank by nRMSE']:g}", f(v["nMAE %"]), f"{v['rank by nMAE']:g}",
                  f(v["nMBE %"])]
        rows.append(r)
    rho = {hn: mt["horizons"][hn]["transition window"]["Spearman rank correlation (nRMSE vs nMAE)"] for hn in HZ}
    table(OUT / "tab_metric.tex",
          "DKASC test split, transition windows: every forecaster by nRMSE and by nMAE (mean of the per-seed values, "
          r"\% of capacity) with its rank under each measure (exploratory, decision 16).",
          "tab:metric", "l" + "rrrrr" * 2,
          ["Model", "nRMSE 1 h", "Rank", "nMAE 1 h", "Rank", "nMBE 1 h", "nRMSE 4 h", "Rank", "nMAE 4 h", "Rank",
           "nMBE 4 h"], rows,
          note=f"Spearman rank correlation of the two rankings: {f(rho['1 h'])} at 1 h and {f(rho['4 h'])} at 4 h. "
               "nMBE: mean bias (forecast minus observation); negative values are under-forecasts. The Oracle is "
               "left out because it sees the future label.")


def macro(k, v) -> str:
    return "\\newcommand{\\" + k + "}{" + v + "}"


def numbers():
    inf = json.loads((RES / "test_inference.json").read_text(encoding="utf-8"))
    ex = json.loads((RES / "exploratory_test.json").read_text(encoding="utf-8"))
    tr = json.loads((RES / "transfer_inference.json").read_text(encoding="utf-8"))
    out = ["% generated by scripts/make_latex.py from results/*.json; do not edit"]
    for hn, H in (("1 h", "One"), ("4 h", "Four")):
        h = inf["horizons"][hn]
        m, g = h["main"]["superiority"], h["main"]["guard"]
        out += [macro(f"Main{H}A", f(m["A"])), macro(f"Main{H}B", f(m["B"])),
                macro(f"Main{H}Diff", f(m["difference"])), macro(f"Main{H}Upper", f(m["upper bound of difference"])),
                macro(f"Main{H}P", fp(m["p"])), macro(f"Main{H}RelRed", f(m["relative reduction %"], 1)),
                macro(f"Main{H}Guard", f(g["upper bound of ratio"], 3)),
                macro(f"Main{H}Days", str(m["days"])), macro(f"Main{H}Rows", str(m["rows"])),
                macro(f"Main{H}Comparator", tex(name(h["comparator"]))), macro(f"Main{H}Rival", tex(name(h["rival"])))]
        nb = h["against the no-BCE control"]["superiority"]
        out += [macro(f"NoBce{H}Diff", f(nb["difference"])),
                macro(f"NoBce{H}Upper", f(nb["upper bound of difference"]))]
        dm = h["Diebold-Mariano"]["h - 1"]
        out += [macro(f"Dm{H}Stat", f(dm["statistic"])), macro(f"Dm{H}P", fp(dm["p (A better)"]))]
        rk = h["risk head (test)"]
        out += [macro(f"Risk{H}TrgAuc", f(rk["TRG-Net p (seed mean)"]["ROC-AUC"], 2)),
                macro(f"Risk{H}LgbAuc", f(rk["LightGBM classifier"]["ROC-AUC"], 2))]
        e = ex["horizons"][hn]["comparisons"]
        key = {k.split(" vs ")[1].split(" (")[0]: k for k in e if k.startswith("best hybrid")}
        for short, lab in (("smart persistence", "Sp"), ("Chronos-2", "Chronos"), ("best single model", "Single")):
            s = e[key[short]]["superiority"]
            out += [macro(f"ExHyb{lab}{H}Diff", f(s["difference"])),
                    macro(f"ExHyb{lab}{H}Holm", fp(s["p (Holm, within this horizon)"]))]
        o = e["Oracle vs TRG-Net"]["superiority"]
        out += [macro(f"ExOracle{H}Diff", f(o["difference"])),
                macro(f"ExOracle{H}Upper", f(o["upper bound of difference"]))]
        for site in ("sg1-transfer", "sg2-transfer", "sg6-transfer"):
            s = tr[site]["comparisons"][hn]["against the comparator"]["superiority"]
            S = {"sg1-transfer": "SgOne", "sg2-transfer": "SgTwo", "sg6-transfer": "SgSix"}[site]
            out += [macro(f"Tr{S}{H}Diff", f(s["difference"])),
                    macro(f"Tr{S}{H}Upper", f(s["upper bound of difference"])), macro(f"Tr{S}{H}P", fp(s["p"]))]
    t1 = pd.read_csv(TAB / "T1_dkasc_test_scores.csv").set_index("model")
    for hn, H in (("1 h", "One"), ("4 h", "Four")):
        out.append(macro(f"TestTrgSm{H}", f(t1.loc["trgnet-l0.1", f"transition window, {hn}"])))
    sel = RES / "selection"
    lam = json.loads((sel / "lambda.json").read_text(encoding="utf-8"))
    riv = json.loads((sel / "rival.json").read_text(encoding="utf-8"))
    out.append(macro("ValLambda", f"{lam['lambda']:g}"))
    for hn, H in (("1 h", "One"), ("4 h", "Four")):
        by = lam["transition nRMSE % by lambda"]
        out += [macro(f"ValTrg{H}", f(by[f"{lam['lambda']:g}"][hn])),
                macro(f"ValComp{H}", f(riv["details"][hn.replace(" ", "")]["comparator"]["transition nRMSE %"]))]
    pw = json.loads((RES / "exploratory_pairwise.json").read_text(encoding="utf-8"))
    sig = [k for k, r in pw["comparisons"].items() if r["superiority"]["significant (both)"]]
    out += [macro("PairwiseN", str(len(pw["comparisons"]))), macro("PairwiseSig", str(len(sig)))]
    lx = json.loads((RES / "exploratory_lambda.json").read_text(encoding="utf-8"))
    fam = [r for r in lx["comparisons"].values() if r["in the family of decision 12"]]
    best = lx["validation (decision 5's rule on the extended grid, reported only)"]["best on the extended grid"]
    mx = json.loads((RES / "exploratory_mcs.json").read_text(encoding="utf-8"))
    out.append(macro("McsModels", str(mx["number of models"])))
    for hn, H in (("1 h", "One"), ("4 h", "Four")):
        out += [macro(f"Mcs{H}N", str(len(mx["horizons"][hn]["days"]["in the MCS"]))),
                macro(f"Mcs{H}BlockN", str(len(mx["horizons"][hn]["3-day blocks"]["in the MCS"]))),
                macro(f"Mcs{H}IndepN", str(len(mx["horizons"][hn]["days, independent seed indices"]["in the MCS"])))]
    n_sig = sum(r["superiority"]["significant (both)"] for r in fam)
    vps = lx["validation, mean of the per-seed transition nRMSE % (descriptive)"]
    for hn, H in (("1 h", "One"), ("4 h", "Four")):
        comp = inf["horizons"][hn]["comparator"]
        out += [macro(f"ValPsTrg{H}", f(vps[f"trgnet-l{lam['lambda']:g}"][hn])),
                macro(f"ValPsComp{H}", f(vps[comp][hn]))]
    out += [macro("LamN", str(len(fam))), macro("LamSig", str(n_sig)), macro("LamValBest", f"{best:g}")]
    mt = json.loads((RES / "exploratory_metric.json").read_text(encoding="utf-8"))
    dv = json.loads((RES / "exploratory_diversity.json").read_text(encoding="utf-8"))
    for hn, H in (("1 h", "One"), ("4 h", "Four")):
        c = mt["horizons"][hn]["transition window"]
        sp = c["models"]["smart persistence"]
        out += [macro(f"MetricRho{H}", f(c["Spearman rank correlation (nRMSE vs nMAE)"])),
                macro(f"MetricBestMae{H}", tex(name(c["lowest nMAE"]))),
                macro(f"MetricSpMae{H}", f(sp["nMAE %"])), macro(f"MetricSpRankRmse{H}", f"{sp['rank by nRMSE']:g}"),
                macro(f"MetricSpRankMae{H}", f"{sp['rank by nMAE']:g}"),
                macro(f"MetricBestRmseMae{H}", f(c["models"][c["lowest nRMSE"]]["nMAE %"]))]
        for split, S in (("validation", "Val"), ("test", "Test")):
            r = dv["splits"][split][hn]
            out += [macro(f"DivCorr{S}{H}", f(r["mean error correlation"])),
                    macro(f"DivSame{S}{H}", f(100 * r["share of rows with the same sign"], 0)),
                    macro(f"DivBest{S}{H}", f(r["nRMSE %"][r["best single expert"]])),
                    macro(f"DivHind{S}{H}", f(r["hindsight best expert nRMSE %"])),
                    macro(f"DivGain{S}{H}", f(r["hindsight gain over the best single expert, % of its nRMSE"], 0))]
    out.append(macro("MetricModels", str(len(mt["models"]))))
    fe = pd.read_csv(RES / "feasibility_dkasc_locked.csv")
    for hn, H in (("1 h", "One"), ("4 h", "Four")):
        r = fe[(fe["dataset"] == "dkasc") & (fe["horizon"] == hn)].iloc[0]
        out += [macro(f"FeasAucFull{H}", f(r["ROC-AUC full"])), macro(f"FeasAucNaive{H}", f(r["ROC-AUC naive"])),
                macro(f"FeasRate{H}", f(r["change rate test %"], 0))]
    wins, v = ft_primary_wins(), ft_table()
    for hn, H in (("1 h", "One"), ("4 h", "Four")):
        w = [k for k, b in wins.items() if b and k[2] == hn]
        out += [macro(f"FtWins{H}", str(len(w))),
                macro(f"FtWinModels{H}", ", ".join(sorted({tex(name(k[0])) for k in w})) or "none")]
    out.append(macro("FtCases", str(len(FT_MODELS) * len(FT_SITES))))
    best_all = min(v[(f"{m} | from scratch, all", ds, "4 h")] for m in FT_MODELS for ds in FT_SITES
                   if (f"{m} | from scratch, all", ds, "4 h") in v)
    worst_all = max(v[(f"{m} | from scratch, all", ds, "4 h")] for m in FT_MODELS for ds in FT_SITES
                    if (f"{m} | from scratch, all", ds, "4 h") in v)
    out += [macro("FtAllFourMin", f(best_all)), macro("FtAllFourMax", f(worst_all))]
    (OUT / "numbers.tex").write_text("\n".join(out) + "\n", encoding="utf-8")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for fn in (t_scores, t_planned, t_components, t_exploratory, t_risk, t_transfer, t_transfer_tests, t_dhi,
               t_pairwise, t_lambda, t_diversity, t_metric, t_finetune, numbers):
        fn()
    inputs = [(p.name, p) for p in sorted(TAB.glob("*.csv"))]
    inputs += [(n, RES / n) for n in ("test_inference.json", "exploratory_test.json", "transfer_inference.json",
                                      "exploratory_pairwise.json", "exploratory_lambda.json", "exploratory_mcs.json",
                                      "exploratory_metric.json", "exploratory_diversity.json",
                                      "feasibility_dkasc_locked.csv", "finetune_scores.csv",
                                      "finetune_inference.json")]
    inputs += [(f"selection {n}", RES / "selection" / n) for n in ("lambda.json", "rival.json")]
    for p in sorted(OUT.glob("*.tex")):
        write_manifest(p, inputs, {"latex": p.name})
    print(f"{len(list(OUT.glob('*.tex')))} files written to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
