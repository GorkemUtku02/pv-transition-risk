"""Figures for the paper, read from the result files only (nothing is computed again, nothing is chosen).
Usage: python scripts/make_paper_figures.py   ->  results/paper/figures/*.png and *.pdf (+ records)

F1  DKASC test: transition-window nRMSE % (mean of the per-seed values) of every forecaster, 1 h and 4 h (dot plot,
    sorted; the models in the 90% model confidence set highlighted, decision 14) - results/test_scores.csv,
    results/exploratory_mcs.json.
F2  DKASC test: TRG-Net minus each model it was compared with, with the 95% day-bootstrap interval (decision 9) and
    the exploratory comparisons beside them, marked - results/test_inference.json, results/exploratory_test.json.
    (The exploratory "best single model" is left out of F2 when it is the planned strongest rival: same pair.)
F3  Transfer: transition-window nRMSE % (mean of the per-seed values) per station and horizon for the transferred
    models, with Chronos-2 and smart persistence marked as references (small multiples) - results/transfer_scores.csv.
Static figures for print: light surface, one highlight hue, labels name every mark (identity is never colour alone)."""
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
HIGHLIGHT = "#257de0"   # categorical slot 1 (blue): F1 models in the model confidence set; F2 TRG-Net
SECOND = "#f47230"      # slot 2 (orange): the comparator / the model a difference is taken against
NEUTRAL = "#9a9a9a"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
NAMES = {"trgnet-l0.1": "TRG-Net", "trgnet-l0": "TRG-Net, no BCE", "trgnet-oracle-l0.1": "TRG-Net, Oracle gate",
         "xlstm": "xLSTM", "mamba": "Mamba", "timexer": "TimeXer", "patchtst": "PatchTST",
         "itransformer": "iTransformer",
         "cnn_bilstm_att": "CNN-BiLSTM-Att", "tcn_bilstm": "TCN-BiLSTM", "dlinear": "DLinear",
         "xlstm+mamba": "xLSTM+Mamba (avg)", "xlstm+timexer": "xLSTM+TimeXer (avg)",
         "mamba+timexer": "Mamba+TimeXer (avg)", "static ensemble": "Static ensemble"}


def label(m: str) -> str:
    if m.startswith("trgnet-") and m not in NAMES:
        body = m.removeprefix("trgnet-")
        pair, lam = body.rsplit("-l", 1)
        return f"TRG-Net {pair.replace('xlstm', 'xLSTM').replace('mamba', 'Mamba').replace('timexer', 'TimeXer')}" \
               f"{', no BCE' if lam == '0' else ''}"
    return NAMES.get(m, m)


def style(ax):
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(TEXT2)
    ax.tick_params(colors=TEXT2, labelsize=8, length=0)


def save(fig, name, inputs):
    for ext in ("png", "pdf"):
        path = OUT / f"{name}.{ext}"
        fig.savefig(path, dpi=200 if ext == "png" else None, bbox_inches="tight")
        write_manifest(path, inputs, {"figure": name})
    plt.close(fig)


def f1(scores, mcsj, inputs):
    """Every forecaster of the model confidence set analysis (decision 14); blue: in the set at alpha 0.10 (days).
    Persistence is left out for the scale (it is far behind), the Oracle because it is not a forecaster."""
    s = per_seed_mean(scores)
    s = s[(s["subset"] == "transition window") & s["model"].isin(mcsj["models"]) & (s["model"] != "persistence")]
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 7.2), sharey=False)
    for ax, hn in zip(axes, HZ):
        v = s[s["horizon"] == hn].set_index("model")["nRMSE %"].sort_values(ascending=False)
        inside = set(mcsj["horizons"][hn]["days"]["in the MCS"])
        colors = [HIGHLIGHT if m in inside else NEUTRAL for m in v.index]
        ax.hlines(range(len(v)), v.min() - 0.3, v.values, color=GRID, linewidth=1)
        ax.scatter(v.values, range(len(v)), s=36, color=colors, zorder=3, edgecolors="white", linewidths=1)
        ax.set_yticks(range(len(v)), [label(m) for m in v.index])
        for t, m in zip(ax.get_yticklabels(), v.index):
            t.set_color(TEXT if m in inside else TEXT2)
        ax.set_xlabel("nRMSE (% of capacity), transition windows", color=TEXT2, fontsize=8)
        ax.set_title(f"{hn} ahead", color=TEXT, fontsize=10, loc="left")
        style(ax)
    fig.suptitle("DKASC test split: transition-window nRMSE (mean of the per-seed values); "
                 "blue: in the 90% model confidence set", color=TEXT, fontsize=11, x=0.02, ha="left")
    fig.tight_layout()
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
                rows.append((hn, name, r["superiority"], "exploratory"))
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, hn in zip(axes, HZ):
        rs = [r for r in rows if r[0] == hn]
        for i, (_, name, s, kind) in enumerate(rs):
            lo, hi = s["difference 95% interval"]
            c = HIGHLIGHT if kind == "planned" else NEUTRAL
            ax.hlines(i, lo, hi, color=c, linewidth=2)
            ax.scatter([s["difference"]], [i], s=34, color=c, zorder=3, edgecolors="white", linewidths=1,
                       marker="o" if kind == "planned" else "D")
        ax.axvline(0, color=TEXT2, linewidth=1)
        ax.set_yticks(range(len(rs)), [f"TRG-Net {name}" + ("  [exploratory]" if kind == "exploratory" else "")
                                       for _, name, _, kind in rs])
        ax.invert_yaxis()
        ax.set_xlabel("difference in nRMSE (percentage points); < 0 means TRG-Net is better", color=TEXT2, fontsize=8)
        ax.set_title(f"{hn} ahead", color=TEXT, fontsize=10, loc="left")
        style(ax)
    fig.suptitle("DKASC test split: TRG-Net minus each model, with 95% day-bootstrap intervals "
                 "(circles planned, diamonds exploratory)", color=TEXT, fontsize=10, x=0.02, ha="left")
    fig.tight_layout()
    save(fig, "F2_dkasc_test_differences", inputs)


def f3(scores, inputs):
    s = per_seed_mean(scores)
    s = s[s["subset"] == "transition window"]
    models = ["trgnet-l0.1", "trgnet-l0", "xlstm", "mamba", "timexer", "xlstm+mamba", "mamba+timexer",
              "Chronos-2", "smart persistence"]
    stations = [("sg1-transfer", "State Grid 1"), ("sg2-transfer", "State Grid 2"), ("sg6-transfer", "State Grid 6")]
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.2), sharey=True)
    for r, hn in enumerate(HZ):
        for c, (ds, title) in enumerate(stations):
            ax = axes[r][c]
            v = s[(s["dataset"] == ds) & (s["horizon"] == hn)].set_index("model")["nRMSE %"].reindex(models)
            colors = [SECOND if m in ("Chronos-2", "smart persistence") else NEUTRAL for m in models]
            ax.hlines(range(len(models)), 0, v.values, color=GRID, linewidth=1)
            ax.scatter(v.values, range(len(models)), s=30, color=colors, zorder=3, edgecolors="white", linewidths=1)
            ax.set_yticks(range(len(models)), [label(m) for m in models])
            ax.invert_yaxis()
            ax.set_xlim(0, max(26, float(v.max()) + 1))
            ax.set_title(f"{title}, {hn} ahead", color=TEXT, fontsize=9, loc="left")
            if r == 1:
                ax.set_xlabel("nRMSE (% of capacity), transition windows", color=TEXT2, fontsize=8)
            style(ax)
    fig.suptitle("Transfer: models trained on DKASC, applied unchanged to State Grid; "
                 "Chronos-2 (zero-shot) and smart persistence for reference", color=TEXT, fontsize=10, x=0.02,
                 ha="left")
    fig.tight_layout()
    save(fig, "F3_transfer_nrmse", inputs)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    src = {"test scores": RES / "test_scores.csv", "test inference": RES / "test_inference.json",
           "transfer scores": RES / "transfer_scores.csv", "exploratory": RES / "exploratory_test.json",
           "model confidence set": RES / "exploratory_mcs.json"}
    inputs = list(src.items())
    inf = json.loads(src["test inference"].read_text(encoding="utf-8"))
    ex = json.loads(src["exploratory"].read_text(encoding="utf-8"))
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
    f1(pd.read_csv(src["test scores"]), json.loads(src["model confidence set"].read_text(encoding="utf-8")), inputs)
    f2(inf, ex, inputs)
    f3(pd.read_csv(src["transfer scores"]), inputs)
    print(f"figures written to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
