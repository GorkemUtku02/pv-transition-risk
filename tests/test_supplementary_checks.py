"""Decision 16: helpers of scripts/metric_robustness.py and scripts/expert_diversity.py, on synthetic numbers."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import metric_robustness as mr  # noqa: E402

ed = pytest.importorskip("expert_diversity")  # imports score_test_split, which needs the full environment


def _scores():
    rows = []
    for m, base in (("a", 10.0), ("b", 11.0)):
        for s in range(3):
            rows.append(dict(dataset="dkasc", horizon="1 h", subset="transition window", model=m,
                             forecast=f"seed {s}", **{"nRMSE %": base + s, "nMAE %": base / 2 + s,
                                                      "nMBE %": -s}))
        rows.append(dict(dataset="dkasc", horizon="1 h", subset="transition window", model=m, forecast="seed mean",
                         **{"nRMSE %": 0.0, "nMAE %": 0.0, "nMBE %": 0.0}))
    rows.append(dict(dataset="dkasc", horizon="1 h", subset="transition window", model="sp", forecast="single",
                     **{"nRMSE %": 12.0, "nMAE %": 4.0, "nMBE %": 0.5}))
    return pd.DataFrame(rows)


def test_per_seed_mean_ignores_the_seed_mean_forecast():
    s = mr.per_seed_mean(_scores()).set_index("model")
    assert s.at["a", "nRMSE %"] == pytest.approx(11.0)
    assert s.at["b", "nMAE %"] == pytest.approx(6.5)
    assert s.at["sp", "nRMSE %"] == pytest.approx(12.0)


def test_per_seed_mean_refuses_mixed_rows():
    sc = _scores()
    extra = sc[sc["model"] == "sp"].assign(model="a")
    with pytest.raises(ValueError):
        mr.per_seed_mean(pd.concat([sc, extra]))


def test_spearman_and_ranks():
    a = pd.Series([1.0, 2.0, 3.0], index=list("xyz"))
    assert mr.spearman(a, a) == pytest.approx(1.0)
    assert mr.spearman(a, -a) == pytest.approx(-1.0)
    assert list(mr.ranks(pd.Series([2.0, 1.0, 2.0]))) == [2.5, 1.0, 2.5]


def test_cell_reports_both_leaders():
    s = mr.per_seed_mean(_scores())
    c = mr.cell(s)
    assert c["lowest nRMSE"] == "a" and c["lowest nMAE"] == "sp"
    assert c["models"]["sp"]["rank by nMAE"] == 1.0


def test_diversity_helpers():
    e = {"x": np.array([1.0, -1.0, 2.0, -2.0]), "y": np.array([0.5, -0.5, -1.0, 1.0]),
         "z": np.array([2.0, -3.0, 1.0, -1.0])}
    assert ed.same_sign_share(e) == pytest.approx(0.5)
    hs = ed.hindsight_error(e)
    assert list(hs) == [0.5, -0.5, -1.0, 1.0]
    assert ed.nrmse(np.array([0.1, -0.1])) == pytest.approx(10.0)
    c = ed.pair_correlations({"x": e["x"], "z": e["z"]})
    assert list(c) == ["x vs z"] and -1.0 <= c["x vs z"] <= 1.0
    assert ed.pair_correlations({"x": e["x"], "x2": 2 * e["x"]})["x vs x2"] == pytest.approx(1.0)


def test_summarise_means_over_seeds():
    per_seed = {"seed 0": {"error correlation": {"a vs b": 0.8}, "share of rows with the same sign": 0.6,
                           "nRMSE %": {"a": 10.0, "b": 12.0}, "hindsight best expert nRMSE %": 8.0},
                "seed 1": {"error correlation": {"a vs b": 1.0}, "share of rows with the same sign": 0.8,
                           "nRMSE %": {"a": 12.0, "b": 10.0}, "hindsight best expert nRMSE %": 9.0}}
    s = ed.summarise(per_seed)
    assert s["error correlation"]["a vs b"] == pytest.approx(0.9)
    assert s["nRMSE %"] == {"a": 11.0, "b": 11.0}
    assert s["best single expert"] == "a"
    assert s["hindsight gain over the best single expert, % of its nRMSE"] == pytest.approx(100 * (1 - 8.5 / 11.0))


def test_busiest_window_rule():
    mdf = pytest.importorskip("make_data_figure")
    idx = pd.date_range("2019-01-01", periods=6 * 96, freq="15min")
    lab = pd.Series(0.0, index=idx)
    split = pd.Series("train", index=idx)
    lab[(idx.day == 3) & (idx.hour == 10)] = 1.0      # 4 origins on day 3
    lab[(idx.day == 5) & (idx.hour == 11)] = 1.0      # 4 origins on day 5
    lab[(idx.day == 4) & (idx.hour == 12)] = 1.0      # 4 origins on day 4
    assert mdf.busiest_window(lab, split, 3) == pd.Timestamp("2019-01-03")
    split[idx.day == 5] = "val"                       # a window must stay inside the training split
    assert mdf.busiest_window(lab, split, 3) in (pd.Timestamp("2019-01-02"), pd.Timestamp("2019-01-01"))
