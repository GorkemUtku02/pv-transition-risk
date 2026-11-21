import numpy as np
import pandas as pd

from . import config


def variability(k: pd.Series, window: int = config.VAR_WINDOW) -> pd.Series:
    """Std of the clear-sky index over the trailing window (past values only)."""
    return k.rolling(window, min_periods=window).std()


def thresholds(std_k: pd.Series, day: pd.Series, split: pd.Series, mode: str = "absolute", values=None):
    """(low, high). 'absolute' = common fixed values (default config.ABS_THRESHOLDS, or `values`);
    'percentile' = 50th/75th percentile of daytime TRAIN values of this dataset only."""
    if mode == "absolute":
        lo, hi = values if values is not None else config.ABS_THRESHOLDS
        if not 0 <= lo < hi:
            raise ValueError("need 0 <= low < high")
        return float(lo), float(hi)
    if mode == "percentile":
        v = std_k[(split == "train") & day].dropna()
        if v.empty:
            raise ValueError("no daytime training values to compute percentiles")
        lo, hi = v.quantile([0.5, 0.75])
        return float(lo), float(hi)
    raise ValueError("mode must be 'absolute' or 'percentile'")


def raw_regime(std_k: pd.Series, lo: float, hi: float, valid: pd.Series) -> pd.Series:
    r = pd.Series(np.where(std_k <= lo, 0, np.where(std_k <= hi, 1, 2)), index=std_k.index, dtype=float)
    return r.where(valid & std_k.notna())


def sticky(raw: pd.Series, steps: int = config.STICKY_STEPS) -> pd.Series:
    """Hysteresis: switch to a new regime only after it is seen in `steps` consecutive valid steps.
    Uses past and current values only. A gap (NaN) resets the pending switch but keeps the current regime."""
    out, cur, cand, cnt = [], np.nan, np.nan, 0
    for v in raw.to_numpy(dtype=float):
        if np.isnan(v):
            out.append(np.nan)
            cand, cnt = np.nan, 0
            continue
        if np.isnan(cur):
            cur = v
        elif v != cur:
            cnt = cnt + 1 if v == cand else 1
            cand = v
            if cnt >= steps:
                cur, cand, cnt = v, np.nan, 0
        else:
            cand, cnt = np.nan, 0
        out.append(cur)
    return pd.Series(out, index=raw.index)


def transition_label(regime: pd.Series, h: int) -> pd.Series:
    """1 if the regime at t+h differs from the regime at t; NaN where either is missing. Target only."""
    future = regime.shift(-h)
    return (future != regime).astype(float).where(regime.notna() & future.notna())
