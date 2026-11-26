"""Check that the transfer runs come from the weights of their DHI-free DKASC source runs (inspection 22, K1).
Writes results/data_checks/transfer_weights.json (+ record). Usage: python scripts/check_transfer_weights.py

The weights are not in git: the Kaggle import copies them to runs/weights/dkasc-nodhi/<model>/seed<k>.pt, and the
record of this check names each file with its SHA-256. For every model of pvtr.transfer.MODELS and every seed:
* the SHA-256 of the weights file equals the "weights sha256" of every applied run made from it (State Grid 1, 2, 6);
* the weights, loaded here, reproduce the source run's own validation forecasts (DKASC without DHI) and the
  validation forecasts of every applied run: largest absolute difference at most TOL.
TOL = 1e-4 per-unit power (0.01 % of capacity): the runs were made in float32 on a Kaggle GPU and the check runs on
a CPU, which differ in the last digits (about 1e-6 to 1e-5 in the development check); a forecast that differs by at
most 1e-4 at every point changes an nRMSE by at most 0.01 percentage points, a tenth of the smallest model
difference the paper discusses (inspection 23, E1). Different weights give differences of order 1e-2 or more.
Only validation forecasts are recomputed and compared; no test file is opened and nothing is scored."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import inputs_for, load_protocol  # noqa: E402
from score_validation import SEEDS  # noqa: E402

from pvtr import transfer as tr  # noqa: E402
from pvtr.provenance import ROOT, sha256_file, write_manifest  # noqa: E402

DEEP = ROOT / "results" / "deep"
WEIGHTS = ROOT / "runs" / "weights" / tr.SOURCE
OUT = ROOT / "results" / "data_checks" / "transfer_weights.json"
TOL = 1e-4


def forecasts(model_name: str, weights: Path, df, split: str):
    """(origin rows, forecasts) of the weights on one frame's split, on the CPU."""
    import torch

    from pvtr.deep import windows
    from pvtr.deep.trg_rules import is_trg

    data = windows.build(df)
    model = tr.build_model(model_name, n_inputs=data.frame.shape[1], n_future=data.future.shape[1])
    model.load_state_dict(torch.load(weights, map_location="cpu"))
    model = model.eval()
    o = data.origins(split)
    with torch.no_grad():
        if is_trg(model_name):
            from pvtr.deep.trgnet import TRGBatches, predict

            return o, predict(model, TRGBatches(data, "cpu"), o)["forecast"]
        from pvtr.deep.train import Batches, predict

        return o, predict(model, Batches(data, "cpu"), o)


def largest_difference(run: Path, rows, fc) -> float:
    z = np.load(run / "val_predictions.npz")
    if not np.array_equal(z["row"], rows):
        return float("inf")
    return float(np.nanmax(np.abs(z["forecast"].astype(float) - fc.astype(float))))


def main() -> int:
    frames = {tr.SOURCE: tr.without_dhi(load_protocol("dkasc", "dkasc-locked"))}
    frames.update({ds: load_protocol(ds, "dkasc-locked") for ds in tr.TARGETS})
    out = {"tolerance": TOL, "compared": "validation forecasts only", "test files opened": False, "runs": {}}
    inputs, ok_all = list(inputs_for(["dkasc", *tr.TARGETS], "dkasc-locked")), True
    for m in tr.MODELS:
        for s in SEEDS:
            w = WEIGHTS / m / f"seed{s}.pt"
            if not w.is_file():
                raise SystemExit(f"{w} is missing: import the Kaggle session's local files first")
            inputs.append((f"weights {tr.SOURCE}/{m}/seed{s}", w))
            sha = sha256_file(w)
            rec = {"weights sha256": sha, "weights sha256 in the applied runs": {}, "largest difference": {}}
            rows, fc = forecasts(m, w, frames[tr.SOURCE], "val")
            rec["largest difference"][tr.SOURCE] = largest_difference(DEEP / tr.SOURCE / m / f"seed{s}", rows, fc)
            for ds in tr.TARGETS:
                run = DEEP / tr.target_name(ds) / m / f"seed{s}"
                summ = json.loads((run / "summary.json").read_text(encoding="utf-8"))
                rec["weights sha256 in the applied runs"][tr.target_name(ds)] = summ.get("weights sha256") == sha
                rows, fc = forecasts(m, w, frames[ds], "val")
                rec["largest difference"][tr.target_name(ds)] = largest_difference(run, rows, fc)
            rec["ok"] = (all(rec["weights sha256 in the applied runs"].values()) and
                         all(d <= TOL for d in rec["largest difference"].values()))
            ok_all &= rec["ok"]
            out["runs"][f"{m}/seed{s}"] = rec
            print(f"{m}/seed{s}: ok {rec['ok']}, largest difference "
                  f"{max(rec['largest difference'].values()):.2e}", flush=True)
    out["all ok"] = bool(ok_all)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("provenance:", write_manifest(OUT, inputs, {"tolerance": TOL, "device": "cpu"}))
    print("all ok:", out["all ok"])
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
