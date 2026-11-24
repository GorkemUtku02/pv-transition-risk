"""Train the deep forecasters: every (dataset, model, seed) that is not finished yet, several at once.
Usage:
  python scripts/train_models.py --models xlstm mamba timexer --datasets dkasc --seeds 0 1 2 --workers 4
  python scripts/train_models.py --smoke            # 1 epoch of 2 batches per run, into runs/smoke (checks only)
Options: --gpus 0 1 (default: every visible GPU), --hours 11 (time budget: no new run starts when less than
--min-hours-left remain, and a run still going when the budget ends is stopped and discarded, to be repeated in full
next time), --max-epochs 60, --patience 8.

Each run trains on the training split with early stopping on validation (pvtr/deep/train.py) and writes its files to
results/deep/<dataset>/<model>/seed<k>/ (see pvtr/deep/runner.py); test forecasts are stored without labels and not
scored. A run is skipped only if it is finished and verified (runner.run_status: strict provenance check and file
SHA-256s); a folder that fails the check is moved to runs/rejected/ with the reason and the run is done again, so the
script can be started again after an interruption. Data are prepared once per dataset with the main protocol
(DKASC-locked thresholds). Only one copy of this script runs at a time per repository (lock file runs/train.lock).

GPUs: with W workers and G GPUs, each GPU takes at most ceil(W/G) runs at a time (pick_device: the least busy GPU
with a free place); that limit is recorded with each run, because it affects the epoch times. Every run gets a fresh
process (max_tasks_per_child=1), so the GPU memory of a finished run is given back before the next run starts. (Until
22 Nov 2026 runs were dealt to GPUs by their place in the queue and the worker processes lived on, keeping the GPU
memory of earlier runs: a GPU could get more runs than the limit, and 11 of 96 runs in the first Kaggle session
stopped at their start; see kaggle/OTURUMLAR.md.) A failed run's traceback is written to runs/failed/."""
import argparse
import math
import os
import shutil
import sys
import time
import traceback
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from multiprocessing import get_context

from _common import DATASETS, inputs_for, load_protocol

from pvtr.deep import windows
from pvtr.deep.experts import all_models
from pvtr.deep.runner import run_one, run_status, save_cache
from pvtr.provenance import ROOT


def pick_device(busy: Counter, devices: list, limit: int):
    """The least busy device that has a free place (fewer than limit runs), or None."""
    free = [d for d in devices if busy[d] < limit]
    return min(free, key=lambda d: (busy[d], devices.index(d))) if free else None


def record_failure(t: dict, exc: BaseException, root=ROOT):
    """Write the traceback of a failed run to runs/failed/<dataset>_<model>_seed<k>.txt and return the path."""
    path = root / "runs" / "failed" / f"{t['dataset']}_{t['model']}_seed{t['seed']}.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{t['dataset']}/{t['model']}/seed{t['seed']} on {t.get('device')}\n"
                    + "".join(traceback.format_exception(exc)), encoding="utf-8")
    return path


def hold_lock(path):
    """An open file holding an exclusive lock, or None if another process holds it. The operating system releases
    the lock when the process ends, so a crash leaves no stale lock."""
    path.parent.mkdir(parents=True, exist_ok=True)
    f = open(path, "a+")
    try:
        if os.name == "nt":
            import msvcrt

            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    return f


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=list(all_models()), choices=list(all_models()))
    ap.add_argument("--datasets", nargs="+", default=DATASETS, choices=DATASETS)
    ap.add_argument("--seeds", nargs="+", type=int, default=[0, 1, 2])
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--gpus", nargs="*", type=int, default=None)
    ap.add_argument("--hours", type=float, default=None, help="time budget of this session")
    ap.add_argument("--min-hours-left", type=float, default=1.5)  # no new run starts later than this
    ap.add_argument("--max-epochs", type=int, default=60)
    ap.add_argument("--patience", type=int, default=8)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()

    lock = hold_lock(ROOT / "runs" / "train.lock")
    if lock is None:
        print("another train_models.py is running in this repository; stop it first", flush=True)
        return 2
    import torch  # after argparse, so --help is fast

    start = time.time()
    gpus = a.gpus if a.gpus is not None else list(range(torch.cuda.device_count()))
    devices = [f"cuda:{g}" for g in gpus] or ["cpu"]
    threads = max(1, (os.cpu_count() or 1) // max(1, a.workers))
    out_root = ROOT / ("runs/smoke" if a.smoke else "results/deep")
    train = dict(max_epochs=1, patience=1, limit_batches=2) if a.smoke else dict(max_epochs=a.max_epochs,
                                                                                 patience=a.patience)

    runs_per_gpu = math.ceil(a.workers / len(devices))
    print(f"devices {devices}, workers {a.workers} (up to {runs_per_gpu} per device), threads per worker {threads}, "
          f"torch {torch.__version__}", flush=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    tasks = []
    for ds in a.datasets:
        pending = []
        for m in a.models:
            for s in a.seeds:
                out = out_root / ds / m / f"seed{s}"
                ok, why = run_status(out)
                if ok:
                    continue
                pending.append((m, s))
                if out.exists() and any(out.iterdir()):  # a broken or unfinished run: keep it aside, do it again
                    dst = ROOT / "runs" / "rejected" / f"{ds}_{m}_seed{s}-{stamp}"
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(out), str(dst))
                    print(f"{ds}/{m}/seed{s}: not counted as finished ({why}); moved to {dst.relative_to(ROOT)}",
                          flush=True)
        if not pending:
            print(f"{ds}: every requested run is finished", flush=True)
            continue
        cache = ROOT / "runs" / "cache" / f"{ds}.npz"
        data = windows.build(load_protocol(ds, "dkasc-locked"))
        save_cache(data, cache)
        print(f"{ds}: {len(data.origins('train'))} training / {len(data.origins('val'))} validation origins, "
              f"{len(pending)} runs to do", flush=True)
        inputs = [[role, str(p)] for role, p in inputs_for([ds], "dkasc-locked")]
        for m, s in pending:
            tasks.append(dict(dataset=ds, model=m, seed=s, cache=str(cache), out=str(out_root / ds / m / f"seed{s}"),
                              weights=str(ROOT / "runs" / "weights" / ds / m / f"seed{s}.pt"),
                              tb=str(ROOT / "runs" / "tb" / ds / m / f"seed{s}"), threads=threads, train=train,
                              inputs=inputs, runs_per_gpu=runs_per_gpu))
    # slowest models first, so that short runs fill the end of a session
    order = {"xlstm": 0, "mamba": 1}
    tasks.sort(key=lambda t: (order.get(t["model"], 2), t["dataset"], t["seed"]))
    print(f"{len(tasks)} runs queued", flush=True)

    done, failed, i = 0, 0, 0
    ctx = get_context("spawn")
    pools = {d: ProcessPoolExecutor(max_workers=runs_per_gpu, mp_context=ctx, max_tasks_per_child=1)
             for d in devices}
    running = {}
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
                print(f"stopping: {left:.2f} h left of the budget, {len(tasks) - i} runs not started", flush=True)
                break
            finished, _ = wait(running, return_when=FIRST_COMPLETED)
            for f in finished:
                t = running.pop(f)
                try:
                    f.result()
                    done += 1
                except Exception as e:  # keep the other runs going; the failed run is retried next time
                    failed += 1
                    path = record_failure(t, e)
                    print(f"FAILED {t['dataset']}/{t['model']}/seed{t['seed']} on {t['device']}: "
                          f"{type(e).__name__}: {e} (traceback: {path.relative_to(ROOT)})", flush=True)
    finally:
        for pool in pools.values():
            pool.shutdown(wait=True, cancel_futures=True)
    print(f"finished {done}, failed {failed}, not started {len(tasks) - i}, "
          f"{(time.time() - start) / 3600:.2f} h", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":  # needed: worker processes are spawned and import this file
    sys.exit(main())
