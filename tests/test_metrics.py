import numpy as np
import pytest

from pvtr import metrics


def test_values():
    y, p = np.array([1.0, 2.0, 3.0]), np.array([1.0, 2.0, 5.0])
    assert metrics.rmse(y, p) == pytest.approx(np.sqrt(4 / 3))
    assert metrics.mae(y, p) == pytest.approx(2 / 3)
    assert metrics.r2(y, y) == 1.0
    assert metrics.skill(y, p, p) == 0.0
    assert np.isnan(metrics.r2(np.ones(3), np.ones(3)))


@pytest.mark.parametrize("bad", [np.array([1.0, np.nan]), np.array([1.0])])
def test_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        metrics.rmse(np.array([1.0, 2.0]), bad)


def test_bias_sign():
    y = np.array([1.0, 2.0, 3.0])
    assert metrics.mbe(y, y + 0.5) == pytest.approx(0.5)
    assert metrics.evaluate(y, y - 1, y)["nMBE %"] == pytest.approx(-100)


def test_classification_perfect_and_threshold():
    y = np.array([0, 0, 0, 1, 1, 0, 1, 0])
    p = np.where(y == 1, 0.8, 0.2)
    thr = metrics.best_threshold(y, p)
    assert 0.2 < thr <= 0.8
    s = metrics.classification_scores(y, p, thr, base_rate=0.375)
    assert s["ROC-AUC"] == 1.0 and s["F1"] == 1.0 and s["MCC"] == pytest.approx(1.0)
    assert s["Brier skill %"] > 0 and s["log-loss skill %"] > 0
    assert s["accuracy of always 'no change'"] == pytest.approx(5 / 8)


def test_calibration_error():
    rng = np.random.default_rng(0)
    p = rng.uniform(size=20000)
    y = (rng.uniform(size=p.size) < p).astype(int)
    assert metrics.expected_calibration_error(y, p) < 0.02
    assert metrics.expected_calibration_error(y, np.clip(p + 0.3, 0, 1)) > 0.2


@pytest.mark.parametrize("y,p", [(np.array([0, 2]), np.array([0.1, 0.9])),
                                 (np.array([0, 1]), np.array([0.1, 1.2])),
                                 (np.array([1, 1]), np.array([0.1, 0.9]))])
def test_classification_rejects_bad_input(y, p):
    with pytest.raises(ValueError):
        metrics.best_threshold(y, p)


def test_mcc_threshold_avoids_all_positive():
    # changes are the majority; F1 can prefer "always change", MCC must not
    rng = np.random.default_rng(1)
    y = (rng.uniform(size=4000) < 0.65).astype(int)
    p = np.clip(0.55 + 0.15 * (y - 0.5) + rng.normal(0, 0.15, y.size), 0, 1)
    t_mcc = metrics.best_threshold(y, p, "mcc")
    assert (p >= t_mcc).mean() < 0.99
    s = metrics.classification_scores(y, p, t_mcc, base_rate=0.65)
    assert s["MCC"] > 0.2


def _brute_best(y, p, scorer):
    cands = np.unique(p)[::-1]  # highest first, same tie rule as best_threshold
    scores = [scorer(y, (p >= t).astype(int)) for t in cands]
    return cands[int(np.argmax(scores))], max(scores)


@pytest.mark.parametrize("seed", range(5))
def test_threshold_counts_match_sklearn(seed):
    from sklearn.metrics import confusion_matrix, f1_score, matthews_corrcoef
    rng = np.random.default_rng(seed)
    y = (rng.uniform(size=300) < 0.4).astype(int)
    p = np.round(rng.uniform(size=300), 1)  # many ties
    t, tp, fp, fn, tn = metrics.threshold_counts(y, p)
    for i in range(len(t)):
        tn_, fp_, fn_, tp_ = confusion_matrix(y, (p >= t[i]).astype(int), labels=[0, 1]).ravel()
        assert (tp[i], fp[i], fn[i], tn[i]) == (tp_, fp_, fn_, tn_)
    for crit, scorer in (("mcc", matthews_corrcoef), ("f1", lambda a, b: f1_score(a, b, zero_division=0))):
        t_best, s_best = _brute_best(y, p, scorer)
        assert metrics.best_threshold(y, p, crit) == pytest.approx(t_best)
        assert scorer(y, (p >= metrics.best_threshold(y, p, crit)).astype(int)) == pytest.approx(s_best)


def test_threshold_reversed_and_degenerate():
    y = np.array([1, 1, 0, 0, 0, 1, 0, 0])
    p_rev = np.where(y == 1, 0.1, 0.9)  # anti-correlated: every high threshold has precision 0
    t = metrics.best_threshold(y, p_rev)
    from sklearn.metrics import matthews_corrcoef
    assert matthews_corrcoef(y, (p_rev >= t).astype(int)) == pytest.approx(0.0)  # best is "all positive", not a negative-MCC cut
    _, tp, fp, fn, tn = metrics.threshold_counts(y, p_rev)
    assert tp[0] == 0 and fp[0] == 5  # precision 0 at the top threshold: FP is counted, not set to 0
    p_const = np.full(y.size, 0.3)
    assert metrics.best_threshold(y, p_const) == pytest.approx(0.3)


def test_extreme_probabilities_are_finite():
    y = np.array([0, 1, 0, 1])
    p = np.array([0.0, 1.0, 1.0, 0.0])  # confidently wrong on half
    s = metrics.classification_scores(y, p, 0.5, base_rate=0.5)
    assert np.isfinite(s["log loss"]) and np.isfinite(s["log-loss skill %"]) and s["log-loss skill %"] < 0
    assert metrics.expected_calibration_error(y, p) == pytest.approx(0.5)


@pytest.mark.parametrize("bins", [0, -3, 2.5, True])
def test_ece_rejects_bad_bins(bins):
    with pytest.raises(ValueError):
        metrics.expected_calibration_error(np.array([0, 1]), np.array([0.2, 0.8]), bins=bins)


@pytest.mark.parametrize("thr", [-0.1, 1.5])
def test_scores_reject_bad_threshold(thr):
    with pytest.raises(ValueError):
        metrics.classification_scores(np.array([0, 1]), np.array([0.2, 0.8]), thr, base_rate=0.5)


@pytest.mark.parametrize("seed", range(5))
def test_threshold_never_worse_than_all_negative(seed):
    # "predict no change everywhere" (MCC 0, F1 0) is never better than the chosen threshold: the lowest
    # candidate, "p >= min(p)", predicts change everywhere and also has MCC 0.
    from sklearn.metrics import f1_score, matthews_corrcoef
    rng = np.random.default_rng(seed)
    y = (rng.uniform(size=200) < 0.3).astype(int)
    p = np.clip(0.6 - 0.3 * y + rng.normal(0, 0.1, y.size), 0, 1)  # anti-correlated predictions
    t = metrics.best_threshold(y, p, "mcc")
    assert matthews_corrcoef(y, (p >= t).astype(int)) >= matthews_corrcoef(y, np.zeros_like(y)) == 0
    t = metrics.best_threshold(y, p, "f1")
    assert f1_score(y, (p >= t).astype(int), zero_division=0) >= f1_score(y, np.zeros_like(y), zero_division=0)
