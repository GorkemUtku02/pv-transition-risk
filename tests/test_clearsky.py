import numpy as np
import pytest

from pvtr.clearsky import envelope


def test_first_window_is_empty(raw):
    env = envelope(raw["P"])
    assert env.iloc[: 30 * 96].isna().all()
    assert env.iloc[30 * 96:].notna().any()


def test_day_uses_only_previous_days(raw):
    env = envelope(raw["P"])
    changed = raw["P"].copy()
    day80 = slice(80 * 96, 81 * 96)
    changed.iloc[day80] = changed.iloc[day80] * 3 + 1
    env2 = envelope(changed)
    np.testing.assert_array_equal(env.iloc[: 81 * 96].to_numpy(), env2.iloc[: 81 * 96].to_numpy())
    assert not np.allclose(env.iloc[81 * 96:].fillna(0), env2.iloc[81 * 96:].fillna(0))


def test_rejects_partial_days(raw):
    with pytest.raises(ValueError):
        envelope(raw["P"].iloc[5:])
