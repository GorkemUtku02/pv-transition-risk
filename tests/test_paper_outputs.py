"""Helpers of the paper tables (scripts/make_paper_tables.py): rows read from a result entry without change."""
import importlib.util

import pandas as pd


def _mod():
    import sys

    from pvtr.provenance import ROOT

    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("tables_under_test", ROOT / "scripts" / "make_paper_tables.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_sup_row_copies_the_result_entry():
    t = _mod()
    sup = {"A": 11.6, "B": 11.3, "difference": 0.3, "relative reduction %": -2.7, "upper bound of difference": 0.9,
           "difference 95% interval": [-0.1, 1.0], "p": 0.8, "H0 rejected": False}
    row = t.sup_row("x", "1 h", {"superiority": sup, "guard": {"upper bound of ratio": 1.06, "passes": False}})
    assert row["A"] == 11.6 and row["95% interval high"] == 1.0 and row["guard passes"] is False
    row2 = t.sup_row("y", "4 h", dict(sup, **{"p (Holm)": 0.5}))  # component entries carry no guard
    assert row2["guard passes"] is None and row2["p"] == 0.8


def test_markdown_table_has_one_line_per_row():
    t = _mod()
    md = t.to_markdown(pd.DataFrame({"model": ["a", "b"], "nRMSE": [11.234, float("nan")]}))
    lines = md.splitlines()
    assert len(lines) == 4 and "11.23" in lines[2] and lines[3].endswith("|  |")


def test_t7_needs_both_criteria_and_marks_the_oracle():
    t = _mod()

    def entry(upper_below_zero, holm):
        sup = {"A": 1.0, "B": 1.1, "difference": -0.1, "relative reduction %": 9.0,
               "upper bound of difference": -0.01 if upper_below_zero else 0.2, "difference 95% interval": [-0.2, 0.0],
               "p": holm / 8, "H0 rejected": upper_below_zero, "share of replicates with difference >= 0": 0.03,
               "p (Holm, within this horizon)": holm}
        return {"superiority": sup, "guard": {}}

    comps = {"x vs y": entry(True, 0.40), "x vs z": entry(True, 0.01), "Oracle vs TRG-Net": entry(False, 0.9)}
    ex = {"horizons": {hn: {"comparisons": comps} for hn in t.HZ}}
    tab = t.t7(ex)
    got = dict(zip(tab["comparison"][:3], tab["superior (both)"][:3]))
    assert got == {"x vs y": False, "x vs z": True, "Oracle vs TRG-Net": False}
    assert tab["note"].iloc[2].startswith("diagnostic, retrospective") and tab["note"].iloc[0] == ""


def _latex():
    import sys

    from pvtr.provenance import ROOT

    spec = importlib.util.spec_from_file_location("latex_under_test", ROOT / "scripts" / "make_latex.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_latex_number_formats():
    lt = _latex()
    assert lt.f(0.375) == "0.38" and lt.f(-0.284) == "$-$0.28" and lt.f(float("nan")) == "--"
    assert lt.fp(0.0004) == r"$<$0.001" and lt.fp(0.0415) == "0.042"
    assert lt.name("trgnet-mamba+timexer-l0") == "TRG-Net 2-branch Mamba+TimeXer, no BCE"
    assert lt.name("best single model (xlstm)") == "best single model (xLSTM)"
    assert lt.tex("50% & a_b") == r"50\% \& a\_b"
