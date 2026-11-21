import numpy as np
import pandas as pd
import pytest

from pvtr import prepare, regimes
from tests.conftest import CAP, synthetic


def test_impossible_power_is_masked_and_counted():
    raw = synthetic()
    spikes = raw.index[[5000, 6000, 7000]]
    raw.loc[spikes, "P"] = 10 * CAP
    d = prepare.prepare(raw, CAP)
    assert d.attrs["n_power_masked"] == 3
    assert d.loc[spikes, "P"].isna().all()


def test_custom_absolute_thresholds_are_used():
    d = prepare.prepare(synthetic(), CAP, "absolute", (0.04, 0.08))
    assert (d.attrs["lo"], d.attrs["hi"]) == (0.04, 0.08)


@pytest.mark.parametrize("bad", [(0.1, 0.05), (-0.01, 0.1)])
def test_bad_thresholds_rejected(bad):
    idx = pd.RangeIndex(10)
    with pytest.raises(ValueError):
        regimes.thresholds(pd.Series(np.zeros(10)), pd.Series(True, index=idx),
                           pd.Series("train", index=idx), "absolute", bad)
