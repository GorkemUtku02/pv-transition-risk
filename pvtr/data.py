"""Loaders. Both return a regular 15-min frame over whole days with columns P, TSI, T, RH (+ DHI for DKASC).
Physically impossible values become NaN; gaps are NOT filled (no interpolation, which would use future values)."""
import re
from pathlib import Path

import numpy as np
import pandas as pd

from . import config


def _whole_days(df: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    full = pd.date_range(pd.Timestamp(start), pd.Timestamp(end) + pd.Timedelta("23:45:00"), freq="15min")
    return df.reindex(full)


def load_dkasc(data_dir=None, array: str = config.DKASC_ARRAY, years=(2019, 2020)) -> pd.DataFrame:
    """DKASC Alice Springs from the column cut made by scripts/make_dkasc_cut.py (5-min -> 15-min mean,
    a 15-min value needs at least 2 of its 3 five-minute readings). P in kW."""
    d = Path(data_dir) if data_dir else config.data_dir()
    frames = [pd.read_csv(d / f"dkasc_kesit_{y}.csv.gz") for y in years]
    df = pd.concat(frames)
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp"]).set_index("timestamp").sort_index()
    df = df[~df.index.duplicated(keep="first")]
    df = df.loc[f"{years[0]}-01-01":f"{years[-1]}-12-31"]
    if array not in df.columns:
        raise KeyError(f"array column {array!r} not in file")
    ws = config.DKASC_WEATHER
    out = pd.DataFrame(index=df.index)
    out["P"] = df[array].clip(lower=0)
    out["TSI"] = df[ws + "Global_Horizontal_Radiation"].where(lambda s: s.between(-10, 1500)).clip(lower=0)
    out["DHI"] = df[ws + "Diffuse_Horizontal_Radiation"].where(lambda s: s.between(-10, 1000)).clip(lower=0)
    out["T"] = df[ws + "Weather_Temperature_Celsius"].where(lambda s: s.between(-10, 50))
    out["RH"] = df[ws + "Weather_Relative_Humidity"].where(lambda s: s.between(0, 105)).clip(upper=100)
    g = out.resample("15min")
    out = g.mean().where(g.count() >= 2)
    return _whole_days(out, f"{years[0]}-01-01", f"{years[-1]}-12-31")


def state_grid_capacity(path) -> float:
    m = re.search(r"capacity-(\d+(?:\.\d+)?)MW", str(path))
    if not m:
        raise ValueError(f"no nominal capacity in file name: {path}")
    return float(m.group(1))


def find_state_grid(site: int, sg_dir=None) -> Path:
    d = Path(sg_dir) if sg_dir else config.sg_dir()
    hits = sorted(d.glob(f"Solar station site {site} (*.xlsx"))
    if len(hits) != 1:
        raise FileNotFoundError(f"expected one file for site {site} in {d}, found {len(hits)}")
    return hits[0]


def load_state_grid(site: int, sg_dir=None):
    """State Grid (Chen & Xu 2022) solar station. P in MW. Returns (frame, nominal capacity in MW).
    Works with the original files and the processed ones (the processed files have no humidity column)."""
    path = find_state_grid(site, sg_dir)
    raw = pd.read_excel(path)
    raw.columns = [str(c).strip() for c in raw.columns]
    tcol = next(c for c in raw.columns if c.lower().startswith("time"))
    raw[tcol] = pd.to_datetime(raw[tcol], errors="coerce")
    raw = raw.dropna(subset=[tcol]).set_index(tcol).sort_index()
    raw = raw[~raw.index.duplicated(keep="first")]

    def pick(pattern):
        cols = [c for c in raw.columns if re.search(pattern, c, re.I)]
        return pd.to_numeric(raw[cols[0]], errors="coerce") if cols else pd.Series(np.nan, index=raw.index)

    out = pd.DataFrame(index=raw.index)
    out["P"] = pick(r"^power")
    out["TSI"] = pick(r"total solar")
    out["T"] = pick(r"air temp")
    out["RH"] = pick(r"humid")
    out = out.mask(out <= -90)  # missing-value codes
    out["TSI"] = out["TSI"].where(out["TSI"].between(-10, 1500)).clip(lower=0)
    out["P"] = out["P"].clip(lower=0)
    start, end = out.index.min().normalize(), out.index.max().normalize()
    return _whole_days(out, str(start.date()), str(end.date())), state_grid_capacity(path)
