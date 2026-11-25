"""Combinations of frozen experts (decision 7): folds, labels, learning rules, out-of-fold forecasts."""
import numpy as np
import pandas as pd
import pytest
from tests.conftest import CAP

from pvtr import combiners as cb
from pvtr.prepare import prepare


def test_folds_are_consecutive_day_blocks():
    idx = pd.date_range("2020-01-01", periods=10 * 96, freq="15min")
    rows = np.arange(0, len(idx), 8)
    f = cb.folds(idx, rows, n=5)
    days = idx[rows].normalize()
    assert np.all(np.diff(f) >= 0) and set(f) == set(range(5))
    for d in np.unique(days):  # a day never spans two folds
        assert len(set(f[days == d])) == 1


def test_ramp_label_and_b1a_threshold(raw):
    df = prepare(raw, CAP)
    y, thr = cb.ramp_label(df, 4)
    assert thr >= cb.RAMP_MIN
    ok = y.notna()
    pt = df["P_pu"].shift(-4)
    assert (pt[ok] > cb.RAMP_P_MIN).all() and df["day"][ok].all()
    d = (pt - df["P_pu"]).abs()
    assert ((d[ok] >= thr) == (y[ok] == 1)).all()
    assert cb.b1a_threshold(df) >= cb.B1A_MIN


def _toy(n=200, seed=0):
    rng = np.random.default_rng(seed)
    y = rng.uniform(0, 1, n)
    E = np.column_stack([y + rng.normal(0, s, n) for s in (0.05, 0.10, 0.20)])
    sp = y + rng.normal(0, 0.3, n)
    side = {"b1a gate": rng.uniform(size=n) > 0.5, "b1b probability": rng.uniform(size=n),
            "ramp label": (rng.uniform(size=n) > 0.7).astype(float), "b2 inputs": rng.normal(size=(n, 4)),
            "p transition": rng.uniform(size=n), "p ramp": rng.uniform(size=n)}
    return E, y, sp, side


def test_static_weights_and_switching_rules():
    E, y, sp, side = _toy()
    w = cb.fit("static ensemble", E, y, sp, side, 0)["weights"]
    assert abs(sum(w) - 1) < 1e-12 and w[0] > w[1] > w[2]  # lower error -> higher weight
    st = cb.fit("B1a", E, y, sp, side, 0)
    assert st["expert"] == 0  # the best expert beats the noisy smart persistence
    out = cb.predict("B1a", st, E, sp, side)
    g = side["b1a gate"]
    assert np.allclose(out[g], E[g, 0]) and np.allclose(out[~g], sp[~g])
    bad = {**side}
    assert cb.fit("B1a", E, y, y, bad, 0)["expert"] == -1  # nothing beats a perfect smart persistence
    st = cb.fit("B1b", E, y, sp, side, 0)
    assert 0 <= st["threshold"] <= 1 and st["expert"] in (-1, 0, 1, 2)


def test_b2_family_and_out_of_fold_forecasts():
    E, y, sp, side = _toy(400)
    fold = np.repeat(np.arange(5), 80)
    for name in ("B2", "C", "C-ramp"):
        oof, states = cb.cross_fit(name, E, y, sp, side, fold, seed=0)
        assert np.isfinite(oof).all() and (oof >= 0).all() and len(states) == 5
    no_risk = {k: v for k, v in side.items() if k not in ("p transition", "p ramp")}  # 15 min: C = B2
    a = cb.predict("B2", cb.fit("B2", E, y, sp, no_risk, 0), E, sp, no_risk)
    b = cb.predict("C", cb.fit("C", E, y, sp, no_risk, 0), E, sp, no_risk)
    assert np.allclose(a, b)
    # out of fold: a fold's forecast does not depend on its own targets
    y2 = y.copy()
    y2[fold == 0] += 5
    o1, _ = cb.cross_fit("static ensemble", E, y, sp, side, fold, 0)
    o2, _ = cb.cross_fit("static ensemble", E, y2, sp, side, fold, 0)
    assert np.allclose(o1[fold == 0], o2[fold == 0])


def test_b1b_gate_is_learned_on_the_training_split_only(raw):
    df = prepare(raw, CAP)
    df["DHI"] = 0.3 * df["TSI"]  # the synthetic data has no diffuse irradiance
    p1 = cb.b1b_probability(df, 4)
    df2 = df.copy()
    later = df2["split"] != "train"
    df2.loc[later, "P_pu"] = df2.loc[later, "P_pu"].sample(frac=1, random_state=0).to_numpy()  # scramble val/test
    p2 = cb.b1b_probability(df2, 4)
    tr = (df["split"] == "train") & p1.notna()
    assert tr.sum() > 0 and np.allclose(p1[tr], p2[tr])  # same gate: nothing after the training split was used
    assert not np.allclose(p1[later & p1.notna() & p2.notna()], p2[later & p1.notna() & p2.notna()])


def test_c_classifiers_use_no_validation_label(raw):
    """Inspection 18, K1: changing every validation and test label leaves the classifier's probabilities unchanged."""
    from pvtr.experiments import transition_target

    df = prepare(raw, CAP)
    fit_rows, es_rows = cb.training_parts(df)
    assert fit_rows.any() and es_rows.any() and not (fit_rows & es_rows).any()
    assert (df["split"][fit_rows | es_rows] == "train").all()
    assert df.index[es_rows].min() > df.index[fit_rows].max()  # early stopping on the latest training days
    y = transition_target(df, 4)
    p1 = cb.classifier_probability(df, y)
    y2 = y.copy()
    later = (df["split"] != "train") & y2.notna()
    y2[later] = 1 - y2[later]
    p2 = cb.classifier_probability(df, y2)
    assert np.allclose(p1, p2)
