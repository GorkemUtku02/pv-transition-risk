"""TRG-Net (decision 5): run names, lambda rule, network, loss and run files."""
import numpy as np
import pytest
from tests.conftest import CAP

from pvtr.deep import windows
from pvtr.deep.trg_rules import BRANCHES, LAMBDAS, PAIRS, choose_lambda, is_trg, model_name, parse_name, planned_name
from pvtr.prepare import prepare


def test_run_names_round_trip_and_bad_names_are_refused():
    from pvtr import scoring

    assert PAIRS == scoring.PAIRS and BRANCHES == scoring.EXPERTS
    for lam in (*LAMBDAS, 0):
        assert parse_name(model_name(lam)) == {"lambda": float(lam), "oracle": False, "branches": BRANCHES}
    assert model_name(0.01) == "trgnet-l0.01" and model_name(0) == "trgnet-l0"
    assert parse_name("trgnet-oracle-l0.01") == {"lambda": 0.01, "oracle": True, "branches": BRANCHES}
    for pair in PAIRS:
        name = model_name(0.01, True, pair)
        assert parse_name(name) == {"lambda": 0.01, "oracle": True, "branches": pair}
    assert model_name(0, branches=("xlstm", "mamba")) == "trgnet-xlstm+mamba-l0"
    for bad in ("trgnet-l0.010", "trgnet-l", "trgnet-lx", "trgnet-l-0.1", "trgnet-oracle-l0", "xlstm", "trgnet",
                "trgnet-mamba+xlstm-l0.01", "trgnet-xlstm+xlstm-l0.01", "trgnet-xlstm+mamba+timexer-l0.01"):
        with pytest.raises(ValueError):
            parse_name(bad)
    assert is_trg("trgnet-l0") and not is_trg("xlstm")


def test_only_planned_lambdas_can_be_trained():
    for lam in (*LAMBDAS, 0):
        planned_name(model_name(lam))
    planned_name("trgnet-mamba+timexer-oracle-l0.1")
    for bad in ("trgnet-l0.5", "trgnet-oracle-l0.003", "trgnet-xlstm+mamba-l1"):
        parse_name(bad)  # a valid name ...
        with pytest.raises(ValueError):
            planned_name(bad)  # ... but not in the plan


def test_lambda_rule_lowest_mean_tie_to_smaller_and_complete_grid():
    s = {0.001: {"1 h": 6.0, "4 h": 8.0}, 0.01: {"1 h": 5.0, "4 h": 8.5}, 0.1: {"1 h": 7.0, "4 h": 7.0}}
    assert choose_lambda(s)["lambda"] == 0.01  # 6.75 < 7.0 = 7.0
    s[0.01] = {"1 h": 6.0, "4 h": 8.0}  # exact tie with 0.001 (and 0.1)
    got = choose_lambda(s)
    assert got["lambda"] == 0.001 and got["model"] == "trgnet-l0.001"
    with pytest.raises(ValueError):
        choose_lambda({0.01: {"1 h": 1.0, "4 h": 1.0}})


torch = pytest.importorskip("torch")


def _net(oracle=False, seed=0, branches=BRANCHES):
    from pvtr.deep.trgnet import TRGNet

    torch.manual_seed(seed)
    return TRGNet(n_inputs=13, n_future=9, oracle=oracle, branches=branches)


def _batch(b=4, seed=1):
    g = torch.Generator().manual_seed(seed)
    return torch.randn(b, windows.INPUT_STEPS, 13, generator=g), torch.randn(b, 9, generator=g)


def test_forward_shapes_gate_sums_to_one_and_15_min_gate_has_no_risk_input():
    m = _net().eval()
    x, z = _batch()
    r = m(x, z)
    assert r["forecast"].shape == (4, 3) and r["risk"].shape == (4, 2)
    assert r["gate"].shape == (4, 3, 3) and r["branch"].shape == (4, 3, 3)
    torch.testing.assert_close(r["gate"].sum(-1), torch.ones(4, 3))
    torch.testing.assert_close(r["forecast"], (r["gate"] * r["branch"]).sum(-1))
    d = 64 + 9
    assert [g[0].in_features for g in m.gates] == [d, d + 1, d + 1]
    two = _net(branches=("mamba", "timexer")).eval()
    r = two(x, z)
    assert r["gate"].shape == (4, 3, 2) and r["branch"].shape == (4, 3, 2) and len(two.branches) == 2
    torch.testing.assert_close(r["gate"].sum(-1), torch.ones(4, 3))


def test_only_the_oracle_uses_the_realized_label():
    x, z = _batch()
    m = _net().eval()
    y1 = torch.tensor([[1.0, 0.0]] * 4)
    with torch.no_grad():
        a, b = m(x, z)["forecast"], m(x, z, y1)["forecast"]
    torch.testing.assert_close(a, b)  # a deployable TRG-Net ignores y even if it is passed
    o = _net(oracle=True).eval()
    o.load_state_dict(m.state_dict())
    with pytest.raises(ValueError):
        o(x, z)
    with torch.no_grad():
        undefined = o(x, z, torch.full((4, 2), float("nan")))
        torch.testing.assert_close(undefined["forecast"], a)  # no label defined -> same as p
        g0, g1 = o(x, z, torch.zeros(4, 2))["gate"], o(x, z, torch.ones(4, 2))["gate"]
    torch.testing.assert_close(g0[:, 0], g1[:, 0])  # 15 min gate does not see the risk
    assert not torch.allclose(g0[:, 1:], g1[:, 1:])


def test_masked_bce():
    from pvtr.deep.trgnet import masked_bce

    logit = torch.tensor([[0.0, 2.0], [1.0, -1.0]], requires_grad=True)
    y = torch.tensor([[1.0, float("nan")], [0.0, float("nan")]])
    expected = (np.log(2) + np.log(1 + np.e)) / 2  # horizon 2 has no label: left out
    assert float(masked_bce(logit, y).detach()) == pytest.approx(expected, rel=1e-6)
    zero = masked_bce(logit, torch.full((2, 2), float("nan")))
    assert float(zero.detach()) == 0.0
    zero.backward()  # still has a gradient path


def test_no_gradient_is_stopped():
    """lambda = 0 (no-BCE control): the forecast loss still reaches the risk head through the gate; lambda > 0 adds
    the BCE gradient on the encoder."""
    from pvtr.deep.train import masked_mse
    from pvtr.deep.trgnet import masked_bce

    x, z = _batch(8)
    y, yr = torch.rand(8, 3), torch.randint(0, 2, (8, 2)).float()
    grads = {}
    for lam in (0.0, 1.0):
        m = _net()
        r = m(x, z)
        (masked_mse(r["forecast"], y) + lam * masked_bce(r["risk logit"], yr)).backward()
        grads[lam] = [p.grad.clone() for p in m.risk.parameters()], [p.grad.clone() for p in m.encoder.parameters()]
    assert all(float(g.abs().sum()) > 0 for g in grads[0.0][0])
    assert any(not torch.allclose(a, b) for a, b in zip(grads[0.0][1], grads[1.0][1]))


def test_gate_diagnostics_flags_a_collapsed_gate():
    from pvtr.deep.trgnet import gate_diagnostics

    even = np.full((10, 3, 3), 1 / 3, dtype=np.float32)
    d = gate_diagnostics(even)
    assert not any(v["collapsed"] for v in d.values())
    assert d["4 h"]["mean entropy"] == pytest.approx(np.log(3), rel=1e-5)
    one = even.copy()
    one[:6, 2, :] = [0.95, 0.03, 0.02]
    d = gate_diagnostics(one)
    assert d["4 h"]["collapsed"] and d["4 h"]["share above 0.9"]["xlstm"] == pytest.approx(0.6)
    assert not d["15 min"]["collapsed"]
    assert set(gate_diagnostics(even[:, :, :2] * 1.5, ("mamba", "timexer"))["1 h"]["mean weight"]) == {"mamba",
                                                                                                    "timexer"}


def test_run_trg_writes_verified_run_files_without_test_labels(tmp_path):
    """One Oracle run (the path with the most steps) on 50 synthetic days; the deployable path is the same code with
    oracle False. Kept small because xLSTM is slow on a CPU."""
    from pvtr.deep import runner
    from pvtr.deep.trgnet import run_trg
    from tests.conftest import synthetic

    d = windows.build(prepare(synthetic(days=50), CAP))
    cache = tmp_path / "cache.npz"
    runner.save_cache(d, cache)
    name, out = "trgnet-oracle-l0.01", tmp_path / "run"
    task = dict(dataset="syn", model=name, seed=0, cache=str(cache), out=str(out), weights=str(tmp_path / "w.pt"),
                tb=str(tmp_path / "tb"), device="cpu", threads=1, inputs=[], runs_per_gpu=2,
                train=dict(max_epochs=1, patience=1, limit_batches=2, batch_size=16))
    s = run_trg(task)
    test = np.load(out / runner.TEST_FILE)
    assert set(test.files) == {"row", "time", "forecast", "horizons", "branches", "risk", "gate", "branch"}
    val = np.load(out / "val_predictions.npz")
    assert {"target", "transition", "risk", "gate"} <= set(val.files)
    assert val["gate"].shape == (len(val["row"]), 3, 3) and np.isfinite(val["forecast"]).all()
    assert runner.run_status(out) == (True, "ok")
    assert s["lambda"] == 0.01 and s["oracle"] is True and s["branches"] == ["xlstm", "mamba", "timexer"]
    assert set(s["gate (validation)"]) == set(windows.HORIZON_NAMES)
