"""Score the fine-tuning of decision 19 (docs/kararlar.md), once, after every run of scripts/run_finetune.py is
finished. Usage: python scripts/score_finetune.py [--rehearse] [--B 10000]

Nothing is chosen here. On the test split of each State Grid station (the rows of the transfer scoring,
scripts/score_transfer.py), per horizon and subset, the scores of
  zero-shot             the DKASC-without-DHI runs applied unchanged (results/deep/<station>-transfer/, decision 10)
  fine-tuned, 28 days   the same runs trained further on the last 28 days of the station's training split
                        (<station>-ft4w/)
  from scratch, 28 days the experts trained on those 28 days (<station>-4w/)
  from scratch, all     the experts trained on the station's whole training split (<station>/, Kaggle session 2; a
                        reference for a site with a long history, scores only)
for xLSTM, Mamba, TimeXer, their equal-weight pairs and TRG-Net (from scratch: the experts and pairs only), and of
Chronos-2 zero-shot, smart persistence and persistence. Then, per horizon (1 h, 4 h), the paired-seed day bootstrap
of the main test (scripts/score_test_split.py, compare; transition windows; one-sided, A better than B) for each
fine-tuned model against: the same model zero-shot, smart persistence, Chronos-2 and the same model from scratch on
the same 28 days. Holm adjustment within each comparison and model, over the six station-horizon cases. All State
Grid results are descriptive (decisions 2.5 and 10).

Every run must pass pvtr.deep.runner.run_status and have been made on the windows rebuilt here (the last-28-days
windows for the 28-day families). A fine-tuned run must have the learning rate pvtr.deep.finetune.FT_LR and name the
station's transfer run as its starting point; a from-scratch run must have the usual learning rate and no starting
point. The transfer runs are checked as in scripts/score_transfer.py (source run, irradiance column, weights check).
Outputs: results/finetune_scores.csv and results/finetune_inference.json (+ records).

--rehearse: the same computation on the validation splits (val_predictions.npz; no test forecast is opened, no record
is written, the outputs go to a temporary folder). It only shows that every step runs; its numbers are not used."""
import argparse
import json
import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import score_test_split as sts  # noqa: E402
import score_transfer as st  # noqa: E402
from _common import inputs_for, load_protocol  # noqa: E402
from score_validation import SEEDS  # noqa: E402

from pvtr import config, scoring, stats  # noqa: E402
from pvtr import transfer as tr  # noqa: E402
from pvtr.deep import finetune as ft  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.runner import data_fingerprint  # noqa: E402
from pvtr.deep.train import TrainConfig  # noqa: E402
from pvtr.provenance import ROOT, manifest_path, rel_path, write_manifest  # noqa: E402

DEEP = ROOT / "results" / "deep"
OUT_SCORES = ROOT / "results" / "finetune_scores.csv"
OUT_INFERENCE = ROOT / "results" / "finetune_inference.json"
ZERO, FT_LAST, SC_ALL, SC_LAST = "zero-shot", "fine-tuned, 28 days", "from scratch, all", "from scratch, 28 days"
START_ROLE = "fine-tuning start: transfer run (weights sha256)"


def family_dirs(ds: str) -> dict:
    """{family: (folder, models, windows key)}; windows key 'all' or 'last'."""
    return {ZERO: (DEEP / tr.target_name(ds), ft.MODELS, "all"),
            FT_LAST: (DEEP / ft.dataset_name(ds, "ft4w"), ft.MODELS, "last"),
            SC_ALL: (DEEP / ds, ft.SCRATCH_MODELS, "all"),
            SC_LAST: (DEEP / ft.dataset_name(ds, ft.SCRATCH_REGIME), ft.SCRATCH_MODELS, "last")}


def check_training(folder: Path, model: str, family: str, ds: str) -> None:
    """Fine-tuned runs: learning rate FT_LR and the station's transfer run as the starting point in the record.
    From-scratch runs: the usual learning rate and no starting point."""
    for s in SEEDS:
        run = folder / model / f"seed{s}"
        summ = json.loads((run / "summary.json").read_text(encoding="utf-8"))
        meta = json.loads(manifest_path(run / "summary.json").read_text(encoding="utf-8"))
        lr = summ.get("train config", {}).get("lr")
        starts = [i for i in meta.get("inputs", []) if i.get("role") == START_ROLE]
        if family == FT_LAST:
            want = rel_path(ft.transfer_summary(ds, model, s))
            if lr != ft.FT_LR or len(starts) != 1 or Path(starts[0]["path"]).as_posix() != want:
                raise SystemExit(f"{rel_path(run)}: not a fine-tuned run of decision 19 (lr {lr}, start {starts})")
        elif lr != TrainConfig.lr or starts:
            raise SystemExit(f"{rel_path(run)}: not a from-scratch run (lr {lr}, start {starts})")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rehearse", action="store_true", help="validation splits only, no test file, no record")
    ap.add_argument("--B", type=int, default=stats.B_DEFAULT)
    a = ap.parse_args()
    split = "val" if a.rehearse else "test"
    weights = st.weights_check()
    inputs = list(inputs_for(list(ft.TARGETS), "dkasc-locked")) + [("weights check", st.WEIGHTS_CHECK)]
    scores, inf, pvals = [], {"split": split, "B": a.B, "rng seed": stats.RNG_SEED, "learning rate": ft.FT_LR,
                              "last days": ft.LAST_DAYS}, {}
    for ds in ft.TARGETS:
        df_t = load_protocol(ds, "dkasc-locked")
        data = {"all": st.windows_of(df_t)}
        data["last"] = ft.last_days(data["all"], ft.LAST_DAYS)
        fps = {k: data_fingerprint(v) for k, v in data.items()}
        n_t = len(df_t)
        d_all = data["all"]
        common = scoring.common_rows(d_all, scoring.window_observed(df_t), split)
        base = scoring.baseline_forecasts(df_t)
        fc, checks = {}, {}
        for fam, (folder, models, key) in family_dirs(ds).items():
            for m in models:
                if fam == ZERO:
                    src = json.loads((DEEP / tr.SOURCE / m / "seed0" / "summary.json").read_text(encoding="utf-8"))
                    checks[f"{m} | {fam}"] = st.check_applied(folder, m, src["data sha256"], weights)
                else:
                    check_training(folder, m, fam, ds)
                fc[f"{m} | {fam}"] = sts.with_seed_mean(st.forecasts_of(folder, m, n_t, fps[key], split))
                for s in SEEDS:
                    inputs.append((f"{split} forecasts {folder.name}/{m}/seed{s}", folder / m / f"seed{s}" /
                                   ("test_forecasts.npz" if split == "test" else "val_predictions.npz")))
            for p in scoring.PAIRS:
                if all(x in models for x in p):
                    fc[f"{'+'.join(p)} | {fam}"] = scoring.pair_average({x: fc[f"{x} | {fam}"] for x in p}, p)
        d_dir = DEEP / tr.target_name(ds)
        fc["Chronos-2"] = {"single": st.forecasts_of(d_dir, st.CHRONOS, n_t, fps["all"], split, seeds=(0,))["seed 0"]}
        inputs.append((f"{split} forecasts {d_dir.name}/{st.CHRONOS}/seed0", d_dir / st.CHRONOS / "seed0" /
                       ("test_forecasts.npz" if split == "test" else "val_predictions.npz")))
        fc["smart persistence"] = {"single": base["smart persistence"]}
        fc["persistence"] = {"single": base["persistence"]}
        scores += st.score_table(ds, fc, d_all, common, base["smart persistence"])

        comps = {}
        for hn in config.RISK_HORIZONS:
            j = windows.HORIZON_NAMES.index(hn)
            comps[hn] = {}
            for fam, scratch in ((FT_LAST, SC_LAST),):
                for name in [k.split(" | ")[0] for k in fc if k.endswith(f" | {fam}")]:
                    a_fc = fc[f"{name} | {fam}"]
                    against = {"zero-shot": fc[f"{name} | {ZERO}"], "smart persistence": fc["smart persistence"],
                               "Chronos-2": fc["Chronos-2"]}
                    if f"{name} | {scratch}" in fc:
                        against["from scratch, same data"] = fc[f"{name} | {scratch}"]
                    for label, b_fc in against.items():
                        r = sts.compare(a_fc, b_fc, d_all, common, j, hn, a.B, stats.RNG_SEED, guard=False)
                        comps[hn][f"{name} | {fam} against {label}"] = r
                        pvals.setdefault(f"{name} | {fam} against {label}", {})[f"{ds} {hn}"] = \
                            r["superiority"]["p"]
        inf[ds] = {"zero-shot runs": checks, "comparisons": comps}
        print(f"{ds}: scored", flush=True)
    inf["Holm (six station-horizon cases per comparison)"] = {k: stats.holm(v) for k, v in pvals.items()}

    out_scores, out_inf = OUT_SCORES, OUT_INFERENCE
    if a.rehearse:
        tmp = Path(tempfile.mkdtemp(prefix="pvtr-finetune-rehearsal-"))
        out_scores, out_inf = tmp / "finetune_scores.csv", tmp / "finetune_inference.json"
    pd.DataFrame(scores).to_csv(out_scores, index=False)
    out_inf.write_text(json.dumps(inf, indent=2) + "\n", encoding="utf-8")
    if a.rehearse:
        print(f"rehearsal on the validation splits finished; outputs in {out_scores.parent} (not used)")
        return 0
    settings = {"split": "test", "datasets": list(ft.TARGETS), "B": a.B, "rng seed": stats.RNG_SEED}
    print("provenance:", write_manifest(OUT_SCORES, inputs, settings))
    print("provenance:", write_manifest(OUT_INFERENCE, inputs, settings))
    return 0


if __name__ == "__main__":
    sys.exit(main())
