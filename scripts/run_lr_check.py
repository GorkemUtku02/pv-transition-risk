"""Learning-rate sensitivity (decision 20 in docs/kararlar.md); new runs only, nothing is scored here.

For each learning rate of pvtr.deep.lr_check.LRS, each of the eight standalone deep models and each seed, one run on
DKASC that is the main run of scripts/train_models.py (same windows from the main protocol, same training loop and
every setting of pvtr.deep.train.TrainConfig) with one change, the learning rate, into
results/deep/dkasc-<tag>/<model>/seed<k>/ (pvtr.deep.lr_check). Other values of --max-epochs or --patience than
TrainConfig's are refused. The scheduler is the one of scripts/train_models.py: finished runs (pvtr.deep.runner.
run_status) are skipped, an unfinished folder is moved to runs/rejected/, one trainer per repository (lock), a time
budget ends the session cleanly, the slowest models (xLSTM, Mamba) go first, and the next start continues where it
stopped. On Kaggle the session is scripts/kaggle_lr_session.py, which passes --models lrcheck and --datasets dkasc.
Usage: python scripts/run_lr_check.py [--models lrcheck] [--seeds 0 1 2] [--workers 4] [--hours 11] [--smoke]
--smoke: seed 0, one epoch of two batches per run, into runs/smoke/ (shows that every run starts; nothing from it is
used)."""
import argparse
import math
import os
import shutil
import sys
import time
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from multiprocessing import get_context
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import inputs_for, load_protocol  # noqa: E402
from train_models import hold_lock, pick_device, record_failure  # noqa: E402

from pvtr.deep import lr_check as lc  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import run_one, run_status, save_cache  # noqa: E402
from pvtr.deep.train import TrainConfig  # noqa: E402
from pvtr.provenance import ROOT, rel_path  # noqa: E402

SLOW_FIRST = {"xlstm": 0, "mamba": 1}  # as in scripts/train_models.py


def build_tasks(a, out_root: Path, threads: int, runs_per_gpu: int) -> list:
    smoke = dict(max_epochs=1, patience=1, limit_batches=2) if a.smoke else {}  # otherwise TrainConfig's own
    stamp = time.strftime("%Y%m%d-%H%M%S")
    cache = ROOT / "runs" / "cache" / f"{lc.SOURCE}.npz"
    save_cache(windows.build(load_protocol(lc.SOURCE, "dkasc-locked")), cache)
    inputs = [[role, str(p)] for role, p in inputs_for([lc.SOURCE], "dkasc-locked")]
    tasks = []
    for tag, lr in lc.LRS.items():
        name = lc.dataset_name(tag)
        for m in lc.models():
            for s in a.seeds:
                out = out_root / name / m / f"seed{s}"
                ok, why = run_status(out)
                if ok:
                    continue
                if out.exists() and any(out.iterdir()):
                    dst = ROOT / "runs" / "rejected" / f"{name}_{m}_seed{s}-{stamp}"
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(out), str(dst))
                    print(f"{name}/{m}/seed{s}: not counted as finished ({why}); moved to {rel_path(dst)}", flush=True)
                tasks.append(dict(dataset=name, model=m, seed=s, cache=str(cache), out=str(out),
                                  weights=str(ROOT / "runs" / ("smoke/weights" if a.smoke else "weights") / name / m
                                              / f"seed{s}.pt"),
                                  tb=str(ROOT / "runs" / "tb" / name / m / f"seed{s}"), threads=threads,
                                  train=dict(smoke, lr=lr), inputs=[list(i) for i in inputs],
                                  runs_per_gpu=runs_per_gpu))
    tasks.sort(key=lambda t: (SLOW_FIRST.get(t["model"], 2), t["dataset"], t["seed"]))
    return tasks


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=[lc.PLAN])  # the Kaggle session passes the plan name
    ap.add_argument("--datasets", nargs="+", default=[lc.SOURCE])
    ap.add_argument("--seeds", nargs="+", type=int, default=list(lc.SEEDS))
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--hours", type=float, default=None, help="time budget of this session")
    ap.add_argument("--min-hours-left", type=float, default=1.5)  # no new run starts later than this
    ap.add_argument("--max-epochs", type=int, default=TrainConfig.max_epochs)
    ap.add_argument("--patience", type=int, default=TrainConfig.patience)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if (a.max_epochs, a.patience) != (TrainConfig.max_epochs, TrainConfig.patience):
        print(f"decision 20 keeps max epochs {TrainConfig.max_epochs} and patience {TrainConfig.patience}; "
              f"got {a.max_epochs} and {a.patience}", flush=True)
        return 2
    if a.models != [lc.PLAN] or a.datasets != [lc.SOURCE]:
        print(f"decision 20 runs --models {lc.PLAN} --datasets {lc.SOURCE}; got {a.models} and {a.datasets}",
              flush=True)
        return 2
    if a.smoke:
        a.seeds = [0]
    lock = hold_lock(ROOT / "runs" / "train.lock")
    if lock is None:
        print("another training script is running in this repository; stop it first", flush=True)
        return 2
    import torch

    devices = [f"cuda:{g}" for g in range(torch.cuda.device_count())] or ["cpu"]
    threads = max(1, (os.cpu_count() or 1) // max(1, a.workers))
    runs_per_gpu = math.ceil(a.workers / len(devices))
    out_root = ROOT / ("runs/smoke" if a.smoke else "results/deep")
    print(f"devices {devices}, workers {a.workers} (up to {runs_per_gpu} per device), torch {torch.__version__}",
          flush=True)
    tasks = build_tasks(a, out_root, threads, runs_per_gpu)
    if not tasks:
        print("every run is finished", flush=True)
        return 0
    print(f"{len(tasks)} runs queued", flush=True)
    start, done, failed, i, running = time.time(), 0, 0, 0, {}
    ctx = get_context("spawn")
    pools = {d: ProcessPoolExecutor(max_workers=runs_per_gpu, mp_context=ctx, max_tasks_per_child=1) for d in devices}
    try:
        while i < len(tasks) or running:
            left = None if a.hours is None else a.hours - (time.time() - start) / 3600
            busy = Counter(t["device"] for t in running.values())
            while i < len(tasks) and len(running) < a.workers and (left is None or left > a.min_hours_left):
                device = pick_device(busy, devices, runs_per_gpu)
                if device is None:
                    break
                t = dict(tasks[i], device=device, deadline=None if a.hours is None else start + a.hours * 3600)
                running[pools[device].submit(run_one, t)] = t
                busy[device] += 1
                print(f"start {t['dataset']}/{t['model']}/seed{t['seed']} on {device} "
                      f"({busy[device]} running there)", flush=True)
                i += 1
            if not running:
                print(f"stopping: {left:.2f} h left of the budget, {len(tasks) - i} runs not started; "
                      "start the script again to continue", flush=True)
                break
            finished, _ = wait(running, return_when=FIRST_COMPLETED)
            for f in finished:
                t = running.pop(f)
                try:
                    f.result()
                    done += 1
                    print(f"finished {t['dataset']}/{t['model']}/seed{t['seed']} ({done} of {len(tasks)})",
                          flush=True)
                except Exception as e:  # keep the other runs going
                    failed += 1
                    path = record_failure(t, e)
                    print(f"FAILED {t['dataset']}/{t['model']}/seed{t['seed']}: {type(e).__name__}: {e} "
                          f"(traceback: {rel_path(path)})", flush=True)
    finally:
        for pool in pools.values():
            pool.shutdown(wait=True, cancel_futures=True)
    print(f"finished {done}, failed {failed}, not started {len(tasks) - i}, "
          f"{(time.time() - start) / 3600:.2f} h", flush=True)
    return 1 if failed or i < len(tasks) else 0


if __name__ == "__main__":  # worker processes are spawned and import this file
    sys.exit(main())
