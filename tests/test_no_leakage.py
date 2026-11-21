"""Changing anything after time t0 must not change any input row at or before t0."""
import numpy as np
import pandas as pd
import pytest

from pvtr import config, features, prepare
from tests.conftest import CAP


def _perturbed(raw, t0, seed=3):
    rng = np.random.default_rng(seed)
    out = raw.copy()
    after = out.index > t0
    for c in out.columns:
        out.loc[after, c] = out.loc[after, c] * rng.uniform(0.2, 1.8, after.sum()) + rng.normal(0, 1, after.sum())
    out.loc[after, "P"] = out.loc[after, "P"].clip(lower=0)
    out.loc[after, "TSI"] = out.loc[after, "TSI"].clip(lower=0)
    return out


@pytest.mark.parametrize("capacity", [CAP, None])
def test_inputs_before_t0_do_not_change(raw, capacity):
    t0 = pd.Timestamp("2021-04-10 12:00")  # a test-split day, noon
    a = prepare.prepare(raw, capacity)
    b = prepare.prepare(_perturbed(raw, t0), capacity)
    assert a.attrs["capacity"] == b.attrs["capacity"]
    upto = a.index <= t0
    for col in ["Pcs", "day", "k", "std_k", "regime"]:
        pd.testing.assert_series_equal(a.loc[upto, col], b.loc[upto, col])
    pd.testing.assert_frame_equal(features.risk_features(a)[upto], features.risk_features(b)[upto])
    for h in config.HORIZONS.values():
        pd.testing.assert_frame_equal(features.forecast_features(a, h)[upto], features.forecast_features(b, h)[upto])


def test_daytime_targets_stay_on_the_origin_day(raw):
    d = prepare.prepare(raw, CAP)
    for h in config.HORIZONS.values():
        target_day = d["day"].shift(-h, fill_value=False)
        rows = d.index[target_day.to_numpy()]
        assert (rows.normalize() == (rows + pd.Timedelta(minutes=15 * h)).normalize()).all()
