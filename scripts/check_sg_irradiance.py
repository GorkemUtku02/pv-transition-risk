"""Data check behind decision 10's irradiance choice (inspection 20, Y1, Y2, E3): what the irradiance columns of the
State Grid files look like, next to DKASC's GHI and DHI. Writes results/data_checks/sg_irradiance.json (+ record).
Usage: python scripts/check_sg_irradiance.py

Source of the column definitions: Chen & Xu (2022), Scientific Data 9:577 (the State Grid data descriptor), Table 2:
"Total solar irradiance" (TSI) is solar power over all wavelengths per square metre, with no plane of measurement
given; "Global horizontal irradiance" is the shortwave radiation on a horizontal surface. Its Table 5 lists the mean
and maximum of each column; the numbers computed here from the files are put next to them.

For each State Grid file used (sites 1, 2, 6): every irradiance column after the missing-value codes (<= -90) are
removed; the mean and maximum over all rows; the clock hour with the highest mean TSI and the means of the three
columns in that hour; on daytime rows (TSI > 50 W/m2) the median ratio of the GHI-labelled column to TSI on the
brightest and on the dullest quarter of days. A day's brightness is its daytime TSI sum over the largest daytime
sum within 15 days either side; it is not a cloudiness measure and does not fully remove the season (inspection 21,
Y2), so the ratios are descriptive only. DKASC (training split only):
the same for GHI and DHI. No power value is read and nothing here is used by a model; the file documents the data
behind the choice already written in decision 10."""
import json
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import inputs_for, load_protocol  # noqa: E402

from pvtr.data import find_state_grid  # noqa: E402
from pvtr.provenance import ROOT, write_manifest  # noqa: E402

OUT = ROOT / "results" / "data_checks" / "sg_irradiance.json"
SITES = (1, 2, 6)
DAYTIME = 50.0  # W/m2
# Chen & Xu (2022), Table 5: mean and maximum (W/m2)
DESCRIPTOR = {1: {"TSI": (266.4, 1359.0), "DNI": (93.3, 980.0), "GHI-labelled": (67.7, 989.0)},
              2: {"TSI": (169.6, 1041.9), "DNI": (122.4, 751.8), "GHI-labelled": (78.3, 561.8)},
              6: {"TSI": (244.1, 1365.4), "DNI": (216.0, 1179.8), "GHI-labelled": (54.1, 296.2)}}
PATTERNS = {"TSI": r"total solar", "DNI": r"direct normal", "GHI-labelled": r"global hori"}  # site 2: "horicontal"


def r1(x):
    return None if pd.isna(x) else round(float(x), 1)


def describe(cols: dict, main: str, other: str) -> dict:
    """cols: {name: series on one time index}; main: the global column, other: the column whose ratio to it is
    taken."""
    g = cols[main]
    hour = int(g.groupby(g.index.hour).mean().idxmax())
    at = g.index.hour == hour
    day = g > DAYTIME
    dsum = g.where(day).resample("D").sum()
    dsum = dsum[dsum > 0]
    clear = dsum / dsum.rolling(31, center=True, min_periods=1).max()  # brightness (see the docstring)
    q1, q3 = clear.quantile([0.25, 0.75])
    per_row = pd.Series(g.index.normalize(), index=g.index).map(clear)
    ratio = (cols[other] / g).where(day)
    return {"mean, max": {k: [r1(v.mean()), r1(v.max())] for k, v in cols.items()},
            "hour of highest mean": hour,
            "mean in that hour": {k: r1(v[at].mean()) for k, v in cols.items()},
            f"median {other} / {main}, daytime rows": {"brightest quarter of days": round(float(ratio[per_row >= q3]
                                                                                                .median()), 3),
                                                      "dullest quarter of days": round(float(ratio[per_row <= q1]
                                                                                             .median()), 3)},
            f"share of daytime rows with {other} > {main} + 5": round(float((cols[other] > g + 5)[day].mean()), 4)}


def main() -> int:
    out = {"source of the definitions": "Chen & Xu (2022), Scientific Data 9:577, Tables 2 and 5",
           "power read": False, "State Grid": {}}
    for site in SITES:
        path = find_state_grid(site)
        raw = pd.read_excel(path)
        raw.columns = [str(c).strip() for c in raw.columns]
        tcol = next(c for c in raw.columns if c.lower().startswith("time"))
        raw[tcol] = pd.to_datetime(raw[tcol], errors="coerce")
        raw = raw.dropna(subset=[tcol]).set_index(tcol).sort_index()
        raw = raw[~raw.index.duplicated(keep="first")]
        cols, names = {}, {}
        for k, pat in PATTERNS.items():
            hits = [c for c in raw.columns if re.search(pat, c, re.I)]
            if len(hits) != 1:
                raise SystemExit(f"site {site}: {len(hits)} columns match {pat!r}")
            names[k] = hits[0]
            v = pd.to_numeric(raw[hits[0]], errors="coerce")
            cols[k] = v.mask(v <= -90)
        d = describe(cols, "TSI", "GHI-labelled")
        out["State Grid"][f"sg{site}"] = {"file": path.name, "columns": names, **d,
                                          "descriptor mean, max": {k: list(v) for k, v in DESCRIPTOR[site].items()}}
    df = load_protocol("dkasc", "dkasc-locked")
    tr = df[df["split"] == "train"]
    out["DKASC (training split)"] = describe({"GHI": tr["TSI"], "DHI": tr["DHI"]}, "GHI", "DHI")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("provenance:", write_manifest(OUT, inputs_for([f"sg{s}" for s in SITES], "dkasc-locked"),
                                        {"daytime threshold W/m2": DAYTIME}))
    for ds, v in out["State Grid"].items():
        print(ds, "mean, max:", v["mean, max"], "| descriptor:", v["descriptor mean, max"])
        print("   ", "hour", v["hour of highest mean"], v["mean in that hour"],
              v["median GHI-labelled / TSI, daytime rows"])
    v = out["DKASC (training split)"]
    print("dkasc", "hour", v["hour of highest mean"], v["mean in that hour"], v["median DHI / GHI, daytime rows"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
