import pandas as pd
import pytest

from pvtr.split import chronological_split


def test_order_and_fractions():
    idx = pd.date_range("2020-01-01", periods=1000, freq="15min")
    s = chronological_split(idx)
    assert (s.iloc[:700] == "train").all() and (s.iloc[700:800] == "val").all() and (s.iloc[800:] == "test").all()


@pytest.mark.parametrize("tr,va", [(0, 0.1), (0.9, 0.2), (1.2, 0.0)])
def test_bad_fractions(tr, va):
    with pytest.raises(ValueError):
        chronological_split(pd.date_range("2020-01-01", periods=10, freq="h"), tr, va)


def test_unsorted_index():
    idx = pd.DatetimeIndex(["2020-01-02", "2020-01-01"])
    with pytest.raises(ValueError):
        chronological_split(idx)
