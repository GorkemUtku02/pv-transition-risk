"""Decision 20: learning-rate sensitivity on DKASC (pvtr/deep/lr_check.py, scripts/run_lr_check.py,
scripts/kaggle_lr_session.py, scripts/score_lr_check.py, kaggle/launch.py)."""
import importlib.util
import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from pvtr.deep import lr_check as lc
from pvtr.deep.experts import all_models
from pvtr.deep.train import TrainConfig
from pvtr.provenance import ROOT


def _script(name):
    import sys

    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location(f"{name}_under_test", ROOT / "scripts" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_names_and_settings():
    assert lc.REFERENCE_LR == TrainConfig.lr  # the main runs' learning rate
    assert lc.models() == tuple(all_models()) and len(lc.models()) == 8
    assert sorted(lc.LRS.values()) == [3e-4, 3e-3] and lc.REFERENCE_LR not in lc.LRS.values()
    assert lc.dataset_name("lr3e-4") == "dkasc-lr3e-4" and lc.dataset_name("lr3e-3") == "dkasc-lr3e-3"
    with pytest.raises(ValueError):
        lc.dataset_name("lr1e-2")
    runs = lc.planned_runs()
    assert len(runs) == len(set(runs)) == 2 * 8 * 3
    assert "dkasc-lr3e-4/xlstm/seed0" in runs and "dkasc-lr3e-3/tcn_bilstm/seed2" in runs
    assert not any(r.startswith("dkasc/") for r in runs)  # the main runs are not redone


def test_run_lr_check_refuses_other_settings(monkeypatch):
    rl = _script("run_lr_check")
    for argv in (["--max-epochs", "30"], ["--patience", "3"], ["--models", "xlstm"], ["--datasets", "sg1"]):
        monkeypatch.setattr("sys.argv", ["run_lr_check.py", *argv])
        assert rl.main() == 2


def test_tasks_change_only_the_learning_rate(tmp_path, monkeypatch):
    rl = _script("run_lr_check")
    monkeypatch.setattr(rl, "load_protocol", lambda name, protocol: name)
    monkeypatch.setattr(rl, "windows", SimpleNamespace(build=lambda df: df))
    monkeypatch.setattr(rl, "save_cache", lambda data, path: None)
    monkeypatch.setattr(rl, "inputs_for", lambda names, protocol: [("dkasc", "data/raw/dkasc.csv.gz")])
    monkeypatch.setattr(rl, "run_status", lambda out: (False, "missing"))
    tasks = rl.build_tasks(SimpleNamespace(seeds=[0, 1, 2], smoke=False), tmp_path, 1, 2)
    assert len(tasks) == 48
    assert {t["train"]["lr"] for t in tasks} == set(lc.LRS.values())
    assert all(set(t["train"]) == {"lr"} for t in tasks)  # every other setting is TrainConfig's own
    for t in tasks:
        tag = t["dataset"].split("-", 1)[1]
        assert t["train"]["lr"] == lc.LRS[tag] and t["out"].endswith(f"{t['dataset']}/{t['model']}/seed{t['seed']}")
    assert [t["model"] for t in tasks[:12]] == ["xlstm"] * 6 + ["mamba"] * 6  # slowest first
    smoke = rl.build_tasks(SimpleNamespace(seeds=[0], smoke=True), tmp_path, 1, 2)
    assert len(smoke) == 16 and all(t["train"]["limit_batches"] == 2 and "smoke" in t["weights"] for t in smoke)


def test_kaggle_session_plan_and_launcher():
    ks = _script("kaggle_lr_session")
    assert ks.training_plan(["lrcheck"]) == [("learning-rate check", "scripts/run_lr_check.py", ["lrcheck"])]
    with pytest.raises(SystemExit):
        ks.training_plan(["lrcheck", "xlstm"])
    assert ks.training_plan(["xlstm"]) == ks._plan(["xlstm"])  # other plans unchanged
    assert ks.planned_runs(["lrcheck"], ["dkasc"], [0, 1, 2]) == lc.planned_runs([0, 1, 2])
    assert ks.planned_runs(["xlstm"], ["dkasc"], [0]) == ["dkasc/xlstm/seed0"]
    launch = (ROOT / "kaggle" / "launch.py").read_text(encoding="utf-8")
    assert '"scripts/kaggle_lr_session.py" if list(g["MODELS"]) == ["lrcheck"]' in launch


def test_rank_correlations():
    sl = _script("score_lr_check")
    a = [1.0, 2.0, 3.0, 4.0]
    assert sl.spearman(a, a) == pytest.approx(1.0) and sl.kendall_tau_b(a, a) == pytest.approx(1.0)
    assert sl.spearman(a, a[::-1]) == pytest.approx(-1.0) and sl.kendall_tau_b(a, a[::-1]) == pytest.approx(-1.0)
    assert sl.kendall_tau_b([1, 2, 3, 4], [1, 3, 2, 4]) == pytest.approx(4 / 6)
    np.testing.assert_array_equal(sl.ranks([3.0, 1.0, 3.0]), [2.5, 1.0, 2.5])


def test_summary_and_run_checks(tmp_path, monkeypatch):
    sl = _script("score_lr_check")
    ms = lc.models()
    rows = []
    for hn in ("1 h", "4 h"):
        for k, m in enumerate(ms):
            for lr in (3e-4, 1e-3, 3e-3):
                v = 10 + k + (0.5 if lr == 3e-3 else 0.0) - (0.2 if (lr == 3e-4 and m == "mamba") else 0.0)
                rows.append({"horizon": hn, "model": m, "learning rate": lr, "nRMSE %": v})
    s = sl.summarize(pd.DataFrame(rows))
    h = s["1 h"]
    assert h["models"]["mamba"]["best learning rate"] == 3e-4
    assert h["models"]["mamba"]["best minus 1e-3 (pp)"] == pytest.approx(-0.2)
    assert h["models"]["xlstm"]["best minus 1e-3 (pp)"] == pytest.approx(0.0)
    assert h["largest gain of another rate over 1e-3 (pp)"] == pytest.approx(-0.2)
    assert h["rank correlation with the order at 1e-3"]["at 0.003"]["Spearman"] == pytest.approx(1.0)
    assert h["order at 1e-3"] == list(ms)

    run = tmp_path / "run"
    run.mkdir()
    monkeypatch.setattr(sl, "run_status", lambda r: (True, "ok"))
    monkeypatch.setattr(sl, "rel_path", lambda p: str(p))
    (run / "summary.json").write_text(json.dumps({"train config": TrainConfig(lr=3e-4, seed=1).as_dict(),
                                                  "data sha256": "abc"}))
    assert sl.check_run(run, 3e-4, 1, "abc")["data sha256"] == "abc"
    for lr, seed, fp in ((3e-3, 1, "abc"), (3e-4, 2, "abc"), (3e-4, 1, "other")):
        with pytest.raises(SystemExit):
            sl.check_run(run, lr, seed, fp)
    cfg = {**TrainConfig(lr=3e-4, seed=1).as_dict(), "limit_batches": 2}  # a smoke run
    (run / "summary.json").write_text(json.dumps({"train config": cfg, "data sha256": "abc"}))
    with pytest.raises(SystemExit):
        sl.check_run(run, 3e-4, 1, "abc")
    assert set(sl.folders()) == {1e-3, 3e-4, 3e-3} and sl.folders()[1e-3].name == "dkasc"
    sl.check_hardware([{"learning rate": 1e-3, "gpu": "Tesla T4"}, {"learning rate": 3e-4, "gpu": "Tesla T4"}])
    for other in ("NVIDIA GeForce RTX 4050 Laptop GPU", None):
        with pytest.raises(SystemExit):
            sl.check_hardware([{"learning rate": 1e-3, "gpu": "Tesla T4"}, {"learning rate": 3e-3, "gpu": other}])
