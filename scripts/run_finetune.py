"""Fine-tuning at the State Grid stations (decision 19 in docs/kararlar.md); new runs only, nothing is scored here.

For each station of pvtr.deep.finetune.TARGETS and each seed:
  <station>-4w    the experts of pvtr.deep.finetune.SCRATCH_MODELS from scratch on the last 28 days of the station's
                  training split;
  <station>-ft4w  the models of pvtr.deep.finetune.MODELS, starting from their DKASC-without-DHI weights
                  (runs/weights/dkasc-nodhi/, decision 10), trained further on those 28 days.
Everything else is as in every other run: the training loop, batch size, weight decay, maximum epochs and patience,
the station's validation split for early stopping, the files and the record (results/deep/<dataset>/<model>/seed<k>/).
Fine-tuned runs use the learning rate pvtr.deep.finetune.FT_LR. The windows are the ones the transfer runs were
applied to (pvtr.transfer: same columns as the DHI-free DKASC frame, irradiance input = the file's "Total solar
irradiance" column, checked again here). Before a fine-tuned run starts, its weights file must have the SHA-256 that
the station's transfer run recorded; the record of the run lists that transfer run's summary and the weights file
as inputs. The maximum epochs and the patience are those of every other run (pvtr.deep.train.TrainConfig); the
script refuses other values (inspection 36, K1).

The scheduler is the one of scripts/run_transfer.py: finished runs (pvtr.deep.runner.run_status) are skipped, an
unfinished folder is moved to runs/rejected/, one trainer per repository (lock), a time budget ends the session
cleanly, and the next start continues where it stopped. The from-scratch runs go first.
Usage: python scripts/run_finetune.py [--seeds 0 1 2] [--workers 1] [--hours 4] [--regimes 4w ft4w] [--smoke]
--smoke: station sg1, seed 0, one epoch of two batches per run, into runs/smoke/ (shows that every kind of run
starts; nothing from it is used)."""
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

from pvtr import transfer as tr  # noqa: E402
from pvtr.deep import finetune as ft  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import run_status, save_cache  # noqa: E402
from pvtr.deep.train import TrainConfig  # noqa: E402
from pvtr.provenance import ROOT, rel_path  # noqa: E402

ORDER = ("4w", "ft4w")


def build_tasks(a, out_root: Path, weights_root: Path, threads: int, runs_per_gpu: int) -> list:
    train = dict(max_epochs=1, patience=1, limit_batches=2) if a.smoke else {}  # otherwise TrainConfig's own
    src_cols = windows.build(tr.without_dhi(load_protocol("dkasc", "dkasc-locked"))).columns
    stamp = time.strftime("%Y%m%d-%H%M%S")
    tasks = []
    for ds in a.targets:
        df = load_protocol(ds, "dkasc-locked")
        irr = tr.irradiance_source(ds, df)  # raises unless TSI is the file's "Total solar irradiance" (decision 10)
        data = windows.build(df)
        if tuple(data.columns) != tuple(src_cols):
            raise SystemExit(f"{ds}: window columns {data.columns} differ from the DHI-free DKASC columns {src_cols}")
        print(f"{ds}: irradiance input = {irr['raw column']!r}; columns as the DHI-free DKASC frame", flush=True)
        cache = ROOT / "runs" / "cache" / f"{ds}-last{ft.LAST_DAYS}.npz"
        save_cache(ft.last_days(data, ft.LAST_DAYS), cache)
        inputs = [[role, str(p)] for role, p in inputs_for([ds], "dkasc-locked")]
        for regime in [r for r in ORDER if r in a.regimes]:
            name = ft.dataset_name(ds, regime)
            models = ft.SCRATCH_MODELS if regime == ft.SCRATCH_REGIME else ft.MODELS
            for s in a.seeds:
                for m in models:
                    out = out_root / name / m / f"seed{s}"
                    ok, why = run_status(out)
                    if ok:
                        continue
                    if out.exists() and any(out.iterdir()):
                        dst = ROOT / "runs" / "rejected" / f"{name}_{m}_seed{s}-{stamp}"
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.move(str(out), str(dst))
                        print(f"{name}/{m}/seed{s}: not counted as finished ({why}); moved to {rel_path(dst)}",
                              flush=True)
                    t = dict(dataset=name, model=m, seed=s, cache=str(cache), out=str(out),
                             weights=str(weights_root / name / m / f"seed{s}.pt"),
                             tb=str(ROOT / "runs" / "tb" / name / m / f"seed{s}"), threads=threads,
                             train=dict(train), inputs=[list(i) for i in inputs], runs_per_gpu=runs_per_gpu)
                    if regime != ft.SCRATCH_REGIME:
                        summ = ft.transfer_summary(ds, m, s)
                        t["init"] = str(ROOT / "runs" / "weights" / ft.SOURCE / m / f"seed{s}.pt")
                        t["init sha256"] = ft.start_weights(ds, m, s)
                        t["train"]["lr"] = ft.FT_LR
                        t["inputs"] += [[ft.START_ROLE, str(summ)], [ft.WEIGHTS_ROLE, t["init"]]]
                    tasks.append(t)
    return tasks


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", nargs="+", type=int, default=[0, 1, 2])
    ap.add_argument("--targets", nargs="+", default=list(ft.TARGETS), choices=list(ft.TARGETS))
    ap.add_argument("--regimes", nargs="+", default=list(ORDER), choices=list(ORDER))
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--hours", type=float, default=None, help="time budget of this session")
    ap.add_argument("--min-hours-left", type=float, default=0.75)  # no new run starts later than this
    ap.add_argument("--max-epochs", type=int, default=TrainConfig.max_epochs)
    ap.add_argument("--patience", type=int, default=TrainConfig.patience)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if (a.max_epochs, a.patience) != (TrainConfig.max_epochs, TrainConfig.patience):
        print(f"decision 19 keeps max epochs {TrainConfig.max_epochs} and patience {TrainConfig.patience}; "
              f"got {a.max_epochs} and {a.patience}", flush=True)
        return 2
    if a.smoke:
        a.targets, a.seeds = ["sg1"], [0]
    lock = hold_lock(ROOT / "runs" / "train.lock")
    if lock is None:
        print("another training script is running in this repository; stop it first", flush=True)
        return 2
    import torch

    devices = [f"cuda:{g}" for g in range(torch.cuda.device_count())] or ["cpu"]
    threads = max(1, (os.cpu_count() or 1) // max(1, a.workers))
    runs_per_gpu = math.ceil(a.workers / len(devices))
    out_root = ROOT / ("runs/smoke" if a.smoke else "results/deep")
    weights_root = ROOT / "runs" / ("smoke/weights" if a.smoke else "weights")
    print(f"devices {devices}, workers {a.workers}, torch {torch.__version__}", flush=True)
    tasks = build_tasks(a, out_root, weights_root, threads, runs_per_gpu)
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
                running[pools[device].submit(ft.run_task, t)] = t
                busy[device] += 1
                print(f"start {t['dataset']}/{t['model']}/seed{t['seed']} on {device}", flush=True)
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
    print(f"finished {done}, failed {failed}, not started {len(tasks) - i}", flush=True)
    return 1 if failed or i < len(tasks) else 0


if __name__ == "__main__":  # worker processes are spawned and import this file
    sys.exit(main())
