"""Provenance record for every result file.

Each script that writes a result (CSV, figure, model file) calls write_manifest() right after writing it. The record
goes next to the result as '<file>.meta.json' and states what produced it: the command, the code (one SHA-256 over
every .py file in pvtr/ and scripts/, plus the hash of each file), the git commit checked out at the time, the SHA-256
of every input data file, the result file's own SHA-256, and the Python, package and hardware versions.

A paper number can then be traced back: paper -> results file (docs/paper-trace.md) -> its .meta.json -> code and data.
git is never called; the commit is read from the .git folder. Because the working tree can differ from that commit,
the code hash is the binding record, not the commit.
"""
import datetime
import hashlib
import json
import platform
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE_DIRS = ("pvtr", "scripts")
PACKAGES = ("numpy", "pandas", "scikit-learn", "lightgbm", "openpyxl", "torch", "tensorboard", "matplotlib")


def sha256_file(path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def code_fingerprint(root=ROOT, dirs=CODE_DIRS) -> dict:
    """SHA-256 of each .py file under the code folders and one hash over all of them (path and hash, sorted)."""
    root = Path(root)
    files = {}
    for d in dirs:
        for p in sorted((root / d).rglob("*.py")):
            if "__pycache__" in p.parts:
                continue
            files[p.relative_to(root).as_posix()] = sha256_file(p)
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


def package_versions(names=PACKAGES) -> dict:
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


def _rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.name


def manifest_path(out_path) -> Path:
    out_path = Path(out_path)
    return out_path.with_name(out_path.name + ".meta.json")


def write_manifest(out_path, inputs=(), extra=None, root=ROOT) -> Path:
    """Write '<out_path>.meta.json' for a result file that already exists. inputs: data files the result was made
    from (each is hashed). extra: settings worth keeping with the result (protocol, datasets, seeds)."""
    out_path, root = Path(out_path), Path(root)
    code = code_fingerprint(root)
    record = {
        "output": _rel(out_path, root),
        "output_sha256": sha256_file(out_path),
        "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "command": [Path(sys.argv[0]).as_posix() if sys.argv and sys.argv[0] else "", *sys.argv[1:]],
        "git_head": git_head(root),
        "code_sha256": code["sha256"],
        "code_files": code["files"],
        "inputs": [{"file": Path(p).name, "sha256": sha256_file(p)} for p in inputs],
        "python": platform.python_version(),
        "packages": package_versions(),
        "hardware": hardware(),
        "settings": extra or {},
    }
    mp = manifest_path(out_path)
    mp.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return mp
