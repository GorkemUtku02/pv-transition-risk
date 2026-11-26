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
