"""One function turns a loaded frame into the modelling frame. Everything that is fitted (capacity proxy,
percentile thresholds) uses the training split only."""
import pandas as pd

from . import clearsky, config, regimes
from .split import chronological_split


def train_capacity(P: pd.Series, split: pd.Series, q: float = 0.999) -> float:
    """Capacity proxy when the nominal value is unknown: high quantile of TRAINING power only."""
    v = P[split == "train"].dropna()
    if v.empty:
        raise ValueError("no training power values")
    return float(v.quantile(q))


def prepare(df: pd.DataFrame, capacity=None, threshold_mode: str = "absolute") -> pd.DataFrame:
    """Adds split, Pcs, day, k, P_pu, std_k, regime. capacity=None -> train_capacity()."""
    out = df.copy()
    out["split"] = chronological_split(out.index)
    cap = float(capacity) if capacity is not None else train_capacity(out["P"], out["split"])
    out["Pcs"] = clearsky.envelope(out["P"])
    out["day"] = (out["Pcs"] > config.DAY_FRACTION * cap) & out["TSI"].notna()
    out["k"] = (out["P"] / out["Pcs"]).where(out["day"]).clip(0, 1.5)
    out["P_pu"] = out["P"] / cap
    out["std_k"] = regimes.variability(out["k"])
    lo, hi = regimes.thresholds(out["std_k"], out["day"], out["split"], threshold_mode)
    raw = regimes.raw_regime(out["std_k"], lo, hi, out["day"])
    out["regime"] = regimes.sticky(raw).where(out["day"])
    out.attrs.update(capacity=cap, lo=lo, hi=hi, threshold_mode=threshold_mode)
    return out
