"""Train the exploratory TRG-Net runs of decision 12 with the scheduler of scripts/train_trgnet.py, unchanged.
Usage:
  python scripts/train_trgnet_extra.py --models trgnet-l0.3 trgnet-l1 --datasets dkasc --seeds 0 1 2 --workers 1
  python scripts/train_trgnet_extra.py --smoke --models trgnet-l0.3 --seeds 0   # 1 epoch of 2 batches, runs/smoke
Only run names of decision 12 are accepted (pvtr.deep.trg_extra.planned_extra): three-branch TRG-Net, no Oracle,
lambda 0.3 or 1.0. Each run is pvtr.deep.trgnet.run_trg through pvtr.deep.trg_extra.run_trg_extra, with the same
training settings, files and record as every other TRG-Net run (results/deep/<dataset>/<name>/seed<k>/). The other
scripts and modules are not changed, so the records of the earlier runs stay valid."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import train_trgnet  # noqa: E402

from pvtr.deep import trg_extra, trgnet  # noqa: E402


def main() -> int:
    train_trgnet.planned_name = trg_extra.planned_extra  # the command line takes decision-12 names only
    trgnet.run_trg = trg_extra.run_trg_extra  # what train_trgnet.main submits to the fresh process of each run
    return train_trgnet.main()


if __name__ == "__main__":
    sys.exit(main())
