"""Run the test suite and keep the report as a result file with its provenance record.
Usage: python scripts/record_tests.py
Writes results/tests/<system>-<cpu|cuda>.xml (JUnit format, one entry per test) and its .meta.json, so the record
shows which code (the whole code scope and tests/), packages and hardware the tests passed on. The deep-model tests need PyTorch; without it they are
reported as skipped. Exit code: the one pytest returns."""
import importlib.util
import platform
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr.provenance import ROOT, tested_code_files, write_manifest  # noqa: E402

device = "nopytorch"
if importlib.util.find_spec("torch"):
    import torch

    device = "cuda" if torch.cuda.is_available() else "cpu"
out = ROOT / "results" / "tests" / f"{platform.system().lower()}-{device}.xml"
out.parent.mkdir(parents=True, exist_ok=True)
code = subprocess.call([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={out}"],
                       cwd=ROOT)
suite = ET.parse(out).getroot()
suite = suite if suite.tag == "testsuite" else suite.find("testsuite")
summary = {k: int(suite.get(k, 0)) for k in ("tests", "failures", "errors", "skipped")}
print("summary:", summary)
print("provenance:", write_manifest(out, [], {"pytest exit code": code, **summary}, files=tested_code_files()))
sys.exit(code)
