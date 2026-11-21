import numpy as np
import pandas as pd

from . import config


def chronological_split(index, train=config.TRAIN_FRAC, val=config.VAL_FRAC) -> pd.Series:
    """Label each row 'train', 'val' or 'test' in time order (no shuffling)."""
    if not (0 < train < 1 and 0 <= val < 1 and train + val < 1):
        raise ValueError("need 0 < train < 1, 0 <= val < 1 and train + val < 1")
    if not pd.Index(index).is_monotonic_increasing:
        raise ValueError("index must be sorted in time")
    n = len(index)
    i = np.arange(n)
    lab = np.where(i < train * n, "train", np.where(i < (train + val) * n, "val", "test"))
    return pd.Series(lab, index=index)
