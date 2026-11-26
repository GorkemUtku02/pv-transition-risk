"""Transfer (decision 10): models trained once on DKASC without DHI, then applied unchanged to other datasets.

* Source runs: results/deep/dkasc-nodhi/<model>/seed<k>/ (the DKASC frame with the DHI column removed before the
  windows are built; everything else as the main DKASC runs, the same scripts and settings).
* Applied runs: results/deep/<target>-transfer/<model>/seed<k>/ with the files of a run (history.csv,
  val_predictions.npz, test_forecasts.npz without target or label, summary.json and its record), so
  pvtr.deep.runner.run_status, the Kaggle import and the scoring treat them like runs. The summary names the source
  run and the SHA-256 of the weights; nothing is fitted on the target.
The window columns of a DHI-free DKASC frame and of a State Grid frame are the same, in the same order; apply_run
refuses a target whose columns differ from the source's.
Irradiance input (decision 10): DKASC's GHI and State Grid's "Total solar irradiance" (TSI) both enter as the TSI
column. irradiance_source checks, against the original file, which raw column a State Grid frame's TSI came from,
and the applied runs record it (inspection 20, K1)."""
import re
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

SOURCE = "dkasc-nodhi"
MODELS = ("trgnet-l0.1", "trgnet-l0", "xlstm", "mamba", "timexer")  # decision 10
TARGETS = ("sg1", "sg2", "sg6")


def without_dhi(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()  # keeps attrs (capacity, thresholds)
    if "DHI" in out:
        del out["DHI"]
    return out


def target_name(ds: str) -> str:
    return f"{ds}-transfer"


def irradiance_source(ds: str, df: pd.DataFrame, sg_dir=None) -> dict:
    """Which column of the original State Grid file the frame's TSI equals. Every numeric column of the file is
    cleaned as pvtr.data.load_state_grid cleans TSI (missing codes, range, clip at 0) and compared with df['TSI'] on
    the frame's times (equal values and equal missing rows). Exactly one column may match and it must be the
    'Total solar irradiance' column; anything else raises ValueError. No power value is read."""
    from .data import find_state_grid

    path = find_state_grid(int(ds.removeprefix("sg")), sg_dir)
    raw = pd.read_excel(path)
    raw.columns = [str(c).strip() for c in raw.columns]
    tcol = next(c for c in raw.columns if c.lower().startswith("time"))
    raw[tcol] = pd.to_datetime(raw[tcol], errors="coerce")
    raw = raw.dropna(subset=[tcol]).set_index(tcol).sort_index()
    raw = raw[~raw.index.duplicated(keep="first")]
    y = df["TSI"]
    matches = []
    for c in raw.columns:
        if c.lower().startswith("power"):
            continue
        v = pd.to_numeric(raw[c], errors="coerce")
        v = v.mask(v <= -90)
        x = v.where(v.between(-10, 1500)).clip(lower=0).reindex(y.index)
        both = x.notna() & y.notna()
        if both.any() and (x.isna() == y.isna()).all() and np.array_equal(x[both].to_numpy(), y[both].to_numpy()):
            matches.append((c, int(both.sum())))
    if len(matches) != 1 or not re.search(r"total solar irradiance", matches[0][0], re.I):
        raise ValueError(f"{ds}: TSI does not come from exactly the 'Total solar irradiance' column of {path.name}: "
                         f"matching columns {matches}")
    return {"file": path.name, "raw column": matches[0][0], "rows compared": matches[0][1],
            "used as": "the irradiance input (TSI), in place of DKASC's GHI (decision 10)"}


def run_task(task: dict) -> dict:
    """Worker entry for one DKASC-without-DHI training run: TRG-Net names go to run_trg, the others to run_one."""
    from .deep.trg_rules import is_trg

    if is_trg(task["model"]):
        from .deep.trgnet import run_trg

        return run_trg(task)
    from .deep.runner import run_one

    return run_one(task)


def build_model(name: str, n_inputs: int, n_future: int):
    from .deep.trg_rules import is_trg

    if is_trg(name):
        from .deep.trgnet import make_trgnet

        return make_trgnet(name, n_inputs, n_future)
    from .deep.experts import make_expert

    return make_expert(name, n_inputs, n_future)


def apply_run(source: Path, weights: Path, source_columns: tuple, target_df: pd.DataFrame, target: str, out: Path,
              inputs: list, device: str = "cpu", irradiance: dict = None) -> dict:
    """Forecast the target's validation and test origins with a trained source run; write a run folder.
    source_columns: the window columns the source run was trained on (windows.build of the DHI-free DKASC frame).
    irradiance: the result of irradiance_source for the target, kept in the summary and the record."""
    import torch

    from .deep import windows
    from .deep.runner import RUN_FILES, TEST_FILE, _write_atomic, data_fingerprint, run_status
    from .deep.trg_rules import is_trg
    from .provenance import sha256_file, write_manifest

    ok, why = run_status(source)
    if not ok:
        raise ValueError(f"{source}: not a verified run ({why})")
    src = json.loads((source / "summary.json").read_text(encoding="utf-8"))
    data = windows.build(target_df)
    if tuple(source_columns) != tuple(data.columns):
        raise ValueError(f"{target}: window columns {data.columns} differ from the source's {tuple(source_columns)}")
    model = build_model(src["model"], n_inputs=data.frame.shape[1], n_future=data.future.shape[1])
    model.load_state_dict(torch.load(weights, map_location=device))
    model = model.to(device).eval()
    out.mkdir(parents=True, exist_ok=True)
    hist = []
    for split in ("val", "test"):
        o = data.origins(split)
        t0 = time.perf_counter()
        if is_trg(src["model"]):
            from .deep.trgnet import TRGBatches, predict

            p = predict(model, TRGBatches(data, device), o)
            extra = {k: p[k] for k in ("risk", "gate", "branch")}
            fc = p["forecast"]
        else:
            from .deep.train import Batches, predict

            fc, extra = predict(model, Batches(data, device), o), {}
        hist.append({"split": split, "origins": int(len(o)), "seconds": time.perf_counter() - t0})
        arrays = dict(row=o, time=data.index.asi8[o], forecast=fc, horizons=np.array(windows.HORIZON_NAMES), **extra)
        if split == "val":
            np.savez_compressed(out / "val_predictions.npz", target=data.target[o], transition=data.transition[o],
                                **arrays)
        else:
            np.savez_compressed(out / TEST_FILE, **arrays)  # forecasts only; not scored here
    pd.DataFrame(hist).to_csv(out / "history.csv", index=False)
    summary = {"dataset": target_name(target), "model": src["model"], "seed": src["seed"], "transfer": True,
               "source run": f"{SOURCE}/{src['model']}/seed{src['seed']}", "source data sha256": src["data sha256"],
               "weights sha256": sha256_file(weights), "columns": list(data.columns), "irradiance input": irradiance,
               "data sha256": data_fingerprint(data), "device": device,
               "files": {f: sha256_file(out / f) for f in RUN_FILES}}
    _write_atomic(out / "summary.json", json.dumps(summary, indent=2) + "\n")
    # the weights are not in git (runs/weights): their SHA-256 is in the summary, the source run is the input
    write_manifest(out / "summary.json", [*inputs, ("source run", source / "summary.json")],
                   {"run": f"{target_name(target)}/{src['model']}/seed{src['seed']}", "transfer from": SOURCE,
                    "data sha256": summary["data sha256"], "irradiance input": irradiance})
    return summary
