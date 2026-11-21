import numpy as np
import pytest

from pvtr import metrics


def test_values():
    y, p = np.array([1.0, 2.0, 3.0]), np.array([1.0, 2.0, 5.0])
    assert metrics.rmse(y, p) == pytest.approx(np.sqrt(4 / 3))
    assert metrics.mae(y, p) == pytest.approx(2 / 3)
    assert metrics.r2(y, y) == 1.0
    assert metrics.skill(y, p, p) == 0.0
    assert np.isnan(metrics.r2(np.ones(3), np.ones(3)))


@pytest.mark.parametrize("bad", [np.array([1.0, np.nan]), np.array([1.0])])
def test_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        metrics.rmse(np.array([1.0, 2.0]), bad)
