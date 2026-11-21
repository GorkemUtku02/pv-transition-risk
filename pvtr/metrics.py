import numpy as np
from sklearn.metrics import (average_precision_score, balanced_accuracy_score, brier_score_loss, f1_score,
                             log_loss, matthews_corrcoef, precision_score, recall_score,
                             roc_auc_score)


def _arr(*xs):
    out = [np.asarray(x, dtype=float) for x in xs]
    if len({a.shape for a in out}) != 1:
        raise ValueError("inputs must have the same shape")
    if not all(np.isfinite(a).all() for a in out):
        raise ValueError("inputs contain NaN or inf")
    if out[0].size == 0:
        raise ValueError("empty input")
    return out


def rmse(y, yhat):
    y, yhat = _arr(y, yhat)
    return float(np.sqrt(np.mean((yhat - y) ** 2)))


def mae(y, yhat):
    y, yhat = _arr(y, yhat)
    return float(np.mean(np.abs(yhat - y)))


def mbe(y, yhat):
    """Mean bias error: positive means the model over-forecasts on average."""
    y, yhat = _arr(y, yhat)
    return float(np.mean(yhat - y))


def r2(y, yhat):
    y, yhat = _arr(y, yhat)
    ss = np.sum((y - y.mean()) ** 2)
    return float("nan") if ss == 0 else float(1 - np.sum((yhat - y) ** 2) / ss)


def skill(y, yhat, yref):
    """1 - RMSE(model) / RMSE(reference); reference = smart persistence."""
    ref = rmse(y, yref)
    return float("nan") if ref == 0 else 1 - rmse(y, yhat) / ref


def evaluate(y, yhat, yref):
    """Errors on capacity-normalised power, so RMSE/MAE x100 are nRMSE/nMAE in % of capacity."""
    return {"nRMSE %": 100 * rmse(y, yhat), "nMAE %": 100 * mae(y, yhat), "nMBE %": 100 * mbe(y, yhat),
            "MSE (pu^2)": rmse(y, yhat) ** 2, "R2": r2(y, yhat), "skill vs SP %": 100 * skill(y, yhat, yref)}


# ---- transition-risk (binary, probabilistic) metrics ----

def _binary(y, p):
    y, p = _arr(y, p)
    if not np.isin(y, (0.0, 1.0)).all():
        raise ValueError("labels must be 0 or 1")
    if ((p < 0) | (p > 1)).any():
        raise ValueError("probabilities must be in [0, 1]")
    if np.unique(y).size < 2:
        raise ValueError("labels contain one class only")
    return y.astype(int), p


def threshold_counts(y, p):
    """For every distinct value t of p (highest first), the confusion counts of the rule 'p >= t'.
    Returns (t, tp, fp, fn, tn) as arrays. Counted directly, so ties and empty classes are exact."""
    y, p = _binary(y, p)
    order = np.argsort(-p, kind="mergesort")
    ps, ys = p[order], y[order]
    last = np.r_[np.nonzero(np.diff(ps))[0], ps.size - 1]  # last index of each distinct value
    tp = np.cumsum(ys)[last].astype(float)
    fp = np.cumsum(1 - ys)[last].astype(float)
    n_pos, n_neg = float(ys.sum()), float((1 - ys).sum())
    return ps[last], tp, fp, n_pos - tp, n_neg - fp


def best_threshold(y, p, criterion="mcc"):
    """Probability threshold that maximises MCC (default) or F1 for the rule 'p >= threshold'. Call it on
    VALIDATION predictions only; the test split is then scored with this fixed threshold. MCC is the default
    because F1 rewards predicting 'change' everywhere when changes are the majority class (as at several
    State Grid stations). Ties in the score go to the highest threshold."""
    if criterion not in ("mcc", "f1"):
        raise ValueError("criterion must be 'mcc' or 'f1'")
    t, tp, fp, fn, tn = threshold_counts(y, p)
    if criterion == "f1":
        den = 2 * tp + fp + fn
        score = np.divide(2 * tp, den, out=np.zeros_like(tp), where=den > 0)
    else:
        den = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
        score = np.divide(tp * tn - fp * fn, den, out=np.zeros_like(tp), where=den > 0)
    return float(t[int(np.argmax(score))])


def expected_calibration_error(y, p, bins=10):
    """Sum over equal-width probability bins of |mean predicted - observed rate|, weighted by bin size.
    Bin b holds b/bins <= p < (b+1)/bins; p = 1 goes to the last bin. The value depends on the binning,
    so the number of bins is fixed (10) for every result."""
    if isinstance(bins, bool) or not isinstance(bins, (int, np.integer)) or bins < 1:
        raise ValueError("bins must be a positive integer")
    y, p = _binary(y, p)
    idx = np.minimum((p * bins).astype(int), bins - 1)
    return float(sum(abs(p[idx == b].mean() - y[idx == b].mean()) * (idx == b).mean()
                     for b in range(bins) if (idx == b).any()))


def classification_scores(y, p, threshold, base_rate):
    """Scores for a predicted transition probability p. base_rate is the TRAINING change rate: the
    reference forecast for the Brier and log-loss skill scores. threshold comes from best_threshold
    on the validation split."""
    y, p = _binary(y, p)
    if not 0 < base_rate < 1:
        raise ValueError("base_rate must be in (0, 1)")
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be in [0, 1]")
    ref = np.full(len(y), base_rate)
    yhat = (p >= threshold).astype(int)
    return {"ROC-AUC": roc_auc_score(y, p), "PR-AUC": average_precision_score(y, p),
            "Brier skill %": 100 * (1 - brier_score_loss(y, p) / brier_score_loss(y, ref)),
            "log loss": log_loss(y, p, labels=[0, 1]),
            "log-loss skill %": 100 * (1 - log_loss(y, p, labels=[0, 1]) / log_loss(y, ref, labels=[0, 1])),
            "ECE": expected_calibration_error(y, p),
            "threshold": float(threshold),
            "precision": precision_score(y, yhat, zero_division=0), "recall": recall_score(y, yhat, zero_division=0),
            "F1": f1_score(y, yhat, zero_division=0), "MCC": matthews_corrcoef(y, yhat),
            "balanced accuracy": balanced_accuracy_score(y, yhat), "accuracy": float((yhat == y).mean()),
            "accuracy of always 'no change'": float((y == 0).mean())}
