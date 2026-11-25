"""Choose, on DKASC validation and per horizon (1 h, 4 h), the comparator of the main claim (decision 4: the strongest
of pvtr.scoring.COMPONENT_POOL) and the strongest rival of the secondary analysis (pvtr.scoring.RIVAL_POOL), with
rule 2.2 (pvtr.scoring.select_rival), and write both to results/selection/rival.json (+ .meta.json). Once that file
passes pvtr.deep.runner.check_selection, the test forecasts may be opened.
Usage: python scripts/select_rivals.py

Reads every validation score file of the pool: results/validation_scores.csv (standalone models, pairwise averages,
LightGBM, baselines), results/validation_scores_combiners.csv (static ensemble, B1a, B1b, B2, C, C-ramp) and
results/validation_scores_chronos.csv (Chronos-2); each must pass the strict check. A model with one forecast
(smart persistence, Chronos-2) competes with it (with_single_as_mean). Refuses unless
results/selection/version.json (decision 6) is on file and passes the strict check too, so the TRG-Net version is
fixed before the comparator is known. A pool member without a score stops the choice."""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pvtr import config, scoring  # noqa: E402
from pvtr.provenance import ROOT, verify_record, write_manifest  # noqa: E402

SCORE_FILES = ("validation_scores.csv", "validation_scores_combiners.csv", "validation_scores_chronos.csv")
VERSION = ROOT / "results" / "selection" / "version.json"
OUT = ROOT / "results" / "selection" / "rival.json"


def checked(path: Path) -> Path:
    if not path.is_file():
        raise SystemExit(f"{path.relative_to(ROOT)} is missing")
    lines, fails = verify_record(path.with_name(path.name + ".meta.json"), strict=True)
    if fails:
        raise SystemExit(f"{path.relative_to(ROOT)} does not pass the strict check: " + "; ".join(lines))
    return path


def with_single_as_mean(scores: pd.DataFrame) -> pd.DataFrame:
    """A model with one forecast and no seeds (persistence, smart persistence, Chronos-2; tag 'single') takes part in
    the choice with that forecast: its rows are added once more under the tag 'seed mean', which
    pvtr.scoring.select_rival reads. A model that has both tags is refused."""
    single = scores[scores["forecast"] == "single"]
    both = set(single["model"]) & set(scores.loc[scores["forecast"] == "seed mean", "model"])
    if both:
        raise SystemExit(f"both 'single' and 'seed mean' forecasts for {sorted(both)}")
    return pd.concat([scores, single.assign(forecast="seed mean")], ignore_index=True)


def main() -> int:
    version = json.loads(checked(VERSION).read_text(encoding="utf-8"))
    files = [checked(ROOT / "results" / f) for f in SCORE_FILES]
    scores = with_single_as_mean(pd.concat([pd.read_csv(f) for f in files], ignore_index=True))
    dup = scores.duplicated(["dataset", "horizon", "subset", "model", "forecast"])
    if dup.any():
        raise SystemExit(f"a model is scored in two files: {sorted(set(scores.loc[dup, 'model']))}")
    out = {"chosen on": "validation", "dataset": "dkasc", "rule": "2.2 (docs/kararlar.md), pools of decision 4",
           "TRG-Net": version["model"], "comparator": {}, "rival": {}, "details": {}}
    for hn in config.RISK_HORIZONS:
        key = hn.replace(" ", "")  # '1 h' -> '1h', as pvtr.deep.runner.check_selection expects
        comp = scoring.select_rival(scores, scoring.COMPONENT_POOL, hn)
        riv = scoring.select_rival(scores, scoring.RIVAL_POOL, hn)
        out["comparator"][key], out["rival"][key] = comp["rival"], riv["rival"]
        out["details"][key] = {"comparator": comp, "rival": riv}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("provenance:", write_manifest(OUT, [("version choice", VERSION), *[("validation scores", f) for f in files]],
                                        {"split": "val", "dataset": "dkasc"}))
    for k in out["comparator"]:
        print(f"{k}: comparator {out['comparator'][k]}, strongest rival {out['rival'][k]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
