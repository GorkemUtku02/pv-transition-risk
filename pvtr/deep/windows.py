"""Inputs and targets for the deep forecasters.

For each origin t the model sees a 24-hour window of past values (96 steps, t-95 .. t, the same window for every
model) and a short 'known future' vector, and predicts capacity-normalised power at t+15 min, t+1 h and t+4 h.

* Window inputs use values at t or earlier only. They are scaled with fixed physical constants, so no statistic is
  fitted on any split. Missing values become 0; a flag marks missing power, and the 'day' column marks daytime.
* Known future: the clear-sky envelope and the time of day at each target time. The envelope of a day is built from
  previous days only, so it is known at t whenever t and t+h are on the same day (see pvtr/features.py).
* Targets are pvtr.experiments.power_target, the same rows the LightGBM baseline is trained and scored on: daytime
  origin and target, origin with a clear-sky index, origin and target in the same split.
* Windows may reach back into an earlier split (past inputs only); targets never cross a split boundary.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .. import config
from ..experiments import power_target, transition_target

INPUT_STEPS = 96  # 24 h at 15 min, fixed before any deep result (docs/teklif.md, TRG-Net)
HORIZON_NAMES = tuple(config.HORIZONS)
HORIZON_STEPS = tuple(config.HORIZONS.values())


def _angles(index, shift=0):
    slot = (index.hour * 4 + index.minute // 15 + shift) % config.SLOTS_PER_DAY
    tod = 2 * np.pi * np.asarray(slot) / config.SLOTS_PER_DAY
    doy = 2 * np.pi * np.asarray(index.dayofyear) / 365.25
    return tod, doy


def step_inputs(df: pd.DataFrame) -> pd.DataFrame:
    """One row per time step. Power is the LAST column: TimeXer reads the last column as its target series."""
    cap = df.attrs["capacity"]
    X = pd.DataFrame(index=df.index)
    X["ghi"] = df["TSI"] / 1000.0
    if "DHI" in df:
        X["dhi"] = df["DHI"] / 1000.0
    X["temp"] = (df["T"] - 20.0) / 15.0
    X["rh"] = df["RH"] / 100.0
    X["k"] = df["k"]
    X["pcs"] = df["Pcs"] / cap
    X["day"] = df["day"].astype(float)
    tod, doy = _angles(df.index)
    X["tod_sin"], X["tod_cos"] = np.sin(tod), np.cos(tod)
    X["doy_sin"], X["doy_cos"] = np.sin(doy), np.cos(doy)
    X["p_missing"] = df["P_pu"].isna().astype(float)
    X["p"] = df["P_pu"]
    return X.fillna(0.0)


def known_future(df: pd.DataFrame) -> pd.DataFrame:
    """Clear-sky envelope (per unit) and time of day at t+h for each horizon."""
    cap = df.attrs["capacity"]
    Z = pd.DataFrame(index=df.index)
    for name, h in config.HORIZONS.items():
        tod, _ = _angles(df.index, h)
        Z[f"pcs {name}"] = df["Pcs"].shift(-h) / cap
        Z[f"tod_sin {name}"], Z[f"tod_cos {name}"] = np.sin(tod), np.cos(tod)
    return Z.fillna(0.0)


@dataclass
class WindowData:
    """Everything as numpy arrays on the full time axis; a sample is an origin row index."""
    frame: np.ndarray  # (T, F) step inputs
    future: np.ndarray  # (T, 3 * len(horizons)) known future
    target: np.ndarray  # (T, H) power at t+h in per unit, NaN where not usable
    transition: np.ndarray  # (T, H) 1 if the regime at t+h differs from t, 0 if not, NaN if unknown
    split: np.ndarray  # (T,) 'train' / 'val' / 'test'
    index: pd.DatetimeIndex
    columns: tuple
    capacity: float

    def origins(self, split: str) -> np.ndarray:
        """Origins in a split with a full input window and at least one usable target."""
        ok = (self.split == split) & np.isfinite(self.target).any(axis=1)
        ok[: INPUT_STEPS - 1] = False
        return np.flatnonzero(ok)


def build(df: pd.DataFrame) -> WindowData:
    """df: output of pvtr.prepare.prepare (whole days, 15 min, with split, regime and capacity)."""
    X = step_inputs(df)
    target = np.column_stack([power_target(df, h).to_numpy(dtype=float) for h in HORIZON_STEPS])
    trans = np.column_stack([transition_target(df, h).to_numpy(dtype=float) for h in HORIZON_STEPS])
    return WindowData(frame=X.to_numpy(dtype=np.float32), future=known_future(df).to_numpy(dtype=np.float32),
                      target=target.astype(np.float32), transition=trans.astype(np.float32),
                      split=df["split"].to_numpy(), index=df.index, columns=tuple(X.columns),
                      capacity=float(df.attrs["capacity"]))


def window_offsets() -> np.ndarray:
    """Row offsets of one input window relative to its origin: -95 .. 0."""
    return np.arange(-(INPUT_STEPS - 1), 1)
