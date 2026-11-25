"""Train TRG-Net runs (decision 5): every (dataset, run name, seed) that is not finished yet, several at once.
Usage:
  python scripts/train_trgnet.py --models trgnet-l0.001 trgnet-l0.01 trgnet-l0.1 trgnet-l0 --datasets dkasc \
      --seeds 0 1 2 --workers 4 [--hours 11]
  python scripts/train_trgnet.py --smoke --models trgnet-l0.01 trgnet-oracle-l0.01   # 1 epoch of 2 batches, runs/smoke
Run names are those of pvtr/deep/trg_rules.py (trgnet-l<lambda>, the no-BCE control trgnet-l0, the Oracle
trgnet-oracle-l<lambda>, two-branch versions trgnet-<a>+<b>-...); lambda must be in the grid of decision 5 or 0. Everything else is scripts/train_models.py: the same scheduler (pick_device, a fresh
process per run, at most ceil(workers/GPUs) runs per GPU, recorded with each run), the same lock (runs/train.lock, so
this script and train_models.py never run at the same time), the same skip rule (pvtr.deep.runner.run_status; a run
folder that fails it is moved to runs/rejected/), the same time budget and the same failure record (runs/failed/).
Each run: pvtr.deep.trgnet.run_trg, files in results/deep/<dataset>/<name>/seed<k>/."""
import argparse
import math
import os
import shutil
import sys
import time
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from multiprocessing import get_context

from _common import DATASETS, inputs_for, load_protocol
from train_models import hold_lock, pick_device, record_failure

from pvtr.deep import windows
from pvtr.deep.runner import run_status, save_cache
from pvtr.deep.trg_rules import planned_name
from pvtr.provenance import ROOT


def run_name(text: str) -> str:
    planned_name(text)  # not a planned run name -> ValueError -> argparse error
    return text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True, type=run_name)
    ap.add_argument("--datasets", nargs="+", default=["dkasc"], choices=DATASETS)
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
        print("another training script is running in this repository; stop it first", flush=True)
        return 2
    import torch

    from pvtr.deep.trgnet import run_trg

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
                if out.exists() and any(out.iterdir()):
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
    tasks.sort(key=lambda t: (t["dataset"], t["seed"], t["model"]))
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
                running[pools[device].submit(run_trg, t)] = t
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
