"""Decision 19: fine-tuning at the State Grid stations (pvtr/deep/finetune.py, scripts/run_finetune.py,
scripts/score_finetune.py)."""
import importlib.util
import json

import numpy as np
import pytest
from tests.conftest import CAP

from pvtr.deep import finetune as ft
from pvtr.deep import windows
from pvtr.prepare import prepare


def _data(raw):
    return windows.build(prepare(raw, CAP))


def _script(name):
    import sys

    from pvtr.provenance import ROOT

    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location(f"{name}_under_test", ROOT / "scripts" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_last_days_keeps_only_the_last_days_of_the_training_split(raw):
    d = _data(raw)
    cut = ft.last_days(d, 10)
    train_dates = np.unique(np.asarray(d.index.normalize())[d.split == "train"])
    kept = np.unique(np.asarray(cut.index.normalize())[cut.split == "train"])
    np.testing.assert_array_equal(kept, train_dates[-10:])
    assert set(cut.split[d.split != "train"]) == set(d.split[d.split != "train"])  # val and test unchanged
    assert set(cut.split[(d.split == "train") & (cut.split != "train")]) == {"before"}
    for name in ("frame", "future", "target", "transition"):
        np.testing.assert_array_equal(getattr(cut, name), getattr(d, name))
    o = cut.origins("train")
    assert len(o) > 0 and set(np.asarray(cut.index.normalize())[o]) <= set(train_dates[-10:])
    np.testing.assert_array_equal(cut.origins("val"), d.origins("val"))
    np.testing.assert_array_equal(cut.origins("test"), d.origins("test"))
    from pvtr.deep import runner

    assert runner.data_fingerprint(cut) != runner.data_fingerprint(d)
    with pytest.raises(ValueError):
        ft.last_days(d, len(train_dates) + 1)
    import dataclasses

    gap = np.asarray(d.split).astype(object)
    gap[np.asarray(d.index.normalize()) == train_dates[-3]] = "missing"  # a date without training rows
    with pytest.raises(ValueError):  # the period would have a gap
        ft.last_days(dataclasses.replace(d, split=gap.astype(str)), 10)


def test_names_and_settings():
    assert ft.dataset_name("sg1", "ft4w") == "sg1-ft4w" and ft.dataset_name("sg6", "4w") == "sg6-4w"
    for bad in (("dkasc", "ft4w"), ("sg1", "ft8w"), ("sg2", "ft")):
        with pytest.raises(ValueError):
            ft.dataset_name(*bad)
    assert set(ft.SCRATCH_MODELS) < set(ft.MODELS) and ft.FT_LR < 1e-3 and ft.LAST_DAYS == 28
    rf = _script("run_finetune")

    assert set(rf.ORDER) == {*ft.REGIMES, ft.SCRATCH_REGIME} and rf.ORDER[0] == ft.SCRATCH_REGIME


def test_run_finetune_refuses_other_epochs_or_patience(monkeypatch):
    rf = _script("run_finetune")
    for argv in (["--max-epochs", "30"], ["--patience", "3"]):
        monkeypatch.setattr("sys.argv", ["run_finetune.py", *argv])
        assert rf.main() == 2


def test_start_weights_come_from_the_transfer_run(tmp_path):
    run = tmp_path / "sg1-transfer" / "xlstm" / "seed0"
    run.mkdir(parents=True)
    (run / "summary.json").write_text(json.dumps({"transfer": True, "source run": "dkasc-nodhi/xlstm/seed0",
                                                  "weights sha256": "abc"}))
    assert ft.start_weights("sg1", "xlstm", 0, deep=tmp_path) == "abc"
    (run / "summary.json").write_text(json.dumps({"transfer": True, "source run": "dkasc-nodhi/mamba/seed0",
                                                  "weights sha256": "abc"}))
    with pytest.raises(ValueError):
        ft.start_weights("sg1", "xlstm", 0, deep=tmp_path)


torch = pytest.importorskip("torch")


def test_loading_factory_loads_the_start_weights(tmp_path):
    def factory():
        return torch.nn.Linear(3, 2)

    torch.manual_seed(1)
    start = factory()
    path = tmp_path / "w.pt"
    torch.save(start.state_dict(), path)
    torch.manual_seed(2)
    loaded = ft._loading(factory, str(path))()
    for k, v in start.state_dict().items():
        assert torch.equal(loaded.state_dict()[k], v)
    other = tmp_path / "other.pt"
    torch.save(torch.nn.Linear(4, 2).state_dict(), other)
    with pytest.raises(RuntimeError):  # strict: a different architecture does not load
        ft._loading(factory, str(other))()


def test_finetuned_run_starts_from_checked_weights(raw, tmp_path, monkeypatch):
    from pvtr.deep import experts, runner
    from pvtr.provenance import sha256_file

    monkeypatch.setattr(experts, "make_expert", experts.make_expert)  # restored after the test
    d = _data(raw)
    cache = tmp_path / "cache.npz"
    runner.save_cache(d, cache)
    base = dict(model="dlinear", seed=0, cache=str(cache), tb=str(tmp_path / "tb"), device="cpu", threads=1,
                inputs=[], runs_per_gpu=1, train=dict(max_epochs=1, patience=1, limit_batches=2, batch_size=32))
    runner.run_one(dict(base, dataset="src", out=str(tmp_path / "src"), weights=str(tmp_path / "src.pt")))
    task = dict(base, dataset="syn-ft", out=str(tmp_path / "ft"), weights=str(tmp_path / "ft.pt"),
                init=str(tmp_path / "src.pt"), train=dict(base["train"], lr=ft.FT_LR))
    with pytest.raises(ValueError):  # wrong SHA-256: stops before training
        ft.run_task(dict(task, **{"init sha256": "0" * 64}))
    assert not (tmp_path / "ft" / "summary.json").exists()
    summary = ft.run_task(dict(task, **{"init sha256": sha256_file(tmp_path / "src.pt")}))
    assert summary["train config"]["lr"] == ft.FT_LR and summary["dataset"] == "syn-ft"
    assert runner.run_status(tmp_path / "ft") == (True, "ok")
    with pytest.raises(RuntimeError):  # the factory is already replaced in this process
        ft.run_finetune(dict(task, **{"init sha256": sha256_file(tmp_path / "src.pt")}))


def test_score_finetune_checks_how_a_run_was_trained(tmp_path):
    sf = _script("score_finetune")
    from pvtr.deep.train import TrainConfig
    from pvtr.provenance import manifest_path, rel_path

    deep = tmp_path / "deep"
    for s in (0, 1, 2):
        summ = ft.transfer_summary("sg1", "xlstm", s, deep)
        summ.parent.mkdir(parents=True, exist_ok=True)
        summ.write_text(json.dumps({"transfer": True, "source run": f"{ft.SOURCE}/xlstm/seed{s}",
                                    "weights sha256": f"w{s}"}))

    def make(fam, lr, start, weights="ok", **change):
        for s in (0, 1, 2):
            run = tmp_path / fam / "xlstm" / f"seed{s}"
            run.mkdir(parents=True, exist_ok=True)
            cfg = {**TrainConfig(lr=lr, seed=s).as_dict(), **change}
            (run / "summary.json").write_text(json.dumps({"train config": cfg}))
            inputs = []
            if start:
                inputs.append({"role": sf.START_ROLE, "path": rel_path(ft.transfer_summary("sg1", "xlstm", s, deep))})
            if weights:
                inputs.append({"role": sf.WEIGHTS_ROLE, "sha256": f"w{s}" if weights == "ok" else "other"})
            manifest_path(run / "summary.json").write_text(json.dumps({"inputs": inputs}))
        return tmp_path / fam

    sf.check_training(make("a", ft.FT_LR, True), "xlstm", sf.FT_LAST, "sg1", deep)
    sf.check_training(make("b", 1e-3, False, weights=None), "xlstm", sf.SC_LAST, "sg1", deep)
    bad = [(make("c", 1e-3, True), sf.FT_LAST),  # learning rate
           (make("d", ft.FT_LR, False), sf.FT_LAST),  # no start in the record
           (make("e", ft.FT_LR, True, weights="other"), sf.FT_LAST),  # other weights
           (make("f", ft.FT_LR, True, patience=3), sf.FT_LAST),  # another setting
           (make("g", 1e-3, False, weights=None, limit_batches=2), sf.SC_LAST),  # a smoke run
           (make("h", 1e-3, True), sf.SC_ALL)]  # a from-scratch run with a start
    for folder, fam in bad:
        with pytest.raises(SystemExit):
            sf.check_training(folder, "xlstm", fam, "sg1", deep)



def test_score_finetune_accepts_either_index_unit(tmp_path):
    """The same windows hash differently with an ns or a us index (Kaggle and the project computer); a run is
    accepted on either fingerprint of the windows rebuilt for scoring, and on no other."""
    import sys

    from pvtr.provenance import ROOT

    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("sf_units", ROOT / "scripts" / "score_finetune.py")
    sf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sf)
    assert sf.INDEX_UNITS == ("ns", "us")
    fps = {"ns": "a" * 64, "us": "b" * 64}
    run = tmp_path / "m" / "seed0"
    run.mkdir(parents=True)
    for sha in fps.values():
        (run / "summary.json").write_text(json.dumps({"data sha256": sha}))
        assert sf.run_fingerprint(tmp_path, "m", fps) == sha
    (run / "summary.json").write_text(json.dumps({"data sha256": "c" * 64}))
    with pytest.raises(SystemExit):
        sf.run_fingerprint(tmp_path, "m", fps)
