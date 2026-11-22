import json

from pvtr import provenance as pv


def _tree(tmp_path):
    (tmp_path / "pvtr").mkdir()
    (tmp_path / "scripts").mkdir()
    (tmp_path / "pvtr" / "a.py").write_text("x = 1\n")
    (tmp_path / "scripts" / "b.py").write_text("y = 2\n")
    return tmp_path


def test_code_fingerprint_is_stable_and_sensitive(tmp_path):
    root = _tree(tmp_path)
    first = pv.code_fingerprint(root)
    assert first == pv.code_fingerprint(root)
    assert set(first["files"]) == {"pvtr/a.py", "scripts/b.py"}
    (root / "pvtr" / "a.py").write_text("x = 2\n")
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


def test_manifest_records_output_and_inputs(tmp_path):
    root = _tree(tmp_path)
    out = root / "result.csv"
    out.write_text("a,b\n1,2\n")
    data = root / "input.csv"
    data.write_text("raw\n")
    mp = pv.write_manifest(out, [data], {"seed": 0}, root=root)
    assert mp.name == "result.csv.meta.json"
    rec = json.loads(mp.read_text(encoding="utf-8"))
    assert rec["output"] == "result.csv"
    assert rec["output_sha256"] == pv.sha256_file(out)
    assert rec["inputs"] == [{"file": "input.csv", "sha256": pv.sha256_file(data)}]
    assert rec["code_sha256"] == pv.code_fingerprint(root)["sha256"]
    assert rec["settings"] == {"seed": 0}
