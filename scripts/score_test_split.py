"""Score the DKASC test split, once (decisions 4, 6, 9, 10 in docs/kararlar.md).
Usage: python scripts/score_test_split.py [--dry-run] [--B 10000]

Before any test forecast is opened:
* pvtr.deep.runner.check_selection must pass (results/selection/rival.json, chosen on validation, strict record);
* every choice is computed again from what it was made of and must agree with its file: the validation scores of
  every lambda and every TRG-Net version are recomputed here from the validation forecasts of their runs, exactly as
  scripts/select_lambda.py and scripts/select_version.py do, must equal the scores listed in lambda.json and
  version.json, and give the same choice (pvtr.deep.trg_rules.choose_lambda, pvtr.selection.choose_version;
  inspection 20, K2); the comparator and strongest rival follow from the validation score files with
  pvtr.scoring.select_rival, as scripts/select_rivals.py (inspection 18, K2 and E3).
--dry-run stops here. Otherwise the test forecasts are read through pvtr.deep.runner.load_test_forecasts (every run
must pass run_status and have the windows rebuilt here), the combinations of frozen experts are learned on the
whole validation split and applied to the test split (decision 7), LightGBM is refitted as in
scripts/score_validation.py, and the script writes:
* results/test_scores.csv: every model, horizon and subset on the test common rows (rule 2.1), seed mean and per seed;
* results/test_inference.json: the main claim (rule 2.2: superiority on the transition windows and the guard on all
  daytime, at 1 h and 4 h, intersection-union), the 3-day-block sensitivity, Diebold-Mariano, TRG-Net against each
  member of the component pool (Holm), against its no-BCE control and against the strongest rival, and the risk
  head's classifier scores (decision 9);
each with its record. Nothing in these files is chosen; the choices are the ones on file."""
import argparse
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import inputs_for, load_protocol  # noqa: E402
from score_validation import SEEDS  # noqa: E402
from select_rivals import SCORE_FILES, with_single_as_mean  # noqa: E402

from pvtr import combiners as cb  # noqa: E402
from pvtr import config, features, models, scoring, stats  # noqa: E402
from pvtr.deep import windows  # noqa: E402
from pvtr.deep.experts import all_models  # noqa: E402
from pvtr.deep.runner import check_selection, data_fingerprint, load_test_forecasts  # noqa: E402
from pvtr.deep.trg_rules import LAMBDAS, choose_lambda, model_name  # noqa: E402
from pvtr.experiments import power_target, transition_target  # noqa: E402
from pvtr.provenance import ROOT, write_manifest  # noqa: E402
from pvtr.selection import choose_version, version_candidates  # noqa: E402

SEL = ROOT / "results" / "selection"
OUT_SCORES = ROOT / "results" / "test_scores.csv"
OUT_INFERENCE = ROOT / "results" / "test_inference.json"
DEEP = ROOT / "results" / "deep" / "dkasc"


# ---- choices, checked again ----------------------------------------------------------------------------------

def validation_scores(names, df, data, fingerprint, inputs, common, sp) -> dict:
    """{run name: {'1 h': ..., '4 h': ...}} transition-window nRMSE % of the seed-mean validation forecast, on the
    common validation rows, against smart persistence: the computation of scripts/select_lambda.py and
    scripts/select_version.py."""
    from score_validation import deep_forecasts

    out = {}
    for name in names:
        fc = deep_forecasts("dkasc", name, fingerprint, inputs, len(df))["seed mean"]
        out[name] = {}
        for hn in config.RISK_HORIZONS:
            j = windows.HORIZON_NAMES.index(hn)
            rows = common[hn]["transition window"]
            yhat = scoring.on_rows(fc, rows, j, f"dkasc/{name}")
            yref = scoring.on_rows(sp, rows, j, "smart persistence")
            out[name][hn] = float(scoring.score_rows(data, rows, j, yhat, yref)["nRMSE %"])
    return out


def same_scores(on_file: dict, computed: dict, what: str) -> None:
    """The scores a choice file lists must be the ones computed again (same keys, equal up to 1e-9)."""
    if set(on_file) != set(computed):
        raise SystemExit(f"{what}: lists {sorted(on_file)}, computed {sorted(computed)}")
    for k in computed:
        if set(on_file[k]) != set(computed[k]) or \
                any(abs(float(on_file[k][hn]) - computed[k][hn]) > 1e-9 for hn in computed[k]):
            raise SystemExit(f"{what}: the scores of {k} on file {on_file[k]} differ from the recomputed {computed[k]}")


def recheck_choices(df, data, fingerprint, inputs, common_val, sp) -> dict:
    """The three choice files, each recomputed from its inputs; raises SystemExit on any disagreement. Reads
    validation forecasts and validation scores only."""
    problems = check_selection()
    if problems:
        raise SystemExit("selection file not accepted: " + "; ".join(problems))
    lam_rec = json.loads((SEL / "lambda.json").read_text(encoding="utf-8"))
    lam_scores = validation_scores([model_name(lam) for lam in LAMBDAS], df, data, fingerprint, inputs, common_val, sp)
    lam_scores = {lam: lam_scores[model_name(lam)] for lam in LAMBDAS}
    same_scores({float(k): v for k, v in lam_rec["transition nRMSE % by lambda"].items()}, lam_scores, "lambda.json")
    if choose_lambda(lam_scores)["lambda"] != lam_rec["lambda"]:
        raise SystemExit("lambda.json does not follow the recomputed validation scores")
    ver_rec = json.loads((SEL / "version.json").read_text(encoding="utf-8"))
    if ver_rec["lambda"] != lam_rec["lambda"]:
        raise SystemExit("version.json was chosen with another lambda than lambda.json")
    ver_scores = validation_scores(version_candidates(lam_rec["lambda"]), df, data, fingerprint, inputs, common_val,
                                   sp)
    same_scores(ver_rec["transition nRMSE % by version"], ver_scores, "version.json")
    if choose_version(ver_scores, ver_rec["lambda"])["model"] != ver_rec["model"]:
        raise SystemExit("version.json does not follow the recomputed validation scores")
    riv_rec = json.loads((SEL / "rival.json").read_text(encoding="utf-8"))
    if riv_rec["TRG-Net"] != ver_rec["model"]:
        raise SystemExit("rival.json names another TRG-Net than version.json")
    scores = with_single_as_mean(pd.concat([pd.read_csv(ROOT / "results" / f) for f in SCORE_FILES],
                                           ignore_index=True))
    for hn in config.RISK_HORIZONS:
        key = hn.replace(" ", "")
        if scoring.select_rival(scores, scoring.COMPONENT_POOL, hn)["rival"] != riv_rec["comparator"][key] or \
                scoring.select_rival(scores, scoring.RIVAL_POOL, hn)["rival"] != riv_rec["rival"][key]:
            raise SystemExit(f"rival.json at {hn} does not follow the validation scores")
    return {"lambda": lam_rec["lambda"], "TRG-Net": ver_rec["model"], "comparator": riv_rec["comparator"],
            "rival": riv_rec["rival"]}


# ---- test forecasts ------------------------------------------------------------------------------------------

def test_forecasts_of(ds_dir: Path, name: str, n: int, fingerprint: str, seeds=SEEDS) -> dict:
    """{'seed k': (T, H)} test forecasts of a run family, through the selection gate."""
    out = {}
    for s in seeds:
        run = ds_dir / name / f"seed{s}"
        summ = json.loads((run / "summary.json").read_text(encoding="utf-8"))
        if summ["data sha256"] != fingerprint:
            raise SystemExit(f"{run.relative_to(ROOT)} was made on other windows")
        z = load_test_forecasts(run)  # gate: check_selection, run_status
        out[f"seed {s}"] = scoring.on_axis(z["row"], z["forecast"], n)
        if "risk" in z:
            out[f"risk seed {s}"] = scoring.on_axis(z["row"], z["risk"], n)
    return out


def combiner_test_forecasts(df, data, common_val, common_test, experts_val, experts_test, sp) -> dict:
    """Decision 7: each combination learned on the whole validation split (all-daytime common rows), applied to the
    test common rows, seed by seed. {name: {'seed k': (T, H)}}."""
    out = {c: {f"seed {s}": np.full((len(df), len(windows.HORIZON_STEPS)), np.nan) for s in SEEDS}
           for c in cb.COMBINERS}
    for j, (hn, h) in enumerate(zip(windows.HORIZON_NAMES, windows.HORIZON_STEPS)):
        side_all = cb.side_information(df, h, risk=hn in config.RISK_HORIZONS)
        rv, rt = common_val[hn]["all daytime"], common_test[hn]["all daytime"]
        sv, st = _side_rows(side_all, rv), _side_rows(side_all, rt)
        yv = data.target[rv, j]
        for s in SEEDS:
            Ev = np.column_stack([scoring.on_rows(experts_val[m][f"seed {s}"], rv, j, m) for m in cb.EXPERTS])
            Et = np.column_stack([scoring.on_rows(experts_test[m][f"seed {s}"], rt, j, m) for m in cb.EXPERTS])
            for c in cb.COMBINERS:
                state = cb.fit(c, Ev, yv, sp[rv, j], sv, s)
                out[c][f"seed {s}"][rt, j] = cb.predict(c, state, Et, sp[rt, j], st)
    return out


def _side_rows(side, rows):
    out = {k: (v.to_numpy(dtype=float)[rows] if isinstance(v, (pd.Series, pd.DataFrame)) else v)
           for k, v in side.items() if k != "thresholds"}
    out["b1a gate"] = out["b1a gate"].astype(bool)
    return out


def lightgbm_test(df) -> dict:
    tr, va, te = (df["split"] == "train"), (df["split"] == "val"), (df["split"] == "test")
    out = {}
    for s in SEEDS:
        arr = np.full((len(df), len(windows.HORIZON_STEPS)), np.nan)
        for j, h in enumerate(windows.HORIZON_STEPS):
            pred = models.fit_predict_regressor(features.forecast_features(df, h), power_target(df, h), tr, va, te,
                                                random_state=s).clip(lower=0)
            arr[df.index.get_indexer(pred.index), j] = pred.to_numpy()
        out[f"seed {s}"] = arr
    return out


def with_seed_mean(fc: dict) -> dict:
    per = {k: v for k, v in fc.items() if k.startswith("seed ")}
    return {**fc, "seed mean": scoring.seed_mean({k: v for k, v in per.items()})}


# ---- inference -----------------------------------------------------------------------------------------------

def err2_matrix(fc: dict, data, rows, j) -> np.ndarray:
    """(S, N) squared errors per seed index; a one-forecast model ('single') repeats its row."""
    y = data.target[rows, j]
    tags = [f"seed {s}" for s in SEEDS] if f"seed {SEEDS[0]}" in fc else ["single"] * len(SEEDS)
    return np.stack([(scoring.on_rows(fc[t], rows, j, t) - y) ** 2 for t in tags])


def day_numbers(index, rows):
    days = pd.DatetimeIndex(index[rows]).normalize()
    uniq = np.unique(days)
    return np.searchsorted(uniq, days.values), len(uniq)


def compare(fa, fb, data, common, j, hn, B, rng_seed, guard=True, block=1):
    """Superiority on the transition windows (and the guard on all daytime) of A against B at horizon j."""
    out = {}
    for subset, kind in (("transition window", "superiority"), ("all daytime", "guard")):
        if kind == "guard" and not guard:
            continue
        rows = common[hn][subset]
        day, D = day_numbers(data.index, rows)
        sa, n = stats.day_sums(err2_matrix(fa, data, rows, j), day, D)
        sb, _ = stats.day_sums(err2_matrix(fb, data, rows, j), day, D)
        rng = np.random.default_rng(rng_seed)
        out[kind] = (stats.superiority(sa, sb, n, B=B, rng=rng, block=block) if kind == "superiority" else
                     stats.guard(sa, sb, n, B=B, rng=rng, block=block))
        out[kind]["rows"], out[kind]["days"] = int(len(rows)), int(D)
    return out


def dm_test(fa, fb, data, common, j, hn, h_steps):
    rows = common[hn]["all daytime"]  # time order
    y = data.target[rows, j]
    trans = np.isin(rows, common[hn]["transition window"])
    d = ((scoring.on_rows(fa["seed mean"], rows, j, "A") - y) ** 2 -
         (scoring.on_rows(fb["seed mean"], rows, j, "B") - y) ** 2) * trans
    lags = {"h - 1": h_steps - 1, "2h": 2 * h_steps, "Newey-West": stats.newey_west_lags(len(d))}
    return {k: stats.diebold_mariano(d, h_steps, max(int(v), 0)) for k, v in lags.items()}


def classifier_scores(p: np.ndarray, y: np.ndarray) -> dict:
    from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

    ok = np.isfinite(p) & np.isfinite(y)
    if ok.sum() == 0 or np.unique(y[ok]).size < 2:
        return {}
    return {"ROC-AUC": float(roc_auc_score(y[ok], p[ok])), "PR-AUC": float(average_precision_score(y[ok], p[ok])),
            "Brier": float(brier_score_loss(y[ok], p[ok])), "positive rate": float(y[ok].mean()), "n": int(ok.sum())}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="check the choices and stop before any test forecast")
    ap.add_argument("--B", type=int, default=stats.B_DEFAULT)
    a = ap.parse_args()
    df = load_protocol("dkasc", "dkasc-locked")
    data = windows.build(df)
    data = dataclasses.replace(data, index=data.index.as_unit("ns"))  # as in score_validation.py
    fp, n = data_fingerprint(data), len(df)
    observed = scoring.window_observed(df)
    common_val = scoring.common_rows(data, observed, "val")
    base = scoring.baseline_forecasts(df)
    inputs = list(inputs_for(["dkasc"], "dkasc-locked"))
    choice = recheck_choices(df, data, fp, inputs, common_val, base["smart persistence"])
    print("choices agree with their files and with the recomputed validation scores:", json.dumps(choice), flush=True)
    if a.dry_run:
        return 0
    trg, lam = choice["TRG-Net"], choice["lambda"]
    common_test = scoring.common_rows(data, observed, "test")
    from score_validation import deep_forecasts

    inputs += [(f"choice {f}", SEL / f) for f in ("lambda.json", "version.json", "rival.json")]
    fc = {}
    for m in all_models():
        fc[m] = with_seed_mean(test_forecasts_of(DEEP, m, n, fp))
    for name in {trg, model_name(0, branches=_branches(trg)), *_other_versions(lam), *_controls(lam),
                 model_name(lam, oracle=True)}:
        fc[name] = with_seed_mean(test_forecasts_of(DEEP, name, n, fp))
    fc["Chronos-2"] = {"single": test_forecasts_of(DEEP, "chronos2", n, fp, seeds=(0,))["seed 0"]}
    for p in scoring.PAIRS:
        fc["+".join(p)] = with_seed_mean({f"seed {s}": scoring.pair_average(
            {m: fc[m][f"seed {s}"] for m in p}, p) for s in SEEDS})
    fc["smart persistence"] = {"single": base["smart persistence"]}
    fc["persistence"] = {"single": base["persistence"]}
    fc["LightGBM"] = with_seed_mean(lightgbm_test(df))
    experts_val = {m: deep_forecasts("dkasc", m, fp, inputs, n) for m in cb.EXPERTS}
    comb = combiner_test_forecasts(df, data, common_val, common_test, experts_val,
                                   {m: fc[m] for m in cb.EXPERTS}, base["smart persistence"])
    for c in cb.COMBINERS:
        fc[c] = with_seed_mean(comb[c])
    for name in fc:
        if name in all_models() or name.startswith("trgnet") or name == "Chronos-2":
            for s in (SEEDS if name != "Chronos-2" else (0,)):
                run = name if name != "Chronos-2" else "chronos2"
                inputs.append((f"test forecasts dkasc/{run}/seed{s}", DEEP / run / f"seed{s}" / "test_forecasts.npz"))

    # descriptive scores
    rows_out = []
    sp = base["smart persistence"]
    for j, hn in enumerate(windows.HORIZON_NAMES):
        for subset in scoring.SUBSETS:
            rows = common_test[hn][subset]
            yref = scoring.on_rows(sp, rows, j, "smart persistence")
            for name, f in fc.items():
                for tag in [t for t in f if not t.startswith("risk")]:
                    rows_out.append({"dataset": "dkasc", "horizon": hn, "subset": subset, "n": int(len(rows)),
                                     "model": name, "forecast": tag,
                                     **scoring.score_rows(data, rows, j, scoring.on_rows(f[tag], rows, j, name),
                                                          yref)})
    pd.DataFrame(rows_out).to_csv(OUT_SCORES, index=False)

    # inference
    inf = {"choices": choice, "B": a.B, "rng seed": stats.RNG_SEED, "horizons": {}}
    for hn in config.RISK_HORIZONS:
        j = windows.HORIZON_NAMES.index(hn)
        key = hn.replace(" ", "")
        h_steps = windows.HORIZON_STEPS[j]
        comp, riv = choice["comparator"][key], choice["rival"][key]
        res = {"comparator": comp, "rival": riv,
               "main": compare(fc[trg], fc[comp], data, common_test, j, hn, a.B, stats.RNG_SEED),
               "main, 3-day blocks": compare(fc[trg], fc[comp], data, common_test, j, hn, a.B, stats.RNG_SEED,
                                             block=3),
               "Diebold-Mariano": dm_test(fc[trg], fc[comp], data, common_test, j, hn, h_steps),
               "against the no-BCE control": compare(fc[trg], fc[model_name(0, branches=_branches(trg))], data,
                                                     common_test, j, hn, a.B, stats.RNG_SEED),
               "against the strongest rival": compare(fc[trg], fc[riv], data, common_test, j, hn, a.B,
                                                      stats.RNG_SEED)}
        comps = {}
        for m in scoring.COMPONENT_POOL:
            comps[m] = compare(fc[trg], fc[m], data, common_test, j, hn, a.B, stats.RNG_SEED,
                               guard=False)["superiority"]
        adj = stats.holm({m: r["p"] for m, r in comps.items()})
        for m in comps:
            comps[m]["p (Holm)"] = adj[m]
        res["against each component"] = comps
        res["main claim supported here"] = bool(res["main"]["superiority"]["H0 rejected"] and
                                                res["main"]["guard"]["passes"])
        rows = common_test[hn]["all daytime"]
        y = data.transition[rows, j]
        k = list(config.RISK_HORIZONS).index(hn)  # column of the risk output
        risk = np.nanmean(np.stack([fc[trg][f"risk seed {s}"][rows, k] for s in SEEDS]), axis=0)
        lgb_p = cb.classifier_probability(df, transition_target(df, h_steps)).to_numpy()[rows]
        res["risk head (test)"] = {"TRG-Net p (seed mean)": classifier_scores(risk, y),
                                   "LightGBM classifier": classifier_scores(lgb_p, y)}
        inf["horizons"][hn] = res
    inf["main claim supported"] = all(inf["horizons"][hn]["main claim supported here"] for hn in config.RISK_HORIZONS)
    OUT_INFERENCE.write_text(json.dumps(inf, indent=2) + "\n", encoding="utf-8")
    settings = {"split": "test", "dataset": "dkasc", "B": a.B, "rng seed": stats.RNG_SEED}
    print("provenance:", write_manifest(OUT_SCORES, inputs, settings))
    print("provenance:", write_manifest(OUT_INFERENCE, inputs, settings))
    for hn in config.RISK_HORIZONS:
        r = inf["horizons"][hn]
        m = r["main"]
        print(f"{hn}: TRG-Net {m['superiority']['A']:.3f} vs {r['comparator']} {m['superiority']['B']:.3f} "
              f"(transition nRMSE %, mean over seeds); upper bound of difference {m['superiority']['upper bound of difference']:.3f}, "
              f"H0 rejected {m['superiority']['H0 rejected']}; guard upper bound {m['guard']['upper bound of ratio']:.4f} "
              f"passes {m['guard']['passes']}")
    print("main claim supported:", inf["main claim supported"])
    return 0


def _branches(name):
    from pvtr.deep.trg_rules import parse_name

    return parse_name(name)["branches"]


def _other_versions(lam):
    from pvtr.selection import version_candidates

    return version_candidates(lam)


def _controls(lam):
    from pvtr.deep.trg_rules import PAIRS

    return [model_name(0)] + [model_name(0, branches=p) for p in PAIRS]


if __name__ == "__main__":
    sys.exit(main())
