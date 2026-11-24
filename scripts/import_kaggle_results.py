"""Bring the results of one Kaggle session into the repository, checked on this computer.
Usage: python scripts/import_kaggle_results.py <pvtr-sonuc.zip> [--datasets dkasc sg1 ...] [--dry-run]
(--datasets: only those datasets' runs, to split a long import into parts; --no-runs: only the session and test
records and the local files. A plain call takes everything.)

What is taken from the zip (written by scripts/kaggle_session.py):
* results/deep/<dataset>/<model>/seed<k>/  - one folder per run. Each is copied to the same place here and must then
  pass pvtr.deep.runner.run_status on this computer: its record passes the strict check against the code checked out
  here and the data in data/raw, and its files match the SHA-256 in its summary. A run that does not pass is moved to
  runs/rejected/ with the reason. A run already here that passes is left as it is.
* results/kaggle/session-*.json and results/tests/*.xml, each with its .meta.json; their records must pass the
  strict check as well (a test report as scripts/check_provenance.py checks it: its code may be older).
* runs/tb, runs/weights (TensorBoard logs and weights; not in git).
Not taken: results/data_verification.csv and results/data_checksums.txt; the repository's own copies are the reference,
and the session record shows that the data check passed on Kaggle.

The script copies and moves, it never deletes. It exits with 1 if anything was rejected."""
import argparse
import json
import shutil
import sys
import tempfile
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))  # scripts/: check_provenance

from check_provenance import check  # noqa: E402
from pvtr.deep.runner import run_status  # noqa: E402
from pvtr.provenance import ROOT, current_code, manifest_path  # noqa: E402


def zip_layout(names) -> dict:
    """The parts of a session zip: {'runs': [...run folders], 'records': [...files with their .meta.json],
    'local': [...files under runs/tb and runs/weights]}. Paths are as in the zip."""
    runs = sorted({"/".join(n.split("/")[:5]) for n in names
                   if n.startswith("results/deep/") and len(n.split("/")) > 5})
    records = sorted(n for n in names if (n.startswith("results/kaggle/session-") or n.startswith("results/tests/"))
                     and not n.endswith(".meta.json") and n + ".meta.json" in names)
    local = sorted(n for n in names if n.startswith(("runs/tb/", "runs/weights/")) and not n.endswith("/"))
    return {"runs": runs, "records": records, "local": local}


def set_aside(path: Path, why: str, stamp: str) -> Path:
    dst = ROOT / "runs" / "rejected" / f"{path.relative_to(ROOT).as_posix().replace('/', '_')}-{stamp}"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(path), str(dst))
    print(f"REJECTED {path.relative_to(ROOT).as_posix()}: {why}; moved to {dst.relative_to(ROOT).as_posix()}")
    return dst


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("zip")
    ap.add_argument("--dry-run", action="store_true", help="only list what is in the zip")
    ap.add_argument("--datasets", nargs="+", default=None, help="only these datasets' runs")
    ap.add_argument("--no-runs", action="store_true", help="only the session and test records and local files")
    a = ap.parse_args()
    stamp = time.strftime("%Y%m%d-%H%M%S")
    with zipfile.ZipFile(a.zip) as z:
        names = z.namelist()
        parts = zip_layout(names)
        if a.no_runs:
            parts["runs"] = []
        elif a.datasets:
            parts = {"runs": [r for r in parts["runs"] if r.split("/")[2] in a.datasets], "records": [], "local": []}
        print(f"{a.zip}: {len(parts['runs'])} runs, {len(parts['records'])} other records, "
              f"{len(parts['local'])} local files (TensorBoard, weights)")
        if a.dry_run:
            return 0
        tmp = Path(tempfile.mkdtemp(prefix="pvtr-import-"))
        z.extractall(tmp, members=[n for n in names
                                   if any(n.startswith(p + "/") or n == p for p in parts["runs"] + parts["local"])
                                   or any(n in (r, r + ".meta.json") for r in parts["records"])])
    imported, kept, rejected = [], [], []
    for run in parts["runs"]:
        dst = ROOT / run
        if dst.exists():
            ok, why = run_status(dst)
            if ok:
                kept.append(run)
                continue
            set_aside(dst, f"already here but not verified ({why})", stamp)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(tmp / run, dst)
        ok, why = run_status(dst)
        if ok:
            imported.append(run)
        else:
            rejected.append(run)
            set_aside(dst, why, stamp)
    for rec in parts["records"]:
        dst = ROOT / rec
        dst.parent.mkdir(parents=True, exist_ok=True)
        for f in (rec, rec + ".meta.json"):
            shutil.copy2(tmp / f, ROOT / f)
        rec_data = json.loads(manifest_path(dst).read_text(encoding="utf-8"))
        lines, fails = check(rec_data, current_code(rec_data["code_files"]), strict=True)
        if fails:
            rejected.append(rec)
            for f in (dst, manifest_path(dst)):
                set_aside(f, "; ".join(x for x in lines if x.startswith("FAIL")), stamp)
        else:
            imported.append(rec)
    for f in parts["local"]:
        (ROOT / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(tmp / f, ROOT / f)
    print(f"imported {len(imported)}, already here and verified {len(kept)}, rejected {len(rejected)}; "
          f"{len(parts['local'])} TensorBoard and weight files copied to runs/")
    print(f"unpacked copy left in {tmp} (temporary folder)")
    return 1 if rejected else 0


if __name__ == "__main__":
    sys.exit(main())
