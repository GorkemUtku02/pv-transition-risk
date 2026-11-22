import numpy as np
import pytest
from tests.conftest import CAP, synthetic

from pvtr import config
from pvtr.deep import windows
from pvtr.experiments import power_target
from pvtr.prepare import prepare


def _data(raw):
    return windows.build(prepare(raw, CAP))


def test_windows_shapes_and_alignment(raw):
    df = prepare(raw, CAP)
    d = windows.build(df)
    assert d.columns[-1] == "p" and np.isfinite(d.frame).all() and np.isfinite(d.future).all()
    assert d.frame.shape == (len(df), len(d.columns)) and d.target.shape == (len(df), len(config.HORIZONS))
    o = d.origins("train")
    assert len(o) > 0 and o.min() >= windows.INPUT_STEPS - 1
    assert set(d.split[o]) == {"train"} and np.isfinite(d.target[o]).any(axis=1).all()
    rows = o[:, None] + windows.window_offsets()[None, :]
    assert (rows[:, -1] == o).all()  # the window ends at the origin
    for j, h in enumerate(config.HORIZONS.values()):
        np.testing.assert_allclose(d.target[:, j], power_target(df, h).to_numpy(), equal_nan=True, rtol=1e-6)
        pcs = (df["Pcs"].shift(-h) / CAP).fillna(0).to_numpy()
        np.testing.assert_allclose(d.future[:, 3 * j], pcs, rtol=1e-6)


def test_inputs_do_not_see_the_future():
    raw = synthetic(seed=3)
    t0 = raw.index[60 * 96 + 50]  # mid-day
    changed = raw.copy()
    changed.loc[changed.index > t0] *= 1.7
    a, b = _data(raw), _data(changed)
    upto = np.flatnonzero(a.index <= t0)
    np.testing.assert_array_equal(a.frame[upto], b.frame[upto])
    for j, h in enumerate(config.HORIZONS.values()):
        known = upto[upto + h < len(a.index)]
        known = known[a.index[known + h] <= t0]
        np.testing.assert_array_equal(a.future[known, 3 * j:3 * j + 3], b.future[known, 3 * j:3 * j + 3])


def test_usable_targets_stay_in_the_split_and_on_the_same_day(raw):
    """Regression guard for leakage rule 5: the known-future clear-sky value is only known when t and t+h are on
    the same day, and no target may cross a split boundary (test start included)."""
    d = _data(raw)
    for j, h in enumerate(config.HORIZONS.values()):
        t = np.flatnonzero(np.isfinite(d.target[:, j]))
        assert len(t) > 0
        assert (d.split[t + h] == d.split[t]).all()
        assert (d.index[t + h].normalize() == d.index[t].normalize()).all()


torch = pytest.importorskip("torch")


def test_masked_mse_ignores_missing_targets():
    from pvtr.deep.train import masked_mse

    pred = torch.tensor([[1.0, 2.0, 0.0], [3.0, 0.0, 0.0]])
    y = torch.tensor([[0.0, float("nan"), float("nan")], [1.0, 1.0, float("nan")]])
    # horizon 1: errors 1 and 2 -> mean 2.5; horizon 2: one error of 1 -> 1; horizon 3: no target, left out
    assert float(masked_mse(pred, y)) == pytest.approx((2.5 + 1.0) / 2)


@pytest.mark.parametrize("name", ["xlstm", "mamba", "timexer"])
def test_experts_forward_backward(name):
    from pvtr.deep.experts import make_expert, n_parameters

    torch.manual_seed(0)
    m = make_expert(name, n_inputs=13, n_future=9)
    x, z = torch.randn(4, windows.INPUT_STEPS, 13), torch.randn(4, 9)
    y = m(x, z)
    assert y.shape == (4, 3)
    y.sum().backward()
    assert n_parameters(m) > 50_000
    assert all(torch.isfinite(p.grad).all() for p in m.parameters() if p.grad is not None)


def test_fit_runs_and_is_reproducible(raw):
    from pvtr.deep.experts import make_expert
    from pvtr.deep.train import TrainConfig, fit, set_seed

    d = _data(raw)
    cfg = TrainConfig(max_epochs=2, patience=2, limit_batches=2, batch_size=32)
    runs = []
    for _ in range(2):
        set_seed(cfg.seed)
        runs.append(fit(make_expert("timexer", d.frame.shape[1], d.future.shape[1]), d, cfg, "cpu", log=lambda s: None))
    assert runs[0]["epochs run"] == 2 and runs[0]["state"] is not None
    assert runs[0]["history"][0]["train loss"] == pytest.approx(runs[1]["history"][0]["train loss"], rel=1e-6)
