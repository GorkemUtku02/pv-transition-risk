"""Check every result file against its provenance record (results/**/*.meta.json).
Usage: python scripts/check_provenance.py [--strict]

For each record it checks:
  1. the result file still has the SHA-256 written when it was produced;
  2. each input data file: found at the recorded path, or else by name in the data folders (PVTR_DATA_DIR,
     PVTR_SG_DIR); its SHA-256 must match. A name found in more than one place is ambiguous;
  3. the code scope (pvtr/, scripts/*.py, requirements*.txt) is the one that produced the result.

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

from pvtr import config  # noqa: E402
from pvtr.provenance import ROOT, code_fingerprint, sha256_file  # noqa: E402


def find_input(inp: dict):
    """(path or None, problem or None)."""
    rec_path = inp.get("path")
    if rec_path:
        p = Path(rec_path)
        p = p if p.is_absolute() else ROOT / p
        if p.is_file():
            return p, None
    name = inp.get("name") or inp.get("file")
    hits = {str(d / name): d / name for d in (config.data_dir(), config.sg_dir()) if (d / name).is_file()}
    if len(hits) > 1:
        return None, "ambiguous: " + ", ".join(hits)
    if not hits:
        return None, "missing"
    return next(iter(hits.values())), None


def check(rec: dict, code: dict, strict: bool):
    """Lines to print and the number of failures for one record."""
    lines, fails = [], 0
    out = ROOT / rec["output"]
    if not out.is_file():
        lines.append("FAIL result file missing")
        fails += 1
    elif sha256_file(out) != rec["output_sha256"]:
        lines.append("FAIL result file changed after it was written")
        fails += 1
    for inp in rec["inputs"]:
        name = inp.get("name") or inp.get("file")
        path, problem = find_input(inp)
        if problem == "missing":
            lines.append(f"{'FAIL' if strict else 'note'} input not on this machine: {name}")
            fails += strict
        elif problem:
            lines.append(f"FAIL input {name} {problem}")
            fails += 1
        elif sha256_file(path) != inp["sha256"]:
            lines.append(f"FAIL input differs: {name}")
            fails += 1
    before, now = rec["code_files"], code["files"]
    if rec["code_sha256"] == code["sha256"]:
        lines.append("ok   code is the code that produced it")
    else:
        changed = sorted(f for f in before.keys() & now.keys() if before[f] != now[f])
        added, removed = sorted(now.keys() - before.keys()), sorted(before.keys() - now.keys())
        parts = [f"{len(changed)} changed: " + ", ".join(changed) if changed else "",
                 f"{len(added)} added" if added else "", f"{len(removed)} removed: " + ", ".join(removed) if removed
                 else ""]
        lines.append(f"{'FAIL' if strict else 'note'} code differs ({'; '.join(p for p in parts if p)})")
        fails += strict
    return lines, fails


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    code = code_fingerprint()
    total = 0
    for mp in sorted((ROOT / "results").rglob("*.meta.json")):
        rec = json.loads(mp.read_text(encoding="utf-8"))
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
