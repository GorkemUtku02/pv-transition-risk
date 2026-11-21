"""Counts behind the README sentences on the feasibility results: in how many cells (dataset x horizon x
threshold setting) the full past-only model beats the naive one, per metric.
Usage: python scripts/summarize_feasibility.py"""
from pathlib import Path

import pandas as pd

RESULTS = Path(__file__).resolve().parents[1] / "results"
HIGHER = ["ROC-AUC", "PR-AUC", "Brier skill %", "log-loss skill %", "MCC", "F1", "balanced accuracy"]
LOWER = ["ECE"]


def col(metric, tag):
    return metric.replace(" %", f" {tag} %") if metric.endswith(" %") else f"{metric} {tag}"


for f in sorted(RESULTS.glob("feasibility_*.csv")):
    d = pd.read_csv(f)
    wins = {m: int((d[col(m, "full")] > d[col(m, "naive")]).sum()) for m in HIGHER}
    wins.update({m: int((d[col(m, "full")] < d[col(m, "naive")]).sum()) for m in LOWER})
    print(f"{f.name}: {len(d)} cells; full beats naive on " + ", ".join(f"{m} {w}/{len(d)}" for m, w in wins.items()))
    lost = d[d[col("MCC", "full")] <= d[col("MCC", "naive")]]
    for _, r in lost.iterrows():
        print(f"   MCC not better: {r.dataset} {r.horizon} {r.thresholds} "
              f"({r[col('MCC', 'full')]:.3f} vs {r[col('MCC', 'naive')]:.3f})")
