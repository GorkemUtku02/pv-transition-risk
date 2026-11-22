import importlib.util
import json
from pathlib import Path

import pytest

from pvtr import provenance as pv


def _tree(tmp_path):
    (tmp_path / "pvtr" / "third_party").mkdir(parents=True)
    (tmp_path / "scripts").mkdir()
    (tmp_path / "pvtr" / "a.py").write_text("x = 1\n")
    (tmp_path / "pvtr" / "third_party" / "LICENSE").write_text("MIT\n")
    (tmp_path / "scripts" / "b.py").write_text("y = 2\n")
    (tmp_path / "requirements.txt").write_text("numpy\n")
    return tmp_path


def test_code_scope_covers_licences_and_requirements(tmp_path):
    root = _tree(tmp_path)
    assert pv.code_files(root) == ["pvtr/a.py", "pvtr/third_party/LICENSE", "requirements.txt", "scripts/b.py"]
    first = pv.code_fingerprint(root)
    assert first == pv.code_fingerprint(root)
    (root / "pvtr" / "third_party" / "LICENSE").write_text("changed\n")
    assert pv.code_fingerprint(root)["sha256"] != first["sha256"]


def test_git_head_reads_loose_and_packed_refs(tmp_path):
    assert pv.git_head(tmp_path) is None
    g = tmp_path / ".git"
    (g / "refs" / "heads").mkdir(parents=True)
    (g / "HEAD").write_text("ref: refs/heads/main\n")
    (g / "packed-refs").write_text("# pack-refs\n" + "a" * 40 + " refs/heads/main\n")
    assert pv.git_head(tmp_path) == "a" * 40
    (g / "refs" / "heads" / "main").write_text("b" * 40 + "\n")
    assert pv.git_head(tmp_path) == "b" * 40


def test_git_state_compares_worktree_with_commit_file_list(tmp_path):
    root = _tree(tmp_path)
    g = root / ".git"
    (g / "refs" / "heads").mkdir(parents=True)
    (g / "HEAD").write_text("ref: refs/heads/main\n")
    (g / "refs" / "heads" / "main").write_text("c" * 40 + "\n")
    assert pv.git_state(root)["worktree"] == "unknown"  # no commit-time file list yet
    lines = [f"commit {'c' * 40}"] + [f"100644 {pv.git_blob_sha1(root / f)} 0\t{f}" for f in pv.code_files(root)]
    (g / "pvtr-index.txt").write_text("\n".join(lines) + "\n")
    assert pv.git_state(root) == {"git_head": "c" * 40, "worktree": "clean", "differing": []}
    (root / "scripts" / "b.py").write_text("y = 3\n")
    assert pv.git_state(root)["differing"] == ["scripts/b.py"]
    (g / "refs" / "heads" / "main").write_text("d" * 40 + "\n")  # list belongs to another commit
    assert pv.git_state(root)["worktree"] == "unknown"


def test_git_blob_sha1_matches_git(tmp_path):
    p = tmp_path / "probe.txt"  # git hash-object of a file containing "hello\n"
    p.write_bytes(b"hello\n")
    assert pv.git_blob_sha1(p) == "ce013625030ba8dba906f756967f9e9ca394464a"


def test_manifest_records_output_inputs_and_environment(tmp_path):
    root = _tree(tmp_path)
    out = root / "result.csv"
    out.write_text("a,b\n1,2\n")
    data = root / "input.csv"
    data.write_text("raw\n")
    mp = pv.write_manifest(out, [("dkasc", data)], {"seed": 0}, root=root)
    assert mp.name == "result.csv.meta.json"
    rec = json.loads(mp.read_text(encoding="utf-8"))
    assert rec["output"] == "result.csv" and rec["output_sha256"] == pv.sha256_file(out)
    assert rec["inputs"] == [{"role": "dkasc", "name": "input.csv", "path": "input.csv",
                              "sha256": pv.sha256_file(data)}]
    assert rec["code_sha256"] == pv.code_fingerprint(root)["sha256"]
    assert rec["settings"] == {"seed": 0} and "pytest" in {k.lower() for k in rec["environment"]}


def _checker():
    path = Path(__file__).resolve().parents[1] / "scripts" / "check_provenance.py"
    spec = importlib.util.spec_from_file_location("check_provenance", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_checker_flags_ambiguous_and_missing_inputs(tmp_path, monkeypatch):
    chk = _checker()
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir(), b.mkdir()
    (a / "x.csv").write_text("1\n")
    (b / "x.csv").write_text("1\n")
    monkeypatch.setenv("PVTR_DATA_DIR", str(a))
    monkeypatch.setenv("PVTR_SG_DIR", str(b))
    assert chk.find_input({"name": "x.csv", "path": "nowhere/x.csv"})[1].startswith("ambiguous")
    assert chk.find_input({"name": "y.csv", "path": "nowhere/y.csv"}) == (None, "missing")
    found, problem = chk.find_input({"name": "x.csv", "path": str(a / "x.csv")})
    assert problem is None and found == a / "x.csv"


@pytest.mark.parametrize("strict,expected", [(False, 0), (True, 1)])
def test_checker_counts_code_changes_only_in_strict_mode(strict, expected):
    chk = _checker()
    code = {"sha256": "new", "files": {"pvtr/a.py": "2"}}
    rec = {"output": "README.md", "output_sha256": pv.sha256_file(pv.ROOT / "README.md"), "inputs": [],
           "code_sha256": "old", "code_files": {"pvtr/a.py": "1"}}
    assert chk.check(rec, code, strict)[1] == expected
