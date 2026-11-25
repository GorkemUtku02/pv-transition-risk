"""Check every result file against its provenance record (results/**/*.meta.json).
Usage: python scripts/check_provenance.py [--strict] [--under results/deep/sg1]

For each record it checks:
  1. the result file still has the SHA-256 written when it was produced;
  2. each input data file: found at the recorded path, or else by name in the data folders (PVTR_DATA_DIR,
     PVTR_SG_DIR); its SHA-256 must match. A name found in more than one place is ambiguous;
  3. the code that produced it is unchanged: every code file listed in the record (for a result: the repository
     files the producing process imported, the licence and source records of the third-party packages it used, and
     requirements*.txt; for a test report: the whole code scope and tests/).

Default mode fails (exit 1) on: a changed result file, an input with a different SHA-256, an ambiguous input.
--strict also fails on: changed code, an input that is not on this machine. A number may enter the paper only if
--strict passes for its result file (docs/paper-trace.md).
Test reports (results/tests/*.xml) record that the tests passed on the code of their commit; they carry no number for
the paper. When the code has changed since, the report is shown as a note ("record the tests again"), not a failure,
also with --strict; a changed report file is still a failure. The test report from a Kaggle session can only be
recorded again in the next session. Kaggle session records (results/kaggle/session-*.json) are treated the same way
(since 25 Nov 2026): each logs what one session ran with the code of its commit and carries no number for the paper;
the runs it produced have records of their own, which are checked in full.
What passing means: the result file, the code and the data here are consistent with the record. It does not prove the
record itself was not edited; that rests on git history and the review log."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr.provenance import ROOT, check_record, current_code, find_input  # noqa: E402,F401


def is_test_report(rec: dict) -> bool:
    return "pytest exit code" in (rec.get("settings") or {})


def is_session_record(rec: dict) -> bool:
    return "session" in (rec.get("settings") or {}) and str(rec.get("output", "")).startswith("results/kaggle/")


def check(rec: dict, code: dict, strict: bool):
    """Lines to print and the number of failures for one record (pvtr.provenance.check_record); a test report or a
    Kaggle session record is checked without --strict (see above)."""
    if not (is_test_report(rec) or is_session_record(rec)):
        return check_record(rec, code, strict, ROOT)
    lines, fails = check_record(rec, code, False, ROOT)
    if any(x.startswith("note code differs") for x in lines):
        commit = str(rec.get("git_head"))[:7]
        lines.append(f"note test report for commit {commit}; record the tests again for the current code"
                     if is_test_report(rec) else
                     f"note record of a Kaggle session at commit {commit}; it logs what ran then and carries no "
                     f"number for the paper")
    return lines, fails


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--under", default=None, help="only records under this folder, e.g. results/deep/sg1")
    a = ap.parse_args()
    base = ROOT / (a.under or "results")
    records = [json.loads(mp.read_text(encoding="utf-8")) for mp in sorted(base.rglob("*.meta.json"))]
    code = current_code({f for rec in records for f in rec["code_files"]})
    total = 0
    for rec in records:
        lines, fails = check(rec, code, a.strict)
        total += fails
        tree = rec.get("worktree", "unknown")
        print(f"{rec['output']}  [{rec['created_utc']}, git {str(rec.get('git_head'))[:7]}, worktree {tree}]")
        for line in lines:
            print("   ", line)
    print("all records consistent" if not total else f"{total} problem(s)")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
