"""Check every result file against its provenance record (results/**/*.meta.json).
Usage: python scripts/check_provenance.py [--strict]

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
What passing means: the result file, the code and the data here are consistent with the record. It does not prove the
record itself was not edited; that rests on git history and the review log."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr.provenance import ROOT, check_record, current_code, find_input  # noqa: E402,F401


def check(rec: dict, code: dict, strict: bool):
    """Lines to print and the number of failures for one record (pvtr.provenance.check_record)."""
    return check_record(rec, code, strict, ROOT)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    records = [json.loads(mp.read_text(encoding="utf-8")) for mp in sorted((ROOT / "results").rglob("*.meta.json"))]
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
