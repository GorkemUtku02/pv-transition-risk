"""Third-party code must stay exactly as recorded in its MANIFEST.json: copied files unchanged unless marked as
modified, and every modification marked in the code."""
import json
from pathlib import Path

import pytest

from pvtr.provenance import sha256_file

TP = Path(__file__).resolve().parents[1] / "pvtr" / "third_party"
PACKAGES = sorted(p.parent.name for p in TP.glob("*/MANIFEST.json"))


def test_every_package_has_licence_source_and_manifest():
    assert PACKAGES == ["mambapy", "tsl", "xlstm"]
    for pkg in PACKAGES:
        assert (TP / pkg / "LICENSE").is_file() and (TP / pkg / "SOURCE.md").is_file()


@pytest.mark.parametrize("pkg", PACKAGES)
def test_files_match_manifest(pkg):
    rec = json.loads((TP / pkg / "MANIFEST.json").read_text())
    on_disk = {p.relative_to(TP / pkg).as_posix() for p in (TP / pkg).rglob("*")
               if p.is_file() and "__pycache__" not in p.parts} - {"SOURCE.md", "MANIFEST.json"}
    assert on_disk == set(rec["files"]), "a file was added or removed without updating MANIFEST.json"
    for rel, f in rec["files"].items():
        assert sha256_file(TP / pkg / rel) == f["sha256"], f"{pkg}/{rel} changed after it was recorded"
        if f.get("modified") is False:
            assert f["sha256"] == f["original_sha256"]
        if f.get("modified"):
            assert "pvtr change" in (TP / pkg / rel).read_text(encoding="utf-8"), f"{pkg}/{rel}: unmarked change"
    assert rec["files"]["LICENSE"]["modified"] is False
