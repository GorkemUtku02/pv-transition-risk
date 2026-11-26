"""Check, after the fact, the run forecasts a scoring result was made from (inspection 22, E2).
Usage: python scripts/check_score_inputs.py results/test_inference.json [more results]
Writes results/data_checks/inputs_of_<result file name>.json (+ record) for each result.

For every input of the result's record that is a run's forecast file (test_forecasts.npz or val_predictions.npz):
the run passes pvtr.deep.runner.run_status on this computer, and the SHA-256 the result's record gives for the file
equals the one in the run's own summary. Nothing is scored and no forecast file is opened."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr.deep.runner import run_status  # noqa: E402
from pvtr.provenance import ROOT, manifest_path, rel_path, write_manifest  # noqa: E402

FORECAST_FILES = ("test_forecasts.npz", "val_predictions.npz")


def check(result: Path) -> dict:
    meta = json.loads(manifest_path(result).read_text(encoding="utf-8"))
    runs = {}
    for i in meta["inputs"]:
        p = ROOT / i["path"]
        if p.name not in FORECAST_FILES:
            continue
        ok, why = run_status(p.parent)
        summ = json.loads((p.parent / "summary.json").read_text(encoding="utf-8"))
        same = summ.get("files", {}).get(p.name) == i["sha256"]
        runs[rel_path(p.parent)] = {"run_status": ok, "reason": None if ok else why, "file": p.name,
                                    "sha256 as in the run's summary": same}
    return {"result": rel_path(result), "result sha256": meta["output_sha256"], "runs": len(runs),
            "all pass run_status": all(r["run_status"] for r in runs.values()),
            "all sha256 as in the summaries": all(r["sha256 as in the run's summary"] for r in runs.values()),
            "per run": runs}


def main() -> int:
    bad = 0
    for arg in sys.argv[1:]:
        result = Path(arg).resolve()
        rec = check(result)
        out = ROOT / "results" / "data_checks" / f"inputs_of_{result.name}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
        print("provenance:", write_manifest(out, [("checked result", result), ("its record", manifest_path(result))]))
        print(f"{rec['result']}: {rec['runs']} runs; all pass run_status {rec['all pass run_status']}; "
              f"all SHA-256 as in the summaries {rec['all sha256 as in the summaries']}")
        bad += not (rec["all pass run_status"] and rec["all sha256 as in the summaries"])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
