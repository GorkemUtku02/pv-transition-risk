"""Decision 12 (docs/kararlar.md): the exploratory extension of TRG-Net's lambda grid (0.3 and 1.0), in new files only.

pvtr/deep/trg_rules.py, pvtr/deep/trgnet.py and scripts/train_trgnet.py stay unchanged: the record of every earlier
run hashes those files, and a change would make all of them fail the strict check. Instead:
  planned_extra     the run names of decision 12: three-branch TRG-Net, no Oracle, lambda from EXTRA_LAMBDAS;
  run_trg_extra     pvtr.deep.trgnet.run_trg with planned_name widened to planned_name or planned_extra. It is what
                    scripts/train_trgnet_extra.py submits; it runs in the fresh process of each run (spawn), so the
                    widening lives only in that process.
choose_lambda (decision 5) still looks at LAMBDAS only; these runs never enter the main choice."""
from .trg_rules import BRANCHES, model_name, parse_name, planned_name

EXTRA_LAMBDAS = (0.3, 1.0)


def planned_extra(name: str) -> dict:
    """parse_name, and the run must be one of decision 12: three branches, no Oracle, lambda from EXTRA_LAMBDAS."""
    spec = parse_name(name)
    if spec["lambda"] not in EXTRA_LAMBDAS or spec["branches"] != BRANCHES or spec["oracle"]:
        raise ValueError(f"{name!r} is not a run of decision 12 ({[model_name(lam) for lam in EXTRA_LAMBDAS]})")
    return spec


def planned_any(name: str) -> dict:
    """A run of decision 5 (pvtr.deep.trg_rules.planned_name) or of decision 12 (planned_extra)."""
    try:
        return planned_name(name)
    except ValueError:
        return planned_extra(name)


def run_trg_extra(task: dict) -> dict:
    """pvtr.deep.trgnet.run_trg for a run of decision 12; everything else (training, files, record) is unchanged."""
    from . import trgnet

    planned_extra(task["model"])
    if trgnet.run_trg is run_trg_extra:
        raise RuntimeError("run_trg_extra must run in the fresh process of a run (spawn), not in the launching process")
    trgnet.planned_name = planned_any
    return trgnet.run_trg(task)
