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


def test_names_and_settings():
    assert ft.dataset_name("sg1", "ft4w") == "sg1-ft4w" and ft.dataset_name("sg6", "4w") == "sg6-4w"
    for bad in (("dkasc", "ft4w"), ("sg1", "ft")):
        with pytest.raises(ValueError):
            ft.dataset_name(*bad)
    assert set(ft.SCRATCH_MODELS) < set(ft.MODELS) and ft.FT_LR < 1e-3 and ft.LAST_DAYS == 28
    rf = _script("run_finetune")

    assert set(rf.ORDER) == {*ft.REGIMES, ft.SCRATCH_REGIME}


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
    from pvtr.provenance import manifest_path, rel_path

    def make(fam, lr, start):
        for s in (0, 1, 2):
            run = tmp_path / fam / "xlstm" / f"seed{s}"
            run.mkdir(parents=True, exist_ok=True)
            (run / "summary.json").write_text(json.dumps({"train config": {"lr": lr}}))
            start_path = rel_path(ft.transfer_summary("sg1", "xlstm", s))
            inputs = [{"role": sf.START_ROLE, "path": start_path}] if start else []
            manifest_path(run / "summary.json").write_text(json.dumps({"inputs": inputs}))
        return tmp_path / fam

    sf.check_training(make("a", ft.FT_LR, True), "xlstm", sf.FT_LAST, "sg1")
    sf.check_training(make("b", 1e-3, False), "xlstm", sf.SC_LAST, "sg1")
    with pytest.raises(SystemExit):
        sf.check_training(make("c", 1e-3, True), "xlstm", sf.FT_LAST, "sg1")
    with pytest.raises(SystemExit):
        sf.check_training(make("d", ft.FT_LR, False), "xlstm", sf.FT_LAST, "sg1")
    with pytest.raises(SystemExit):
        sf.check_training(make("e", 1e-3, True), "xlstm", sf.SC_ALL, "sg1")
