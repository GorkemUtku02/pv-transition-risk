import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

CAP = 5.0


def synthetic(days=120, seed=0):
    """Whole days at 15 min: clear-sky bell curve x cloud factor; about 40% of days are cloudy."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2021-01-01", periods=days * 96, freq="15min")
    slot = np.tile(np.arange(96), days)
    clear = np.clip(np.sin(np.pi * (slot - 24) / 48), 0, None)
    factor = np.ones(len(idx))
    for d in range(days):
        s = slice(d * 96, (d + 1) * 96)
        if rng.random() < 0.4:
            walk = np.clip(0.7 + np.cumsum(rng.normal(0, 0.12, 96)) * 0.3, 0.1, 1.05)
            factor[s] = walk
        else:
            factor[s] = 1 + rng.normal(0, 0.005, 96)
    P = CAP * clear * factor
    return pd.DataFrame({"P": P, "TSI": 1000 * clear * factor,
                         "T": 25 + rng.normal(0, 1, len(idx)), "RH": 30 + rng.normal(0, 3, len(idx))}, index=idx)


@pytest.fixture
def raw():
    return synthetic()
