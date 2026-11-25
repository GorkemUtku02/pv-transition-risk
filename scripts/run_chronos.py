"""Chronos-2 zero-shot forecasts (decision 8 in docs/kararlar.md), written as a run folder like every trained model:
results/deep/<dataset>/chronos2/seed0/ with history.csv, val_predictions.npz, test_forecasts.npz (no target, no label),
summary.json and its record, so pvtr.deep.runner.run_status, the Kaggle import and the scoring treat it like a run.
Usage (on Kaggle, GPU and internet on; scripts/kaggle_session.py calls it for the model name 'chronos2'):
  python scripts/run_chronos.py --datasets dkasc sg1 sg2 sg6 [--device cuda:0]
The other options (--models --seeds --workers --hours --max-epochs --patience) are accepted because the session
script passes them to every training step; they are not used: Chronos-2 is not trained and gives one forecast.

Per origin t (the same origins as the deep runs: pvtr.deep.windows.WindowData.origins):
* target: P_pu over the 96-step window t-95 .. t (the same window as every model);
* past covariates over the window: the other measured series (TSI, T, RH, and DHI where the data has it) and the
  clear-sky envelope Pcs / capacity;
* future covariate: Pcs / capacity at t+1 .. t+16 (known at t: the envelope of a day is built from earlier days);
* forecast: the 0.5 quantile of a 16-step forecast at steps 1, 4 and 16 (15 min, 1 h, 4 h), clipped at 0.
Model: amazon/chronos-2 through chronos-forecasting CHRONOS_VERSION (installed with pip when missing); the Hugging
Face snapshot (commit) actually loaded is written to the summary."""
import argparse
import importlib.metadata
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import DATASETS, inputs_for, load_protocol  # noqa: E402

from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import RUN_FILES, TEST_FILE, _write_atomic, data_fingerprint  # noqa: E402
from pvtr.provenance import ROOT, sha256_file, write_manifest  # noqa: E402

MODEL = "chronos2"
MODEL_ID = "amazon/chronos-2"
CHRONOS_VERSION = "2.3.2"
PREDICTION_LENGTH = max(windows.HORIZON_STEPS)  # 16 steps = 4 h
COVARIATES = ("TSI", "T", "RH", "DHI")  # those the dataset has


def series(df: pd.DataFrame) -> dict:
    cap = df.attrs["capacity"]
    s = {"target": df["P_pu"].to_numpy(dtype=float), "pcs": (df["Pcs"] / cap).to_numpy(dtype=float)}
    for c in COVARIATES:
        if c in df:
            s[c] = df[c].to_numpy(dtype=float)
    return s


def task(s: dict, t: int) -> dict:
    """Chronos-2 input of origin t: the 96-step window and the known future envelope."""
    w = slice(t - windows.INPUT_STEPS + 1, t + 1)
    fut = s["pcs"][t + 1:t + 1 + PREDICTION_LENGTH]
    if len(fut) < PREDICTION_LENGTH:  # the last origins of the series
        fut = np.concatenate([fut, np.full(PREDICTION_LENGTH - len(fut), np.nan)])
    return {"target": s["target"][w], "past_covariates": {k: v[w] for k, v in s.items() if k != "target"},
            "future_covariates": {"pcs": fut}}


def forecast(pipeline, df: pd.DataFrame, origins: np.ndarray, batch_size: int = 256) -> np.ndarray:
    """(N, 3) median forecasts at the three horizons, clipped at 0."""
    s = series(df)
    q = list(pipeline.quantiles)
    j = q.index(0.5)
    steps = [h - 1 for h in windows.HORIZON_STEPS]
    out = np.empty((len(origins), len(steps)), dtype=np.float32)
    for i in range(0, len(origins), batch_size):
        batch = [task(s, int(t)) for t in origins[i:i + batch_size]]
        preds = pipeline.predict(batch, prediction_length=PREDICTION_LENGTH, batch_size=batch_size)
        for k, p in enumerate(preds):  # p: (n_variates = 1, n_quantiles, prediction_length)
            out[i + k] = np.clip(p[0, j, steps].float().cpu().numpy(), 0, None)
    return out


def run(ds: str, pipeline, out_root: Path, info: dict, df: pd.DataFrame = None, inputs=None) -> dict:
    """One dataset; df and inputs only for tests (default: the dataset's prepared frame and its raw files)."""
    if df is None:
        df = load_protocol(ds, "dkasc-locked")
        inputs = [tuple(i) for i in inputs_for([ds], "dkasc-locked")]
    data = windows.build(df)
    out = out_root / ds / MODEL / "seed0"
    out.mkdir(parents=True, exist_ok=True)
    hist = []
    for split in ("val", "test"):
        o = data.origins(split)
        t0 = time.perf_counter()
        f = forecast(pipeline, df, o)
        hist.append({"split": split, "origins": int(len(o)), "seconds": time.perf_counter() - t0})
        arrays = dict(row=o, time=data.index.asi8[o], forecast=f, horizons=np.array(windows.HORIZON_NAMES))
        if split == "val":
            np.savez_compressed(out / "val_predictions.npz", target=data.target[o], transition=data.transition[o],
                                **arrays)
        else:
            np.savez_compressed(out / TEST_FILE, **arrays)  # forecasts only; not scored here
    pd.DataFrame(hist).to_csv(out / "history.csv", index=False)
    summary = {"dataset": ds, "model": MODEL, "seed": 0, "zero-shot": True, **info,
               "inputs": {"target": "P_pu", "past covariates": [c for c in COVARIATES if c in df] + ["pcs"],
                          "future covariates": ["pcs"], "window": windows.INPUT_STEPS,
                          "prediction length": PREDICTION_LENGTH, "point forecast": "0.5 quantile, clipped at 0"},
               "data sha256": data_fingerprint(data), "files": {f: sha256_file(out / f) for f in RUN_FILES}}
    _write_atomic(out / "summary.json", json.dumps(summary, indent=2) + "\n")
    write_manifest(out / "summary.json", inputs or [],
                   {"run": f"{ds}/{MODEL}/seed0", "data sha256": summary["data sha256"], **info})
    print(f"{ds}: {', '.join(f'{h['split']} {h['origins']} origins in {h['seconds']:.0f} s' for h in hist)}",
          flush=True)
    return summary


def load_pipeline(device: str):
    try:
        importlib.metadata.version("chronos-forecasting")
    except importlib.metadata.PackageNotFoundError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", f"chronos-forecasting=={CHRONOS_VERSION}"],
                       check=True)
    from chronos import Chronos2Pipeline
    from huggingface_hub import snapshot_download

    path = snapshot_download(MODEL_ID)
    pipeline = Chronos2Pipeline.from_pretrained(path, device_map=device)
    info = {"model id": MODEL_ID, "snapshot": Path(path).name, "device": device,
            "chronos-forecasting": importlib.metadata.version("chronos-forecasting")}
    return pipeline, info


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", default=list(DATASETS), choices=DATASETS)
    ap.add_argument("--device", default=None)
    for unused in ("--models", "--seeds"):
        ap.add_argument(unused, nargs="*")
    for unused in ("--workers", "--hours", "--max-epochs", "--patience"):
        ap.add_argument(unused)
    a = ap.parse_args()
    import torch

    device = a.device or ("cuda:0" if torch.cuda.is_available() else "cpu")
    from pvtr.deep.runner import run_status

    todo = [ds for ds in a.datasets if not run_status(ROOT / "results" / "deep" / ds / MODEL / "seed0")[0]]
    if not todo:
        print("Chronos-2: every requested dataset is done", flush=True)
        return 0
    pipeline, info = load_pipeline(device)
    print(f"Chronos-2 {info['snapshot']} on {device}, chronos-forecasting {info['chronos-forecasting']}", flush=True)
    for ds in todo:
        run(ds, pipeline, ROOT / "results" / "deep", info)
    return 0


if __name__ == "__main__":
    sys.exit(main())
