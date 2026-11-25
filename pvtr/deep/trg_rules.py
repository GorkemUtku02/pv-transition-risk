"""Decision 5 (docs/kararlar.md) in code: the names of the TRG-Net runs, the lambda grid and the rule that picks
lambda on DKASC validation. No torch here, so the Kaggle session script and the selection script can use it.

Run names (results/deep/<dataset>/<name>/seed<k>):
  trgnet-l<lambda>              TRG-Net over the three experts with risk-loss weight lambda
  trgnet-l0                     the no-BCE control: the same network and training with lambda = 0
  trgnet-oracle-l<lambda>       the Oracle: the gate gets the realized label y(t, h) instead of p(t, h); not deployable
  trgnet-<a>+<b>[-oracle]-l<lambda>  the same over two experts, one pair of PAIRS (decision 5: a two-branch version
                                may be tried once the three-branch runs are scored on DKASC validation)
lambda is written with Python's 'g' format (0.001, 0.01, 0.1, 0), so each value has one name. Only names of the plan
can be trained (planned_name): lambda from LAMBDAS, or 0 for the no-BCE control."""
import re

LAMBDAS = (0.001, 0.01, 0.1)  # TRG-Net grid on DKASC validation; lambda = 0 is the no-BCE control, not a candidate
BRANCHES = ("xlstm", "mamba", "timexer")  # same order as pvtr.scoring.EXPERTS
PAIRS = (("xlstm", "mamba"), ("xlstm", "timexer"), ("mamba", "timexer"))  # same as pvtr.scoring.PAIRS
_NAME = re.compile(r"trgnet(?:-(?P<pair>[a-z]+\+[a-z]+))?(?P<oracle>-oracle)?-l(?P<lam>[0-9.e+-]+)")


def model_name(lam: float, oracle: bool = False, branches: tuple = BRANCHES) -> str:
    branches = tuple(branches)
    pair = "" if branches == BRANCHES else "-" + "+".join(branches)
    return f"trgnet{pair}{'-oracle' if oracle else ''}-l{float(lam):g}"


def is_trg(name: str) -> bool:
    return name.startswith("trgnet")


def parse_name(name: str) -> dict:
    """{'lambda': float, 'oracle': bool, 'branches': tuple}; raises ValueError for a name model_name would not write."""
    m = _NAME.fullmatch(name)
    if m is None:
        raise ValueError(f"not a TRG-Net run name: {name!r} (expected e.g. {model_name(0.01)!r})")
    try:
        lam = float(m["lam"])
    except ValueError:
        raise ValueError(f"not a TRG-Net run name: {name!r}") from None
    oracle = m["oracle"] is not None
    branches = BRANCHES if m["pair"] is None else tuple(m["pair"].split("+"))
    if branches != BRANCHES and branches not in PAIRS:
        raise ValueError(f"{name!r}: the branches must be the three experts or one of {['+'.join(p) for p in PAIRS]}")
    if lam < 0 or model_name(lam, oracle, branches) != name:
        raise ValueError(f"not a TRG-Net run name: {name!r} (expected {model_name(abs(lam), oracle, branches)!r})")
    if oracle and lam == 0:
        raise ValueError("the Oracle uses the chosen lambda, not 0")
    return {"lambda": lam, "oracle": oracle, "branches": branches}


def planned_name(name: str) -> dict:
    """parse_name, and the run must be in the plan of decision 5: lambda from LAMBDAS (or 0 for the no-BCE control)."""
    spec = parse_name(name)
    if spec["lambda"] not in LAMBDAS and spec["lambda"] != 0:
        raise ValueError(f"{name!r}: lambda {spec['lambda']:g} is not in the grid of decision 5 {LAMBDAS} (or 0)")
    return spec


def choose_lambda(scores: dict) -> dict:
    """scores: {lambda: {'1 h': transition nRMSE %, '4 h': transition nRMSE %}} of the seed-mean forecasts of
    trgnet-l<lambda> on the DKASC validation common rows (rule 2.1). The chosen lambda has the lowest mean of the
    two; no tolerance; an exact tie goes to the smaller lambda. Every value of LAMBDAS must be scored."""
    missing = [lam for lam in LAMBDAS if lam not in scores]
    if missing:
        raise ValueError(f"lambda grid not complete: no validation score for {missing}")
    crit = {lam: (scores[lam]["1 h"] + scores[lam]["4 h"]) / 2 for lam in LAMBDAS}
    ranked = sorted(LAMBDAS, key=lambda lam: (crit[lam], lam))
    return {"lambda": ranked[0], "model": model_name(ranked[0]),
            "criterion": "mean of the 1 h and 4 h transition-window nRMSE % (seed-mean forecast, DKASC validation)",
            "ranking": [(lam, crit[lam]) for lam in ranked]}
