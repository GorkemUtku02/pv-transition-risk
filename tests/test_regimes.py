import numpy as np
import pandas as pd

from pvtr import regimes


def test_sticky_needs_two_consecutive_steps():
    raw = pd.Series([0, 0, 1, 0, 1, 1, 1, 2, 2], dtype=float)
    assert regimes.sticky(raw).tolist() == [0, 0, 0, 0, 0, 1, 1, 1, 2]


def test_sticky_is_causal():
    rng = np.random.default_rng(1)
    raw = pd.Series(rng.integers(0, 3, 500).astype(float))
    raw[rng.random(500) < 0.1] = np.nan
    base = regimes.sticky(raw)
    changed = raw.copy()
    changed.iloc[300:] = rng.integers(0, 3, 200)
    out = regimes.sticky(changed)
    pd.testing.assert_series_equal(base.iloc[:300], out.iloc[:300])


def test_percentile_thresholds_ignore_test_rows():
    idx = pd.RangeIndex(1000)
    split = pd.Series(np.where(idx < 700, "train", np.where(idx < 800, "val", "test")), index=idx)
    day = pd.Series(True, index=idx)
    v = pd.Series(np.random.default_rng(2).random(1000), index=idx)
    t1 = regimes.thresholds(v, day, split, "percentile")
    v2 = v.copy()
    v2[split == "test"] = 99.0
    assert t1 == regimes.thresholds(v2, day, split, "percentile")
    assert regimes.thresholds(v, day, split, "absolute") == (0.05, 0.10)


def test_transition_label():
    r = pd.Series([0, 0, 1, 1, np.nan, 2], dtype=float)
    lab = regimes.transition_label(r, 1)
    assert lab.iloc[0] == 0 and lab.iloc[1] == 1 and lab.iloc[2] == 0
    assert np.isnan(lab.iloc[3]) and np.isnan(lab.iloc[4]) and np.isnan(lab.iloc[5])
