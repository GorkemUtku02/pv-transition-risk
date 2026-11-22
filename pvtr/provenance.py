"""Provenance record for every result file.

Each script that writes a result (CSV, figure, model file, test report) calls write_manifest() right after writing it.
The record goes next to the result as '<file>.meta.json'. It records:

* the command, the time and the result's own SHA-256;
* the code: a SHA-256 for every file in the code scope (all of pvtr/ including third-party licences and source
  records, scripts/*.py and requirements*.txt) and one hash over all of them;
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


def git_state(root=ROOT) -> dict:
    """Commit checked out and whether the code files match it.

    worktree: 'clean' (every code file is committed and unchanged), 'differs' (see 'differing'), or 'unknown' (no
    repository, or no commit-time file list for the current commit)."""
    root = Path(root)
    head = git_head(root)
    state = {"git_head": head, "worktree": "unknown", "differing": []}
    idx = root / INDEX_FILE
    if head is None or not idx.is_file():
        return state
    lines = idx.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != f"commit {head}":
        return state
    committed = {}
    for line in lines[1:]:
        meta, _, path = line.partition("\t")
        parts = meta.split()
        if len(parts) == 3:
            committed[path] = parts[1]
    differing = [f for f in code_files(root) if committed.get(f) != git_blob_sha1(root / f)]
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


def write_manifest(out_path, inputs=(), extra=None, root=ROOT) -> Path:
    """Write '<out_path>.meta.json' for a result file that already exists. inputs: data files the result was made
    from, each a path or a (role, path) pair. extra: settings worth keeping with the result."""
    out_path, root = Path(out_path), Path(root)
    code = code_fingerprint(root)
    record = {
        "output": rel_path(out_path, root),
        "output_sha256": sha256_file(out_path),
        "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "command": [Path(sys.argv[0]).as_posix() if sys.argv and sys.argv[0] else "", *sys.argv[1:]],
        **git_state(root),
        "code_sha256": code["sha256"],
        "code_files": code["files"],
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
