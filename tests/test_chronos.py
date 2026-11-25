"""Chronos-2 run (decision 8): inputs per origin, output files, no labels in the test file. Uses a tiny randomly
initialised Chronos-2 network; the real weights are only loaded on Kaggle."""
import importlib.util

import numpy as np
import pytest
from tests.conftest import CAP

from pvtr.deep import windows
from pvtr.prepare import prepare

pytest.importorskip("chronos")
torch = pytest.importorskip("torch")


def _script():
    from pvtr.provenance import ROOT

    spec = importlib.util.spec_from_file_location("run_chronos_under_test", ROOT / "scripts" / "run_chronos.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _tiny_pipeline():
    from chronos.chronos2 import Chronos2CoreConfig, Chronos2Model, Chronos2Pipeline

    torch.manual_seed(0)
    cfg = Chronos2CoreConfig(d_model=16, d_kv=8, d_ff=32, num_layers=1, num_heads=2,
                             chronos_config=dict(context_length=128, output_patch_size=16, input_patch_size=16,
                                                 input_patch_stride=16,
                                                 quantiles=[0.01, 0.05, *np.round(np.arange(0.1, 0.95, 0.1), 2).tolist(), 0.95, 0.99],
                                                 max_output_patches=1, use_reg_token=True, use_arcsinh=True))
    return Chronos2Pipeline(Chronos2Model(cfg).eval())


def test_inputs_use_the_window_and_the_known_future_only(raw):
    rc = _script()
    df = prepare(raw, CAP)
    s = rc.series(df)
    t = 500
    task = rc.task(s, t)
    assert len(task["target"]) == windows.INPUT_STEPS and task["target"][-1] == s["target"][t]
    assert set(task["past_covariates"]) == {"pcs", "TSI", "T", "RH"}  # no DHI in the synthetic data
    assert all(len(v) == windows.INPUT_STEPS for v in task["past_covariates"].values())
    assert list(task["future_covariates"]) == ["pcs"]
    assert np.array_equal(task["future_covariates"]["pcs"], s["pcs"][t + 1:t + 17], equal_nan=True)


def test_run_writes_a_verified_run_without_test_labels(raw, tmp_path):
    from pvtr.deep import runner

    rc = _script()
    df = prepare(raw, CAP)
    s = rc.run("syn", _tiny_pipeline(), tmp_path, {"model id": "tiny test network"}, df=df, inputs=[])
    out = tmp_path / "syn" / "chronos2" / "seed0"
    assert runner.run_status(out) == (True, "ok")
    test = np.load(out / runner.TEST_FILE)
    assert set(test.files) == {"row", "time", "forecast", "horizons"}
    val = np.load(out / "val_predictions.npz")
    assert val["forecast"].shape == (len(val["row"]), 3) and np.isfinite(val["forecast"]).all()
    assert (val["forecast"] >= 0).all() and s["zero-shot"] is True
