"""Score the fine-tuning of decision 19 (docs/kararlar.md), once, after every run of scripts/run_finetune.py is
finished. Usage: python scripts/score_finetune.py [--rehearse] [--B 10000]

Nothing is chosen here. On the test split of each State Grid station (the rows of the transfer scoring,
scripts/score_transfer.py), per horizon and subset, the scores of
  zero-shot             the DKASC-without-DHI runs applied unchanged (results/deep/<station>-transfer/, decision 10)
  fine-tuned, 28 days   the same runs trained further on the last 28 days of the station's training split
                        (<station>-ft4w/)
  from scratch, 28 days the experts trained from random weights on those 28 days (<station>-4w/)
  from scratch, all     the experts trained from random weights on the whole training split (<station>/, Kaggle
                        session 2; decision 10 had kept them out of every result; a reference for a site with a
                        long history, scores only)
for xLSTM, Mamba, TimeXer, their equal-weight pairs and TRG-Net (from scratch: the experts and pairs only), and of
Chronos-2 zero-shot, smart persistence and persistence. Then, per horizon (1 h, 4 h), the paired-seed day bootstrap
of the main test (scripts/score_test_split.py, compare; transition windows; one-sided, A better than B) for each
fine-tuned model against smart persistence (the primary comparison: the transfer result to be revisited is that no
DKASC-trained model beat smart persistence at 1 h) and, as secondary comparisons, against the same model zero-shot,
Chronos-2 and the same model from scratch on the same 28 days. Holm adjustment within
each comparison and model, over the six station-horizon cases. All State Grid results are descriptive (decisions
2.5 and 10): no comparison is a condition of success.

Every run must pass pvtr.deep.runner.run_status and have been made on the windows rebuilt here (the last-28-days
windows for the 28-day families). Its whole training configuration must be the one of decision 19
(pvtr.deep.train.TrainConfig with its seed; learning rate pvtr.deep.finetune.FT_LR for a fine-tuned run). A
fine-tuned run's record must list the station's transfer run and the weights file as inputs, and the weights file's
SHA-256 in the record must equal the one in that transfer run's summary; a from-scratch run must have neither. The
transfer runs are checked as in scripts/score_transfer.py (source run, irradiance column, weights check).
Outputs: results/finetune_scores.csv and results/finetune_inference.json (+ records).

--rehearse: the same computation on the validation splits (val_predictions.npz; no test forecast is opened, no record
is written, the outputs go to a temporary folder). It only shows that every step runs; its numbers are not used."""
import argparse
import dataclasses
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
INDEX_UNITS = ("ns", "us")
OUT_SCORES = ROOT / "results" / "finetune_scores.csv"
OUT_INFERENCE = ROOT / "results" / "finetune_inference.json"
ZERO, FT_LAST = "zero-shot", "fine-tuned, 28 days"
SC_LAST, SC_ALL = "from scratch, 28 days", "from scratch, all"
START_ROLE, WEIGHTS_ROLE = ft.START_ROLE, ft.WEIGHTS_ROLE
PRIMARY = "smart persistence"  # decision 19: the primary comparison of every fine-tuned model


def run_fingerprint(folder: Path, model: str, candidates: dict) -> str:
    """The window fingerprint (of `candidates`, by index unit) that the model's seed-0 run was made on."""
    sha = json.loads((folder / model / "seed0" / "summary.json").read_text(encoding="utf-8")).get("data sha256")
    if sha not in candidates.values():
        raise SystemExit(f"{rel_path(folder / model / 'seed0')} was made on other windows")
    return sha


def family_dirs(ds: str) -> dict:
    """{family: (folder, models, windows key)}; windows key 'all' or 'last'."""
    return {ZERO: (DEEP / tr.target_name(ds), ft.MODELS, "all"),
            FT_LAST: (DEEP / ft.dataset_name(ds, "ft4w"), ft.MODELS, "last"),
            SC_ALL: (DEEP / ds, ft.SCRATCH_MODELS, "all"),
            SC_LAST: (DEEP / ft.dataset_name(ds, ft.SCRATCH_REGIME), ft.SCRATCH_MODELS, "last")}


def expected_config(family: str, seed: int) -> dict:
    """The whole training configuration decision 19 expects: TrainConfig with the run's seed, and FT_LR for a
    fine-tuned run (no smoke setting, no other change)."""
    lr = ft.FT_LR if family == FT_LAST else TrainConfig.lr
    return TrainConfig(lr=lr, seed=int(seed)).as_dict()


def check_training(folder: Path, model: str, family: str, ds: str, deep: Path = DEEP) -> None:
    """The run's train config is expected_config. Fine-tuned runs: the record lists the station's transfer run and
    the weights file, whose SHA-256 equals the 'weights sha256' of that transfer run's summary. From-scratch runs:
    neither input."""
    for s in SEEDS:
        run = folder / model / f"seed{s}"
        summ = json.loads((run / "summary.json").read_text(encoding="utf-8"))
        meta = json.loads(manifest_path(run / "summary.json").read_text(encoding="utf-8"))
        cfg = summ.get("train config")
        if cfg != expected_config(family, s):
            raise SystemExit(f"{rel_path(run)}: train config {cfg} is not the one of decision 19 for {family!r}")
        starts = [i for i in meta.get("inputs", []) if i.get("role") == START_ROLE]
        wts = [i for i in meta.get("inputs", []) if i.get("role") == WEIGHTS_ROLE]
        if family == FT_LAST:
            want = ft.transfer_summary(ds, model, s, deep)
            if len(starts) != 1 or Path(starts[0]["path"]).as_posix() != rel_path(want):
                raise SystemExit(f"{rel_path(run)}: the record does not name {rel_path(want)} as its start")
            if len(wts) != 1 or wts[0].get("sha256") != ft.start_weights(ds, model, s, deep):
                raise SystemExit(f"{rel_path(run)}: the recorded weights are not those of {rel_path(want)}")
        elif starts or wts:
            raise SystemExit(f"{rel_path(run)}: a from-scratch run with a starting point in its record")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rehearse", action="store_true", help="validation splits only, no test file, no record")
    ap.add_argument("--B", type=int, default=stats.B_DEFAULT)
    a = ap.parse_args()
    split = "val" if a.rehearse else "test"
    weights = st.weights_check()
    inputs = list(inputs_for(list(ft.TARGETS), "dkasc-locked")) + [("weights check", st.WEIGHTS_CHECK)]
    inf = {"split": split, "B": a.B, "rng seed": stats.RNG_SEED, "learning rate": ft.FT_LR, "last days": ft.LAST_DAYS,
           "primary comparison": f"each fine-tuned model against {PRIMARY}",
           "State Grid": "descriptive (decisions 2.5 and 10)"}
    scores, pvals, units = [], {}, {}
    for ds in ft.TARGETS:
        df_t = load_protocol(ds, "dkasc-locked")
        data = {"all": st.windows_of(df_t)}
        data["last"] = ft.last_days(data["all"], ft.LAST_DAYS)
        # The same windows hash differently with the index stored in ns (Kaggle) or us (pandas 3 on the project
        # computer): a run is accepted on either, the values being the same (decision 19, addendum of 1 December).
        fps = {k: {u: data_fingerprint(dataclasses.replace(v, index=v.index.as_unit(u))) for u in INDEX_UNITS}
               for k, v in data.items()}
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
                fp = run_fingerprint(folder, m, fps[key])
                units[f"{ds} | {m} | {fam}"] = next(u for u, v in fps[key].items() if v == fp)
                fc[f"{m} | {fam}"] = sts.with_seed_mean(st.forecasts_of(folder, m, n_t, fp, split))
                for s in SEEDS:
                    inputs.append((f"{split} forecasts {folder.name}/{m}/seed{s}", folder / m / f"seed{s}" /
                                   ("test_forecasts.npz" if split == "test" else "val_predictions.npz")))
            for p in scoring.PAIRS:
                if all(x in models for x in p):
                    fc[f"{'+'.join(p)} | {fam}"] = scoring.pair_average({x: fc[f"{x} | {fam}"] for x in p}, p)
        d_dir = DEEP / tr.target_name(ds)
        fc["Chronos-2"] = {"single": st.forecasts_of(d_dir, st.CHRONOS, n_t, run_fingerprint(d_dir, st.CHRONOS, fps["all"]),
                                                     split, seeds=(0,))["seed 0"]}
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
                    against = {PRIMARY: fc["smart persistence"], "zero-shot": fc[f"{name} | {ZERO}"],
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
    inf["window index unit of each family's runs"] = units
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
