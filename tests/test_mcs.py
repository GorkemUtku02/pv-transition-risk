"""pvtr/mcs.py: the model confidence set of decision 14 (T_max elimination with decision 9's bootstrap)."""
import numpy as np
import pytest

from pvtr import mcs, stats


def _sse(rng, scale, S=3, D=60, rows=10):
    """(S, D) day sums of squared errors for errors of standard deviation `scale` (pu)."""
    e = rng.normal(0, scale, size=(S, D, rows))
    return (e ** 2).sum(axis=2), np.full(D, float(rows))


def test_clearly_worse_model_leaves_first_and_equal_models_stay():
    rng = np.random.default_rng(0)
    sse = {}
    for m, scale in (("a", 0.10), ("b", 0.10), ("c", 0.10), ("bad", 0.20)):
        sse[m], n = _sse(rng, scale)
    point, boot = mcs.replicates(sse, n, 2000, np.random.default_rng(1))
    r = mcs.mcs(point, boot, 0.10)
    assert r["elimination"][0]["removed"] == "bad" and r["elimination"][0]["p"] < 0.01
    assert "bad" not in r["in the MCS"] and {"a", "b", "c"} <= set(r["in the MCS"])
    p = [r["MCS p-value"][s["removed"]] for s in r["elimination"]]
    assert p == sorted(p)  # MCS p-values never fall along the elimination
    assert max(r["MCS p-value"].values()) == 1.0 and len(r["MCS p-value"]) == 4


def test_point_loss_is_the_mean_of_per_seed_nrmse_and_draws_are_shared():
    rng = np.random.default_rng(2)
    sse = {m: _sse(rng, 0.1)[0] for m in ("x", "y")}
    n = np.full(60, 10.0)
    point, boot = mcs.replicates(sse, n, 500, np.random.default_rng(3), block=3)
    for m in sse:
        assert point[m] == pytest.approx(float(stats.nrmse(sse[m].sum(axis=1), n.sum()).mean()))
        assert boot[m].shape == (500,)
    same, _ = mcs.replicates({"x": sse["x"], "x2": sse["x"]}, n, 50, np.random.default_rng(4))
    assert same["x"] == same["x2"]
    with pytest.raises(ValueError):
        mcs.replicates({"x": sse["x"], "short": sse["x"][:2]}, n, 10, np.random.default_rng(5))


def test_independent_seed_indices_change_only_the_bootstrap():
    rng = np.random.default_rng(6)
    sse = {m: _sse(rng, 0.1)[0] for m in ("x", "y")}
    n = np.full(60, 10.0)
    p1, b1 = mcs.replicates(sse, n, 300, np.random.default_rng(7), paired_seeds=True)
    p2, b2 = mcs.replicates(sse, n, 300, np.random.default_rng(7), paired_seeds=False)
    assert p1 == p2 and not np.allclose(b1["y"], b2["y"])


def test_model_set_must_equal_table_minus_oracle():
    import importlib.util
    import sys

    import pandas as pd

    pytest.importorskip("torch")  # the script imports the model registry through score_test_split
    from pvtr.provenance import ROOT

    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("mcs_script_under_test", ROOT / "scripts" / "model_confidence_set.py")
    mx = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mx)
    scores = pd.DataFrame({"model": ["a", "b", "trgnet-oracle-l0.1"]})
    mx.check_model_set(["a", "b"], scores, "trgnet-oracle-l0.1")
    for bad in (["a"], ["a", "b", "c"], ["a", "b", "b"]):
        with pytest.raises(SystemExit):
            mx.check_model_set(bad, scores, "trgnet-oracle-l0.1")
