"""Decision 12: the exploratory lambda runs (pvtr.deep.trg_extra) and the family of scripts/lambda_extension.py."""
import importlib.util
import sys

import pytest

from pvtr.deep.trg_extra import EXTRA_LAMBDAS, planned_any, planned_extra
from pvtr.deep.trg_rules import LAMBDAS, choose_lambda, model_name
from pvtr.provenance import ROOT


def test_decision_12_names_three_branch_only():
    assert [model_name(lam) for lam in EXTRA_LAMBDAS] == ["trgnet-l0.3", "trgnet-l1"]
    for lam in EXTRA_LAMBDAS:
        assert planned_extra(model_name(lam))["lambda"] == lam
        assert planned_any(model_name(lam))["lambda"] == lam
        for bad in (model_name(lam, oracle=True), model_name(lam, branches=("xlstm", "mamba"))):
            with pytest.raises(ValueError):
                planned_any(bad)
    for lam in (*LAMBDAS, 0):  # the runs of decision 5 are not runs of decision 12 ...
        with pytest.raises(ValueError):
            planned_extra(model_name(lam))
        assert planned_any(model_name(lam))["lambda"] == lam  # ... but stay planned
    with pytest.raises(ValueError):
        planned_any("trgnet-l0.5")


def test_main_choice_ignores_the_extra_lambdas():
    s = {lam: {"1 h": 9.0, "4 h": 9.0} for lam in LAMBDAS}
    s.update({lam: {"1 h": 1.0, "4 h": 1.0} for lam in EXTRA_LAMBDAS})  # better, but not candidates
    assert choose_lambda(s)["lambda"] == LAMBDAS[0]


def _script():
    pytest.importorskip("torch")  # the script imports the model registry through score_test_split
    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("lambda_extension_under_test",
                                                  ROOT / "scripts" / "lambda_extension.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_family_is_two_lambdas_at_two_horizons_and_ranking_rule():
    lx = _script()
    assert lx.family() == [("1 h", 0.3), ("1 h", 1.0), ("4 h", 0.3), ("4 h", 1.0)]
    r = lx.extended_ranking({0.1: {"1 h": 6.0, "4 h": 8.0}, 0.3: {"1 h": 7.0, "4 h": 7.0},
                             1.0: {"1 h": 5.0, "4 h": 9.5}})
    assert [lam for lam, _ in r] == [0.1, 0.3, 1.0]  # 7.0 = 7.0 -> the smaller lambda first; 7.25 last


def test_run_trg_extra_refuses_the_launching_process():
    pytest.importorskip("torch")
    from pvtr.deep import trg_extra, trgnet

    original = trgnet.run_trg
    try:
        trgnet.run_trg = trg_extra.run_trg_extra
        with pytest.raises(RuntimeError):
            trg_extra.run_trg_extra({"model": "trgnet-l0.3"})
        with pytest.raises(ValueError):
            trg_extra.run_trg_extra({"model": "trgnet-l0.1"})  # not a run of decision 12
    finally:
        trgnet.run_trg = original
        trgnet.planned_name = trg_extra.planned_name
