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
