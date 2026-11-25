"""Selection rules fixed after decision 5 (docs/kararlar.md), in a module of their own: pvtr/deep/trg_rules.py is in
the record of every TRG-Net run and of results/selection/lambda.json, so it is not changed any more. No torch here.

choose_version (decision 6): which TRG-Net version is TRG-Net. Candidates: the three-branch network and the three
two-branch networks, all with the lambda chosen in results/selection/lambda.json; only versions with the BCE term
(the no-BCE controls are not candidates). Criterion as for lambda: the mean of the 1 h and 4 h transition-window nRMSE
of the seed-mean forecast on the DKASC validation common rows (rule 2.1); lowest wins; no tolerance. Tie rule, unlike
lambda's: on an exact tie the three-branch version wins (then the order of PAIRS)."""
from .deep.trg_rules import BRANCHES, PAIRS, model_name


def version_candidates(lam: float) -> list:
    """The three-branch version first, then the pairs in the order of PAIRS."""
    return [model_name(lam)] + [model_name(lam, branches=p) for p in PAIRS]


def choose_version(scores: dict, lam: float) -> dict:
    """scores: {run name: {'1 h': transition nRMSE %, '4 h': transition nRMSE %}} for every candidate of
    version_candidates(lam), and nothing else."""
    cands = version_candidates(lam)
    missing = [c for c in cands if c not in scores]
    if missing:
        raise ValueError(f"version comparison not complete: no validation score for {missing}")
    extra = [c for c in scores if c not in cands]
    if extra:
        raise ValueError(f"not a candidate of decision 6 for lambda {lam:g}: {extra}")
    crit = {c: (scores[c]["1 h"] + scores[c]["4 h"]) / 2 for c in cands}
    ranked = sorted(cands, key=lambda c: (crit[c], cands.index(c)))
    best = ranked[0]
    return {"model": best, "lambda": lam,
            "branches": list(BRANCHES) if best == cands[0] else list(PAIRS[cands.index(best) - 1]),
            "criterion": "mean of the 1 h and 4 h transition-window nRMSE % (seed-mean forecast, DKASC validation)",
            "tie rule": "exact tie: the three-branch version, then the order of the pairs",
            "ranking": [(c, crit[c]) for c in ranked]}
