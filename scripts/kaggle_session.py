"""One training session on Kaggle. The notebook (kaggle/pvtr_train.ipynb) holds the plan and finds the code package;
the package's kaggle/launch.py copies it to /kaggle/working and runs this script there. Every step of the session is
here, in committed code, and the plan is written into the session record.
Usage (from the copied package):
  python scripts/kaggle_session.py --input /kaggle/input --models ... --datasets ... --seeds 0 1 2 --workers 4 \
      --hours 11 [--cells notebook_cells.json] [--max-epochs 60 --patience 8]

Steps:
1. Package check (pvtr.provenance.check_package): every file of the copied package is in PVTR_COMMIT.txt with the
   same git blob id, nothing else is there and nothing is missing. Otherwise the session stops before anything runs.
   This checks the package against its own commit list: it catches an accidental change, not a deliberate edit of a
   file and the list together. The anchor is on the project computer: there the strict check compares every record's
   code hashes with the committed files. The SHA-256 of PVTR_COMMIT.txt goes into the session record.
   Notebook: when the kernel keeps its input history (--cells), the cells as run are written into the session record
   and the launcher cell must be the committed one (kaggle/pvtr_train.ipynb); otherwise the session stops. Without a
   history this is recorded as "not available".
2. Data: the pvtr-veri dataset is copied into data/raw and checked (scripts/verify_data.py --record). Its files
   carry an extra '.pvtr' ending (scripts/make_kaggle_package.py) because Kaggle unpacks .gz files when a dataset is
   uploaded, which would change the bytes and break the SHA-256 check; the ending is removed when copying.
3. Tests: scripts/record_tests.py (results/tests/linux-cuda.xml). If the data check or the tests fail, no training
   starts; the session goes straight to step 6.
4. Earlier sessions: a run from an earlier session's output (added as an input) is carried over only if it passes
   pvtr.deep.runner.run_status (strict provenance check and file SHA-256s); the others are listed and trained again.
5. Training: the standalone models with scripts/train_models.py, then the TRG-Net runs (names starting with
   'trgnet', pvtr/deep/trg_rules.py) with scripts/train_trgnet.py, then Chronos-2 ('chronos2', zero-shot, seed 0
   only) with scripts/run_chronos.py, then the transfer runs of decision 10 ('transfer') with
   scripts/run_transfer.py; each gets what is left of --hours.
6. Strict check of every record (scripts/check_provenance.py --strict).
7. Session record results/kaggle/session-<UTC time>.json (+ .meta.json): plan, commit, exit code of each step, runs
   carried over, runs rejected, failed runs with the last line of their traceback, and which planned runs are finished
   and verified or still to do. Then results/, runs/tb, runs/weights, runs/rejected and runs/failed (tracebacks) are
   packed into /kaggle/working/pvtr-sonuc.zip; the data copy is removed;
   PVTR_COMMIT.txt is renamed to PVTR_COMMIT.used.txt so that the next session finds only the uploaded package.
Exit code 0 only if every step passed, 3 if no training was started (kaggle/launch.py then raises, so that Kaggle
marks the version as failed), 1 if training ran but a step failed. Otherwise KANIT_KONTROLU_BASARISIZ.txt (with the
failed steps) is written next to the zip, and nothing from that session may enter the paper until the records pass on
the project computer."""
import argparse
import datetime
import hashlib
import json
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr.deep.runner import run_status  # noqa: E402
from pvtr.deep.trg_rules import is_trg  # noqa: E402
from pvtr.provenance import PACKAGE_INDEX, ROOT, check_package, committed_files, write_manifest  # noqa: E402


def step(name: str, cmd: list, codes: dict) -> int:
    print(f"\n==== {name}: {' '.join(cmd)}", flush=True)
    codes[name] = subprocess.call([sys.executable, *cmd], cwd=ROOT)
    print(f"==== {name}: exit code {codes[name]}", flush=True)
    return codes[name]


DATA_SUFFIX = ".pvtr"  # added to every data file in pvtr-veri.zip; see step 2 above


def copy_data(inp: Path, dst: Path) -> list:
    """Copy the pvtr-veri dataset found under inp into dst, removing the '.pvtr' ending; returns the copied names.
    Raises FileNotFoundError when the dataset is not found exactly once."""
    marker = list(inp.rglob("dkasc_kesit_2019.csv.gz" + DATA_SUFFIX))
    if len(marker) != 1:
        seen = sorted({p.name for p in inp.rglob("dkasc_kesit_2019*")})
        raise FileNotFoundError(f"expected the pvtr-veri dataset once, found {len(marker)}; "
                                f"files named like it: {seen}")
    src = marker[0].parent
    copied = []
    for p in sorted(src.rglob("*" + DATA_SUFFIX)):
        rel = p.relative_to(src).as_posix()[:-len(DATA_SUFFIX)]
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst / rel)
        copied.append(rel)
    return copied


CHRONOS = "chronos2"  # zero-shot, one forecast: only seed 0 (scripts/run_chronos.py)
TRANSFER = "transfer"  # decision 10: DKASC without DHI, applied to the targets (scripts/run_transfer.py)


def training_plan(models: list) -> list:
    """[(step name, script, models)]: standalone models first, then TRG-Net runs, then Chronos-2 (no training, one
    forecast); empty groups left out."""
    plan = [("training", "scripts/train_models.py",
             [m for m in models if not is_trg(m) and m not in (CHRONOS, TRANSFER)]),
            ("training TRG-Net", "scripts/train_trgnet.py", [m for m in models if is_trg(m)]),
            ("Chronos-2", "scripts/run_chronos.py", [m for m in models if m == CHRONOS]),
            ("transfer", "scripts/run_transfer.py", [m for m in models if m == TRANSFER])]
    return [p for p in plan if p[2]]


def planned_runs(models: list, datasets: list, seeds: list) -> list:
    """Run folders the plan asks for; Chronos-2 has seed 0 only; 'transfer' stands for the DKASC-without-DHI runs,
    their application to every target and Chronos-2 on the targets (pvtr.transfer; the datasets are not used)."""
    from pvtr import transfer as tr

    out = []
    for m in models:
        if m == TRANSFER:
            out += [f"{tr.SOURCE}/{x}/seed{k}" for x in tr.MODELS for k in seeds]
            out += [f"{tr.target_name(t)}/{x}/seed{k}" for t in tr.TARGETS for x in tr.MODELS for k in seeds]
            out += [f"{tr.target_name(t)}/{CHRONOS}/seed0" for t in tr.TARGETS]
        else:
            out += [f"{ds}/{m}/seed{k}" for ds in datasets for k in ([0] if m == CHRONOS else seeds)]
    return out


def notebook_check(cells_file) -> dict:
    """The notebook cells as run, the plan cell, and whether the launcher cell is the committed one."""
    if not cells_file or not Path(cells_file).is_file():
        return {"cells": None, "launcher cell is the committed one": None, "note": "input history not available"}
    cells = [c.strip() for c in json.loads(Path(cells_file).read_text(encoding="utf-8"))]
    if not cells:
        return {"cells": [], "launcher cell is the committed one": None, "note": "input history not available"}
    nb = json.loads((ROOT / "kaggle" / "pvtr_train.ipynb").read_text(encoding="utf-8"))
    src = {c.get("id"): "".join(c["source"]).strip() for c in nb["cells"]}
    return {"cells": cells, "launcher cell is the committed one": src["run"] in cells,
            "launcher sha256": hashlib.sha256(src["run"].encode()).hexdigest()}


def carry_over(inp: Path) -> tuple:
    """Copy verified finished runs from earlier sessions' outputs; returns (carried, rejected)."""
    carried, rejected = [], []
    for meta in sorted(inp.rglob("summary.json.meta.json")):
        parts = meta.parts
        if "results" not in parts or "deep" not in parts:
            continue
        rel = Path(*parts[parts.index("results"):-1])
        dst = ROOT / rel
        if run_status(dst)[0]:
            continue  # already here and verified
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(meta.parent, dst)
        ok, why = run_status(dst)
        if ok:
            carried.append(rel.as_posix())
        else:
            shutil.rmtree(dst)
            rejected.append({"run": rel.as_posix(), "reason": why})
            print(f"not carried over: {rel.as_posix()}: {why}", flush=True)
    return carried, rejected


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="/kaggle/input")
    ap.add_argument("--cells", default=None, help="the notebook's input history as JSON (kaggle/launch.py writes it)")
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--datasets", nargs="+", required=True)
    ap.add_argument("--seeds", nargs="+", type=int, required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--hours", type=float, default=11.0)
    ap.add_argument("--max-epochs", type=int, default=60)
    ap.add_argument("--patience", type=int, default=8)
    a = ap.parse_args()
    start = time.time()
    inp, work = Path(a.input), ROOT.parent
    head = committed_files(ROOT)[0]
    index = ROOT / PACKAGE_INDEX
    record = {"plan": vars(a), "commit": head,
              "PVTR_COMMIT.txt sha256": hashlib.sha256(index.read_bytes()).hexdigest() if index.is_file() else None,
              "steps": {}, "carried over": [], "rejected": []}
    codes = record["steps"]

    problems = check_package(ROOT)
    print(f"commit {head}: package check {'passed' if not problems else 'FAILED'}", flush=True)
    for p in problems[:20]:
        print("   ", p, flush=True)
    if problems:
        (work / "KANIT_KONTROLU_BASARISIZ.txt").write_text("package check failed:\n" + "\n".join(problems) + "\n")
        return 3

    record["notebook"] = notebook_check(a.cells)
    if record["notebook"]["launcher cell is the committed one"] is False:
        codes["notebook"] = 1
        print("the notebook's launcher cell is not the committed one: no training", flush=True)
    else:
        print(f"notebook: {record['notebook'].get('note') or 'launcher cell is the committed one'}", flush=True)

    try:
        record["data files"] = copy_data(inp, ROOT / "data" / "raw")
        print(f"data files copied: {len(record['data files'])}", flush=True)
    except FileNotFoundError as e:
        print(e, flush=True)
        (work / "KANIT_KONTROLU_BASARISIZ.txt").write_text(f"{e}\n")
        return 3
    step("data check", ["scripts/verify_data.py", "--record"], codes)
    step("tests", ["scripts/record_tests.py"], codes)
    record["carried over"], record["rejected"] = carry_over(inp)
    print(f"runs carried over from earlier sessions: {len(record['carried over'])}, "
          f"rejected: {len(record['rejected'])}", flush=True)
    blocking = [k for k in ("notebook", "data check", "tests") if codes.get(k)]
    if blocking:
        codes["training"] = "not started"
        print(f"no training: {', '.join(blocking)} failed", flush=True)
    else:
        for name, script, models in training_plan(a.models):
            hours_left = a.hours - (time.time() - start) / 3600
            step(name, [script, "--models", *models, "--datasets", *a.datasets, "--seeds", *map(str, a.seeds),
                        "--workers", str(a.workers), "--hours", f"{hours_left:.3f}", "--max-epochs",
                        str(a.max_epochs), "--patience", str(a.patience)], codes)
    step("strict provenance check", ["scripts/check_provenance.py", "--strict"], codes)

    planned = planned_runs(a.models, a.datasets, a.seeds)
    finished = [r for r in planned if run_status(ROOT / "results" / "deep" / r)[0]]
    record["runs planned"], record["runs finished"] = len(planned), len(finished)
    record["failed runs"] = {f.stem: f.read_text(encoding="utf-8").strip().splitlines()[-1]
                             for f in sorted((ROOT / "runs" / "failed").glob("*.txt"))}
    record["runs still to do"] = [r for r in planned if r not in finished]
    print(f"\nplanned runs finished and verified: {len(finished)} of {len(planned)}"
          + (f"; still to do (next session): {len(record['runs still to do'])}" if record["runs still to do"] else ""),
          flush=True)
    failed = [k for k, v in codes.items() if v != 0]
    record["failed steps"] = failed
    record["hours"] = round((time.time() - start) / 3600, 3)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    rec_path = ROOT / "results" / "kaggle" / f"session-{stamp}.json"
    rec_path.parent.mkdir(parents=True, exist_ok=True)
    rec_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    write_manifest(rec_path, [], {"session": stamp})

    out = work / "pvtr-sonuc.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for base in ("results", "runs/tb", "runs/weights", "runs/rejected", "runs/failed"):
            for p in sorted((ROOT / base).rglob("*")):
                if p.is_file():
                    z.write(p, p.relative_to(ROOT).as_posix())
    shutil.rmtree(ROOT / "data", ignore_errors=True)  # the data are an input; no copy in the output
    (ROOT / PACKAGE_INDEX).rename(ROOT / "PVTR_COMMIT.used.txt")
    if failed:
        (work / "KANIT_KONTROLU_BASARISIZ.txt").write_text("failed steps: " + ", ".join(failed) + "\n")
    print(f"\n{out}: {out.stat().st_size / 2**20:.1f} MB; failed steps: {failed or 'none'}", flush=True)
    if codes.get("training") == "not started":
        return 3
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
