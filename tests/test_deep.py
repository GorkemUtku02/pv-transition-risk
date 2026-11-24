import numpy as np
import pytest
from tests.conftest import CAP, synthetic

from pvtr import config
from pvtr.deep import windows
from pvtr.experiments import power_target
from pvtr.prepare import prepare


def _data(raw):
    return windows.build(prepare(raw, CAP))


def test_windows_shapes_and_alignment(raw):
    df = prepare(raw, CAP)
    d = windows.build(df)
    assert d.columns[-1] == "p" and np.isfinite(d.frame).all() and np.isfinite(d.future).all()
    assert d.frame.shape == (len(df), len(d.columns)) and d.target.shape == (len(df), len(config.HORIZONS))
    o = d.origins("train")
    assert len(o) > 0 and o.min() >= windows.INPUT_STEPS - 1
    assert set(d.split[o]) == {"train"} and np.isfinite(d.target[o]).any(axis=1).all()
    rows = o[:, None] + windows.window_offsets()[None, :]
    assert (rows[:, -1] == o).all()  # the window ends at the origin
    for j, h in enumerate(config.HORIZONS.values()):
        np.testing.assert_allclose(d.target[:, j], power_target(df, h).to_numpy(), equal_nan=True, rtol=1e-6)
        pcs = (df["Pcs"].shift(-h) / CAP).fillna(0).to_numpy()
        np.testing.assert_allclose(d.future[:, 3 * j], pcs, rtol=1e-6)


def test_inputs_do_not_see_the_future():
    raw = synthetic(seed=3)
    t0 = raw.index[60 * 96 + 50]  # mid-day
    changed = raw.copy()
    changed.loc[changed.index > t0] *= 1.7
    a, b = _data(raw), _data(changed)
    upto = np.flatnonzero(a.index <= t0)
    np.testing.assert_array_equal(a.frame[upto], b.frame[upto])
    for j, h in enumerate(config.HORIZONS.values()):
        known = upto[upto + h < len(a.index)]
        known = known[a.index[known + h] <= t0]
        np.testing.assert_array_equal(a.future[known, 3 * j:3 * j + 3], b.future[known, 3 * j:3 * j + 3])


def test_usable_targets_stay_in_the_split_and_on_the_same_day(raw):
    """Regression guard for leakage rule 5: the known-future clear-sky value is only known when t and t+h are on
    the same day, and no target may cross a split boundary (test start included)."""
    d = _data(raw)
    for j, h in enumerate(config.HORIZONS.values()):
        t = np.flatnonzero(np.isfinite(d.target[:, j]))
        assert len(t) > 0
        assert (d.split[t + h] == d.split[t]).all()
        assert (d.index[t + h].normalize() == d.index[t].normalize()).all()


torch = pytest.importorskip("torch")


def test_masked_mse_ignores_missing_targets():
    from pvtr.deep.train import masked_mse

    pred = torch.tensor([[1.0, 2.0, 0.0], [3.0, 0.0, 0.0]])
    y = torch.tensor([[0.0, float("nan"), float("nan")], [1.0, 1.0, float("nan")]])
    # horizon 1: errors 1 and 2 -> mean 2.5; horizon 2: one error of 1 -> 1; horizon 3: no target, left out
    assert float(masked_mse(pred, y)) == pytest.approx((2.5 + 1.0) / 2)


@pytest.mark.parametrize("name", ["xlstm", "mamba", "timexer"])
def test_experts_forward_backward(name):
    from pvtr.deep.experts import make_expert, n_parameters

    torch.manual_seed(0)
    m = make_expert(name, n_inputs=13, n_future=9)
    x, z = torch.randn(4, windows.INPUT_STEPS, 13), torch.randn(4, 9)
    y = m(x, z)
    assert y.shape == (4, 3)
    y.sum().backward()
    assert n_parameters(m) > 50_000
    assert all(torch.isfinite(p.grad).all() for p in m.parameters() if p.grad is not None)


def test_fit_runs_and_is_reproducible(raw):
    from pvtr.deep.experts import make_expert
    from pvtr.deep.train import TrainConfig, fit, set_seed

    d = _data(raw)
    cfg = TrainConfig(max_epochs=2, patience=2, limit_batches=2, batch_size=32)
    runs = []
    for _ in range(2):
        set_seed(cfg.seed)
        runs.append(fit(make_expert("timexer", d.frame.shape[1], d.future.shape[1]), d, cfg, "cpu", log=lambda s: None))
    assert runs[0]["epochs run"] == 2 and runs[0]["state"] is not None
    assert runs[0]["history"][0]["train loss"] == pytest.approx(runs[1]["history"][0]["train loss"], rel=1e-6)


def test_fit_stops_cleanly_at_the_deadline(raw):
    import time

    from pvtr.deep.experts import make_expert
    from pvtr.deep.train import TrainConfig, fit, set_seed

    d = _data(raw)
    set_seed(0)
    with pytest.raises(TimeoutError):
        fit(make_expert("dlinear", d.frame.shape[1], d.future.shape[1]), d,
            TrainConfig(max_epochs=3, patience=3, limit_batches=1, batch_size=16), "cpu", log=lambda s: None,
            deadline=time.time() - 1)


@pytest.mark.parametrize("name", ["patchtst", "itransformer", "dlinear", "cnn_bilstm_att", "tcn_bilstm"])
def test_references_forward_backward(name):
    from pvtr.deep.experts import make_expert

    torch.manual_seed(0)
    m = make_expert(name, n_inputs=12, n_future=9)
    y = m(torch.randn(4, windows.INPUT_STEPS, 12), torch.randn(4, 9))
    assert y.shape == (4, 3)
    y.sum().backward()


def test_tcn_is_causal():
    from pvtr.deep.references import TCNBiLSTM

    torch.manual_seed(0)
    tcn = TCNBiLSTM(5, 0).tcn.eval()
    x = torch.randn(1, 5, 40)
    y = tcn(x)
    x2 = x.clone()
    x2[:, :, 30:] += 5.0  # change only the future part
    assert torch.allclose(tcn(x2)[:, :, :30], y[:, :, :30])


def test_run_files_verification_and_closed_test_forecasts(raw, tmp_path):
    import json

    from pvtr.deep import runner
    from pvtr.provenance import manifest_path, write_manifest

    d = _data(raw)
    cache = tmp_path / "cache.npz"
    runner.save_cache(d, cache)
    assert runner.data_fingerprint(runner.load_cache(cache)) == runner.data_fingerprint(d)
    out = tmp_path / "run"
    task = dict(dataset="syn", model="dlinear", seed=0, cache=str(cache), out=str(out), weights=str(tmp_path / "w.pt"),
                tb=str(tmp_path / "tb"), device="cpu", threads=1, inputs=[], runs_per_gpu=2,
                train=dict(max_epochs=1, patience=1, limit_batches=2, batch_size=32))
    summary = runner.run_one(task)
    assert summary["data sha256"] == runner.data_fingerprint(d) and summary["runs sharing the GPU"] == 2
    assert set(np.load(out / runner.TEST_FILE).files) == {"row", "time", "forecast", "horizons"}  # no labels
    assert {"target", "transition"} <= set(np.load(out / "val_predictions.npz").files)
    assert runner.run_status(out) == (True, "ok")
    selection = tmp_path / "selection" / "rival.json"
    with pytest.raises(PermissionError):
        runner.load_test_forecasts(out, selection)
    selection.parent.mkdir()
    selection.write_text("{}")
    manifest_path(selection).write_text("{}")  # empty files do not open the gate
    with pytest.raises(PermissionError):
        runner.load_test_forecasts(out, selection)
    selection.write_text(json.dumps({"chosen on": "validation", "rival": {"1h": "xlstm"}}))
    write_manifest(selection)
    assert any("1h" in p for p in runner.check_selection(selection))  # 4 h rival missing
    selection.write_text(json.dumps({"chosen on": "validation", "rival": {"1h": "xlstm", "4h": "mamba"}}))
    write_manifest(selection)
    assert runner.check_selection(selection) == []
    assert runner.load_test_forecasts(out, selection)["forecast"].shape[1] == 3
    selection.write_text(json.dumps({"chosen on": "validation", "rival": {"1h": "mamba", "4h": "mamba"}}))
    assert runner.check_selection(selection)  # changed after its record was written
    (out / "history.csv").write_text("changed\n")
    assert runner.run_status(out) == (False, "history.csv missing or changed")
    (out / "summary.json.meta.json").unlink()
    assert runner.run_status(out)[0] is False
    rec_dir = tmp_path / "run2"
    rec_dir.mkdir()
    (rec_dir / "summary.json").write_text(json.dumps({"files": {}}))
    assert runner.run_status(rec_dir) == (False, "no provenance record (unfinished)")


def _train_models():
    import importlib.util
    import sys

    scripts = config.ROOT / "scripts"
    sys.path.insert(0, str(scripts))
    try:
        spec = importlib.util.spec_from_file_location("train_models_under_test", scripts / "train_models.py")
        tm = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tm)
    finally:
        sys.path.remove(str(scripts))
    return tm


def test_gpu_places_never_exceed_the_limit():
    from collections import Counter

    tm = _train_models()
    devices, busy = ["cuda:0", "cuda:1"], Counter()
    picked = []
    for _ in range(5):
        d = tm.pick_device(busy, devices, 2)
        if d is None:
            break
        busy[d] += 1
        picked.append(d)
    assert picked == ["cuda:0", "cuda:1", "cuda:0", "cuda:1"] and max(busy.values()) == 2
    busy["cuda:1"] -= 1  # a run on cuda:1 ends: the next run goes there, not to the full cuda:0
    assert tm.pick_device(busy, devices, 2) == "cuda:1"


def test_failed_run_keeps_its_traceback(tmp_path):
    tm = _train_models()
    try:
        raise RuntimeError("CUDA out of memory (test)")
    except RuntimeError as e:
        path = tm.record_failure(dict(dataset="dkasc", model="timexer", seed=0, device="cuda:0"), e, tmp_path)
    text = path.read_text(encoding="utf-8")
    assert path.name == "dkasc_timexer_seed0.txt" and "dkasc/timexer/seed0 on cuda:0" in text
    assert text.strip().splitlines()[-1] == "RuntimeError: CUDA out of memory (test)"


def test_only_one_trainer_at_a_time(tmp_path):
    tm = _train_models()
    first = tm.hold_lock(tmp_path / "train.lock")
    assert first is not None and tm.hold_lock(tmp_path / "train.lock") is None
    first.close()
    second = tm.hold_lock(tmp_path / "train.lock")
    assert second is not None
    second.close()
