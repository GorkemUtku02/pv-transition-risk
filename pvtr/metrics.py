import numpy as np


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
    return {"nRMSE %": 100 * rmse(y, yhat), "nMAE %": 100 * mae(y, yhat), "MSE (pu^2)": rmse(y, yhat) ** 2,
            "R2": r2(y, yhat), "skill vs SP %": 100 * skill(y, yhat, yref)}
