"""Choose which TRG-Net version is TRG-Net (decision 6, pvtr.selection.choose_version) on DKASC validation and write the
choice to results/selection/version.json (+ .meta.json), before any State Grid TRG-Net run, before the comparator of
the main claim is chosen and before the test split is opened.
Usage: python scripts/select_version.py

lambda comes from results/selection/lambda.json, whose record must pass the strict check. Candidates: the
three-branch run trgnet-l<lambda> and the two-branch runs trgnet-<a>+<b>-l<lambda>, three seeds each on DKASC; every
run must pass pvtr.deep.runner.run_status and have the windows rebuilt here (scripts/score_validation.py:
deep_forecasts). Their seed-mean forecasts are scored on the common validation rows of rule 2.1 exactly as in
scripts/select_lambda.py. Nothing else is looked at: no test forecast, no no-BCE control, no State Grid run."""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import inputs_for, load_protocol  # noqa: E402
from score_validation import deep_forecasts  # noqa: E402

from pvtr import config, scoring  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import data_fingerprint  # noqa: E402
from pvtr.provenance import ROOT, verify_record, write_manifest  # noqa: E402
from pvtr.selection import choose_version, version_candidates  # noqa: E402

LAMBDA_FILE = ROOT / "results" / "selection" / "lambda.json"
OUT = ROOT / "results" / "selection" / "version.json"


def chosen_lambda() -> float:
    lines, fails = verify_record(LAMBDA_FILE.with_name(LAMBDA_FILE.name + ".meta.json"), strict=True)
    if fails:
        raise SystemExit(f"{LAMBDA_FILE.relative_to(ROOT)} does not pass the strict check: " + "; ".join(lines))
    rec = json.loads(LAMBDA_FILE.read_text(encoding="utf-8"))
    if rec.get("chosen on") != "validation" or rec.get("dataset") != "dkasc":
        raise SystemExit(f"{LAMBDA_FILE.relative_to(ROOT)}: not a DKASC validation choice")
    return float(rec["lambda"])


def main() -> int:
    lam = chosen_lambda()
    df = load_protocol("dkasc", "dkasc-locked")
    data = windows.build(df)
    data = dataclasses.replace(data, index=data.index.as_unit("ns"))  # as in score_validation.py
    fingerprint = data_fingerprint(data)
    common = scoring.common_rows(data, scoring.window_observed(df), "val")
    inputs = list(inputs_for(["dkasc"], "dkasc-locked")) + [("lambda choice", LAMBDA_FILE)]
    sp = scoring.baseline_forecasts(df)["smart persistence"]
    scores = {}
    for name in version_candidates(lam):
        fc = deep_forecasts("dkasc", name, fingerprint, inputs, len(df))["seed mean"]
        scores[name] = {}
        for hn in config.RISK_HORIZONS:
            j = windows.HORIZON_NAMES.index(hn)
            rows = common[hn]["transition window"]
            yhat = scoring.on_rows(fc, rows, j, f"dkasc/{name}")
            yref = scoring.on_rows(sp, rows, j, "smart persistence")
            scores[name][hn] = float(scoring.score_rows(data, rows, j, yhat, yref)["nRMSE %"])
    choice = choose_version(scores, lam)
    record = {"chosen on": "validation", "dataset": "dkasc", "rule": "decision 6 (docs/kararlar.md)", **choice,
              "transition nRMSE % by version": scores,
              "rows": {hn: int(len(common[hn]["transition window"])) for hn in config.RISK_HORIZONS}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print("provenance:", write_manifest(OUT, inputs, {"split": "val", "dataset": "dkasc", "lambda": lam}))
    print(f"chosen version {choice['model']}; ranking: " +
          ", ".join(f"{name}: {v:.3f}" for name, v in choice["ranking"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
