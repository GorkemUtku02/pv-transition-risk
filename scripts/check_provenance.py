"""Check every result file against its provenance record (results/*.meta.json).
Usage: python scripts/check_provenance.py
For each record it reports whether (1) the result file is unchanged since it was written, (2) the code in pvtr/ and
scripts/ is still the code that produced it (otherwise it lists the changed files), and (3) the input data files on
this machine are the ones it was made from (skipped when the data are not here). Exit code 1 if a result file was
changed by hand or an input differs."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr import config  # noqa: E402
from pvtr.provenance import ROOT, code_fingerprint, sha256_file  # noqa: E402


def main() -> int:
    code = code_fingerprint()
    bad = 0
    for mp in sorted((ROOT / "results").rglob("*.meta.json")):
        rec = json.loads(mp.read_text(encoding="utf-8"))
        out = ROOT / rec["output"]
        lines = []
        if not out.is_file():
            lines.append("result file missing")
            bad += 1
        elif sha256_file(out) != rec["output_sha256"]:
            lines.append("RESULT CHANGED after it was written")
            bad += 1
        if rec["code_sha256"] == code["sha256"]:
            lines.append("code: same as now")
        else:
            before, now = rec["code_files"], code["files"]
            changed = sorted(f for f in before.keys() & now.keys() if before[f] != now[f])
            added, removed = sorted(now.keys() - before.keys()), sorted(before.keys() - now.keys())
            lines.append("code: " + ("; ".join(part for part in (
                f"{len(changed)} file(s) changed: " + ", ".join(changed) if changed else "",
                f"{len(added)} file(s) added since" if added else "",
                f"{len(removed)} file(s) removed: " + ", ".join(removed) if removed else "") if part)
                                     or "same files, same content"))
        for inp in rec["inputs"]:
            hits = [d / inp["file"] for d in (config.data_dir(), config.sg_dir()) if (d / inp["file"]).is_file()]
            if not hits:
                lines.append(f"input not on this machine: {inp['file']}")
            elif sha256_file(hits[0]) != inp["sha256"]:
                lines.append(f"INPUT DIFFERS: {inp['file']}")
                bad += 1
        print(f"{rec['output']}  [{rec['created_utc']}, git {str(rec['git_head'])[:7]}]")
        for line in lines:
            print("   ", line)
    print("all records consistent" if not bad else f"{bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
