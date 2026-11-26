"""Transfer (decision 10): DHI-free source frame, same window columns as a target without DHI, applied runs."""
import numpy as np
import pytest
from tests.conftest import CAP, synthetic

from pvtr import transfer as tr
from pvtr.deep import windows
from pvtr.prepare import prepare


def _frames():
    src = prepare(synthetic(days=50, seed=0), CAP)
    src["DHI"] = 0.3 * src["TSI"]  # a DKASC-like frame with DHI
    tgt = prepare(synthetic(days=50, seed=1), CAP)  # a State-Grid-like frame without DHI
    return src, tgt


def test_without_dhi_gives_the_target_columns_and_keeps_attrs():
    src, tgt = _frames()
    assert "dhi" in windows.build(src).columns
    nodhi = tr.without_dhi(src)
    assert "DHI" not in nodhi and nodhi.attrs == src.attrs and "DHI" in src  # the original is untouched
    assert windows.build(nodhi).columns == windows.build(tgt).columns


def test_plan_names_and_targets():
    assert tr.MODELS == ("trgnet-l0.1", "trgnet-l0", "xlstm", "mamba", "timexer")
    assert [tr.target_name(t) for t in tr.TARGETS] == ["sg1-transfer", "sg2-transfer", "sg6-transfer"]


torch = pytest.importorskip("torch")


def test_apply_run_writes_a_verified_run_without_test_labels(tmp_path):
    from pvtr.deep import runner

    src, tgt = _frames()
    nodhi = tr.without_dhi(src)
    data = windows.build(nodhi)
    cache = tmp_path / "cache.npz"
    runner.save_cache(data, cache)
    run_dir, weights = tmp_path / "src" / "timexer" / "seed0", tmp_path / "w.pt"
    tr.run_task(dict(dataset="syn-nodhi", model="timexer", seed=0, cache=str(cache), out=str(run_dir),
                     weights=str(weights), tb=str(tmp_path / "tb"), device="cpu", threads=1, inputs=[],
                     runs_per_gpu=1, train=dict(max_epochs=1, patience=1, limit_batches=2, batch_size=16)))
    out = tmp_path / "tgt" / "timexer" / "seed0"
    s = tr.apply_run(run_dir, weights, data.columns, tgt, "syn", out, [], "cpu")
    assert runner.run_status(out) == (True, "ok") and s["transfer"] is True and s["dataset"] == "syn-transfer"
    assert s["source run"] == f"{tr.SOURCE}/timexer/seed0"  # a portable name, not a machine path
    test = np.load(out / runner.TEST_FILE)
    assert set(test.files) == {"row", "time", "forecast", "horizons"}
    assert np.isfinite(np.load(out / "val_predictions.npz")["forecast"]).all()
    with pytest.raises(ValueError):  # a target with other columns is refused (here: the frame with DHI)
        tr.apply_run(run_dir, weights, data.columns, src, "syn", tmp_path / "bad", [], "cpu")
