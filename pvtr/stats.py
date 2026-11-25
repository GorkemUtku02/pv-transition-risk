"""Inference of rules 2.2-2.4 and decision 9 (docs/kararlar.md) for one comparison A vs B on one horizon.

Everything is built from per-day sums, so a bootstrap replicate costs one matrix product:
  sse[s, d] = sum of squared errors of seed index s on test day d (rows of one subset), n[d] = rows on day d.
Two-stage bootstrap: days drawn with replacement (or 3-day moving blocks), and one seed index per replicate, the same
for both models (paired seeds). A model with one forecast (no seeds) has the same row for every seed index.
nRMSE = 100 * sqrt(sum sse / sum n) on power divided by capacity."""
import numpy as np
from scipy import stats as sps

B_DEFAULT = 10_000
RNG_SEED = 20261121  # fixed before the test split was opened (decision 9)


def day_sums(err2: np.ndarray, day: np.ndarray, n_days: int):
    """err2: (S, N) squared errors of S seed indices on N rows; day: (N,) day number 0..n_days-1.
    Returns sse (S, n_days) and n (n_days,)."""
    err2 = np.atleast_2d(err2)
    sse = np.stack([np.bincount(day, weights=e, minlength=n_days) for e in err2])
    return sse, np.bincount(day, minlength=n_days).astype(float)


def draw_days(n_days: int, B: int, rng, block: int = 1) -> np.ndarray:
    """(B, n_days) counts: how often each day is drawn in each replicate. block = 1: days with replacement;
    block = k: moving blocks of k consecutive days with a uniform start, until n_days days are drawn (the last block
    cut short)."""
    if block == 1:
        idx = rng.integers(0, n_days, size=(B, n_days))
    else:
        starts = rng.integers(0, n_days - block + 1, size=(B, -(-n_days // block)))
        idx = (starts[:, :, None] + np.arange(block)).reshape(B, -1)[:, :n_days]
    w = np.zeros((B, n_days))
    np.add.at(w, (np.repeat(np.arange(B), idx.shape[1]), idx.ravel()), 1)
    return w


def nrmse(sse, n):
    return 100 * np.sqrt(sse / n)


def bootstrap(sse_a, sse_b, n, B=B_DEFAULT, rng=None, block=1, seeds=None):
    """Replicates of nRMSE for A and B (paired days, paired seed index). sse_*: (S, D). Returns (a*, b*), each (B,)."""
    rng = rng if rng is not None else np.random.default_rng(RNG_SEED)
    S = sse_a.shape[0]
    if sse_b.shape[0] != S:
        raise ValueError("both models need the same number of seed indices")
    w = draw_days(len(n), B, rng, block)
    s = rng.integers(0, S, size=B) if seeds is None else seeds
    nt = w @ n
    a = nrmse((w @ sse_a.T)[np.arange(B), s], nt)
    b = nrmse((w @ sse_b.T)[np.arange(B), s], nt)
    return a, b


def point(sse_a, sse_b, n) -> dict:
    """Per-seed nRMSE on the whole test subset, and their mean over seed indices (the centre of the bootstrap)."""
    a, b = nrmse(sse_a.sum(axis=1), n.sum()), nrmse(sse_b.sum(axis=1), n.sum())
    return {"A per seed": a.tolist(), "B per seed": b.tolist(), "A": float(a.mean()), "B": float(b.mean()),
            "difference": float((a - b).mean()), "ratio": float((a / b).mean()),
            "relative reduction %": float(100 * (1 - (a / b).mean()))}


def superiority(sse_a, sse_b, n, alpha=0.05, **kw) -> dict:
    """H0: nRMSE_A >= nRMSE_B, one-sided.
    Decision (rules 2.2, 2.4): H0 is rejected when the upper (1 - alpha) percentile bound of the bootstrap difference
    A - B is below 0.
    p (null-centred, decision 9 after inspection 19, K1): the bootstrap replicates shifted to the H0 boundary,
    d* - d, approximate the distribution of the estimate under difference 0; p = (1 + #{d* - d <= d}) / (B + 1).
    This is the p that the Holm step uses. The share of replicates with d* >= 0 is reported too, as a description
    only (it is not a p-value).
    Relative reduction with a two-sided 95% percentile interval."""
    a, b = bootstrap(sse_a, sse_b, n, **kw)
    pt = point(sse_a, sse_b, n)
    d, d_hat = a - b, pt["difference"]
    rr = 100 * (1 - a / b)
    upper = float(np.quantile(d, 1 - alpha))
    p = float((1 + np.sum(d - d_hat <= d_hat)) / (len(d) + 1))
    return {**pt, "upper bound of difference": upper, "H0 rejected": upper < 0, "p": p,
            "share of replicates with difference >= 0": float((d >= 0).mean()),
            "difference 95% interval": np.quantile(d, [0.025, 0.975]).tolist(),
            "relative reduction 95% interval": np.quantile(rr, [0.025, 0.975]).tolist()}


def guard(sse_a, sse_b, n, margin=1.02, alpha=0.05, **kw) -> dict:
    """Rule 2.3: the upper one-sided (1 - alpha) bootstrap bound of nRMSE_A / nRMSE_B (all daytime) below margin;
    also the verdicts at 1.01 and 1.03 (sensitivity; the decision uses 1.02)."""
    a, b = bootstrap(sse_a, sse_b, n, **kw)
    upper = float(np.quantile(a / b, 1 - alpha))
    return {**point(sse_a, sse_b, n), "upper bound of ratio": upper, "passes": upper < margin,
            "passes at 1.01": upper < 1.01, "passes at 1.03": upper < 1.03}


def diebold_mariano(d: np.ndarray, h: int, lags: int) -> dict:
    """DM test on the loss difference series d (time order kept), HAC variance with Bartlett weights up to `lags`,
    Harvey-Leybourne-Newbold small-sample correction for horizon h. One-sided p for mean(d) < 0 (A better), from
    Student's t with n - 1 degrees of freedom."""
    d = np.asarray(d, dtype=float)
    n = len(d)
    dc = d - d.mean()
    gamma = [dc @ dc / n] + [dc[k:] @ dc[:-k] / n for k in range(1, lags + 1)]
    var = gamma[0] + 2 * sum((1 - k / (lags + 1)) * gamma[k] for k in range(1, lags + 1))
    dm = d.mean() / np.sqrt(var / n)
    hln = np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    stat = float(dm * hln)
    return {"statistic": stat, "p (A better)": float(sps.t.cdf(stat, df=n - 1)), "lags": int(lags), "n": int(n)}


def newey_west_lags(n: int) -> int:
    """Newey-West (1994) rule of thumb for the Bartlett kernel: floor(4 (n / 100)^(2/9))."""
    return int(np.floor(4 * (n / 100) ** (2 / 9)))


def holm(pvals: dict) -> dict:
    """Holm-adjusted p-values (step-down, monotone, capped at 1)."""
    names = sorted(pvals, key=lambda k: pvals[k])
    m, out, running = len(names), {}, 0.0
    for i, k in enumerate(names):
        running = max(running, min(1.0, (m - i) * pvals[k]))
        out[k] = running
    return out
