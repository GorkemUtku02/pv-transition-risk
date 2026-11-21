"""Model inputs. Every column at row t uses values at t or earlier, except `pcs_future`, which is the
clear-sky envelope at t+h: the envelope of a day is built from previous days only, so it is known at t
whenever t and t+h fall on the same day. That holds for every daytime target with h <= 4 h (a target on
the next day is before sunrise), and models are trained and scored on daytime targets only."""
import numpy as np
import pandas as pd

from . import config


def _slot(index, shift=0):
    s = (index.hour * 4 + index.minute // 15 + shift) % config.SLOTS_PER_DAY
    return 2 * np.pi * np.asarray(s) / config.SLOTS_PER_DAY


def forecast_features(df: pd.DataFrame, h: int, nlags: int = 8) -> pd.DataFrame:
    X = pd.DataFrame(index=df.index)
    for lag in range(nlags):
        X[f"p_lag{lag}"] = df["P_pu"].shift(lag)
    for lag in range(4):
        X[f"tsi_lag{lag}"] = df["TSI"].shift(lag)
    X["T"] = df["T"]
    X["RH"] = df["RH"]
    a = _slot(df.index, h)
    X["target_sin"], X["target_cos"] = np.sin(a), np.cos(a)
    X["pcs_future"] = df["Pcs"].shift(-h) / df.attrs["capacity"]
    return X


def risk_features(df: pd.DataFrame) -> pd.DataFrame:
    """Past-only inputs for predicting a regime transition."""
    X = pd.DataFrame(index=df.index)
    k, tsi, r = df["k"], df["TSI"], df["regime"]
    for lag in range(8):
        X[f"k_lag{lag}"] = k.shift(lag)
    for lag in range(4):
        X[f"tsi_lag{lag}"] = tsi.shift(lag)
    X["dtsi1"], X["dtsi4"] = tsi.diff(1), tsi.diff(4)
    X["dp1"], X["dp4"] = df["P_pu"].diff(1), df["P_pu"].diff(4)
    for w in (2, 4, 8, 16):
        X[f"kstd{w}"] = k.rolling(w, min_periods=2).std()
        m = tsi.rolling(w, min_periods=2).mean()
        X[f"tsicv{w}"] = (tsi.rolling(w, min_periods=2).std() / m).where(m > 20)
    X["std_k"] = df["std_k"]
    X["regime"] = r
    for lag in range(1, 5):
        X[f"regime_lag{lag}"] = r.shift(lag)
    X["changes_last4"] = (r != r.shift(1)).astype(float).where(r.notna()).rolling(4, min_periods=1).sum()
    X["T"], X["RH"] = df["T"], df["RH"]
    a = _slot(df.index)
    X["sin"], X["cos"] = np.sin(a), np.cos(a)
    doy = 2 * np.pi * df.index.dayofyear.to_numpy() / 365.25
    X["doy_sin"], X["doy_cos"] = np.sin(doy), np.cos(doy)
    return X
