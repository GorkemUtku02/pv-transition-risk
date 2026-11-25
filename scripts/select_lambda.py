"""Choose TRG-Net's risk-loss weight lambda on DKASC validation (decision 5, pvtr.deep.trg_rules.choose_lambda) and
write the choice to results/selection/lambda.json (+ .meta.json) before any State Grid TRG-Net run and before the
comparator of the main claim is chosen.
Usage: python scripts/select_lambda.py

For each lambda in the grid: the three runs results/deep/dkasc/trgnet-l<lambda>/seed{0,1,2} must pass
pvtr.deep.runner.run_status and have the windows rebuilt here (scripts/score_validation.py: deep_forecasts); their
seed-mean forecast is scored on the common validation rows of rule 2.1 (pvtr/scoring.py). The chosen lambda has the
lowest mean of the 1 h and 4 h transition-window nRMSE; an exact tie goes to the smaller lambda. Nothing else is
looked at: no test forecast is opened and no State Grid run is read. The file also lists every lambda's scores."""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from _common import inputs_for, load_protocol  # noqa: E402
from score_validation import deep_forecasts  # noqa: E402

from pvtr import config, scoring  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import data_fingerprint  # noqa: E402
from pvtr.deep.trg_rules import LAMBDAS, choose_lambda, model_name  # noqa: E402
from pvtr.provenance import ROOT, write_manifest  # noqa: E402

OUT = ROOT / "results" / "selection" / "lambda.json"


def main() -> int:
    df = load_protocol("dkasc", "dkasc-locked")
    data = windows.build(df)
    data = dataclasses.replace(data, index=data.index.as_unit("ns"))  # as in score_validation.py
    fingerprint = data_fingerprint(data)
    common = scoring.common_rows(data, scoring.window_observed(df), "val")
    inputs = list(inputs_for(["dkasc"], "dkasc-locked"))
    sp = scoring.baseline_forecasts(df)["smart persistence"]
    per_lambda = {}
    for lam in LAMBDAS:
        fc = deep_forecasts("dkasc", model_name(lam), fingerprint, inputs, len(df))["seed mean"]
        per_lambda[lam] = {}
        for hn in config.RISK_HORIZONS:
            j = windows.HORIZON_NAMES.index(hn)
            rows = common[hn]["transition window"]
            yhat = scoring.on_rows(fc, rows, j, f"dkasc/{model_name(lam)}")
            yref = scoring.on_rows(sp, rows, j, "smart persistence")
            per_lambda[lam][hn] = float(scoring.score_rows(data, rows, j, yhat, yref)["nRMSE %"])
    choice = choose_lambda(per_lambda)
    record = {"chosen on": "validation", "dataset": "dkasc", "rule": "decision 5 (docs/kararlar.md)", **choice,
              "transition nRMSE % by lambda": {f"{lam:g}": v for lam, v in per_lambda.items()},
              "rows": {hn: int(len(common[hn]["transition window"])) for hn in config.RISK_HORIZONS}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print("provenance:", write_manifest(OUT, inputs, {"split": "val", "dataset": "dkasc", "lambdas": list(LAMBDAS)}))
    print(f"chosen lambda {choice['lambda']:g} ({choice['model']}); ranking: " +
          ", ".join(f"{lam:g}: {v:.3f}" for lam, v in choice["ranking"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
