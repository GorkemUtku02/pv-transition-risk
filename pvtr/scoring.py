"""Scoring forecasts on a common set of rows (docs/kararlar.md, rules 2.1 and 2.2).

Common rows of a split and horizon h, defined from the data alone (no score is looked at):
  1. the origin t and the target t+h are daytime, in the same split, and the target power is known (the usable rows
     of pvtr.experiments.power_target);
  2. the 24 h input window t-95 .. t is fully observed: the measured series MEASURED are finite (no NaN, no +-inf)
     all through it. The clear-sky index k is not in that list: it is undefined at night by construction and known at
     every daytime step where the irradiance is;
  3. for the transition subset also: the regime is defined at t and t+h and differs (pvtr.experiments
     .transition_target); "no transition": defined and equal.
Every model must give a finite forecast on every common row; a missing one is an error, never a dropped row.

Forecasts of a model with seeds are scored as the mean forecast of its seeds (rule 2.2) and, for the spread, seed by
seed. Deterministic models (persistence, smart persistence) have one forecast."""
import numpy as np
import pandas as pd

from . import metrics
from .deep.windows import HORIZON_NAMES, HORIZON_STEPS, INPUT_STEPS, WindowData

MEASURED = ("P_pu", "TSI", "DHI", "T", "RH")  # DHI only where the dataset has it
SUBSETS = ("all daytime", "transition window", "no transition")
# Pools in the order of docs/kararlar.md (the order breaks exact ties); names as in results/validation_scores.csv.
# Decision 4 (25 Nov 2026): the main claim compares TRG-Net with the strongest of its components and their simple
# combinations (COMPONENT_POOL); the strongest of all models (RIVAL_POOL, rule 2.2) is reported alongside.
EXPERTS = ("xlstm", "mamba", "timexer")
PAIRS = (("xlstm", "mamba"), ("xlstm", "timexer"), ("mamba", "timexer"))
COMPONENT_POOL = [*EXPERTS, *("+".join(p) for p in PAIRS), "static ensemble", "B1a", "B1b", "B2"]
RIVAL_POOL = ["B1a", "B1b", "B2", "static ensemble", "xlstm", "mamba", "timexer", "patchtst", "itransformer",
              "cnn_bilstm_att", "tcn_bilstm", "LightGBM", "dlinear", "Chronos-2", "smart persistence"]


def pair_average(forecasts: dict, pair: tuple) -> dict:
    """Equal-weight average of two models' forecasts, tag by tag ('seed mean', 'seed k'): {tag: (T, H)}."""
    a, b = (forecasts[m] for m in pair)
    return {tag: (a[tag] + b[tag]) / 2 for tag in a if tag in b}


def window_observed(df: pd.DataFrame) -> np.ndarray:
    """True at t when the measured series are finite all through t-95 .. t (False for the first 95 rows)."""
    cols = [c for c in MEASURED if c in df]
    gap = ~np.isfinite(df[cols].to_numpy(dtype=float)).all(axis=1)
    c = np.concatenate([[0], np.cumsum(gap)])
    t = np.arange(len(df))
    ok = (c[t + 1] - c[np.maximum(t - (INPUT_STEPS - 1), 0)]) == 0
    ok[: INPUT_STEPS - 1] = False
    return ok


def common_rows(data: WindowData, observed: np.ndarray, split: str) -> dict:
    """{horizon name: {subset: sorted row indices}} for one split."""
    out = {}
    in_split = data.split == split
    for j, hn in enumerate(HORIZON_NAMES):
        base = in_split & observed & np.isfinite(data.target[:, j])
        tr = data.transition[:, j]
        out[hn] = {"all daytime": np.flatnonzero(base),
                   "transition window": np.flatnonzero(base & np.isfinite(tr) & (tr == 1)),
                   "no transition": np.flatnonzero(base & np.isfinite(tr) & (tr == 0))}
    return out


def baseline_forecasts(df: pd.DataFrame) -> dict:
    """Persistence and smart persistence as in pvtr.experiments.run_baselines: {model: (T, H) array}."""
    cap = df.attrs["capacity"]
    pers = np.column_stack([df["P_pu"].to_numpy(dtype=float)] * len(HORIZON_STEPS))
    sp = np.column_stack([(df["k"] * df["Pcs"].shift(-h) / cap).to_numpy(dtype=float) for h in HORIZON_STEPS])
    return {"persistence": pers, "smart persistence": sp}


def on_axis(rows: np.ndarray, forecast: np.ndarray, length: int) -> np.ndarray:
    """Forecasts given for some origin rows -> a (length, H) array on the full time axis, NaN elsewhere."""
    out = np.full((length, forecast.shape[1]), np.nan)
    out[np.asarray(rows, dtype=int)] = forecast
    return out


def on_rows(forecast: np.ndarray, rows: np.ndarray, j: int, name: str) -> np.ndarray:
    """forecast: (T, H) on the full time axis. The forecasts at rows for horizon j; every row must have a finite one
    (NaN = no forecast)."""
    vals = forecast[rows, j]
    bad = ~np.isfinite(vals)
    if bad.any():
        raise ValueError(f"{name}: no finite forecast for {int(bad.sum())} common rows (first: {rows[bad][:3]})")
    return vals


def seed_mean(per_seed: dict) -> np.ndarray:
    """{seed: (T, H)} -> their mean; NaN wherever a seed has no forecast, so a gap cannot be hidden."""
    return np.mean([per_seed[s] for s in sorted(per_seed)], axis=0)


def score_rows(data: WindowData, rows: np.ndarray, j: int, yhat: np.ndarray, yref: np.ndarray) -> dict:
    return metrics.evaluate(data.target[rows, j], yhat, yref)


def select_rival(scores: pd.DataFrame, pool: list, horizon: str, dataset: str = "dkasc") -> dict:
    """Rule 2.2, for any pool (COMPONENT_POOL for the comparator of decision 4, RIVAL_POOL for the strongest rival):
    the pool member with the lowest transition-window nRMSE of its seed-mean forecast on the validation split of
    DKASC, for one horizon. No tolerance; only an exact tie goes to the lower all-daytime nRMSE, then to the
    earlier place in the pool list. scores: rows of results/validation_scores.csv, which holds the scores at full
    precision (rounded scores could make ties that are not there). Raises if a pool member has no score: the choice
    is made only when the whole pool is scored."""
    s = scores[(scores["dataset"] == dataset) & (scores["horizon"] == horizon) & (scores["forecast"] == "seed mean")]
    missing = [m for m in pool if m not in set(s["model"])]
    if missing:
        raise ValueError(f"pool not complete for {horizon}: no validation score for {missing}")
    tw = s[s["subset"] == "transition window"].set_index("model")["nRMSE %"]
    ad = s[s["subset"] == "all daytime"].set_index("model")["nRMSE %"]
    ranked = sorted(pool, key=lambda m: (tw[m], ad[m], pool.index(m)))
    best = ranked[0]
    return {"rival": best, "transition nRMSE %": float(tw[best]), "all daytime nRMSE %": float(ad[best]),
            "ranking": [(m, float(tw[m])) for m in ranked]}
