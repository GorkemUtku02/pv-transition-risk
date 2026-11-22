"""One training run = one (dataset, model, seed). Used by scripts/train_models.py, which runs several in parallel.

Files written for a run (`out` = results/deep/<dataset>/<model>/seed<k>):

* history.csv                  - one row per epoch: losses, validation nRMSE, seconds
* val_predictions.npz          - validation origins: row, time (ns), forecast, target, transition label
* test_forecasts.npz           - test origins: row, time (ns), forecast only. No targets or labels: the scoring step
                                 rebuilds them from the raw data and checks the rebuilt windows against the
                                 'data sha256' of the summary. load_test_forecasts() refuses to open it until the
                                 strongest rival chosen on validation is on file with a record that passes the strict
                                 check (docs/kararlar.md, rule 2.2). This is a procedural guard against opening the
                                 file too early by mistake, not access control: np.load can still read the file.
* summary.json (+ .meta.json)  - best epoch, validation scores, epoch-time median and spread, parameters, device,
                                 runs sharing the GPU, the SHA-256 of the windows used and of the three files above.
                                 The .meta.json is written last.
* weights in runs/weights/ and TensorBoard logs in runs/tb/ (not in git).

A run counts as finished only if run_status() passes: its record passes the strict provenance check (result file,
inputs and the code it used unchanged) and the three files match the SHA-256 in the summary. Anything else is run
again. This catches a damaged or partial run and a change of code or data; it cannot catch files, summary and record
edited together on purpose, which rests on git history and the reviews.
"""
import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np

from ..provenance import ROOT, manifest_path, sha256_file, verify_record
from .windows import HORIZON_NAMES, WindowData

TEST_FILE = "test_forecasts.npz"
RUN_FILES = ("history.csv", "val_predictions.npz", TEST_FILE)
SELECTION = ROOT / "results" / "selection" / "rival.json"  # written by the validation-only rival choice


def data_fingerprint(data: WindowData) -> str:
    """SHA-256 over the window arrays (name, dtype, shape, bytes). Same raw data and code -> same value."""
    h = hashlib.sha256()
    arrays = dict(frame=data.frame, future=data.future, target=data.target, transition=data.transition,
                  split=np.asarray(data.split).astype(str), index=data.index.asi8,
                  columns=np.array(data.columns), capacity=np.array(data.capacity, dtype=np.float64))
    for k in sorted(arrays):
        a = np.ascontiguousarray(arrays[k])
        h.update(f"{k}|{a.dtype.str}|{a.shape}|".encode())
        h.update(a.tobytes())
    return h.hexdigest()


def save_cache(data: WindowData, path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, frame=data.frame, future=data.future, target=data.target, transition=data.transition,
                        split=data.split.astype(str), index=data.index.asi8, columns=np.array(data.columns),
                        capacity=np.array(data.capacity))


def load_cache(path) -> WindowData:
    import pandas as pd

    z = np.load(path, allow_pickle=False)
    return WindowData(frame=z["frame"], future=z["future"], target=z["target"], transition=z["transition"],
                      split=z["split"], index=pd.DatetimeIndex(z["index"]), columns=tuple(z["columns"].tolist()),
                      capacity=float(z["capacity"]))


def _write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def run_status(out):
    """(finished, reason) for one run folder. Finished: the record passes the strict check and the run's files
    match the SHA-256 written in the summary."""
    out = Path(out)
    meta = manifest_path(out / "summary.json")
    if not meta.is_file():
        return False, "no provenance record (unfinished)"
    try:
        lines, fails = verify_record(meta, strict=True)
        if fails:
            return False, "; ".join(x for x in lines if x.startswith("FAIL"))
        recorded = json.loads((out / "summary.json").read_text(encoding="utf-8"))["files"]
    except (OSError, ValueError, KeyError) as e:
        return False, f"unreadable record or summary: {type(e).__name__}: {e}"
    for f in RUN_FILES:
        if f not in recorded or not (out / f).is_file() or sha256_file(out / f) != recorded[f]:
            return False, f"{f} missing or changed"
    return True, "ok"


def is_done(out) -> bool:
    return run_status(out)[0]


def check_selection(selection=None) -> list:
    """Problems with the rival choice file; empty when test forecasts may be opened. The file must exist, say it was
    chosen on validation, name a rival for each horizon, and have a provenance record that passes the strict check."""
    selection = Path(selection or SELECTION)
    meta = manifest_path(selection)
    if not (selection.is_file() and meta.is_file()):
        return [f"{selection} or its .meta.json is missing"]
    try:
        lines, fails = verify_record(meta, strict=True)
        choice = json.loads(selection.read_text(encoding="utf-8"))
    except (OSError, ValueError, KeyError, TypeError) as e:
        return [f"unreadable choice or record: {type(e).__name__}: {e}"]
    problems = [x for x in lines if x.startswith("FAIL")] if fails else []
    rivals = choice.get("rival") if isinstance(choice, dict) else None
    if not isinstance(choice, dict) or choice.get("chosen on") != "validation":
        problems.append('the choice must say "chosen on": "validation"')
    if not isinstance(rivals, dict) or any(not rivals.get(h) for h in ("1h", "4h")):
        problems.append('the choice must name "rival" for "1h" and "4h"')
    return problems


def load_test_forecasts(run_dir, selection=None):
    """Test forecasts of one run, only once check_selection() passes (rule 2.2 in docs/kararlar.md)."""
    problems = check_selection(selection)
    if problems:
        raise PermissionError("test forecasts stay closed until the validation-only rival choice is on file: "
                              + "; ".join(problems))
    return dict(np.load(Path(run_dir) / TEST_FILE, allow_pickle=False))


def run_one(task: dict) -> dict:
    """task: dataset, model, seed, cache, out, weights, tb, device, threads, train (TrainConfig fields),
    inputs (list of [role, path]), deadline (time.time() value or None). Returns the summary."""
    import pandas as pd
    import torch

    from ..provenance import write_manifest
    from .experts import make_expert, n_parameters
    from .train import Batches, TrainConfig, fit, predict, scores, set_seed

    torch.set_num_threads(int(task.get("threads", 1)))
    device = task["device"]
    if device.startswith("cuda"):
        torch.cuda.set_device(torch.device(device))
    out = Path(task["out"])
    out.mkdir(parents=True, exist_ok=True)
    name = f"{task['dataset']}/{task['model']}/seed{task['seed']}"
    log_path = out / "train.log"
    log_file = open(log_path, "w", encoding="utf-8")

    def log(msg):
        line = f"[{time.strftime('%H:%M:%S')}] {msg}"
        print(line, flush=True)
        log_file.write(line + "\n")
        log_file.flush()

    data = load_cache(task["cache"])
    cfg = TrainConfig(**{**task.get("train", {}), "seed": int(task["seed"])})
    set_seed(cfg.seed)  # initial weights depend on the seed only
    model = make_expert(task["model"], n_inputs=data.frame.shape[1], n_future=data.future.shape[1])
    writer = None
    try:
        from torch.utils.tensorboard import SummaryWriter

        writer = SummaryWriter(str(task["tb"]))
    except ImportError:
        log("tensorboard not installed: no live charts")
    t0 = time.perf_counter()
    res = fit(model, data, cfg, device, name=name, writer=writer, log=log, deadline=task.get("deadline"))
    if writer is not None:
        writer.close()
    model.load_state_dict(res["state"])
    Path(task["weights"]).parent.mkdir(parents=True, exist_ok=True)
    torch.save(res["state"], task["weights"])

    batches = Batches(data, device)
    val_scores = {}
    for split in ("val", "test"):
        o = data.origins(split)
        pred = predict(model, batches, o, cfg.eval_batch)
        arrays = dict(row=o, time=data.index.asi8[o], forecast=pred.astype(np.float32),
                      horizons=np.array(HORIZON_NAMES))
        if split == "val":
            np.savez_compressed(out / "val_predictions.npz", target=data.target[o], transition=data.transition[o],
                                **arrays)
            val_scores = scores(pred, data, o)
        else:
            np.savez_compressed(out / TEST_FILE, **arrays)  # forecasts only; not scored here
    hist = pd.DataFrame(res["history"])
    hist.to_csv(out / "history.csv", index=False)
    secs = hist["epoch seconds"].to_numpy()
    gpu = torch.cuda.get_device_name(torch.device(device)) if device.startswith("cuda") else "none (CPU)"
    summary = {"dataset": task["dataset"], "model": task["model"], "seed": int(task["seed"]),
               "parameters": n_parameters(model), "best epoch": res["best epoch"], "epochs run": res["epochs run"],
               "best validation loss": res["best val loss"],
               "validation": {k: round(v, 4) for k, v in val_scores.items()},
               "epoch seconds": {"median": float(np.median(secs)), "p10": float(np.percentile(secs, 10)),
                                 "p90": float(np.percentile(secs, 90)), "first": float(secs[0])},
               "wall seconds": round(time.perf_counter() - t0, 1), "device": device, "gpu": gpu,
               "runs sharing the GPU": int(task.get("runs_per_gpu", 1)), "peak GPU GB": res["peak GPU GB"],
               "train config": cfg.as_dict(), "data sha256": data_fingerprint(data),
               "files": {f: sha256_file(out / f) for f in RUN_FILES}}
    _write_atomic(out / "summary.json", json.dumps(summary, indent=2) + "\n")
    inputs = [tuple(i) for i in task.get("inputs", [])]
    write_manifest(out / "summary.json", inputs, {"run": name, "device": device, "gpu": gpu,
                                                  "threads": task.get("threads", 1),
                                                  "runs sharing the GPU": int(task.get("runs_per_gpu", 1)),
                                                  "data sha256": summary["data sha256"]})
    log(f"done: best epoch {res['best epoch']}, validation " +
        ", ".join(f"{k} {v:.2f}" for k, v in val_scores.items() if k != "loss"))
    log_file.close()
    return summary
