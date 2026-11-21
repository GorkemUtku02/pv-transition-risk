"""The two experiments reported in results/: transition feasibility and forecasting baselines."""
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

from . import config, features, metrics, models, regimes


def _masks(df):
    return tuple(df["split"] == s for s in ("train", "val", "test"))


def within_split(df: pd.DataFrame, h: int) -> pd.Series:
    """True where t and t+h are in the same split, so no target crosses a train/val/test boundary."""
    return df["split"].shift(-h) == df["split"]


def transition_target(df: pd.DataFrame, h: int) -> pd.Series:
    return regimes.transition_label(df["regime"], h).where(within_split(df, h))


def power_target(df: pd.DataFrame, h: int) -> pd.Series:
    """Capacity-normalised power at t+h, kept only where origin and target are daytime, the origin has a
    clear-sky index and both times are in the same split."""
    target_day = df["day"].shift(-h, fill_value=False)
    usable = df["day"] & target_day & df["k"].notna() & df["P_pu"].notna() & within_split(df, h)
    return df["P_pu"].shift(-h).where(usable)


def run_feasibility(df: pd.DataFrame, name: str, horizons=None, **model_params) -> pd.DataFrame:
    """Can a regime change between t and t+h be predicted from past data? Full past-only model vs a naive
    model that knows only the current regime and time of day. Scored on the test split."""
    horizons = horizons or config.RISK_HORIZONS
    tr, va, te = _masks(df)
    X = features.risk_features(df)
    Xn = X[["regime", "sin", "cos"]]
    rows = []
    for hn, h in horizons.items():
        y = transition_target(df, h)
        pf = models.fit_predict_proba(X, y, tr, va, te, **model_params)
        pn = models.fit_predict_proba(Xn, y, tr, va, te, **model_params)
        yt = y[pf.index]
        if yt.nunique() < 2:
            raise ValueError(f"{name} {hn}: test labels contain one class only")
        base = float(y[tr].mean())
        b_ref = brier_score_loss(yt, np.full(len(yt), base))
        rows.append({"dataset": name, "horizon": hn, "n test": int(len(yt)),
                     "change rate test %": 100 * float(yt.mean()), "base rate train %": 100 * base,
                     "ROC-AUC full": roc_auc_score(yt, pf), "ROC-AUC naive": roc_auc_score(yt, pn),
                     "PR-AUC full": average_precision_score(yt, pf), "PR-AUC naive": average_precision_score(yt, pn),
                     "Brier skill full %": 100 * (1 - brier_score_loss(yt, pf) / b_ref),
                     "Brier skill naive %": 100 * (1 - brier_score_loss(yt, pn) / b_ref)})
    return pd.DataFrame(rows)


def run_baselines(df: pd.DataFrame, name: str, horizons=None, **model_params) -> pd.DataFrame:
    """Persistence, smart persistence (clear-sky index) and LightGBM on capacity-normalised power.
    Train, validation and test rows all need a daytime origin and a daytime target in the same split.
    Every model is scored on the same rows: those where all predictions are finite."""
    horizons = horizons or config.HORIZONS
    cap = df.attrs["capacity"]
    tr, va, te = _masks(df)
    rows = []
    for hn, h in horizons.items():
        y = power_target(df, h)
        preds = {"persistence": df["P_pu"],
                 "smart persistence": df["k"] * df["Pcs"].shift(-h) / cap}
        X = features.forecast_features(df, h)
        preds["LightGBM"] = models.fit_predict_regressor(X, y, tr, va, te, **model_params).clip(lower=0)
        finite = pd.concat(preds.values(), axis=1).notna().all(axis=1)
        evalm = te & y.notna() & finite  # one common set of rows for every model
        r0, rh = df["regime"], df["regime"].shift(-h)
        both = r0.notna() & rh.notna()
        subsets = {"all daytime": evalm,
                   "stable at origin": evalm & (r0 == 0),
                   "variable at origin": evalm & (r0 == 1),
                   "highly variable at origin": evalm & (r0 == 2),
                   "transition window": evalm & both & (rh != r0),
                   "no transition": evalm & both & (rh == r0)}
        for sn, m in subsets.items():
            idx = m[m].index
            if len(idx) < 2:
                continue
            for mn, p in preds.items():
                rows.append({"dataset": name, "horizon": hn, "subset": sn, "n": int(len(idx)), "model": mn,
                             **metrics.evaluate(y[idx], p.reindex(idx), preds["smart persistence"][idx])})
    return pd.DataFrame(rows)
