"""Helpers of scripts/score_transfer.py (decision 10): the comparator rebuilt from DHI-free members, the checks on the
applied runs. Synthetic files only; no run or test split is read."""
import importlib.util
import json

import numpy as np
import pytest

pytest.importorskip("torch")  # the script imports the model registry through score_test_split


def _mod():
    import sys

    from pvtr.provenance import ROOT

    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("score_transfer_under_test", ROOT / "scripts" / "score_transfer.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_comparator_is_rebuilt_from_dhi_free_members_only():
    st = _mod()
    a = {"seed 0": np.ones((4, 3)), "seed mean": np.ones((4, 3))}
    b = {"seed 0": 3 * np.ones((4, 3)), "seed mean": 3 * np.ones((4, 3))}
    fc = {"xlstm": a, "mamba": b}
    assert st.comparator_forecast(fc, "xlstm") is a
    pair = st.comparator_forecast(fc, "xlstm+mamba")
    assert np.allclose(pair["seed 0"], 2) and np.allclose(pair["seed mean"], 2)
    with pytest.raises(SystemExit):  # a combination has no DHI-free counterpart in decision 10
        st.comparator_forecast(fc, "static ensemble")


def _applied(tmp_path, name, seeds, **over):
    for s in seeds:
        d = tmp_path / name / f"seed{s}"
        d.mkdir(parents=True)
        summ = {"transfer": True, "source run": f"dkasc-nodhi/{name}/seed{s}", "source data sha256": "abc",
                "irradiance input": {"raw column": "Total solar irradiance (W/m2)"}}
        summ.update(over)
        (d / "summary.json").write_text(json.dumps(summ), encoding="utf-8")


def test_check_applied_accepts_a_named_source_and_the_tsi_column(tmp_path):
    st = _mod()
    _applied(tmp_path, "xlstm", st.SEEDS)
    assert st.check_applied(tmp_path, "xlstm", "abc") == {"irradiance input": ["Total solar irradiance (W/m2)"]}
    with pytest.raises(SystemExit):  # applied from a source on other windows
        st.check_applied(tmp_path, "xlstm", "other")


@pytest.mark.parametrize("over", [{"source run": "/tmp/x"}, {"transfer": False},
                                  {"irradiance input": {"raw column": "Global horizontal irradiance (W/m2)"}},
                                  {"irradiance input": None}])
def test_check_applied_refuses(tmp_path, over):
    st = _mod()
    _applied(tmp_path, "mamba", st.SEEDS, **over)
    with pytest.raises(SystemExit):
        st.check_applied(tmp_path, "mamba", "abc")


def _weights_file(tmp_path, st, bad=None):
    from pvtr.provenance import write_manifest

    runs = {f"{m}/seed{s}": {"weights sha256": f"w-{m}-{s}", "ok": True} for m in st.tr.MODELS for s in st.SEEDS}
    if bad:
        runs[bad]["ok"] = False
    path = tmp_path / "transfer_weights.json"
    path.write_text(json.dumps({"runs": runs, "all ok": bad is None}), encoding="utf-8")
    write_manifest(path, [])
    return path


def test_weights_check_needs_every_run_checked_and_the_recorded_file(tmp_path):
    st = _mod()
    path = _weights_file(tmp_path, st)
    w = st.weights_check(path)
    assert w["xlstm/seed0"] == "w-xlstm-0" and len(w) == len(st.tr.MODELS) * len(st.SEEDS)
    path.write_text(path.read_text(encoding="utf-8").replace("w-xlstm-0", "w-other"), encoding="utf-8")
    with pytest.raises(SystemExit):  # the file no longer matches its record
        st.weights_check(path)
    with pytest.raises(SystemExit):  # one run failed the check
        st.weights_check(_weights_file(tmp_path / "b" if (tmp_path / "b").mkdir() is None else tmp_path, st,
                                       bad="mamba/seed1"))
    with pytest.raises(SystemExit):  # no check on file
        st.weights_check(tmp_path / "missing.json")


def test_check_applied_refuses_weights_other_than_the_checked_ones(tmp_path):
    st = _mod()
    _applied(tmp_path, "xlstm", st.SEEDS, **{"weights sha256": "w-xlstm-0"})
    with pytest.raises(SystemExit):  # seeds 1 and 2 carry the same hash as seed 0 here
        st.check_applied(tmp_path, "xlstm", "abc", {f"xlstm/seed{s}": f"w-xlstm-{s}" for s in st.SEEDS})


def _inputs_mod():
    import sys

    from pvtr.provenance import ROOT

    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("check_score_inputs_under_test",
                                                  ROOT / "scripts" / "check_score_inputs.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_expected_run_sets_are_complete():
    ci = _inputs_mod()
    from pvtr import transfer as tr

    t = ci.expected_runs("test_inference.json")
    assert len(t) == 52 and "results/deep/dkasc/chronos2/seed0" in t  # 8 deep models and 9 TRG-Net names x 3, + 1
    x = ci.expected_runs("transfer_inference.json")
    assert len(x) == 2 * len(tr.MODELS) * 3 + len(tr.TARGETS) * (len(tr.MODELS) * 3 + 1)


def test_input_check_fails_on_a_record_without_forecast_inputs(tmp_path):
    ci = _inputs_mod()
    from pvtr.provenance import write_manifest

    res = tmp_path / "test_inference.json"
    res.write_text("{}", encoding="utf-8")
    write_manifest(res, [])
    rec = ci.check(res)
    assert rec["result matches its record"] and rec["runs in the record"] == 0 and not rec["ok"]
