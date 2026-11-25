import importlib.util
import json
import sys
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
    assert rec["code_scope_sha256"] == pv.code_fingerprint(root)["sha256"]
    assert set(rec["code_files"]) == {"requirements.txt"}  # nothing under this test tree was imported
    assert rec["settings"] == {"seed": 0} and "pytest" in {k.lower() for k in rec["environment"]}


def test_test_report_records_whole_code_scope_and_tests(tmp_path):
    root = _tree(tmp_path)
    (root / "tests").mkdir()
    (root / "tests" / "test_x.py").write_text("def test_x(): pass\n")
    assert pv.tested_code_files(root) == pv.code_files(root) + ["tests/test_x.py"]
    out = root / "report.xml"
    out.write_text("<testsuite/>\n")
    rec = json.loads(pv.write_manifest(out, [], {}, root=root, files=pv.tested_code_files(root)).read_text())
    assert set(rec["code_files"]) == set(pv.tested_code_files(root))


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
    code = {"files": {"pvtr/a.py": "2", "pvtr/unrelated.py": "9"}}
    rec = {"output": "README.md", "output_sha256": pv.sha256_file(pv.ROOT / "README.md"), "inputs": [],
           "code_sha256": "old", "code_files": {"pvtr/a.py": "1"}}
    assert chk.check(rec, code, strict)[1] == expected
    rec["code_files"] = {"pvtr/a.py": "2"}  # a file the result did not use may change freely
    assert chk.check(rec, code, strict)[1] == 0


def test_used_code_files_lists_imported_modules_and_licences(tmp_path, monkeypatch):
    import types

    import pvtr.deep.windows  # noqa: F401

    used = pv.used_code_files()
    assert "pvtr/deep/windows.py" in used and "pvtr/provenance.py" in used and "requirements.txt" in used
    # a third-party package brings its licence and source records (a stand-in package: the real ones need torch)
    pkg = tmp_path / "pvtr" / "third_party" / "fake"
    pkg.mkdir(parents=True)
    for n in ("mod.py", "LICENSE", "SOURCE.md", "MANIFEST.json"):
        (pkg / n).write_text("x\n")
    (tmp_path / "requirements.txt").write_text("numpy\n")
    fake = types.ModuleType("pvtr_test_fake_third_party")
    fake.__file__ = str(pkg / "mod.py")
    monkeypatch.setitem(sys.modules, fake.__name__, fake)
    assert pv.used_code_files(tmp_path) == ["pvtr/third_party/fake/LICENSE", "pvtr/third_party/fake/MANIFEST.json",
                                            "pvtr/third_party/fake/SOURCE.md", "pvtr/third_party/fake/mod.py",
                                            "requirements.txt"]


def test_git_state_without_git_uses_package_commit_file(tmp_path):
    root = _tree(tmp_path)
    lines = [f"commit {'e' * 40}"] + [f"100644 {pv.git_blob_sha1(root / f)} 0\t{f}" for f in pv.code_files(root)]
    (root / "PVTR_COMMIT.txt").write_text("\n".join(lines) + "\n")
    assert pv.git_state(root) == {"git_head": "e" * 40, "worktree": "clean", "differing": []}
    (root / "pvtr" / "a.py").write_text("x = 5\n")
    assert pv.git_state(root)["differing"] == ["pvtr/a.py"]


def test_package_check_against_the_commit(tmp_path):
    import shutil

    repo, pkg = tmp_path / "repo", tmp_path / "pkg"
    files = {"pvtr/a.py": "a = 1\n", "scripts/b.py": "b = 2\n", "tests/t.py": "t = 3\n", "kaggle/k.ipynb": "{}\n",
             "README.md": "r\n", "requirements.txt": "numpy\n", "results/data_checksums.txt": "x\n",
             "docs/d.md": "not packaged\n"}
    for f, text in files.items():
        (repo / f).parent.mkdir(parents=True, exist_ok=True)
        (repo / f).write_text(text)
    committed = {f: pv.git_blob_sha1(repo / f) for f in files}
    members = pv.package_members(committed)
    assert "docs/d.md" not in members and len(members) == 7
    assert pv.not_committed(members, repo, committed) == []
    for f in members:
        (pkg / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(repo / f, pkg / f)
    lines = [f"commit {'f' * 40}"] + [f"100644 {b} 0\t{f}" for f, b in committed.items()]
    (pkg / "PVTR_COMMIT.txt").write_text("\n".join(lines) + "\n")
    assert pv.check_package(pkg) == []
    (pkg / "kaggle" / "k.ipynb").write_text('{"edited": 1}\n')
    (pkg / "scripts" / "extra.py").write_text("x = 1\n")
    (pkg / "tests" / "t.py").unlink()
    shutil.copy(repo / "docs" / "d.md", pkg / "README2.md")
    (pkg / "docs").mkdir()
    shutil.copy(repo / "docs" / "d.md", pkg / "docs" / "d.md")
    assert sorted(pv.check_package(pkg)) == sorted([
        "not the committed file: README2.md", "not the committed file: kaggle/k.ipynb",
        "not the committed file: scripts/extra.py", "not a package file: docs/d.md", "missing: tests/t.py"])
    assert pv.check_package(tmp_path / "nothing") == ["no usable PVTR_COMMIT.txt (commit and file list)"]


def test_stale_test_report_is_a_note_not_a_failure(tmp_path, monkeypatch):
    import importlib.util

    spec = importlib.util.spec_from_file_location("chk_under_test", pv.ROOT / "scripts" / "check_provenance.py")
    chk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chk)
    out = tmp_path / "linux-cuda.xml"
    out.write_text("<testsuite/>\n")
    base = {"output": str(out), "output_sha256": pv.sha256_file(out), "inputs": [], "git_head": "a" * 40,
            "code_files": {"pvtr/x.py": "old"}}
    report = dict(base, settings={"pytest exit code": 0})
    lines, fails = chk.check(report, {"files": {"pvtr/x.py": "new"}}, strict=True)
    assert fails == 0 and any("record the tests again" in x for x in lines)
    result = dict(base, settings={"seed": 0})
    assert chk.check(result, {"files": {"pvtr/x.py": "new"}}, strict=True)[1] == 1
    out.write_text("changed\n")
    assert chk.check(report, {"files": {"pvtr/x.py": "new"}}, strict=True)[1] == 1


def test_stale_kaggle_session_record_is_a_note_not_a_failure(tmp_path):
    import importlib.util

    spec = importlib.util.spec_from_file_location("chk_under_test2", pv.ROOT / "scripts" / "check_provenance.py")
    chk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chk)
    out = tmp_path / "session.json"
    out.write_text("{}\n")
    rec = {"output": "results/kaggle/session-x.json", "output_sha256": pv.sha256_file(out), "inputs": [],
           "git_head": "b" * 40, "code_files": {"scripts/kaggle_session.py": "old"}, "settings": {"session": "x"}}
    chk_root = chk.ROOT
    try:
        chk.ROOT = tmp_path  # check_record resolves the output path against the root
        rec["output"] = "session.json"
        assert chk.is_session_record(rec) is False  # only records under results/kaggle/ count
        rec["output"] = "results/kaggle/session.json"
        (tmp_path / "results" / "kaggle").mkdir(parents=True)
        (tmp_path / "results" / "kaggle" / "session.json").write_text("{}\n")
        lines, fails = chk.check(rec, {"files": {"scripts/kaggle_session.py": "new"}}, strict=True)
    finally:
        chk.ROOT = chk_root
    assert fails == 0 and any("Kaggle session" in x for x in lines)
