"""Combinations of the frozen experts (decision 7 in docs/kararlar.md): A (static ensemble), B1a, B1b, B2, C and
C-ramp of the ablation table in docs/teklif.md.

Everything that uses expert forecasts is learned on the validation split (the experts' training-split forecasts
would be in-sample). Validation forecasts are out-of-fold: the validation days are cut into N_FOLDS consecutive
blocks and each block is forecast by a combination learned on the other blocks (`cross_fit`). Test forecasts come
from a combination learned on the whole validation split (`fit` then `predict`), and only after the rival choice is
on file. What uses no expert forecast (B1a's threshold, B1b's logistic gate, the classifiers of C and C-ramp) is
learned on the training split alone; no validation label enters it (the classifiers stop early on the last 10% of the
training days).

Arrays below are per horizon on the learning rows: E (n, 3) expert forecasts of one seed in the order of EXPERTS,
y (n,) target, sp (n,) smart persistence, and side information per combination (see SIDE)."""
import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from . import features, metrics, models
from .experiments import transition_target, within_split

EXPERTS = ("xlstm", "mamba", "timexer")  # same order as pvtr.scoring.EXPERTS
COMBINERS = ("static ensemble", "B1a", "B1b", "B2", "C", "C-ramp")
N_FOLDS = 5
B1A_QUANTILE, B1A_MIN = 0.80, 0.02  # threshold of the 3-step ramp at the origin: max(training quantile, min)
RAMP_QUANTILE, RAMP_MIN, RAMP_P_MIN = 0.90, 0.05, 0.02  # C-ramp label (Iqbal et al. 2026)
ES_SHARE = 0.10  # last share of the training days: early stopping of the C / C-ramp classifiers
B2_PARAMS = dict(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=50, subsample=0.8,
                 subsample_freq=1, colsample_bytree=0.8, verbose=-1, n_jobs=1, deterministic=True,
                 force_row_wise=True)


# ---- side information that does not use expert forecasts -------------------------------------------------------

def folds(index: pd.DatetimeIndex, rows: np.ndarray, n: int = N_FOLDS) -> np.ndarray:
    """Fold number of each row: its day's place among n consecutive, equal blocks of the days the rows cover."""
    days = pd.DatetimeIndex(index[rows]).normalize()
    uniq = np.unique(days)
    block = {d: i for i, part in enumerate(np.array_split(uniq, n)) for d in part}
    return np.array([block[d] for d in days.values], dtype=int)


def origin_ramp(df: pd.DataFrame) -> pd.Series:
    """|P(t) - P(t-3)|: the ramp over the 3 steps (45 min) ending at the origin. Iqbal et al. use 3 steps of 5 min
    (15 min); the step count is kept, not the duration (decision 7)."""
    return (df["P_pu"] - df["P_pu"].shift(3)).abs()


def b1a_threshold(df: pd.DataFrame) -> float:
    r = origin_ramp(df)[(df["split"] == "train") & df["day"]]
    return float(max(r.quantile(B1A_QUANTILE), B1A_MIN))


def ramp_label(df: pd.DataFrame, h: int):
    """Iqbal's realized ramp label for horizon h steps, and its threshold: 1 if |P(t+h) - P(t)| >= max(90th
    percentile of the training daytime horizon ramps, 0.05); defined only for daytime origins and targets in the
    same split with P(t+h) > 0.02."""
    p, pt = df["P_pu"], df["P_pu"].shift(-h)
    ok = df["day"] & df["day"].shift(-h, fill_value=False) & p.notna() & pt.notna() & within_split(df, h)
    ok &= pt > RAMP_P_MIN
    d = (pt - p).abs()
    thr = float(max(d[ok & (df["split"] == "train")].quantile(RAMP_QUANTILE), RAMP_MIN))
    return (d >= thr).astype(float).where(ok), thr


def b1b_features(df: pd.DataFrame, h: int) -> pd.DataFrame:
    """Inputs of Iqbal's logistic gate at the origin; the target-time clear-sky envelope and time of day stand in
    for solar elevation and clear-sky irradiance, and the diffuse fraction is used where the data has DHI (decision
    7)."""
    p, g = df["P_pu"], df["TSI"]
    X = pd.DataFrame(index=df.index)
    X["dp1"], X["dp3"] = p.diff(1), p.diff(3)
    X["k"] = df["k"]
    if "DHI" in df:  # DKASC only; State Grid has no diffuse irradiance (as pvtr.scoring.MEASURED)
        X["diffuse fraction"] = (df["DHI"] / g).where(g > 10).clip(0, 1)
    X["std p 6"], X["std ghi 6"] = p.rolling(6).std(), g.rolling(6).std()
    X["pcs target"] = df["Pcs"].shift(-h) / df.attrs["capacity"]
    a = features._slot(df.index, h)
    X["target sin"], X["target cos"] = np.sin(a), np.cos(a)
    return X


def b1b_probability(df: pd.DataFrame, h: int) -> pd.Series:
    """Logistic gate learned on the training split (rows with a label and every input); NaN where an input is
    missing."""
    X, (y, _) = b1b_features(df, h), ramp_label(df, h)
    complete = X.notna().all(axis=1)
    fit = complete & y.notna() & (df["split"] == "train")
    clf = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X[fit], y[fit])
    out = pd.Series(np.nan, index=df.index)
    out[complete] = clf.predict_proba(X[complete])[:, 1]
    return out


def training_parts(df: pd.DataFrame, share: float = ES_SHARE):
    """(fit, early stop): the training split's days in time order, the last `share` of them held out for early
    stopping, so that no validation label is used (inspection 18, K1)."""
    tr = df["split"] == "train"
    days = np.unique(df.index[tr].normalize())
    cut = days[int(np.floor(len(days) * (1 - share)))]
    late = df.index.normalize() >= cut
    return tr & ~late, tr & late


def classifier_probability(df: pd.DataFrame, y: pd.Series) -> pd.Series:
    """Phase 1 LightGBM classifier (pvtr.models defaults) on features.risk_features, learned on the training split
    only: the first 90% of its days for the trees, the last 10% for early stopping. Probability on every row."""
    X = features.risk_features(df)
    fit_rows, es_rows = training_parts(df)
    m = models._fit(lgb.LGBMClassifier(**models.DEFAULT), X, y, fit_rows, es_rows)
    return pd.Series(m.predict_proba(X)[:, 1], index=df.index)


def side_information(df: pd.DataFrame, h: int, risk: bool) -> dict:
    """Per-row side information for horizon h steps (Series on df.index). risk: 1 h or 4 h, where C and C-ramp add a
    probability."""
    ramp_y, ramp_thr = ramp_label(df, h)
    side = {"b1a gate": origin_ramp(df) >= b1a_threshold(df), "b1b probability": b1b_probability(df, h),
            "ramp label": ramp_y, "b2 inputs": features.forecast_features(df, h).assign(regime=df["regime"])}
    if risk:
        side["p transition"] = classifier_probability(df, transition_target(df, h))
        side["p ramp"] = classifier_probability(df, ramp_y)
    side["thresholds"] = {"b1a ramp": b1a_threshold(df), "ramp label": ramp_thr}
    return side


# ---- learning and forecasting ------------------------------------------------------------------------------------

def _expert_rule(E, y, sp, gate) -> int:
    """Index of the expert with the lowest MSE on the gate-on rows, or -1 (smart persistence) if none beats smart
    persistence there or no row has the gate on."""
    if not gate.any():
        return -1
    mse = ((E[gate] - y[gate, None]) ** 2).mean(axis=0)
    best = int(np.argmin(mse))
    return best if mse[best] < ((sp[gate] - y[gate]) ** 2).mean() else -1


def _switch(E, sp, gate, choice):
    out = sp.copy()
    if choice >= 0:
        out[gate] = E[gate, choice]
    return out


def _b2_matrix(E, X):
    return np.column_stack([E, X])


def fit(name: str, E, y, sp, side: dict, seed: int):
    """Learn one combination on the given rows. side holds the rows' side information as arrays: 'b1a gate',
    'b1b probability', 'ramp label', 'b2 inputs' (n, k), and for C / C-ramp 'p transition' / 'p ramp' (or None at
    15 min). Returns the learned state (plain values, or a LightGBM model for B2, C and C-ramp)."""
    if name == "static ensemble":
        inv = 1 / ((E - y[:, None]) ** 2).mean(axis=0)
        return {"weights": (inv / inv.sum()).tolist()}
    if name == "B1a":
        return {"expert": _expert_rule(E, y, sp, side["b1a gate"])}
    if name == "B1b":
        p, lab = side["b1b probability"], side["ramp label"]
        ok = np.isfinite(p) & np.isfinite(lab)
        thr = float(metrics.best_threshold(lab[ok], p[ok], criterion="f1")) if ok.any() else float("inf")
        gate = np.isfinite(p) & (np.nan_to_num(p, nan=-1.0) >= thr)
        return {"threshold": thr, "expert": _expert_rule(E, y, sp, gate)}
    X = side["b2 inputs"]
    extra = {"B2": None, "C": side.get("p transition"), "C-ramp": side.get("p ramp")}[name]
    if extra is not None:
        X = np.column_stack([X, extra])
    return lgb.LGBMRegressor(**B2_PARAMS, random_state=seed).fit(_b2_matrix(E, X), y)


def predict(name: str, state, E, sp, side: dict) -> np.ndarray:
    if name == "static ensemble":
        return E @ np.asarray(state["weights"])
    if name == "B1a":
        return _switch(E, sp, side["b1a gate"], state["expert"])
    if name == "B1b":
        p = side["b1b probability"]
        gate = np.isfinite(p) & (np.nan_to_num(p, nan=-1.0) >= state["threshold"])
        return _switch(E, sp, gate, state["expert"])
    X = side["b2 inputs"]
    extra = {"B2": None, "C": side.get("p transition"), "C-ramp": side.get("p ramp")}[name]
    if extra is not None:
        X = np.column_stack([X, extra])
    return np.clip(state.predict(_b2_matrix(E, X)), 0, None)


def state_summary(state):
    """What was learned, for the record (LightGBM models: the number of trees)."""
    return {"trees": state.n_estimators} if isinstance(state, lgb.LGBMRegressor) else state


def cross_fit(name: str, E, y, sp, side: dict, fold: np.ndarray, seed: int):
    """Out-of-fold forecasts on the learning rows, and the learned state of each fold."""
    out, states = np.full(len(y), np.nan), []
    for f in np.unique(fold):
        tr, te = fold != f, fold == f
        st = fit(name, E[tr], y[tr], sp[tr], _take(side, tr), seed)
        out[te] = predict(name, st, E[te], sp[te], _take(side, te))
        states.append(state_summary(st))
    return out, states


def _take(side: dict, mask) -> dict:
    return {k: (v[mask] if isinstance(v, np.ndarray) else v) for k, v in side.items()}
