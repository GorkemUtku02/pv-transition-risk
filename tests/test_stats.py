"""Inference helpers (rules 2.2-2.4, decision 9)."""
import numpy as np
import pytest

from pvtr import stats


def _rows(n_days=60, per_day=20, seed=0, better=0.0):
    rng = np.random.default_rng(seed)
    day = np.repeat(np.arange(n_days), per_day)
    e_b = rng.normal(0, 0.1, size=(3, len(day)))
    e_a = e_b * (1 - better) + rng.normal(0, 0.01, size=(3, len(day)))
    return day, e_a ** 2, e_b ** 2, n_days


def test_day_sums_and_nrmse():
    day = np.array([0, 0, 1, 2, 2, 2])
    err2 = np.array([[1.0, 1, 4, 0, 0, 3]])
    sse, n = stats.day_sums(err2, day, 3)
    assert sse.tolist() == [[2.0, 4.0, 3.0]] and n.tolist() == [2.0, 1.0, 3.0]
    assert stats.nrmse(sse.sum(), n.sum()) == pytest.approx(100 * np.sqrt(9 / 6))


def test_draws_count_every_day_once_per_slot():
    rng = np.random.default_rng(1)
    for block in (1, 3):
        w = stats.draw_days(10, 50, rng, block)
        assert w.shape == (50, 10) and np.all(w.sum(axis=1) == 10)


def test_superiority_detects_a_clear_gain_and_not_a_tie():
    day, a, b, D = _rows(better=0.2)
    sa, n = stats.day_sums(a, day, D)
    sb, _ = stats.day_sums(b, day, D)
    r = stats.superiority(sa, sb, n, B=2000)
    assert r["H0 rejected"] and r["p"] < 0.05 and r["relative reduction %"] > 10
    tie = stats.superiority(sb, sb, n, B=2000)
    assert not tie["H0 rejected"] and tie["p"] == 1.0  # identical forecasts: difference 0 in every replicate


def test_null_centred_p_is_roughly_uniform_under_h0():
    """Inspection 19, K1: under no true difference the p used for Holm should reject about 5% of the time."""
    rej = []
    for seed in range(60):
        day, a, b, D = _rows(seed=seed, better=0.0)
        a = np.random.default_rng(seed + 100).normal(0, 0.1, b.shape) ** 2  # same error size as B, own noise
        sa, n = stats.day_sums(a, day, D)
        sb, _ = stats.day_sums(b, day, D)
        rej.append(stats.superiority(sa, sb, n, B=400, rng=np.random.default_rng(seed))["p"] < 0.05)
    assert np.mean(rej) < 0.2  # far from the always-reject / never-calibrated cases; a loose check


def test_guard_and_paired_seeds():
    day, a, b, D = _rows(better=0.0)
    sa, n = stats.day_sums(a, day, D)
    sb, _ = stats.day_sums(b, day, D)
    g = stats.guard(sa, sb, n, B=2000)
    assert g["passes at 1.03"] and g["upper bound of ratio"] < 1.05
    single = np.repeat(sb[:1], 3, axis=0)  # a one-forecast model: the same row for every seed index
    x, y = stats.bootstrap(single, single, n, B=100)
    assert np.allclose(x, y)


def test_diebold_mariano_sign_and_holm():
    rng = np.random.default_rng(3)
    d = rng.normal(-0.5, 1, 500)
    assert stats.diebold_mariano(d, h=4, lags=3)["p (A better)"] < 0.01
    assert stats.diebold_mariano(-d, h=4, lags=3)["p (A better)"] > 0.99
    assert stats.newey_west_lags(1000) == 6  # floor(4 * 10 ** (2 / 9)) = floor(6.67)
    adj = stats.holm({"x": 0.01, "y": 0.04, "z": 0.03})
    assert adj == {"x": 0.03, "z": 0.06, "y": 0.06}
