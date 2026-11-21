import numpy as np

from pvtr import config, experiments, prepare
from tests.conftest import CAP, synthetic


def test_targets_do_not_cross_split_boundaries():
    d = prepare.prepare(synthetic(), CAP)
    for h in config.HORIZONS.values():
        crossing = d["split"].shift(-h) != d["split"]
        assert crossing.sum() >= 2 * h - 1  # the two internal boundaries (plus the end of the series)
        assert experiments.power_target(d, h)[crossing].isna().all()
        assert experiments.transition_target(d, h)[crossing].isna().all()


def test_gaps_do_not_break_scoring_and_models_share_rows():
    raw = synthetic(days=150, seed=7)
    rng = np.random.default_rng(0)
    for col in ["P", "TSI", "T", "RH"]:
        raw.loc[raw.sample(frac=0.03, random_state=int(rng.integers(1e6))).index, col] = np.nan
    d = prepare.prepare(raw, CAP)
    b = experiments.run_baselines(d, "gaps", n_estimators=50)
    assert np.isfinite(b[["nRMSE %", "nMAE %"]].to_numpy()).all()
    assert (b.groupby(["horizon", "subset"])["n"].nunique() == 1).all()
