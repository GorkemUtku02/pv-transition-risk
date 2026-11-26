"""Transfer runs of decision 10, in two steps (scripts/kaggle_session.py runs this for the plan name 'transfer'):
1. train on DKASC without DHI the models of pvtr.transfer.MODELS, three seeds, into results/deep/dkasc-nodhi/
   (the scheduler, lock, skip rule, time budget and failure record of scripts/train_models.py; each run is
   pvtr.deep.runner.run_one or pvtr.deep.trgnet.run_trg with the usual settings);
2. apply every verified DKASC-without-DHI run, unchanged, to each target dataset (pvtr.transfer.TARGETS):
   results/deep/<target>-transfer/<model>/seed<k>/ (pvtr.transfer.apply_run). Chronos-2 zero-shot is run on the
   targets as well (results/deep/<target>-transfer/chronos2/seed0/, scripts/run_chronos.py), unless --no-chronos.
Usage: python scripts/run_transfer.py [--seeds 0 1 2] [--workers 4] [--hours 11] [--no-chronos] [--smoke]
--models and --datasets are accepted because the session script passes them to every step; they are not used."""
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
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import run_status, save_cache  # noqa: E402
from pvtr.provenance import ROOT  # noqa: E402


def train_step(a, out_root: Path, weights_root: Path, devices: list, threads: int) -> int:
    train = dict(max_epochs=1, patience=1, limit_batches=2) if a.smoke else dict(max_epochs=a.max_epochs,
                                                                                 patience=a.patience)
    runs_per_gpu = math.ceil(a.workers / len(devices))
    stamp = time.strftime("%Y%m%d-%H%M%S")
    pending = []
    for m in tr.MODELS:
        for s in a.seeds:
            out = out_root / tr.SOURCE / m / f"seed{s}"
            ok, why = run_status(out)
            if ok:
                continue
            pending.append((m, s))
            if out.exists() and any(out.iterdir()):
                dst = ROOT / "runs" / "rejected" / f"{tr.SOURCE}_{m}_seed{s}-{stamp}"
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(out), str(dst))
                print(f"{tr.SOURCE}/{m}/seed{s}: not counted as finished ({why}); moved to "
                      f"{dst.relative_to(ROOT)}", flush=True)
    if not pending:
        print(f"{tr.SOURCE}: every run is finished", flush=True)
        return 0
    data = windows.build(tr.without_dhi(load_protocol("dkasc", "dkasc-locked")))
    cache = ROOT / "runs" / "cache" / f"{tr.SOURCE}.npz"
    save_cache(data, cache)
    inputs = [[role, str(p)] for role, p in inputs_for(["dkasc"], "dkasc-locked")]
    tasks = [dict(dataset=tr.SOURCE, model=m, seed=s, cache=str(cache), out=str(out_root / tr.SOURCE / m / f"seed{s}"),
                  weights=str(weights_root / tr.SOURCE / m / f"seed{s}.pt"),
                  tb=str(ROOT / "runs" / "tb" / tr.SOURCE / m / f"seed{s}"), threads=threads, train=train,
                  inputs=inputs, runs_per_gpu=runs_per_gpu) for m, s in sorted(pending, key=lambda x: (x[1], x[0]))]
    print(f"{tr.SOURCE}: columns {data.columns}; {len(tasks)} runs queued", flush=True)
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
                running[pools[device].submit(tr.run_task, t)] = t
                busy[device] += 1
                print(f"start {t['dataset']}/{t['model']}/seed{t['seed']} on {device}", flush=True)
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
                except Exception as e:  # keep the other runs going
                    failed += 1
                    path = record_failure(t, e)
                    print(f"FAILED {t['dataset']}/{t['model']}/seed{t['seed']}: {type(e).__name__}: {e} "
                          f"(traceback: {path.relative_to(ROOT)})", flush=True)
    finally:
        for pool in pools.values():
            pool.shutdown(wait=True, cancel_futures=True)
    print(f"training: finished {done}, failed {failed}, not started {len(tasks) - i}", flush=True)
    return 1 if failed or i < len(tasks) else 0


def apply_step(a, out_root: Path, weights_root: Path, device: str) -> int:
    src_cols = windows.build(tr.without_dhi(load_protocol("dkasc", "dkasc-locked"))).columns
    bad = 0
    for ds in tr.TARGETS:
        df = load_protocol(ds, "dkasc-locked")
        inputs = [tuple(i) for i in inputs_for([ds], "dkasc-locked")]
        irr = tr.irradiance_source(ds, df)  # raises unless TSI is the file's "Total solar irradiance" (decision 10)
        print(f"{ds}: irradiance input = {irr['raw column']!r} of {irr['file']} ({irr['rows compared']} rows)",
              flush=True)
        for m in tr.MODELS:
            for s in a.seeds:
                src = out_root / tr.SOURCE / m / f"seed{s}"
                out = out_root / tr.target_name(ds) / m / f"seed{s}"
                if run_status(out)[0]:
                    continue
                if not run_status(src)[0]:
                    print(f"{ds}: {m}/seed{s} not applied, the DKASC run is not finished", flush=True)
                    bad += 1
                    continue
                w = weights_root / tr.SOURCE / m / f"seed{s}.pt"
                tr.apply_run(src, w, src_cols, df, ds, out, inputs, device, irradiance=irr)
                print(f"{ds}: {m}/seed{s} applied", flush=True)
    if not a.no_chronos:
        import run_chronos as rc

        todo = [ds for ds in tr.TARGETS if not run_status(out_root / tr.target_name(ds) / rc.MODEL / "seed0")[0]]
        if todo:
            pipeline, info = rc.load_pipeline(device)
            for ds in todo:
                df = load_protocol(ds, "dkasc-locked")
                rc.run(tr.target_name(ds), pipeline, out_root, info, df=df,
                       inputs=[tuple(i) for i in inputs_for([ds], "dkasc-locked")])
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", nargs="+", type=int, default=[0, 1, 2])
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--hours", type=float, default=None)
    ap.add_argument("--min-hours-left", type=float, default=1.5)
    ap.add_argument("--max-epochs", type=int, default=60)
    ap.add_argument("--patience", type=int, default=8)
    ap.add_argument("--no-chronos", action="store_true")
    ap.add_argument("--smoke", action="store_true")
    for unused in ("--models", "--datasets"):
        ap.add_argument(unused, nargs="*")
    a = ap.parse_args()
    lock = hold_lock(ROOT / "runs" / "train.lock")
    if lock is None:
        print("another training script is running in this repository; stop it first", flush=True)
        return 2
    import torch

    devices = [f"cuda:{g}" for g in range(torch.cuda.device_count())] or ["cpu"]
    threads = max(1, (os.cpu_count() or 1) // max(1, a.workers))
    out_root = ROOT / ("runs/smoke" if a.smoke else "results/deep")
    weights_root = ROOT / "runs" / ("smoke/weights" if a.smoke else "weights")
    rc1 = train_step(a, out_root, weights_root, devices, threads)
    rc2 = apply_step(a, out_root, weights_root, devices[0])
    return rc1 or rc2


if __name__ == "__main__":  # worker processes are spawned and import this file
    sys.exit(main())
