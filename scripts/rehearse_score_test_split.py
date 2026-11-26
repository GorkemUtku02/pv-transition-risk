"""Rehearsal of scripts/score_test_split.py on the VALIDATION split (26 Nov 2026, after the first official run
stopped on a programming error; decision 9, implementation note). Every place where the script would read the test
split is replaced by its validation counterpart: the common rows of the test split by those of the validation split,
pvtr.deep.runner.load_test_forecasts by the run's val_predictions.npz, LightGBM's test prediction by its validation
prediction. No test forecast file is opened, no record is written, and the outputs go to a temporary folder. It
only shows that every step of the script runs to the end; its numbers are validation numbers and are not used.
Usage: python scripts/rehearse_score_test_split.py [--B 300]"""
import importlib.util
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))


def main() -> int:
    B = sys.argv[sys.argv.index("--B") + 1] if "--B" in sys.argv else "300"
    sys.argv = ["score_test_split.py", "--B", B]
    spec = importlib.util.spec_from_file_location("score_test_rehearsal", ROOT / "scripts" / "score_test_split.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    from pvtr import features, models
    from pvtr.experiments import power_target

    common_rows = m.scoring.common_rows
    m.scoring.common_rows = lambda data, observed, split: common_rows(data, observed, "val")
    read = []

    def validation_forecasts(run):
        z = np.load(Path(run) / "val_predictions.npz")
        read.append(str(run))
        return {k: z[k] for k in z.files if k in ("row", "forecast", "risk", "gate", "branch")}

    def lightgbm_validation(df):
        tr, va = (df["split"] == "train"), (df["split"] == "val")
        out = {}
        for s in m.SEEDS:
            arr = np.full((len(df), len(m.windows.HORIZON_STEPS)), np.nan)
            for j, h in enumerate(m.windows.HORIZON_STEPS):
                pred = models.fit_predict_regressor(features.forecast_features(df, h), power_target(df, h), tr, va,
                                                    va, random_state=s).clip(lower=0)
                arr[df.index.get_indexer(pred.index), j] = pred.to_numpy()
            out[f"seed {s}"] = arr
        return out

    tmp = Path(tempfile.mkdtemp(prefix="pvtr-rehearsal-"))
    m.load_test_forecasts = validation_forecasts
    m.lightgbm_test = lightgbm_validation
    m.write_manifest = lambda *a, **k: "(no record in the rehearsal)"
    m.OUT_SCORES, m.OUT_INFERENCE = tmp / "scores.csv", tmp / "inference.json"
    rc = m.main()
    print(f"rehearsal on the validation split: exit {rc}, validation predictions of {len(read)} runs read, "
          f"outputs in {tmp} (not used)")
    return rc


if __name__ == "__main__":
    sys.exit(main())
