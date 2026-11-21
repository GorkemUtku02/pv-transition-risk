import numpy as np

from pvtr import experiments, prepare
from tests.conftest import CAP, synthetic


def test_baselines_and_feasibility_run():
    d = prepare.prepare(synthetic(days=150, seed=5), CAP)
    b = experiments.run_baselines(d, "synthetic", n_estimators=50)
    assert set(b["model"]) == {"persistence", "smart persistence", "LightGBM"}
    assert np.isfinite(b[["nRMSE %", "nMAE %"]].to_numpy()).all()
    sp = b[b["model"] == "smart persistence"]["skill vs SP %"]
    assert np.allclose(sp, 0)
    f = experiments.run_feasibility(d, "synthetic", n_estimators=50)
    assert set(f["horizon"]) == {"1 h", "4 h"}
    v = f[["ROC-AUC full", "ROC-AUC naive", "F1 full", "F1 naive", "ECE full", "threshold full"]].to_numpy()
    assert np.isfinite(v).all() and ((v >= 0) & (v <= 1)).all()
    assert np.isfinite(b["nMBE %"]).all()
