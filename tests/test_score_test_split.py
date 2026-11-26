"""Helpers of scripts/score_test_split.py (decision 9): squared errors per seed index, day numbers, comparison, classifier
scores. Synthetic arrays only; the real test split is not touched."""
import importlib.util

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("torch")  # the script imports the model registry


def _mod():
    from pvtr.provenance import ROOT

    spec = importlib.util.spec_from_file_location("score_test_under_test", ROOT / "scripts" / "score_test_split.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class _Data:
    def __init__(self, n=480):
        rng = np.random.default_rng(0)
        self.index = pd.date_range("2020-01-01", periods=n, freq="15min")
        self.target = rng.uniform(0, 1, (n, 3))


def _fc(data, noise, seed):
    rng = np.random.default_rng(seed)
    return {f"seed {s}": data.target + rng.normal(0, noise, data.target.shape) for s in (0, 1, 2)}


def test_err2_single_model_repeats_and_days():
    st = _mod()
    d = _Data()
    rows = np.arange(10, 400)
    single = {"single": d.target + 0.1}
    e = st.err2_matrix(single, d, rows, 1)
    assert e.shape == (3, len(rows)) and np.allclose(e, 0.01)
    day, D = st.day_numbers(d.index, rows)
    assert D == 5 and day.min() == 0 and day.max() == 4 and np.all(np.diff(day) >= 0)


def test_compare_finds_the_better_model_and_classifier_scores():
    st = _mod()
    d = _Data(96 * 40)
    rows = np.arange(0, len(d.index), 3)
    common = {"1 h": {"transition window": rows[::2], "all daytime": rows}}
    good, bad = _fc(d, 0.05, 1), _fc(d, 0.10, 2)
    r = st.compare(good, bad, d, common, 1, "1 h", B=500, rng_seed=1)
    assert r["superiority"]["H0 rejected"] and r["guard"]["passes"]
    r2 = st.compare(bad, good, d, common, 1, "1 h", B=500, rng_seed=1)
    assert not r2["superiority"]["H0 rejected"] and not r2["guard"]["passes"]
    y = np.array([0, 1, 0, 1, np.nan])
    c = st.classifier_scores(np.array([0.1, 0.9, 0.2, 0.8, 0.5]), y)
    assert c["ROC-AUC"] == 1.0 and c["n"] == 4


def test_same_scores_accepts_equal_and_refuses_changed_or_missing():
    st = _mod()
    computed = {0.1: {"1 h": 6.37, "4 h": 7.54}, 0.01: {"1 h": 6.5, "4 h": 7.7}}
    st.same_scores({0.1: {"1 h": 6.37, "4 h": 7.54}, 0.01: {"1 h": 6.5, "4 h": 7.7}}, computed, "lambda.json")
    with pytest.raises(SystemExit):  # one score edited by hand
        st.same_scores({0.1: {"1 h": 6.30, "4 h": 7.54}, 0.01: {"1 h": 6.5, "4 h": 7.7}}, computed, "lambda.json")
    with pytest.raises(SystemExit):  # a candidate left out
        st.same_scores({0.1: {"1 h": 6.37, "4 h": 7.54}}, computed, "lambda.json")
    with pytest.raises(SystemExit):  # a horizon left out
        st.same_scores({0.1: {"1 h": 6.37}, 0.01: {"1 h": 6.5, "4 h": 7.7}}, computed, "lambda.json")
