import importlib.util
import json

from pvtr.provenance import ROOT


def _session():
    spec = importlib.util.spec_from_file_location("kaggle_session_under_test", ROOT / "scripts" / "kaggle_session.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _launcher_cell():
    nb = json.loads((ROOT / "kaggle" / "pvtr_train.ipynb").read_text(encoding="utf-8"))
    return next("".join(c["source"]) for c in nb["cells"] if c.get("id") == "run")


def test_notebook_check(tmp_path):
    ks = _session()
    assert ks.notebook_check(None)["launcher cell is the committed one"] is None
    f = tmp_path / "cells.json"
    f.write_text(json.dumps([]))
    assert ks.notebook_check(f)["note"] == "input history not available"
    plan = 'MODELS = ["dlinear"]'
    f.write_text(json.dumps(["", plan, _launcher_cell() + "\n"]))
    got = ks.notebook_check(f)
    assert got["launcher cell is the committed one"] is True and plan in got["cells"]
    f.write_text(json.dumps([plan, _launcher_cell().replace("HOURS=HOURS", "HOURS=99")]))
    assert ks.notebook_check(f)["launcher cell is the committed one"] is False


def test_launcher_is_in_the_package():
    from pvtr.provenance import package_members

    files = {p.relative_to(ROOT).as_posix(): "x" for p in (ROOT / "kaggle").iterdir() if p.is_file()}
    assert {"kaggle/launch.py", "kaggle/pvtr_train.ipynb"} <= set(package_members(files))
    assert '"kaggle" / "launch.py"' in _launcher_cell()


def test_copy_data_restores_names_and_bytes(tmp_path):
    import gzip

    ks = _session()
    raw = tmp_path / "input" / "pvtr-veri" / "raw"
    (raw / "solar_stations").mkdir(parents=True)
    gz = gzip.compress(b"a,b\n1,2\n")
    (raw / ("dkasc_kesit_2019.csv.gz" + ks.DATA_SUFFIX)).write_bytes(gz)
    (raw / "solar_stations" / ("Solar station site 1 (Nominal capacity-50MW).xlsx" + ks.DATA_SUFFIX)).write_bytes(b"x")
    out = tmp_path / "data" / "raw"
    assert ks.copy_data(tmp_path / "input", out) == ["dkasc_kesit_2019.csv.gz",
                                                     "solar_stations/Solar station site 1 (Nominal capacity-50MW).xlsx"]
    assert (out / "dkasc_kesit_2019.csv.gz").read_bytes() == gz
    unpacked = tmp_path / "input2" / "pvtr-veri" / "raw"  # what Kaggle makes of a plain .gz upload
    unpacked.mkdir(parents=True)
    (unpacked / "dkasc_kesit_2019.csv").write_bytes(b"a,b\n1,2\n")
    import pytest

    with pytest.raises(FileNotFoundError, match="dkasc_kesit_2019.csv"):
        ks.copy_data(tmp_path / "input2", out)


def test_zip_layout_of_a_session_zip():
    import importlib.util

    spec = importlib.util.spec_from_file_location("import_under_test", ROOT / "scripts" / "import_kaggle_results.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    names = ["results/deep/dkasc/xlstm/seed0/summary.json", "results/deep/dkasc/xlstm/seed0/summary.json.meta.json",
             "results/deep/sg1/mamba/seed2/history.csv", "results/kaggle/session-X.json",
             "results/kaggle/session-X.json.meta.json", "results/tests/linux-cuda.xml",
             "results/tests/linux-cuda.xml.meta.json", "results/data_verification.csv",
             "results/data_verification.csv.meta.json", "runs/tb/dkasc/xlstm/seed0/events", "runs/weights/x.pt"]
    parts = mod.zip_layout(names)
    assert parts["runs"] == ["results/deep/dkasc/xlstm/seed0", "results/deep/sg1/mamba/seed2"]
    assert parts["records"] == ["results/kaggle/session-X.json", "results/tests/linux-cuda.xml"]
    assert parts["local"] == ["runs/tb/dkasc/xlstm/seed0/events", "runs/weights/x.pt"]


def test_training_plan_sends_trgnet_runs_to_their_own_script():
    ks = _session()
    plan = ks.training_plan(["xlstm", "trgnet-l0.01", "dlinear", "trgnet-l0"])
    assert plan == [("training", "scripts/train_models.py", ["xlstm", "dlinear"]),
                    ("training TRG-Net", "scripts/train_trgnet.py", ["trgnet-l0.01", "trgnet-l0"])]
    assert ks.training_plan(["trgnet-l0"]) == [("training TRG-Net", "scripts/train_trgnet.py", ["trgnet-l0"])]
    plan = ks.training_plan(["chronos2", "xlstm", "trgnet-l0.1"])
    assert [p[0] for p in plan] == ["training", "training TRG-Net", "Chronos-2"] and plan[0][2] == ["xlstm"]
    t = ks.planned_runs(["transfer"], ["dkasc"], [0])
    assert "dkasc-nodhi/trgnet-l0.1/seed0" in t and "sg6-transfer/timexer/seed0" in t and "sg1-transfer/chronos2/seed0" in t
    assert len(t) == 5 + 3 * 5 + 3 and ks.training_plan(["transfer"])[0][1] == "scripts/run_transfer.py"
    assert ks.planned_runs(["chronos2", "xlstm"], ["dkasc"], [0, 1]) == ["dkasc/chronos2/seed0", "dkasc/xlstm/seed0",
                                                                       "dkasc/xlstm/seed1"]
