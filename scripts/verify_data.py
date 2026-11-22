"""Check that the data files on this machine are exactly the ones behind the results.
Usage: python scripts/verify_data.py [--record]
Reads the expected SHA-256 values from results/data_checksums.txt and looks for each file in the DKASC folder
(PVTR_DATA_DIR, default data/raw) and the State Grid folder (PVTR_SG_DIR, default data/raw/solar_stations).
Exit code 1 if a file is missing or differs. With --record the outcome is also written to
results/data_verification.csv with its provenance record. Sources of the files: docs/data-sources.md."""
import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr import config  # noqa: E402
from pvtr.provenance import ROOT, rel_path, sha256_file, write_manifest  # noqa: E402

CHECKSUMS = ROOT / "results" / "data_checksums.txt"


def expected(path=CHECKSUMS) -> dict:
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            digest, name = line.split(maxsplit=1)
            out[name] = digest
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", action="store_true")
    a = ap.parse_args()
    rows, found = [], []
    for name, digest in expected().items():
        hits = [d / name for d in (config.data_dir(), config.sg_dir()) if (d / name).is_file()]
        if not hits:
            rows.append({"file": name, "path": "", "expected sha256": digest, "sha256": "", "status": "missing"})
            continue
        actual = sha256_file(hits[0])
        found.append(("data", hits[0]))
        rows.append({"file": name, "path": rel_path(hits[0]), "expected sha256": digest, "sha256": actual,
                     "status": "ok" if actual == digest else "differs"})
    for r in rows:
        print(f"{r['status'].upper():8} {r['file']}")
    bad = sum(r["status"] != "ok" for r in rows)
    print("all data files match" if not bad else f"{bad} file(s) missing or different")
    if a.record:
        out = ROOT / "results" / "data_verification.csv"
        pd.DataFrame(rows).to_csv(out, index=False)
        print("provenance:", write_manifest(out, [("expected checksums", CHECKSUMS), *found], {"files": len(rows)}))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
