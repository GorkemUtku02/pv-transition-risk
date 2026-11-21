import numpy as np
import pandas as pd

from . import config


def envelope(P: pd.Series, window_days: int = 30, q: float = 0.95, min_obs: int = 10, smooth_slots: int = 3) -> pd.Series:
    """Empirical clear-sky power for each 15-min slot of day d, built ONLY from days d-window_days .. d-1.

    The series must start at 00:00 and cover whole days at 15-min steps. Smoothing runs across
    neighbouring slots of the same day, whose values also come from previous days, so no value
    from day d or later enters the envelope of day d. A slot needs at least `min_obs` past values;
    otherwise only that slot is NaN. The first `window_days` days are NaN.
    """
    S = config.SLOTS_PER_DAY
    if len(P) % S or P.index[0].hour or P.index[0].minute:
        raise ValueError("series must start at 00:00 and contain whole days of 15-min slots")
    if (pd.Series(P.index).diff().dropna() != pd.Timedelta("15min")).any():
        raise ValueError("index must be regular 15-min steps")
    mat = P.to_numpy(dtype=float).reshape(-1, S)
    env = np.full_like(mat, np.nan)
    enough = np.zeros_like(mat, dtype=bool)
    for d in range(window_days, mat.shape[0]):
        past = mat[d - window_days:d]
        ok = np.isfinite(past).sum(axis=0) >= min_obs  # judged slot by slot
        if ok.any():
            env[d, ok] = np.nanquantile(past[:, ok], q, axis=0)
            enough[d] = ok
    env = pd.DataFrame(env).T.rolling(smooth_slots, center=True, min_periods=1).mean().T.to_numpy(copy=True)
    env[~enough] = np.nan  # a slot without enough history stays empty; smoothing does not fill it
    return pd.Series(env.reshape(-1), index=P.index)
