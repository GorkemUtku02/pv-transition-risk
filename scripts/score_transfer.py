"""Score the transfer (decision 10 in docs/kararlar.md), once, after Kaggle session 6 is imported.
Usage: python scripts/score_transfer.py [--rehearse] [--B 10000]

Nothing is chosen here: TRG-Net is the version on file (version.json), its no-BCE control is the same version with
lambda 0, and the comparator is the one on file (rival.json) rebuilt from DHI-free members (a pair is the
equal-weight average of its two DHI-free experts). The choices are first recomputed and checked as in
scripts/score_test_split.py (recheck_choices).

* DKASC test split, on the common rows of the main test (rule 2.1, the frame with DHI): the DHI-free runs
  (results/deep/dkasc-nodhi/) - TRG-Net against the comparator and against the no-BCE control (decision 9's
  statistics); and the contribution of DHI: each model of pvtr.transfer.MODELS with DHI (results/deep/dkasc/)
  against the same model without DHI (descriptive).
* State Grid 1, 2, 6 test splits (results/deep/<station>-transfer/, applied without any fitting): the same two
  comparisons per station and horizon (descriptive; decisions 2.5 and 10), and the scores of Chronos-2 zero-shot,
  smart persistence and persistence on the same rows.

Every run must pass pvtr.deep.runner.run_status and have been made on the windows rebuilt here; every applied run
must name its DHI-free DKASC source run (whose data fingerprint it repeats) and the "Total solar irradiance" column
as its irradiance input, and its weights must be the ones checked by scripts/check_transfer_weights.py
(results/data_checks/transfer_weights.json: the weights file's SHA-256 equals the applied runs' and the weights
reproduce the source and applied validation forecasts; inspection 22, K1). Outputs: results/transfer_scores.csv and
results/transfer_inference.json (+ records).

--rehearse: the same computation on the validation splits (val_predictions.npz; no test forecast is opened, no
record is written, the outputs go to a temporary folder). It only shows that every step runs; its numbers are
validation numbers and are not used."""
import argparse
import dataclasses
import json
import re
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import score_test_split as sts  # noqa: E402
from _common import inputs_for, load_protocol  # noqa: E402
from score_validation import SEEDS  # noqa: E402

from pvtr import config, scoring, stats  # noqa: E402
from pvtr import transfer as tr  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import data_fingerprint, load_test_forecasts, run_status  # noqa: E402
from pvtr.deep.trg_rules import model_name, parse_name  # noqa: E402
from pvtr.provenance import ROOT, manifest_path, rel_path, sha256_file, write_manifest  # noqa: E402

DEEP = ROOT / "results" / "deep"
OUT_SCORES = ROOT / "results" / "transfer_scores.csv"
OUT_INFERENCE = ROOT / "results" / "transfer_inference.json"
CHRONOS = "chronos2"
WEIGHTS_CHECK = ROOT / "results" / "data_checks" / "transfer_weights.json"


def windows_of(df):
    data = windows.build(df)
    return dataclasses.replace(data, index=data.index.as_unit("ns"))  # as in score_validation.py


def forecasts_of(ds_dir: Path, name: str, n: int, fingerprint: str, split: str, seeds=None) -> dict:
    """{'seed k': (T, H)} forecasts of a run family on one split; every run must pass run_status."""
    out = {}
    for s in (SEEDS if seeds is None else seeds):
        run = ds_dir / name / f"seed{s}"
        ok, why = run_status(run)
        if not ok:
            raise SystemExit(f"{rel_path(run)} is not a verified run: {why}")
        summ = json.loads((run / "summary.json").read_text(encoding="utf-8"))
        if summ["data sha256"] != fingerprint:
            raise SystemExit(f"{rel_path(run)} was made on other windows")
        z = load_test_forecasts(run) if split == "test" else dict(np.load(run / "val_predictions.npz"))
        out[f"seed {s}"] = scoring.on_axis(z["row"], z["forecast"], n)
    return out


def check_applied(ds_dir: Path, name: str, source_fp: str, weights: dict = None) -> dict:
    """The applied runs of one model name their DHI-free DKASC source run, the irradiance column and (when given,
    {'<model>/seed<k>': sha256} from weights_check) the checked weights."""
    irr = set()
    for s in SEEDS:
        summ = json.loads((ds_dir / name / f"seed{s}" / "summary.json").read_text(encoding="utf-8"))
        if weights is not None and summ.get("weights sha256") != weights.get(f"{name}/seed{s}"):
            raise SystemExit(f"{ds_dir.name}/{name}/seed{s}: weights are not the checked ones")
        if not summ.get("transfer") or summ.get("source run") != f"{tr.SOURCE}/{name}/seed{s}":
            raise SystemExit(f"{ds_dir.name}/{name}/seed{s} does not name its source run {tr.SOURCE}/{name}/seed{s}")
        if summ.get("source data sha256") != source_fp:
            raise SystemExit(f"{ds_dir.name}/{name}/seed{s} was applied from a source on other windows")
        col = (summ.get("irradiance input") or {}).get("raw column", "")
        if not re.search(r"total solar irradiance", col, re.I):
            raise SystemExit(f"{ds_dir.name}/{name}/seed{s}: irradiance input {col!r}, not 'Total solar irradiance'")
        irr.add(col)
    return {"irradiance input": sorted(irr)}


def weights_check(path: Path = WEIGHTS_CHECK) -> dict:
    """The weights check on file: present, recorded, every model and seed checked and passed. Returns
    {'<model>/seed<k>': weights sha256}."""
    if not path.is_file() or not manifest_path(path).is_file():
        raise SystemExit(f"{rel_path(path)} (+ record) is missing: run scripts/check_transfer_weights.py first")
    meta = json.loads(manifest_path(path).read_text(encoding="utf-8"))
    if meta.get("output_sha256") != sha256_file(path):
        raise SystemExit(f"{rel_path(path)} does not match its record")
    rec = json.loads(path.read_text(encoding="utf-8"))
    want = {f"{m}/seed{s}" for m in tr.MODELS for s in SEEDS}
    runs = rec.get("runs", {})
    if not rec.get("all ok") or set(runs) != want or not all(runs[k].get("ok") for k in want):
        raise SystemExit(f"{rel_path(path)}: not every transfer run passed the weights check")
    return {k: runs[k]["weights sha256"] for k in want}


def comparator_forecast(fc: dict, comp: str) -> dict:
    if comp in tr.MODELS:
        return fc[comp]
    members = tuple(comp.split("+"))
    if len(members) == 2 and all(m in tr.MODELS for m in members):
        return scoring.pair_average(fc, members)
    raise SystemExit(f"comparator {comp!r} has no DHI-free counterpart in pvtr.transfer.MODELS (decision 10)")


def score_table(dataset, fc, data, common, sp) -> list:
    rows_out = []
    for j, hn in enumerate(windows.HORIZON_NAMES):
        for subset in scoring.SUBSETS:
            rows = common[hn][subset]
            yref = scoring.on_rows(sp, rows, j, "smart persistence")
            for name, f in fc.items():
                for tag in f:
                    rows_out.append({"dataset": dataset, "horizon": hn, "subset": subset, "n": int(len(rows)),
                                     "model": name, "forecast": tag,
                                     **scoring.score_rows(data, rows, j, scoring.on_rows(f[tag], rows, j, name),
                                                          yref)})
    return rows_out


def comparisons(fc, trg, control, comp_of, data, common, B) -> dict:
    out = {}
    for hn in config.RISK_HORIZONS:
        j = windows.HORIZON_NAMES.index(hn)
        h_steps = windows.HORIZON_STEPS[j]
        comp = comp_of[hn.replace(" ", "")]
        fcomp = comparator_forecast(fc, comp)
        out[hn] = {"comparator (DHI-free)": comp,
                   "against the comparator": sts.compare(fc[trg], fcomp, data, common, j, hn, B, stats.RNG_SEED),
                   "against the comparator, 3-day blocks": sts.compare(fc[trg], fcomp, data, common, j, hn, B,
                                                                       stats.RNG_SEED, block=3),
                   "Diebold-Mariano": sts.dm_test(fc[trg], fcomp, data, common, j, hn, h_steps),
                   "against the no-BCE control": sts.compare(fc[trg], fc[control], data, common, j, hn, B,
                                                             stats.RNG_SEED)}
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rehearse", action="store_true", help="validation splits only, no test file, no record")
    ap.add_argument("--B", type=int, default=stats.B_DEFAULT)
    a = ap.parse_args()
    split = "val" if a.rehearse else "test"

    # DKASC, the frame of the main test (with DHI): choices checked again, the common rows of rule 2.1
    df = load_protocol("dkasc", "dkasc-locked")
    data = windows_of(df)
    fp, n = data_fingerprint(data), len(df)
    observed = scoring.window_observed(df)
    base = scoring.baseline_forecasts(df)
    inputs = list(inputs_for(["dkasc", *tr.TARGETS], "dkasc-locked"))
    choice = sts.recheck_choices(df, data, fp, list(inputs_for(["dkasc"], "dkasc-locked")),
                                 scoring.common_rows(data, observed, "val"), base["smart persistence"])
    trg = choice["TRG-Net"]
    control = model_name(0, branches=parse_name(trg)["branches"])
    if trg not in tr.MODELS or control not in tr.MODELS:
        raise SystemExit(f"{trg} or {control} is not among the transfer models {tr.MODELS}")
    print("choices agree with their files:", json.dumps(choice), "| no-BCE control:", control, flush=True)
    inputs += [(f"choice {f}", sts.SEL / f) for f in ("lambda.json", "version.json", "rival.json")]
    weights = weights_check()
    inputs.append(("weights check", WEIGHTS_CHECK))

    nodhi = tr.without_dhi(df)
    data_nd = windows_of(nodhi)
    fp_nd = data_fingerprint(data_nd)
    if not (np.array_equal(data.target, data_nd.target, equal_nan=True) and
            np.array_equal(data.transition, data_nd.transition, equal_nan=True) and
            np.array_equal(data.split, data_nd.split)):
        raise SystemExit("the DHI-free DKASC windows do not have the same targets, labels and splits")
    common = scoring.common_rows(data, observed, split)
    fc_nd = {m: sts.with_seed_mean(forecasts_of(DEEP / tr.SOURCE, m, n, fp_nd, split)) for m in tr.MODELS}
    fc_dhi = {m: sts.with_seed_mean(forecasts_of(DEEP / "dkasc", m, n, fp, split)) for m in tr.MODELS}
    fc = dict(fc_nd)
    for p in scoring.PAIRS:
        fc["+".join(p)] = scoring.pair_average(fc_nd, p)
    fc.update({f"{m} (with DHI)": f for m, f in fc_dhi.items()})
    fc["smart persistence"] = {"single": base["smart persistence"]}
    fc["persistence"] = {"single": base["persistence"]}
    scores = score_table("dkasc", fc, data, common, base["smart persistence"])
    inf = {"split": split, "choices": choice, "no-BCE control": control, "B": a.B, "rng seed": stats.RNG_SEED,
           "dkasc": {"comparisons (DHI-free)": comparisons(fc_nd, trg, control, choice["comparator"], data, common,
                                                           a.B),
                     "contribution of DHI (with against without)": {}}}
    for hn in config.RISK_HORIZONS:
        j = windows.HORIZON_NAMES.index(hn)
        inf["dkasc"]["contribution of DHI (with against without)"][hn] = {
            m: sts.compare(fc_dhi[m], fc_nd[m], data, common, j, hn, a.B, stats.RNG_SEED) for m in tr.MODELS}
    for m in tr.MODELS:
        for s in SEEDS:
            for d in (tr.SOURCE, "dkasc"):
                inputs.append((f"{split} forecasts {d}/{m}/seed{s}", DEEP / d / m / f"seed{s}" /
                               ("test_forecasts.npz" if split == "test" else "val_predictions.npz")))

    # State Grid: the applied runs, nothing fitted on the target
    for ds in tr.TARGETS:
        df_t = load_protocol(ds, "dkasc-locked")
        data_t = windows_of(df_t)
        fp_t, n_t = data_fingerprint(data_t), len(df_t)
        common_t = scoring.common_rows(data_t, scoring.window_observed(df_t), split)
        base_t = scoring.baseline_forecasts(df_t)
        d_dir = DEEP / tr.target_name(ds)
        checks = {}
        for m in tr.MODELS:
            src = json.loads((DEEP / tr.SOURCE / m / "seed0" / "summary.json").read_text(encoding="utf-8"))
            checks[m] = check_applied(d_dir, m, src["data sha256"], weights)
        fc_t = {m: sts.with_seed_mean(forecasts_of(d_dir, m, n_t, fp_t, split)) for m in tr.MODELS}
        for p in scoring.PAIRS:
            fc_t["+".join(p)] = scoring.pair_average(fc_t, p)
        fc_t["Chronos-2"] = {"single": forecasts_of(d_dir, CHRONOS, n_t, fp_t, split, seeds=(0,))["seed 0"]}
        fc_t["smart persistence"] = {"single": base_t["smart persistence"]}
        fc_t["persistence"] = {"single": base_t["persistence"]}
        scores += score_table(tr.target_name(ds), fc_t, data_t, common_t, base_t["smart persistence"])
        inf[tr.target_name(ds)] = {"applied runs": checks,
                                   "comparisons": comparisons(fc_t, trg, control, choice["comparator"], data_t,
                                                              common_t, a.B)}
        for m in [*tr.MODELS, CHRONOS]:
            for s in (SEEDS if m != CHRONOS else (0,)):
                inputs.append((f"{split} forecasts {tr.target_name(ds)}/{m}/seed{s}", d_dir / m / f"seed{s}" /
                               ("test_forecasts.npz" if split == "test" else "val_predictions.npz")))
        print(f"{ds}: scored", flush=True)

    out_scores, out_inf = OUT_SCORES, OUT_INFERENCE
    if a.rehearse:
        tmp = Path(tempfile.mkdtemp(prefix="pvtr-transfer-rehearsal-"))
        out_scores, out_inf = tmp / "transfer_scores.csv", tmp / "transfer_inference.json"
    pd.DataFrame(scores).to_csv(out_scores, index=False)
    out_inf.write_text(json.dumps(inf, indent=2) + "\n", encoding="utf-8")
    if a.rehearse:
        print(f"rehearsal on the validation splits finished; outputs in {out_scores.parent} (not used)")
        return 0
    settings = {"split": "test", "datasets": ["dkasc", *tr.TARGETS], "B": a.B, "rng seed": stats.RNG_SEED}
    print("provenance:", write_manifest(OUT_SCORES, inputs, settings))
    print("provenance:", write_manifest(OUT_INFERENCE, inputs, settings))
    for key in ["dkasc", *map(tr.target_name, tr.TARGETS)]:
        c = inf[key]["comparisons (DHI-free)" if key == "dkasc" else "comparisons"]
        for hn, r in c.items():
            s = r["against the comparator"]["superiority"]
            print(f"{key} {hn}: TRG-Net {s['A']:.3f} vs {r['comparator (DHI-free)']} {s['B']:.3f} "
                  f"(transition nRMSE %), upper bound of difference {s['upper bound of difference']:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
