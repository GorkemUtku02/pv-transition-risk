"""Decision 19 (docs/kararlar.md): fine-tuning at the State Grid stations, in new files only.

pvtr/deep/runner.py, pvtr/deep/train.py, pvtr/deep/trgnet.py, pvtr/deep/experts.py and pvtr/transfer.py stay
unchanged: the record of every earlier run hashes the files it used, and a change would make those records fail the
strict check. Instead:

* Fine-tuned runs start from the weights of a DKASC-without-DHI run (decision 10), the same weights that were applied
  unchanged to the stations, and are trained further on the last LAST_DAYS days of a station's training split (a new
  plant with little history) with the usual training loop and settings, except the learning rate (FT_LR, one tenth
  of the training rate). Early stopping uses the station's validation split. Folder:
  results/deep/<station>-ft4w/<model>/seed<k>/.
* From-scratch runs on the last LAST_DAYS days ('4w', the experts only) are ordinary runs (pvtr.deep.runner.run_one,
  random initial weights, the usual learning rate) on the same windows: results/deep/<station>-4w/... The
  from-scratch runs on the whole training split already exist (results/deep/<station>/, Kaggle session 2 of
  24 November 2026; decision 10 kept them out of every result, decision 19 uses them as a reference).
* The last LAST_DAYS days are marked by last_days(): the LAST_DAYS calendar dates that end on the last date of the
  training split, every one of which must have training rows (otherwise it raises: no gap, no shorter period);
  earlier training rows get the split label 'before', so they are never an origin; the validation and test rows,
  every input and every target stay as they are. An origin's input window still reaches 24 h back, so a station
  needs LAST_DAYS + 1 days of history.
* run_task is what scripts/run_finetune.py submits. For a fine-tuned run it calls run_finetune, which, in the fresh
  process of that run (spawn), replaces the model factory (pvtr.deep.experts.make_expert or
  pvtr.deep.trgnet.make_trgnet) by one that loads the starting weights right after building the model, and then
  calls pvtr.deep.runner.run_one or pvtr.deep.trgnet.run_trg unchanged. The files and the record of a run are the
  usual ones; the summary's train config shows the learning rate, and the record lists as inputs the station's
  transfer run (whose summary holds the SHA-256 of the starting weights) and the weights file itself. The weights
  file must have that SHA-256, otherwise the run stops before training.
"""
import dataclasses
import json
from pathlib import Path

import numpy as np

from .. import transfer as tr
from ..provenance import ROOT, sha256_file

SOURCE = tr.SOURCE  # "dkasc-nodhi"
TARGETS = tr.TARGETS  # ("sg1", "sg2", "sg6")
MODELS = ("xlstm", "mamba", "timexer", "trgnet-l0.1")  # fine-tuned (decision 19)
SCRATCH_MODELS = ("xlstm", "mamba", "timexer")  # from scratch on the last LAST_DAYS days
LAST_DAYS = 28
FT_LR = 1e-4  # pvtr.deep.train.TrainConfig.lr is 1e-3
REGIMES = {"ft4w": LAST_DAYS}  # fine-tuned on the last LAST_DAYS days of the training split
SCRATCH_REGIME = "4w"
START_ROLE = "fine-tuning start: transfer run (weights sha256)"  # record input roles of a fine-tuned run
WEIGHTS_ROLE = "fine-tuning start: weights"
DEEP = ROOT / "results" / "deep"


def dataset_name(target: str, regime: str) -> str:
    if target not in TARGETS or regime not in (*REGIMES, SCRATCH_REGIME):
        raise ValueError(f"unknown station or regime: {target!r}, {regime!r}")
    return f"{target}-{regime}"


def last_days(data, days: int = LAST_DAYS):
    """A copy of the windows whose training rows before the last `days` calendar days of the training split are
    marked 'before'. The kept dates lie in the `days` calendar dates ending on the last training date; it raises
    unless every one of them has training rows, so the period has no gap."""
    split = np.asarray(data.split).astype(object)
    train = split == "train"
    if not train.any():
        raise ValueError("no training rows")
    dates = np.asarray(data.index.normalize())
    last = dates[train].max()
    first_kept = last - np.timedelta64(days - 1, "D")
    split[train & (dates < first_kept)] = "before"
    out = dataclasses.replace(data, split=split.astype(str))
    kept = np.unique(dates[out.split == "train"])
    if len(kept) != days:
        raise ValueError(f"the last {days} calendar days of the training split have training rows on {len(kept)} "
                         "dates only")
    return out


def transfer_summary(target: str, model: str, seed: int, deep: Path = DEEP) -> Path:
    return deep / tr.target_name(target) / model / f"seed{seed}" / "summary.json"


def start_weights(target: str, model: str, seed: int, deep: Path = DEEP) -> str:
    """SHA-256 of the weights the station's transfer run applied (decision 10); the fine-tuned run starts from them.
    The transfer run must name its source run."""
    path = transfer_summary(target, model, seed, deep)
    s = json.loads(path.read_text(encoding="utf-8"))
    if not s.get("transfer") or s.get("source run") != f"{SOURCE}/{model}/seed{seed}" or not s.get("weights sha256"):
        raise ValueError(f"{path}: not a transfer run of {SOURCE}/{model}/seed{seed} with its weights' SHA-256")
    return s["weights sha256"]


def _loading(factory, weights: str):
    def make(*args, **kwargs):
        import torch

        model = factory(*args, **kwargs)
        model.load_state_dict(torch.load(weights, map_location="cpu"))  # strict: every tensor must match
        return model

    make.loads_start_weights = True
    return make


def run_finetune(task: dict) -> dict:
    """One fine-tuned run: task as for run_one plus 'init' (weights file) and 'init sha256'."""
    from . import experts, runner, trgnet
    from .trg_rules import is_trg

    if sha256_file(task["init"]) != task["init sha256"]:
        raise ValueError(f"{task['init']}: SHA-256 differs from the weights of the transfer run")
    if getattr(experts.make_expert, "loads_start_weights", False) or \
            getattr(trgnet.make_trgnet, "loads_start_weights", False):
        raise RuntimeError("run_finetune must run in the fresh process of a run (spawn), not in the launching process")
    if is_trg(task["model"]):
        trgnet.make_trgnet = _loading(trgnet.make_trgnet, task["init"])
        return trgnet.run_trg(task)
    experts.make_expert = _loading(experts.make_expert, task["init"])
    return runner.run_one(task)


def run_task(task: dict) -> dict:
    """Worker entry: a fine-tuned run when the task names starting weights, otherwise an ordinary run_one."""
    if task.get("init"):
        return run_finetune(task)
    from .runner import run_one

    return run_one(task)
