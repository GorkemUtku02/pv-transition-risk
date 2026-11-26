"""Check, after the fact, the run forecasts a scoring result was made from (inspections 22 and 23, E2).
Usage: python scripts/check_score_inputs.py results/test_inference.json [results/transfer_inference.json]
Writes results/data_checks/inputs_of_<result file name>.json (+ record) for each result.

For each result:
* the result file matches the SHA-256 in its record, and its record passes the strict check (code unchanged);
* the set of runs whose forecast file (test_forecasts.npz) is an input of the record equals, exactly, the set the
  scoring script loads (expected_runs: rebuilt here from the choice files and the model registry, not from the record);
  an empty or partial set fails;
* every one of those runs passes pvtr.deep.runner.run_status on this computer, and the SHA-256 the record gives for its
  forecast file equals the one in the run's own summary.
Nothing is scored and no forecast file is opened."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from score_validation import SEEDS  # noqa: E402

from pvtr.deep.runner import run_status  # noqa: E402
from pvtr.provenance import ROOT, manifest_path, rel_path, sha256_file, verify_record, write_manifest  # noqa: E402

TEST_FILE = "test_forecasts.npz"
DEEP = "results/deep"


def expected_runs(result_name: str) -> set:
    """Repository-relative run folders whose test forecasts the scoring script reads, from the choice files."""
    sel = json.loads((ROOT / "results" / "selection" / "version.json").read_text(encoding="utf-8"))
    lam = json.loads((ROOT / "results" / "selection" / "lambda.json").read_text(encoding="utf-8"))["lambda"]
    if result_name == "test_inference.json":  # scripts/score_test_split.py
        import score_test_split as sts
        from pvtr.deep.experts import all_models
        from pvtr.deep.trg_rules import model_name

        trg = sel["model"]
        names = {*all_models(), trg, model_name(0, branches=sts._branches(trg)), *sts._other_versions(lam),
                 *sts._controls(lam), model_name(lam, oracle=True)}
        runs = {f"{DEEP}/dkasc/{m}/seed{s}" for m in names for s in SEEDS}
        return runs | {f"{DEEP}/dkasc/chronos2/seed0"}
    if result_name == "transfer_inference.json":  # scripts/score_transfer.py
        from pvtr import transfer as tr

        runs = {f"{DEEP}/{d}/{m}/seed{s}" for d in (tr.SOURCE, "dkasc") for m in tr.MODELS for s in SEEDS}
        for ds in tr.TARGETS:
            runs |= {f"{DEEP}/{tr.target_name(ds)}/{m}/seed{s}" for m in tr.MODELS for s in SEEDS}
            runs.add(f"{DEEP}/{tr.target_name(ds)}/chronos2/seed0")
        return runs
    raise SystemExit(f"no expected run set for {result_name}")


def check(result: Path) -> dict:
    meta_path = manifest_path(result)
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    lines, fails = verify_record(meta_path, strict=True)  # fails: the number of failed checks
    found, per_run = set(), {}
    for i in meta["inputs"]:
        p = ROOT / i["path"]
        if p.name != TEST_FILE:
            continue
        run = rel_path(p.parent)
        found.add(run)
        ok, why = run_status(p.parent)
        summ = json.loads((p.parent / "summary.json").read_text(encoding="utf-8"))
        per_run[run] = {"run_status": ok, "reason": None if ok else why,
                        "sha256 as in the run's summary": summ.get("files", {}).get(TEST_FILE) == i["sha256"]}
    expected = expected_runs(result.name)
    rec = {"result": rel_path(result),
           "result matches its record": meta["output_sha256"] == sha256_file(result),
           "record passes the strict check": not fails, "record problems": [ln for ln in lines if ln.lstrip().startswith("FAIL")],
           "expected runs": len(expected), "runs in the record": len(found),
           "missing from the record": sorted(expected - found), "not expected": sorted(found - expected),
           "all pass run_status": bool(per_run) and all(r["run_status"] for r in per_run.values()),
           "all sha256 as in the summaries": bool(per_run) and all(r["sha256 as in the run's summary"]
                                                                   for r in per_run.values()),
           "per run": dict(sorted(per_run.items()))}
    rec["ok"] = bool(expected and found == expected and rec["result matches its record"] and
                     rec["record passes the strict check"] and rec["all pass run_status"] and
                     rec["all sha256 as in the summaries"])
    return rec


def main() -> int:
    bad = 0
    for arg in sys.argv[1:]:
        result = Path(arg).resolve()
        rec = check(result)
        out = ROOT / "results" / "data_checks" / f"inputs_of_{result.name}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
        print("provenance:", write_manifest(out, [("checked result", result), ("its record", manifest_path(result))]))
        print(f"{rec['result']}: {rec['runs in the record']} of {rec['expected runs']} expected runs; "
              f"missing {len(rec['missing from the record'])}, not expected {len(rec['not expected'])}; "
              f"all pass run_status {rec['all pass run_status']}; ok {rec['ok']}")
        bad += not rec["ok"]
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
