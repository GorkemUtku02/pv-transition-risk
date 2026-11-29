"""Figure of the data and the regime labels (decision 16, 29 Nov 2026): three days of the DKASC TRAINING split.
Usage: python scripts/make_data_figure.py   ->  results/paper/figures/F0_regimes_example.png and .pdf (+ records)

Only the training split is shown, so no validation or test value enters the figure. The days are chosen by a rule
fixed before the figure was drawn (decision 16): the three consecutive training days with the largest number of
daytime forecast origins whose 1-h transition label is 1 (the earliest such window if several tie). Panels: (a) power
and the causal clear-sky envelope, both per unit of capacity; (b) the 60-min standard deviation of the clear-sky index
with the two DKASC thresholds and the regime as a shaded band; (c) the origins whose regime 1 h later differs (the 1-h
transition windows). Static figure for print, 190 mm wide, Arial-like font, no title inside the figure; one column per day, night left out."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import inputs_for, load_protocol  # noqa: E402

from pvtr import config, regimes  # noqa: E402
from pvtr.provenance import ROOT, write_manifest  # noqa: E402

OUT = ROOT / "results" / "paper" / "figures"
NAME = "F0_regimes_example"
MM = 1 / 25.4
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
REGIME_FILL = {0: "#ffffff", 1: "#b6d5f8", 2: "#519ced"}   # one hue, light -> dark (sequential)
REGIME_NAME = {0: "stable", 1: "variable", 2: "highly variable"}
N_DAYS = 3


def busiest_window(label: pd.Series, split: pd.Series, n_days: int = N_DAYS) -> pd.Timestamp:
    """First day of the n consecutive training days with the most origins labelled 1 (earliest on ties)."""
    per_day = label.where(split == "train").eq(1).groupby(label.index.normalize()).sum()
    train_days = split.eq("train").groupby(split.index.normalize()).all()
    per_day = per_day[train_days.reindex(per_day.index, fill_value=False)]
    days = per_day.index
    best, best_n = None, -1
    for i in range(len(days) - n_days + 1):
        w = days[i:i + n_days]
        if (w[-1] - w[0]).days != n_days - 1:
            continue
        n = int(per_day.iloc[i:i + n_days].sum())
        if n > best_n:
            best, best_n = w[0], n
    if best is None:
        raise SystemExit("no window of consecutive training days")
    return best


def main() -> int:
    df = load_protocol("dkasc", "dkasc-locked")
    cap = float(df.attrs["capacity"])
    lo, hi = float(df.attrs["lo"]), float(df.attrs["hi"])
    h = config.RISK_HORIZONS["1 h"]
    lab = regimes.transition_label(df["regime"], h)
    start = busiest_window(lab, df["split"])
    sel = (df.index >= start) & (df.index < start + pd.Timedelta(days=N_DAYS))
    d, lab = df[sel], lab[sel]
    if not d["split"].eq("train").all():
        raise SystemExit("the window leaves the training split")
    on = lab.eq(1) & (d["Pcs"] / cap > 0.02)

    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
                         "font.size": 7, "pdf.fonttype": 42, "ps.fonttype": 42, "axes.linewidth": 0.6})
    from matplotlib.patches import Patch
    fig, axes = plt.subplots(3, N_DAYS, figsize=(190 * MM, 100 * MM), sharey="row", sharex="col",
                             gridspec_kw={"height_ratios": [2.0, 1.6, 0.45]})
    for col in range(N_DAYS):
        d0 = start + pd.Timedelta(days=col)
        m = (d.index >= d0) & (d.index < d0 + pd.Timedelta(days=1))
        dd, ll = d[m], lab[m]
        day = (dd["Pcs"] / cap > 0.02).to_numpy()
        x = dd.index
        a, b, c = axes[0][col], axes[1][col], axes[2][col]
        a.plot(x, dd["Pcs"] / cap, color=TEXT2, linewidth=0.8, linestyle=(0, (3, 2)), label="clear-sky envelope")
        a.plot(x, dd["P_pu"], color="#257de0", linewidth=0.9, label="power")
        reg = dd["regime"].where(day)
        for r, fill in REGIME_FILL.items():
            if r:
                b.fill_between(x, 0, 1, where=(reg == r).to_numpy(), color=fill, step="post", linewidth=0,
                               transform=b.get_xaxis_transform())
        b.plot(x, dd["std_k"].where(day), color=TEXT, linewidth=0.7)
        for v in (lo, hi):
            b.axhline(v, color=TEXT2, linewidth=0.6, linestyle=(0, (1, 1.5)))
        b.set_yscale("log")
        b.set_ylim(2e-3, 0.6)
        on_d = (ll.eq(1).to_numpy() & day)
        c.vlines(x[on_d], 0, 1, color="#f47230", linewidth=0.7)
        c.set_yticks([])
        t = x[day]
        for ax in (a, b, c):
            ax.set_xlim(t.min() - pd.Timedelta(minutes=30), t.max() + pd.Timedelta(minutes=30))
            ax.grid(axis="x", color=GRID, linewidth=0.6)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            for side in ("bottom", "left"):
                ax.spines[side].set_color(TEXT2)
            ax.tick_params(colors=TEXT2, labelsize=6.5, width=0.6, length=2)
        a.set_title(d0.strftime("%-d %B %Y"), color=TEXT, fontsize=7.5, loc="left")
        c.xaxis.set_major_locator(matplotlib.dates.HourLocator(byhour=range(6, 21, 3)))
        c.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%H:%M"))
        if col:
            for ax in (a, b):
                ax.tick_params(labelleft=False)
    axes[0][0].set_ylabel("per unit of capacity", color=TEXT2, fontsize=7)
    axes[1][0].set_ylabel("60-min std of $k$", color=TEXT2, fontsize=7)
    axes[2][0].set_ylabel("1-h\ntransition", color=TEXT2, fontsize=6.5, rotation=0, ha="right", va="center")
    for row, k in enumerate("abc"):
        axes[row][0].text(-0.28, 1.0, f"({k})", transform=axes[row][0].transAxes, fontsize=7.5, color=TEXT,
                          va="top")
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color="#257de0", linewidth=0.9, label="power"),
               Line2D([], [], color=TEXT2, linewidth=0.8, linestyle=(0, (3, 2)), label="clear-sky envelope"),
               Line2D([], [], color=TEXT, linewidth=0.7, label="60-min std of clear-sky index $k$"),
               Line2D([], [], color=TEXT2, linewidth=0.6, linestyle=(0, (1, 1.5)), label="regime thresholds"),
               Patch(facecolor=REGIME_FILL[1], label="variable"), Patch(facecolor=REGIME_FILL[2],
                                                                       label="highly variable"),
               Line2D([], [], color="#f47230", linewidth=0.8, label="origin of a 1-h transition window")]
    fig.tight_layout(rect=(0.025, 0.1, 1, 1), h_pad=0.3, w_pad=0.6)
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=6.5, bbox_to_anchor=(0.5, 0.0),
               handlelength=1.8, columnspacing=1.2)
    OUT.mkdir(parents=True, exist_ok=True)
    inputs = list(inputs_for(["dkasc"], "dkasc-locked"))
    for ext in ("png", "pdf"):
        path = OUT / f"{NAME}.{ext}"
        fig.savefig(path, dpi=600 if ext == "png" else None)
        write_manifest(path, inputs, {"figure": NAME, "first day": str(start.date()), "days": N_DAYS,
                                      "rule": "three consecutive training days with the most 1-h transition origins"})
    plt.close(fig)
    n_on = int(on.sum())
    print(f"{NAME}: {start.date()} + {N_DAYS - 1} days, {n_on} daytime origins with a 1-h transition")
    return 0


if __name__ == "__main__":
    sys.exit(main())
