"""Build the two files to upload to Kaggle, from the last commit.
Usage: python scripts/make_kaggle_package.py [--dest <folder>]   (default: <Desktop>/kaggle_yukle)

pvtr-kod.zip  - the committed files under pvtr/, scripts/, tests/ and kaggle/, requirements*.txt, README.md and
                results/data_checksums.txt (pvtr.provenance.package_members), taken from the commit's file list, plus
                PVTR_COMMIT.txt (the commit and that list, written at commit time). Every file is checked against the
                commit (git blob id) before it is packed, and scripts/kaggle_session.py checks the unpacked package
                the same way on Kaggle before anything runs.
pvtr-veri.zip - the five data files from data/raw (DKASC cut files and State Grid stations 1, 2, 6), each with an
                extra '.pvtr' ending: Kaggle unpacks .gz files when a dataset is uploaded, which would change their
                bytes; scripts/kaggle_session.py removes the ending when it copies them.
Refuses to build if the commit-time file list is missing or older than the commit, if a code file differs from the
commit, or if a file to pack is not committed or differs from it: commit first (CALISTIR), then package."""
import argparse
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr import config  # noqa: E402
from pvtr.provenance import (INDEX_FILE, ROOT, committed_files, git_state, not_committed,  # noqa: E402
                             package_members)

ap = argparse.ArgumentParser()
ap.add_argument("--dest", default=str(ROOT.parent / "kaggle_yukle"))
a = ap.parse_args()
state = git_state()
if state["worktree"] != "clean":
    sys.exit(f"code is not the committed code ({state['worktree']}: {state['differing'][:5]}); commit first")
head, committed = committed_files()
members = package_members(committed)
bad = not_committed(members, ROOT, committed)
if bad:
    sys.exit(f"{len(bad)} file(s) to pack differ from the commit or are missing: {bad[:5]}; commit first")
dest = Path(a.dest)
dest.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(dest / "pvtr-kod.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in members:
        z.write(ROOT / f, f"pv-transition-risk/{f}")
    z.write(ROOT / INDEX_FILE, "pv-transition-risk/PVTR_COMMIT.txt")
data = [config.data_dir() / f"dkasc_kesit_{y}.csv.gz" for y in (2019, 2020)]
data += sorted(config.sg_dir().glob("Solar station site [126] (*.xlsx"))
with zipfile.ZipFile(dest / "pvtr-veri.zip", "w", zipfile.ZIP_STORED) as z:
    for p in data:
        z.write(p, f"raw/{p.relative_to(config.data_dir()).as_posix()}.pvtr")
print(f"commit {head[:7]}: {len(members)} committed files, each checked -> {dest / 'pvtr-kod.zip'}")
print(f"{len(data)} data files -> {dest / 'pvtr-veri.zip'}")
