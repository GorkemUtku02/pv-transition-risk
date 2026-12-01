"""Figures for the paper, read from the result files only (nothing is computed again, nothing is chosen).
Usage: python scripts/make_paper_figures.py   ->  results/paper/figures/*.png and *.pdf (+ records)

F1  DKASC test: transition-window nRMSE % (mean of the per-seed values) of every forecaster, 1 h and 4 h (dot plot,
    sorted, coloured by family; filled: in the 90% model confidence set, decision 14) - results/test_scores.csv,
    results/exploratory_mcs.json.
F2  DKASC test: TRG-Net minus each model it was compared with, with the 95% day-bootstrap interval (decision 9) and
    the exploratory comparisons beside them, marked - results/test_inference.json, results/exploratory_test.json.
    (The exploratory "best single model" is left out of F2 when it is the planned strongest rival: same pair.)
F3  Transfer: transition-window nRMSE % (mean of the per-seed values) per station and horizon for the transferred
    models, with Chronos-2 and smart persistence as references (small multiples) - results/transfer_scores.csv.
GA  Graphical abstract: the 1-h DKASC result (as F1) and the 1-h transfer result (as F3), 13 x 5.2 cm.
S1  DKASC test: nRMSE against nMAE of every forecaster on the transition windows (decision 16, exploratory) -
    results/exploratory_metric.json.
Static figures for print (29 Nov 2026, Solar Energy): sized to the journal's column widths (90 / 190 mm), Arial-like
font, no title inside the figure (the caption is in the paper), the same colour for a model family in every figure,
and identity never by colour alone (every mark is labelled; filled / open marks carry the confidence set)."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr.provenance import ROOT, write_manifest  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_paper_tables import per_seed_mean  # noqa: E402

RES = ROOT / "results"
OUT = RES / "paper" / "figures"
HZ = ("1 h", "4 h")
MM = 1 / 25.4
DOUBLE, SINGLE = 190 * MM, 90 * MM
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
PLANNED, EXPLORATORY = "#257de0", "#9a9a9a"
# model families, in the fixed order of the categorical palette (blue, orange, aqua, yellow, magenta)
FAMILIES = {"Deep model": "#257de0", "Simple combination": "#f47230", "Risk-gated network (TRG-Net)": "#00b894",
            "Learned combination": "#f2a600", "LightGBM, Chronos-2, persistence": "#ee7fac"}
DEEP = ("xlstm", "mamba", "timexer", "patchtst", "itransformer", "cnn_bilstm_att", "tcn_bilstm", "dlinear")
SIMPLE = ("xlstm+mamba", "xlstm+timexer", "mamba+timexer", "static ensemble")
LEARNED = ("B1a", "B1b", "B2", "C", "C-ramp")
NAMES = {"trgnet-l0.1": "TRG-Net", "trgnet-l0": "TRG-Net, no BCE", "trgnet-oracle-l0.1": "TRG-Net, Oracle gate",
         "xlstm": "xLSTM", "mamba": "Mamba", "timexer": "TimeXer", "patchtst": "PatchTST",
         "itransformer": "iTransformer",
         "cnn_bilstm_att": "CNN-BiLSTM-Att", "tcn_bilstm": "TCN-BiLSTM", "dlinear": "DLinear",
         "xlstm+mamba": "xLSTM+Mamba avg.", "xlstm+timexer": "xLSTM+TimeXer avg.",
         "mamba+timexer": "Mamba+TimeXer avg.", "static ensemble": "Static ensemble",
         "smart persistence": "Smart persistence", "persistence": "Persistence"}


def family(m: str) -> str:
    if m.startswith("trgnet-"):
        return "Risk-gated network (TRG-Net)"
    if m in DEEP:
        return "Deep model"
    if m in SIMPLE:
        return "Simple combination"
    if m in LEARNED:
        return "Learned combination"
    return "LightGBM, Chronos-2, persistence"


def label(m: str) -> str:
    if m.startswith("trgnet-") and m not in NAMES:
        body = m.removeprefix("trgnet-")
        pair, lam = body.rsplit("-l", 1)
        return f"TRG-Net {pair.replace('xlstm', 'xLSTM').replace('mamba', 'Mamba').replace('timexer', 'TimeXer')}" \
               f"{', no BCE' if lam == '0' else ''}"
    return NAMES.get(m, m)


def style(ax, grid="x"):
    ax.grid(axis=grid, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right") + (("left",) if grid == "x" else ()):
        ax.spines[side].set_visible(False)
    for side in ("bottom", "left"):
        ax.spines[side].set_color(TEXT2)
        ax.spines[side].set_linewidth(0.6)
    ax.tick_params(colors=TEXT2, labelsize=6.5, length=0 if grid == "x" else 2, width=0.6)


def family_legend(fig, families, y=0.0, extra=(), ncol=None):
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", linestyle="", markersize=4.5, markerfacecolor=FAMILIES[f],
                markeredgecolor=FAMILIES[f], label=f) for f in families]
    h += list(extra)
    fig.legend(handles=h, loc="lower center", ncol=ncol or len(h), frameon=False, fontsize=6.5, handletextpad=0.3,
               columnspacing=1.2, bbox_to_anchor=(0.5, y))


def save(fig, name, inputs):
    for ext in ("png", "pdf"):
        path = OUT / f"{name}.{ext}"
        fig.savefig(path, dpi=600 if ext == "png" else None)
        write_manifest(path, inputs, {"figure": name})
    plt.close(fig)


def f1(scores, mcsj, inputs):
    """Every forecaster of the model confidence set analysis (decision 14), coloured by family; filled: in the set
    at alpha 0.10 (days). Persistence is left out for the scale (it is far behind), the Oracle because it is not a
    forecaster."""
    from matplotlib.lines import Line2D
    s = per_seed_mean(scores)
    s = s[(s["subset"] == "transition window") & s["model"].isin(mcsj["models"]) & (s["model"] != "persistence")]
    fig, axes = plt.subplots(1, 2, figsize=(DOUBLE, 128 * MM))
    for ax, hn in zip(axes, HZ):
        v = s[s["horizon"] == hn].set_index("model")["nRMSE %"].sort_values(ascending=False)
        inside = set(mcsj["horizons"][hn]["days"]["in the MCS"])
        y = range(len(v))
        ax.hlines(y, v.min() - 0.25, v.values, color=GRID, linewidth=0.8)
        for i, m in enumerate(v.index):
            c = FAMILIES[family(m)]
            ax.scatter([v[m]], [i], s=22, zorder=3, linewidths=1.0, edgecolors=c,
                       facecolors=c if m in inside else "white")
        ax.set_yticks(list(y), [label(m) for m in v.index])
        for t, m in zip(ax.get_yticklabels(), v.index):
            t.set_color(TEXT if m in inside else TEXT2)
        ax.set_ylim(-0.7, len(v) - 0.3)
        ax.set_xlabel("nRMSE in transition windows (% of capacity)", color=TEXT2, fontsize=7)
        ax.set_title(f"({'ab'[HZ.index(hn)]}) {hn} ahead", color=TEXT, fontsize=7.5, loc="left")
        style(ax)
    extra = (Line2D([], [], marker="o", linestyle="", markersize=4.5, markerfacecolor=TEXT2, markeredgecolor=TEXT2,
                    label="filled: in 90% MCS"),
             Line2D([], [], marker="o", linestyle="", markersize=4.5, markerfacecolor="white", markeredgecolor=TEXT2,
                    label="open: outside"))
    fig.tight_layout(rect=(0, 0.075, 1, 1), w_pad=2.0)
    family_legend(fig, list(FAMILIES), y=0.0, extra=extra, ncol=4)
    save(fig, "F1_dkasc_test_nrmse", inputs)


def f2(inf, ex, inputs):
    rows = []
    for hn in HZ:
        h = inf["horizons"][hn]
        rows.append((hn, f"vs comparator ({label(h['comparator'])})", h["main"]["superiority"], "planned"))
        rows.append((hn, "vs no-BCE control", h["against the no-BCE control"]["superiority"], "planned"))
        rows.append((hn, f"vs strongest rival ({label(h['rival'])})", h["against the strongest rival"]["superiority"],
                     "planned"))
        best_single = ex["horizons"][hn]["chosen on validation"]["best single model"]["model"]
        for k, r in ex["horizons"][hn]["comparisons"].items():
            same_as_rival = k.startswith("TRG-Net vs best single") and best_single == h["rival"]
            if k.startswith("TRG-Net vs") and not same_as_rival:
                name = k.removeprefix("TRG-Net ").replace(f"({best_single})", f"({label(best_single)})")
                name = name.replace("smart persistence", "Smart persistence")
                rows.append((hn, name, r["superiority"], "exploratory"))
    fig, axes = plt.subplots(1, 2, figsize=(DOUBLE, 62 * MM))
    for ax, hn in zip(axes, HZ):
        rs = [r for r in rows if r[0] == hn]
        for i, (_, name, s, kind) in enumerate(rs):
            lo, hi = s["difference 95% interval"]
            c = PLANNED if kind == "planned" else EXPLORATORY
            ax.hlines(i, lo, hi, color=c, linewidth=1.4)
            ax.scatter([s["difference"]], [i], s=18, color=c, zorder=3, edgecolors="white", linewidths=0.6,
                       marker="o" if kind == "planned" else "D")
        ax.axvline(0, color=TEXT2, linewidth=0.7)
        ax.set_yticks(range(len(rs)), [name[3:] + (" *" if kind == "exploratory" else "")
                                       for _, name, _, kind in rs])
        ax.invert_yaxis()
        ax.set_xlabel("TRG-Net minus model, nRMSE (percentage points)", color=TEXT2, fontsize=7)
        ax.set_title(f"({'ab'[HZ.index(hn)]}) {hn} ahead", color=TEXT, fontsize=7.5, loc="left")
        style(ax)
    fig.tight_layout(w_pad=2.0)
    save(fig, "F2_dkasc_test_differences", inputs)


def f3(scores, inputs):
    s = per_seed_mean(scores)
    s = s[s["subset"] == "transition window"]
    models = ["xlstm", "mamba", "timexer", "xlstm+mamba", "mamba+timexer", "trgnet-l0.1", "trgnet-l0",
              "Chronos-2", "smart persistence"]
    stations = [("sg1-transfer", "Station 1"), ("sg2-transfer", "Station 2"), ("sg6-transfer", "Station 6")]
    fig, axes = plt.subplots(2, 3, figsize=(DOUBLE, 100 * MM), sharey=True)
    for r, hn in enumerate(HZ):
        top = float(s[s["dataset"].isin([d for d, _ in stations]) & (s["horizon"] == hn)
                      & s["model"].isin(models)]["nRMSE %"].max())
        for c, (ds, title) in enumerate(stations):
            ax = axes[r][c]
            v = s[(s["dataset"] == ds) & (s["horizon"] == hn)].set_index("model")["nRMSE %"].reindex(models)
            ref = float(v["smart persistence"])
            ax.axvline(ref, color=FAMILIES["LightGBM, Chronos-2, persistence"], linewidth=0.6, linestyle=(0, (2, 2)))
            ax.hlines(range(len(models)), 0, v.values, color=GRID, linewidth=0.8)
            for i, m in enumerate(models):
                col = FAMILIES[family(m)]
                ax.scatter([v[m]], [i], s=18, color=col, zorder=3, edgecolors="white", linewidths=0.6)
            ax.set_yticks(range(len(models)), [label(m) for m in models])
            ax.invert_yaxis()
            ax.set_xlim(0, top * 1.05)
            ax.set_title(f"({'abcdef'[3 * r + c]}) {title}, {hn} ahead", color=TEXT, fontsize=7.5, loc="left")
            if r == 1:
                ax.set_xlabel("nRMSE in transition windows (% of capacity)", color=TEXT2, fontsize=7)
            style(ax)
    fig.tight_layout(rect=(0, 0.05, 1, 1), w_pad=1.2, h_pad=0.8)
    family_legend(fig, ["Deep model", "Simple combination", "Risk-gated network (TRG-Net)",
                        "LightGBM, Chronos-2, persistence"], y=0.0)
    save(fig, "F3_transfer_nrmse", inputs)


def s1(metric, inputs):
    """nRMSE against nMAE (mean of the per-seed values) on the transition windows (decision 16, exploratory)."""
    fig, axes = plt.subplots(1, 2, figsize=(DOUBLE, 82 * MM))
    for ax, hn in zip(axes, HZ):
        c = metric["horizons"][hn]["transition window"]
        ms = {m: v for m, v in c["models"].items() if m != "persistence"}
        for m, v in ms.items():
            col = FAMILIES[family(m)]
            ax.scatter([v["nRMSE %"]], [v["nMAE %"]], s=16, color=col, zorder=3, edgecolors="white", linewidths=0.5)
        lowest = [min(ms, key=lambda m: ms[m]["nRMSE %"]), min(ms, key=lambda m: ms[m]["nMAE %"])]
        for m in dict.fromkeys([*lowest, "smart persistence", "Chronos-2"]):
            left = m == lowest[0]
            ax.annotate(label(m), (ms[m]["nRMSE %"], ms[m]["nMAE %"]), xytext=(1 if left else 4, -9 if left else -2),
                        textcoords="offset points", fontsize=6, color=TEXT, ha="left")
        rho = c["Spearman rank correlation (nRMSE vs nMAE)"]
        ax.set_title(f"({'ab'[HZ.index(hn)]}) {hn} ahead (Spearman rank correlation {rho:.2f})", color=TEXT,
                     fontsize=7.5, loc="left")
        ax.set_xlabel("nRMSE in transition windows (% of capacity)", color=TEXT2, fontsize=7)
        ax.set_ylabel("nMAE in transition windows (% of capacity)", color=TEXT2, fontsize=7)
        style(ax, grid="both")
    fig.tight_layout(rect=(0, 0.07, 1, 1), w_pad=2.0)
    family_legend(fig, list(FAMILIES), y=0.0)
    save(fig, "S1_metric_robustness", inputs)


def graphical_abstract(scores, mcsj, transfer, inputs):
    """Graphical abstract for Solar Energy (13 x 5.2 cm, at least 1328 x 531 px): the 1-h DKASC result and the 1-h
    transfer result, from the same files as F1 and F3."""
    s = per_seed_mean(scores)
    s = s[(s["subset"] == "transition window") & s["model"].isin(mcsj["models"]) & (s["model"] != "persistence")
          & (s["horizon"] == "1 h")].set_index("model")["nRMSE %"].sort_values()
    inside = set(mcsj["horizons"]["1 h"]["days"]["in the MCS"])
    fig = plt.figure(figsize=(130 * MM, 52 * MM))
    a = fig.add_axes((0.06, 0.24, 0.42, 0.56))
    for m, v in s.items():
        c = FAMILIES[family(m)]
        a.scatter([v], [0], s=26, linewidths=1.0, edgecolors=c, facecolors=c if m in inside else "white", zorder=3,
                  alpha=0.9)
    lo_in, hi_in = min(s[m] for m in inside), max(s[m] for m in inside)
    a.axvspan(lo_in - 0.03, hi_in + 0.03, color="#eaf3fd", zorder=0)
    a.set_yticks([])
    a.set_ylim(-1, 1)
    for side in ("top", "right", "left"):
        a.spines[side].set_visible(False)
    a.tick_params(colors=TEXT2, labelsize=6.5, length=2, width=0.6)
    a.set_xlabel("nRMSE in transition windows, 1 h (% of capacity)", color=TEXT2, fontsize=6.5)
    a.set_title(f"DKASC: {len(inside)} of {len(mcsj['models'])} forecasters cannot be told apart", color=TEXT,
                fontsize=7.5, loc="left")
    a.text(lo_in, 0.55, "deep models, averages,\nTRG-Net, LightGBM", fontsize=6.2, color=TEXT2, va="bottom")
    a.text(s["smart persistence"], -0.45, "smart\npersistence", fontsize=6.2, color=TEXT2, va="top", ha="center")
    t = per_seed_mean(transfer)
    t = t[(t["subset"] == "transition window") & (t["horizon"] == "1 h")]
    b = fig.add_axes((0.6, 0.24, 0.38, 0.56))
    trained = ["xlstm", "mamba", "timexer", "xlstm+mamba", "mamba+timexer", "trgnet-l0.1", "trgnet-l0"]
    groups = [("best model trained\nat Alice Springs", trained, FAMILIES["Simple combination"]),
              ("Chronos-2\n(zero-shot)", ["Chronos-2"], FAMILIES["LightGBM, Chronos-2, persistence"]),
              ("smart\npersistence", ["smart persistence"], TEXT2)]
    stations = [("sg1-transfer", "1"), ("sg2-transfer", "2"), ("sg6-transfer", "6")]
    width = 0.26
    for k, (lab, ms, col) in enumerate(groups):
        vals = [float(t[(t["dataset"] == ds) & t["model"].isin(ms)]["nRMSE %"].min()) for ds, _ in stations]
        b.bar([i + (k - 1) * width for i in range(3)], vals, width=width * 0.92, color=col, label=lab)
    b.set_xticks(range(3), [f"station {n}" for _, n in stations])
    b.set_ylabel("nRMSE, 1 h (%)", color=TEXT2, fontsize=6.5)
    style(b, grid="y")
    b.set_title("Three plants in China, no retraining", color=TEXT, fontsize=7.5, loc="left")
    b.legend(frameon=False, fontsize=5.8, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.16), handlelength=1.0,
             columnspacing=0.8)
    for ext in ("png", "pdf"):
        path = OUT / f"GA_graphical_abstract.{ext}"
        fig.savefig(path, dpi=300 if ext == "png" else None)
        write_manifest(path, inputs, {"figure": "graphical abstract"})
    plt.close(fig)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    src = {"test scores": RES / "test_scores.csv", "test inference": RES / "test_inference.json",
           "transfer scores": RES / "transfer_scores.csv", "exploratory": RES / "exploratory_test.json",
           "model confidence set": RES / "exploratory_mcs.json", "metric robustness": RES / "exploratory_metric.json"}
    inputs = list(src.items())
    inf = json.loads(src["test inference"].read_text(encoding="utf-8"))
    ex = json.loads(src["exploratory"].read_text(encoding="utf-8"))
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
                         "font.size": 7, "pdf.fonttype": 42, "ps.fonttype": 42, "axes.linewidth": 0.6})
    mcs = json.loads(src["model confidence set"].read_text(encoding="utf-8"))
    f1(pd.read_csv(src["test scores"]), mcs, inputs)
    f2(inf, ex, inputs)
    f3(pd.read_csv(src["transfer scores"]), inputs)
    s1(json.loads(src["metric robustness"].read_text(encoding="utf-8")), inputs)
    graphical_abstract(pd.read_csv(src["test scores"]), mcs, pd.read_csv(src["transfer scores"]), inputs)
    print(f"figures written to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
