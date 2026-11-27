"""The exploratory family of scripts/pairwise_hybrids.py (decision 11, addendum) and its paper table (T8)."""
import importlib.util
import sys

import pytest

from pvtr.provenance import ROOT


def _load(name, file):
    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_family_is_six_hybrids_each_with_two_experts():
    pytest.importorskip("torch")  # the script imports the model registry through score_test_split
    pw = _load("pairwise_under_test", "pairwise_hybrids.py")
    fam = pw.hybrids(0.1)
    assert len(fam) == 6
    assert set(fam) == {"xlstm+mamba", "xlstm+timexer", "mamba+timexer", "trgnet-xlstm+mamba-l0.1",
                        "trgnet-xlstm+timexer-l0.1", "trgnet-mamba+timexer-l0.1"}
    assert all(len(c) == 2 and set(c) <= set(pw.EXPERTS) for c in fam.values())
    assert sum(len(c) for c in fam.values()) * 2 == 24  # two horizons


def test_t8_keeps_every_comparison_and_needs_both_criteria():
    t = _load("tables_pairwise_under_test", "make_paper_tables.py")

    def entry(bound_below_zero, holm):
        sup = {"A": 1.0, "B": 1.1, "difference": -0.1, "relative reduction %": 9.0,
               "upper bound of difference": -0.01 if bound_below_zero else 0.02,
               "difference 95% interval": [-0.2, 0.0], "p": 0.001, "H0 rejected": bound_below_zero,
               "share of replicates with difference >= 0": 0.01, "p (Holm, all 24)": holm,
               "significant (both)": bool(bound_below_zero and holm < 0.05)}
        return {"superiority": sup, "guard": {"upper bound of ratio": 0.99, "passes": True}}

    pw = {"comparisons": {"1 h | xlstm+mamba vs xlstm": entry(True, 0.01),
                          "1 h | xlstm+mamba vs mamba": entry(True, 0.20),
                          "4 h | trgnet-xlstm+mamba-l0.1 vs mamba": entry(False, 0.01)}}
    tab = t.t8(pw)
    assert len(tab) == 3 and list(tab["horizon"]) == ["1 h", "1 h", "4 h"]
    assert list(tab["superior (both)"]) == [True, False, False]
    assert tab["exploratory"].all() and tab.loc[2, "comparison"] == "trgnet-xlstm+mamba-l0.1 vs mamba"
