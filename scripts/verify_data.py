"""Check that the data files on this machine are exactly the ones behind the results.
Usage: python scripts/verify_data.py
Reads the expected SHA-256 values from results/data_checksums.txt and looks for each file in the DKASC folder
(PVTR_DATA_DIR, default data/raw) and the State Grid folder (PVTR_SG_DIR, default data/raw/solar_stations).
Exit code 1 if a file is missing or differs. Sources of the files: docs/data-sources.md."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr import config  # noqa: E402
from pvtr.provenance import ROOT, sha256_file  # noqa: E402


def expected(path=ROOT / "results" / "data_checksums.txt") -> dict:
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            digest, name = line.split(maxsplit=1)
            out[name] = digest
    return out


def main() -> int:
    bad = 0
    for name, digest in expected().items():
        hits = [d / name for d in (config.data_dir(), config.sg_dir()) if (d / name).is_file()]
        if not hits:
            print(f"MISSING  {name}")
            bad += 1
            continue
        ok = sha256_file(hits[0]) == digest
        print(f"{'OK      ' if ok else 'DIFFERS '} {name}")
        bad += not ok
    print("all data files match" if not bad else f"{bad} file(s) missing or different")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
