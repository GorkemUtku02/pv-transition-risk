"""Provenance record for every result file.

Each script that writes a result (CSV, figure, model file, test report) calls write_manifest() right after writing it.
The record goes next to the result as '<file>.meta.json'. It records:

* the command, the time and the result's own SHA-256;
* the code that produced it: a SHA-256 for every repository file the producing process imported (our modules, the
  script, and for each third-party package used its LICENSE, SOURCE.md and MANIFEST.json), requirements*.txt, and
  one hash over all of them; plus one hash over the whole code scope (all of pvtr/, scripts/*.py, requirements*.txt)
  for reference;
* the git commit checked out and, when the commit-time file list written by _calistir/adim.sh is present, whether
  the code files in the working tree are the committed ones (git itself is never called);
* every input data file: its role, its path and its SHA-256;
* Python, every installed package with its version, and the hardware.

What this gives: scripts/check_provenance.py can check that a result file, the code and the data on a machine are
consistent with the record. It cannot prove that the record itself was not edited; git history and the review log
(incelemeler/) are the other half of the evidence.
"""
import datetime
import hashlib
import json
import platform
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX_FILE = ".git/pvtr-index.txt"  # written by _calistir/adim.sh right after each commit
PACKAGE_INDEX = "PVTR_COMMIT.txt"  # the same list, shipped in a code package where there is no .git (Kaggle)
KEY_PACKAGES = ("numpy", "pandas", "scikit-learn", "lightgbm", "openpyxl", "torch", "tensorboard", "matplotlib",
                "einops")


def sha256_file(path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def git_blob_sha1(path) -> str:
    """The id git gives this file's content (blob SHA-1)."""
    data = Path(path).read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def code_files(root=ROOT) -> list:
    """Files in the code scope, as repository-relative paths."""
    root = Path(root)
    found = [p for p in (root / "pvtr").rglob("*") if p.is_file()
             and "__pycache__" not in p.parts and p.suffix != ".pyc"]
    found += list((root / "scripts").rglob("*.py")) if (root / "scripts").is_dir() else []
    found += list(root.glob("requirements*.txt"))
    return sorted({p.relative_to(root).as_posix() for p in found if "__pycache__" not in p.parts})


def code_fingerprint(root=ROOT) -> dict:
    """SHA-256 of each file in the code scope and one hash over all of them (path and hash, sorted)."""
    root = Path(root)
    files = {f: sha256_file(root / f) for f in code_files(root)}
    combined = hashlib.sha256("".join(f"{k}\0{v}\n" for k, v in sorted(files.items())).encode()).hexdigest()
    return {"sha256": combined, "files": files}


def used_code_files(root=ROOT) -> list:
    """Repository files this process has imported, the script it runs, requirements*.txt, and the licence and
    source records of every third-party package it imported."""
    root = Path(root).resolve()
    used = set()
    for mod in list(sys.modules.values()):
        f = getattr(mod, "__file__", None)
        if not f:
            continue
        try:
            rel = Path(f).resolve().relative_to(root)
        except ValueError:
            continue
        if "__pycache__" in rel.parts:
            continue
        used.add(rel.as_posix())
        if len(rel.parts) > 3 and rel.parts[:2] == ("pvtr", "third_party"):
            pkg = root / rel.parts[0] / rel.parts[1] / rel.parts[2]
            used |= {(pkg / n).relative_to(root).as_posix() for n in ("LICENSE", "SOURCE.md", "MANIFEST.json")
                     if (pkg / n).is_file()}
    used |= {p.relative_to(root).as_posix() for p in root.glob("requirements*.txt")}
    return sorted(f for f in used if (root / f).is_file())


def tested_code_files(root=ROOT) -> list:
    """The whole code scope plus tests/**/*.py: what a test run checks. The tests run in a child process, so the
    imports of the recording process do not show what was tested."""
    root = Path(root)
    tests = [p.relative_to(root).as_posix() for p in (root / "tests").rglob("*.py")
             if "__pycache__" not in p.parts] if (root / "tests").is_dir() else []
    return sorted(set(code_files(root)) | set(tests))


def git_head(root=ROOT):
    """Commit hash checked out in root, read from .git without calling git; None if there is no repository."""
    g = Path(root) / ".git"
    head = g / "HEAD"
    if not head.is_file():
        return None
    ref = head.read_text().strip()
    if not ref.startswith("ref: "):
        return ref or None
    name = ref[5:]
    loose = g / name
    if loose.is_file():
        return loose.read_text().strip() or None
    packed = g / "packed-refs"
    if packed.is_file():
        for line in packed.read_text().splitlines():
            parts = line.split()
            if len(parts) == 2 and parts[1] == name:
                return parts[0]
    return None


def committed_files(root=ROOT):
    """(commit, {path: git blob id}) of the commit checked out, from the commit-time file list; (commit, None) when
    there is no list for that commit. Without .git (a code package on Kaggle) both come from PVTR_COMMIT.txt,
    written by scripts/make_kaggle_package.py."""
    root = Path(root)
    head = git_head(root)
    idx = root / INDEX_FILE
    if head is None and (root / PACKAGE_INDEX).is_file():  # code package made from a clean commit
        idx = root / PACKAGE_INDEX
        first = idx.read_text(encoding="utf-8").splitlines()[:1]
        head = first[0].split()[1] if first and first[0].startswith("commit ") else None
    if head is None or not idx.is_file():
        return head, None
    lines = idx.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != f"commit {head}":
        return head, None
    committed = {}
    for line in lines[1:]:
        meta, _, path = line.partition("\t")
        parts = meta.split()
        if len(parts) == 3:
            committed[path] = parts[1]
    return head, committed


def not_committed(files, root=ROOT, committed=None) -> list:
    """The files (repository-relative) that are missing from the commit or differ from it."""
    root = Path(root)
    if committed is None:
        committed = committed_files(root)[1] or {}
    return [f for f in files if committed.get(f) != git_blob_sha1(root / f)]


PACKAGE_DIRS = ("pvtr/", "scripts/", "tests/", "kaggle/")
PACKAGE_FILES = ("README.md", "results/data_checksums.txt")


def package_members(committed: dict) -> list:
    """The committed files that make up the Kaggle code package (scripts/make_kaggle_package.py)."""
    return sorted(f for f in committed if f.startswith(PACKAGE_DIRS) or f in PACKAGE_FILES
                  or ("/" not in f and f.startswith("requirements") and f.endswith(".txt")))


def check_package(root) -> list:
    """Problems with a code package unpacked at root, judged against its PVTR_COMMIT.txt: a file that is not in the
    commit or differs from it, a file that does not belong in a package, a package file that is missing."""
    root = Path(root)
    head, committed = committed_files(root)
    if head is None or committed is None:
        return [f"no usable {PACKAGE_INDEX} (commit and file list)"]
    present = sorted(p.relative_to(root).as_posix() for p in root.rglob("*")
                     if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
    present = [f for f in present if f != PACKAGE_INDEX]
    expected = set(package_members(committed))
    problems = [f"not the committed file: {f}" for f in not_committed(present, root, committed)]
    problems += [f"not a package file: {f}" for f in present if f not in expected and f in committed]
    problems += [f"missing: {f}" for f in sorted(expected - set(present))]
    return problems


def git_state(root=ROOT) -> dict:
    """Commit checked out and whether the code files match it.

    worktree: 'clean' (every code file is committed and unchanged), 'differs' (see 'differing'), or 'unknown' (no
    repository, or no commit-time file list for the current commit)."""
    head, committed = committed_files(root)
    state = {"git_head": head, "worktree": "unknown", "differing": []}
    if committed is None:
        return state
    differing = not_committed(code_files(root), root, committed)
    state.update(worktree="differs" if differing else "clean", differing=differing)
    return state


def environment() -> dict:
    """Every installed distribution with its version."""
    out = {}
    for d in metadata.distributions():
        name = d.metadata["Name"]
        if name:
            out[name] = d.version
    return dict(sorted(out.items(), key=lambda kv: kv[0].lower()))


def package_versions(names=KEY_PACKAGES) -> dict:
    out = {}
    for n in names:
        try:
            out[n] = metadata.version(n)
        except metadata.PackageNotFoundError:
            out[n] = None
    return out


def hardware() -> dict:
    info = {"platform": platform.platform(), "machine": platform.machine(), "processor": platform.processor() or None}
    torch = sys.modules.get("torch")  # torch is not imported here just to ask: that costs seconds
    if torch is not None and torch.cuda.is_available():
        info["gpu"] = torch.cuda.get_device_name(0)
        info["cuda"] = torch.version.cuda
    return info


def rel_path(path, root=ROOT) -> str:
    """Repository-relative path when the file is inside the repository, else the absolute path."""
    p = Path(path).resolve()
    try:
        return p.relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def manifest_path(out_path) -> Path:
    out_path = Path(out_path)
    return out_path.with_name(out_path.name + ".meta.json")


def _input_record(item, root):
    role, path = item if isinstance(item, tuple) else ("", item)
    return {"role": role, "name": Path(path).name, "path": rel_path(path, root), "sha256": sha256_file(path)}


def find_input(inp: dict, root=ROOT):
    """Where a recorded input is on this machine: (path or None, problem or None). The recorded path first, else
    the same name in the data folders (PVTR_DATA_DIR, PVTR_SG_DIR); a name found in more than one place is
    ambiguous."""
    from . import config

    rec_path = inp.get("path")
    if rec_path:
        p = Path(rec_path)
        p = p if p.is_absolute() else Path(root) / p
        if p.is_file():
            return p, None
    name = inp.get("name") or inp.get("file")
    hits = {str(d / name): d / name for d in (config.data_dir(), config.sg_dir()) if (d / name).is_file()}
    if len(hits) > 1:
        return None, "ambiguous: " + ", ".join(hits)
    if not hits:
        return None, "missing"
    return next(iter(hits.values())), None


def current_code(files, root=ROOT) -> dict:
    """{path: SHA-256} of the given repository files that exist now."""
    root = Path(root)
    return {"files": {f: sha256_file(root / f) for f in sorted(files) if (root / f).is_file()}}


def check_record(rec: dict, code: dict, strict: bool, root=ROOT):
    """Check one record against this machine: (lines to print, number of failures).

    Always a failure: the result file missing or changed, an input with a different SHA-256, an ambiguous input.
    With strict also: a recorded code file changed or gone, an input not on this machine. code: current_code() of
    at least the files the record lists."""
    lines, fails = [], 0
    out = Path(root) / rec["output"]
    if not out.is_file():
        lines.append("FAIL result file missing")
        fails += 1
    elif sha256_file(out) != rec["output_sha256"]:
        lines.append("FAIL result file changed after it was written")
        fails += 1
    for inp in rec["inputs"]:
        name = inp.get("name") or inp.get("file")
        path, problem = find_input(inp, root)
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
    changed = sorted(f for f in before if now.get(f) != before[f])
    if not changed:
        lines.append(f"ok   the {len(before)} code files that produced it are unchanged")
    else:
        gone = [f for f in changed if f not in now]
        lines.append(f"{'FAIL' if strict else 'note'} code differs: {len(changed)} of {len(before)} files changed"
                     f" ({', '.join(changed[:8])}{' ...' if len(changed) > 8 else ''})"
                     + (f"; missing now: {', '.join(gone)}" if gone else ""))
        fails += strict
    return lines, fails


def verify_record(meta_path, strict: bool = True, root=ROOT):
    """check_record() for one '<file>.meta.json' on disk."""
    rec = json.loads(Path(meta_path).read_text(encoding="utf-8"))
    return check_record(rec, current_code(rec["code_files"], root), strict, root)


def write_manifest(out_path, inputs=(), extra=None, root=ROOT, files=None) -> Path:
    """Write '<out_path>.meta.json' for a result file that already exists. inputs: data files the result was made
    from, each a path or a (role, path) pair. extra: settings worth keeping with the result. files: the
    repository-relative code files to record; default: the ones this process used (used_code_files)."""
    out_path, root = Path(out_path), Path(root)
    scope = code_fingerprint(root)
    files = {f: scope["files"].get(f) or sha256_file(root / f)
             for f in (used_code_files(root) if files is None else files)}
    code = {"sha256": hashlib.sha256("".join(f"{k}\0{v}\n" for k, v in sorted(files.items())).encode()).hexdigest(),
            "files": files}
    record = {
        "output": rel_path(out_path, root),
        "output_sha256": sha256_file(out_path),
        "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "command": [Path(sys.argv[0]).as_posix() if sys.argv and sys.argv[0] else "", *sys.argv[1:]],
        **git_state(root),
        "code_sha256": code["sha256"],
        "code_files": code["files"],
        "code_scope_sha256": scope["sha256"],
        "inputs": [_input_record(i, root) for i in inputs],
        "python": platform.python_version(),
        "packages": package_versions(),
        "environment": environment(),
        "hardware": hardware(),
        "settings": extra or {},
    }
    mp = manifest_path(out_path)
    mp.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return mp
