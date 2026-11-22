"""Pilot: how long does one training epoch take for each expert, and how much GPU memory does it use?
Usage: python scripts/pilot_timing.py [--dataset dkasc] [--models xlstm mamba timexer] [--epochs 3] [--seed 0]

Trains each expert for a few epochs on the training split (main protocol, DKASC-locked thresholds), scores only the
validation split, and writes results/pilot_timing.csv with seconds per epoch, peak GPU memory and parameters, plus
a linear estimate of the full training load (seconds per epoch x epochs x runs; a few epochs of one
run give no warm-up correction, spread or early-stopping effect, so the full runs report their own times). Live charts go to runs/pilot/ (TensorBoard). A pilot is not a result: its
validation numbers after a few epochs are shown for monitoring only and are not written to the CSV.
The test split is not used."""
import argparse
import sys
import time

import pandas as pd
import torch
from _common import DATASETS, inputs_for, load_protocol, write_manifest

from pvtr.deep import windows
from pvtr.deep.experts import EXPERTS, make_expert, n_parameters
from pvtr.deep.train import TrainConfig, fit, set_seed
from pvtr.provenance import ROOT

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", default="dkasc", choices=DATASETS)
ap.add_argument("--models", nargs="+", default=list(EXPERTS), choices=list(EXPERTS))
ap.add_argument("--epochs", type=int, default=3)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--limit-batches", type=int, default=0, help="smoke test only: batches per epoch")
ap.add_argument("--out", default="results/pilot_timing.csv")
a = ap.parse_args()

device = "cuda" if torch.cuda.is_available() else "cpu"
gpu = torch.cuda.get_device_name(0) if device == "cuda" else "none (CPU)"
print(f"device: {device}, GPU: {gpu}, torch {torch.__version__}", flush=True)
df = load_protocol(a.dataset, "dkasc-locked")
data = windows.build(df)
n_tr, n_va = len(data.origins("train")), len(data.origins("val"))
print(f"{a.dataset}: {len(data.columns)} inputs per step ({', '.join(data.columns)}), "
      f"{n_tr} training and {n_va} validation origins", flush=True)
try:
    from torch.utils.tensorboard import SummaryWriter
except ImportError:  # tensorboard not installed: train without live charts
    SummaryWriter = None
    print("tensorboard is not installed: no live charts (run the task 'Update GPU environment packages')")

rows = []
for name in a.models:
    set_seed(a.seed)  # initial weights depend on the seed only
    model = make_expert(name, n_inputs=data.frame.shape[1], n_future=data.future.shape[1])
    writer = SummaryWriter(str(ROOT / "runs" / "pilot" / f"{a.dataset}-{name}-{time.strftime('%Y%m%d-%H%M%S')}")) \
        if SummaryWriter else None
    cfg = TrainConfig(max_epochs=a.epochs, patience=a.epochs, seed=a.seed, limit_batches=a.limit_batches)
    t0 = time.perf_counter()
    res = fit(model, data, cfg, device, name=name, writer=writer, log=lambda s: print(s, flush=True))
    if writer:
        writer.close()
    sec = res["mean epoch seconds"]
    rows.append({"dataset": a.dataset, "model": name, "device": gpu, "parameters": n_parameters(model),
                 "training origins": n_tr, "validation origins": n_va, "batch size": cfg.batch_size,
                 "epochs timed": res["epochs run"], "seconds per epoch": round(sec, 2),
                 "peak GPU GB": round(res["peak GPU GB"], 3) if res["peak GPU GB"] is not None else None,
                 # 12 runs per model = 4 datasets x 3 seeds (one run covers all three horizons)
                 # linear estimate from a few epochs of one run: no warm-up, spread or early stopping
                 "linear estimate: hours for 12 runs at 30 epochs": round(12 * 30 * sec / 3600, 2),
                 "linear estimate: hours for 12 runs at 60 epochs (cap)": round(12 * 60 * sec / 3600, 2),
                 "wall seconds": round(time.perf_counter() - t0, 1)})
    del model
    if device == "cuda":
        torch.cuda.empty_cache()

out = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print(out.to_string(index=False))
if a.limit_batches:
    print("smoke test (--limit-batches): timings are not representative and nothing is written")
    sys.exit(0)
out.to_csv(a.out, index=False)
print("provenance:", write_manifest(a.out, inputs_for([a.dataset], "dkasc-locked"),
                                    {"dataset": a.dataset, "models": a.models, "epochs": a.epochs, "seed": a.seed,
                                     "train config": TrainConfig(max_epochs=a.epochs, patience=a.epochs,
                                                                 seed=a.seed).as_dict()}))
