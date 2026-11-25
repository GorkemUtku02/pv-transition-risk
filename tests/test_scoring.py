import numpy as np
import pandas as pd
import pytest

from pvtr import scoring
from pvtr.deep.windows import INPUT_STEPS, WindowData


def _data(T=300, target=None, transition=None):
    idx = pd.date_range("2020-01-01", periods=T, freq="15min")
    tgt = np.full((T, 3), 0.5, dtype=np.float32) if target is None else target
    trn = np.zeros((T, 3), dtype=np.float32) if transition is None else transition
    split = np.array(["train"] * 100 + ["val"] * (T - 100))
    return WindowData(frame=np.zeros((T, 2), np.float32), future=np.zeros((T, 9), np.float32), target=tgt,
                      transition=trn, split=split, index=idx, columns=("x", "p"), capacity=1.0)


def test_window_observed_needs_a_gap_free_day():
    df = pd.DataFrame({"P_pu": np.ones(300), "TSI": np.ones(300), "T": np.ones(300), "RH": np.ones(300),
                       "k": np.nan})  # k is not a measured series: NaN at night does not count
    df.loc[150, "TSI"] = np.nan
    ok = scoring.window_observed(df)
    assert not ok[: INPUT_STEPS - 1].any() and ok[INPUT_STEPS - 1:150].all()
    assert not ok[150:150 + INPUT_STEPS].any() and ok[150 + INPUT_STEPS:].all()
    df.loc[150, "TSI"] = 1.0
    df.loc[160, "P_pu"] = np.inf  # not finite either
    ok = scoring.window_observed(df)
    assert ok[159] and not ok[160:160 + INPUT_STEPS].any() and ok[160 + INPUT_STEPS:].all()


def test_common_rows_by_split_target_and_transition():
    T = 300
    target = np.full((T, 3), 0.5, dtype=np.float32)
    target[200, 1] = np.nan
    trn = np.zeros((T, 3), dtype=np.float32)
    trn[[120, 121], 1] = 1
    trn[130, 1] = np.nan
    rows = scoring.common_rows(_data(T, target, trn), np.ones(T, bool), "val")["1 h"]
    assert rows["all daytime"][0] == 100 and 200 not in rows["all daytime"] and len(rows["all daytime"]) == 199
    assert list(rows["transition window"]) == [120, 121]
    assert 130 not in rows["no transition"] and len(rows["no transition"]) == 199 - 3


def test_missing_forecast_is_an_error_not_a_dropped_row():
    f = scoring.on_axis(np.array([5, 6, 7]), np.ones((3, 3)), 10)
    assert scoring.on_rows(f, np.array([5, 7]), 0, "m").tolist() == [1.0, 1.0]
    with pytest.raises(ValueError, match="no finite forecast for 1"):
        scoring.on_rows(f, np.array([5, 8]), 0, "m")
    g = scoring.on_axis(np.array([5, 6]), np.ones((2, 3)), 10)
    mean = scoring.seed_mean({0: f, 1: g})
    with pytest.raises(ValueError):  # seed 1 has no forecast at row 7: the mean has none either
        scoring.on_rows(mean, np.array([7]), 0, "m")


def _scores(tw, ad):
    rows = []
    for m in tw:
        rows += [{"dataset": "dkasc", "horizon": "1 h", "forecast": "seed mean", "subset": "transition window",
                  "model": m, "nRMSE %": tw[m]},
                 {"dataset": "dkasc", "horizon": "1 h", "forecast": "seed mean", "subset": "all daytime",
                  "model": m, "nRMSE %": ad[m]}]
    return pd.DataFrame(rows)


def test_rival_choice_rule():
    pool = ["B1a", "xlstm", "tcn_bilstm"]
    s = _scores({"B1a": 6.3, "xlstm": 6.2801, "tcn_bilstm": 6.28}, {"B1a": 5, "xlstm": 5, "tcn_bilstm": 6})
    assert scoring.select_rival(s, pool, "1 h")["rival"] == "tcn_bilstm"  # no tolerance
    s = _scores({"B1a": 6.3, "xlstm": 6.28, "tcn_bilstm": 6.28}, {"B1a": 5, "xlstm": 5.5, "tcn_bilstm": 5.4})
    assert scoring.select_rival(s, pool, "1 h")["rival"] == "tcn_bilstm"  # exact tie: lower all-daytime nRMSE
    s = _scores({"B1a": 6.3, "xlstm": 6.28, "tcn_bilstm": 6.28}, {"B1a": 5, "xlstm": 5.4, "tcn_bilstm": 5.4})
    assert scoring.select_rival(s, pool, "1 h")["rival"] == "xlstm"  # still tied: earlier in the pool list
    with pytest.raises(ValueError, match="pool not complete"):
        scoring.select_rival(s, pool + ["Chronos-2"], "1 h")
    assert scoring.RIVAL_POOL[:4] == ["B1a", "B1b", "B2", "static ensemble"]


def test_pair_average_and_component_pool():
    a = {"seed mean": np.full((4, 3), 1.0), "seed 0": np.full((4, 3), 2.0)}
    b = {"seed mean": np.full((4, 3), 3.0), "seed 0": np.full((4, 3), np.nan)}
    avg = scoring.pair_average({"xlstm": a, "timexer": b}, ("xlstm", "timexer"))
    assert (avg["seed mean"] == 2.0).all() and np.isnan(avg["seed 0"]).all()  # a gap stays a gap
    assert scoring.COMPONENT_POOL == ["xlstm", "mamba", "timexer", "xlstm+mamba", "xlstm+timexer", "mamba+timexer",
                                      "static ensemble", "B1a", "B1b", "B2"]
    assert not set(scoring.COMPONENT_POOL) & {"cnn_bilstm_att", "tcn_bilstm", "LightGBM", "Chronos-2"}


def test_version_rule_lowest_mean_and_tie_to_three_branches():
    from pvtr.selection import choose_version, version_candidates

    c = version_candidates(0.1)
    assert c == ["trgnet-l0.1", "trgnet-xlstm+mamba-l0.1", "trgnet-xlstm+timexer-l0.1", "trgnet-mamba+timexer-l0.1"]
    s = {n: {"1 h": 7.0, "4 h": 8.0} for n in c}
    s["trgnet-mamba+timexer-l0.1"] = {"1 h": 6.0, "4 h": 8.5}  # mean 7.25 < 7.5
    got = choose_version(s, 0.1)
    assert got["model"] == "trgnet-mamba+timexer-l0.1" and got["branches"] == ["mamba", "timexer"]
    s["trgnet-l0.1"] = {"1 h": 6.5, "4 h": 8.0}  # exact tie with the pair: three branches win
    assert choose_version(s, 0.1)["model"] == "trgnet-l0.1"
    with pytest.raises(ValueError):
        choose_version({n: s[n] for n in c[:3]}, 0.1)  # a candidate missing
    with pytest.raises(ValueError):
        choose_version({**s, "trgnet-l0": {"1 h": 1.0, "4 h": 1.0}}, 0.1)  # the no-BCE control is not a candidate


def test_single_forecast_models_take_part_in_the_rival_choice():
    import importlib.util

    from pvtr.provenance import ROOT

    spec = importlib.util.spec_from_file_location("select_rivals_under_test", ROOT / "scripts" / "select_rivals.py")
    sr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sr)
    rows = [{"dataset": "dkasc", "horizon": "1 h", "subset": sub, "model": m, "forecast": tag, "nRMSE %": v}
            for m, tag, v in (("a", "seed mean", 5.0), ("smart persistence", "single", 4.0))
            for sub in ("transition window", "all daytime")]
    s = sr.with_single_as_mean(pd.DataFrame(rows))
    assert scoring.select_rival(s, ["a", "smart persistence"], "1 h")["rival"] == "smart persistence"
    bad = pd.DataFrame(rows + [{**rows[2], "forecast": "seed mean"}])
    with pytest.raises(SystemExit):
        sr.with_single_as_mean(bad)
