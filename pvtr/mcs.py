"""Model confidence set (Hansen, Lunde & Nason, 2011, Econometrica 79(2), 453-497) with the bootstrap of decision 9.

Decision 14 (docs/kararlar.md). In a new file so that pvtr/stats.py, which the records of earlier results hash, stays
unchanged; the day draws and the nRMSE come from pvtr/stats.py.

Input per model: sse (S, D), the sum of squared errors of seed index s on day d, and n (D,) rows per day, as from
pvtr.stats.day_sums. A model without seeds repeats its one row S times. The loss of a model is the mean over seed
indices of its per-seed nRMSE (the value of the tables). One bootstrap replicate draws days (or 3-day blocks) with
replacement and one seed index, the same for every model (paired_seeds=True, as in decision 9) or drawn for each model
on its own (paired_seeds=False, a sensitivity check: seeds of different models share nothing), and recomputes every
model's nRMSE on those days. This is the T_max elimination of Hansen et al. on this nRMSE and this bootstrap, an
adaptation: their set-up uses mean losses of a time series.

T_max procedure: for the models still in the set, d_i = L_i - mean_j L_j; its bootstrap replicates d*_i are centred at
d_i and give var_i; t_i = d_i / sqrt(var_i); T = max_i t_i, compared with T* = max_i (d*_i - d_i) / sqrt(var_i).
The p-value is the share of replicates with T* >= T. The model with the largest t_i is removed and the test repeated
until one model is left. The MCS p-value of a model is the largest p-value of the tests up to its removal (1 for the
last model); the MCS at level alpha is the set of models whose MCS p-value is at least alpha."""
import numpy as np

from . import stats


def replicates(sse: dict, n: np.ndarray, B: int, rng, block: int = 1, paired_seeds: bool = True) -> tuple:
    """Point losses {model: L} and bootstrap losses {model: (B,)}, all models on the same days."""
    names = list(sse)
    S = {sse[m].shape[0] for m in names}
    if len(S) != 1:
        raise ValueError("every model needs the same number of seed indices")
    S = S.pop()
    w = stats.draw_days(len(n), B, rng, block)
    s = rng.integers(0, S, size=B)
    seed_of = {m: (s if paired_seeds else rng.integers(0, S, size=B)) for m in names}
    nt = w @ n
    point = {m: float(stats.nrmse(sse[m].sum(axis=1), n.sum()).mean()) for m in names}
    boot = {m: stats.nrmse((w @ sse[m].T)[np.arange(B), seed_of[m]], nt) for m in names}
    return point, boot


def mcs(point: dict, boot: dict, alpha: float = 0.10) -> dict:
    """The T_max elimination on given point and bootstrap losses; see the module text."""
    alive = list(point)
    pvals, steps, pmax = {}, [], 0.0
    while len(alive) > 1:
        L = np.array([point[m] for m in alive])
        Lb = np.stack([boot[m] for m in alive])  # (k, B)
        d = L - L.mean()
        db = Lb - Lb.mean(axis=0)
        sd = np.sqrt(((db - d[:, None]) ** 2).mean(axis=1))
        if np.any(sd <= 0):
            raise ValueError("a model's relative loss does not vary over the bootstrap; identical forecasts?")
        t = d / sd
        T = float(t.max())
        Tb = ((db - d[:, None]) / sd[:, None]).max(axis=0)
        p = float((Tb >= T).mean())
        worst = alive[int(t.argmax())]
        pmax = max(pmax, p)
        pvals[worst] = pmax
        steps.append({"models left": len(alive), "T max": T, "p": p, "removed": worst})
        alive.remove(worst)
    pvals[alive[0]] = 1.0
    return {"alpha": alpha, "MCS p-value": pvals,
            "in the MCS": [m for m in sorted(point, key=point.get) if pvals[m] >= alpha],
            "nRMSE % (mean of the per-seed values)": point, "elimination": steps}
