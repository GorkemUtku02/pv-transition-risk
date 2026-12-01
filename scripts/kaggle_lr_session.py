"""Kaggle session of decision 20 (learning-rate sensitivity on DKASC): scripts/kaggle_session.py, unchanged, with two
of its functions widened in this process only. The records of the earlier sessions hash kaggle_session.py, so it is
not edited (the method of pvtr/deep/trg_extra.py, decision 12):
  training_plan   the plan name 'lrcheck' (alone) runs scripts/run_lr_check.py;
  planned_runs    'lrcheck' stands for the runs of pvtr.deep.lr_check: per learning rate, the eight standalone deep
                  models on DKASC, every seed.
Everything else (package check, notebook check, data check, tests, carrying over verified runs from earlier outputs,
strict provenance check, session record, pvtr-sonuc.zip) is kaggle_session.py's own.
kaggle/launch.py starts this script instead of scripts/kaggle_session.py when the plan is MODELS = ["lrcheck"].
Usage as scripts/kaggle_session.py: --models lrcheck --datasets dkasc --seeds 0 1 2 --workers 4 --hours 11."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import kaggle_session as ks  # noqa: E402

from pvtr.deep import lr_check as lc  # noqa: E402

_plan, _planned = ks.training_plan, ks.planned_runs


def training_plan(models: list) -> list:
    if lc.PLAN not in models:
        return _plan(models)
    if list(models) != [lc.PLAN]:
        raise SystemExit(f"the learning-rate session runs '{lc.PLAN}' alone, not {models}")
    return [("learning-rate check", "scripts/run_lr_check.py", [lc.PLAN])]


def planned_runs(models: list, datasets: list, seeds: list) -> list:
    if lc.PLAN not in models:
        return _planned(models, datasets, seeds)
    return lc.planned_runs(seeds)


def main() -> int:
    ks.training_plan, ks.planned_runs = training_plan, planned_runs
    return ks.main()


if __name__ == "__main__":
    sys.exit(main())
