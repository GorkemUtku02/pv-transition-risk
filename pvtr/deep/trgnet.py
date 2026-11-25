"""TRG-Net (Transition-Risk-Gated Network), as fixed in decision 5 (docs/kararlar.md) before any TRG-Net result.

Parts, trained together from random initial weights (no weights are taken from the standalone runs):
* Branches: the three experts of pvtr/deep/experts.py (xLSTM, Mamba, TimeXer) at their standalone sizes, each with
  its own head of the shared form, so each gives one forecast per horizon (15 min, 1 h, 4 h). A two-branch version
  over one pair of experts has the same parts with two branches (run name trgnet-<a>+<b>-l<lambda>).
* Shared encoder: a one-layer GRU with 64 units over the same 96-step input window; its last state joined with the
  known-future vector is the encoder state e. The risk head and the gate share it; the branches do not use it.
* Risk head: e -> 64 -> 2 logits (GELU); p(t, h) = sigmoid, for 1 h and 4 h only (at 15 min the regime label
  overlaps the inputs).
* Gate, one per horizon: [e] at 15 min, [e, p(t, h)] at 1 h and 4 h -> 32 -> one logit per branch (GELU), softmax
  over the branches.
  The forecast is the weighted sum of the branch forecasts.
* Loss: mean MSE over the three horizons (pvtr.deep.train.masked_mse) + lambda * mean binary cross-entropy of the two
  risk outputs against y(t, h) where y is defined. No gradient is stopped: the forecast loss reaches the risk head
  through the gate, also when lambda = 0 (the no-BCE control).
* Oracle (not deployable, an upper bound): the gate gets the realized label y(t, h) where it is defined, p(t, h)
  where it is not. Only the Oracle ever passes y to the network; for every other run the forward pass does not take
  it (see TRGNet.forward).

Training mirrors pvtr.deep.train.fit (same optimiser, batches, gradient clipping, seeds, early stopping and deadline);
the only differences are the BCE term and the gate diagnostics in the history. Early stopping uses the validation
forecast loss alone (mean MSE over the three horizons, as for the experts), so runs with different lambda stop by the
same criterion. Run files are those of pvtr/deep/runner.py, with extra arrays in the npz files: risk (N, 2), gate
(N, 3 horizons, branches), branch forecasts (N, 3, branches) and the branch names; the test file still holds no
target or label (the Oracle's test forecasts are made with the test labels, so they are an upper bound only)."""
import copy
import json
import math
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn

from .. import config
from .experts import EXPERTS, n_parameters
from .train import Batches, TrainConfig, _figure, masked_mse, plot_day, scores, set_seed
from .trg_rules import BRANCHES, parse_name, planned_name
from .windows import HORIZON_NAMES

RISK_J = tuple(HORIZON_NAMES.index(h) for h in config.RISK_HORIZONS)  # (1, 2): 1 h and 4 h
COLLAPSE_WEIGHT, COLLAPSE_SHARE = 0.9, 0.5  # collapse: one branch has > 0.9 of the weight for > 50% of samples


class TRGNet(nn.Module):
    def __init__(self, n_inputs, n_future, n_out=3, oracle=False, branches=BRANCHES, enc_hidden=64, risk_hidden=64,
                 gate_hidden=32):
        super().__init__()
        self.oracle = bool(oracle)
        self.branch_names = tuple(branches)
        self.branches = nn.ModuleList([EXPERTS[b](n_inputs, n_future, n_out) for b in self.branch_names])
        self.encoder = nn.GRU(n_inputs, enc_hidden, batch_first=True)
        d = enc_hidden + n_future
        self.risk = nn.Sequential(nn.Linear(d, risk_hidden), nn.GELU(), nn.Linear(risk_hidden, len(RISK_J)))
        self.gates = nn.ModuleList([nn.Sequential(nn.Linear(d + (j in RISK_J), gate_hidden), nn.GELU(),
                                                  nn.Linear(gate_hidden, len(self.branch_names)))
                                    for j in range(n_out)])

    def forward(self, x, z, y_risk=None) -> dict:
        """x (B, 96, F), z (B, n_future); y_risk (B, 2) realized labels, used only by the Oracle (NaN = undefined).
        Returns forecast (B, H), risk logit and risk (B, 2), gate (B, H, branches), branch (B, H, branches)."""
        branch = torch.stack([b(x, z) for b in self.branches], dim=-1)
        _, h_n = self.encoder(x)
        e = torch.cat([h_n[-1], z], dim=-1)
        logit = self.risk(e)
        p = torch.sigmoid(logit)
        g_in = p
        if self.oracle:
            if y_risk is None:
                raise ValueError("the Oracle needs the realized labels y_risk")
            g_in = torch.where(torch.isfinite(y_risk), torch.nan_to_num(y_risk), p)
        weights = []
        for j, gate in enumerate(self.gates):
            inp = torch.cat([e, g_in[:, [RISK_J.index(j)]]], dim=-1) if j in RISK_J else e
            weights.append(torch.softmax(gate(inp), dim=-1))
        w = torch.stack(weights, dim=1)
        return {"forecast": (w * branch).sum(dim=-1), "risk logit": logit, "risk": p, "gate": w, "branch": branch}


def make_trgnet(name: str, n_inputs: int, n_future: int) -> TRGNet:
    spec = parse_name(name)
    return TRGNet(n_inputs, n_future, oracle=spec["oracle"], branches=spec["branches"])


def masked_bce(logit: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    """Mean over the risk horizons of the BCE where y is defined; a horizon with no label in the batch is left out;
    zero (with a gradient path) if no label is defined at all."""
    mask = torch.isfinite(y)
    loss = nn.functional.binary_cross_entropy_with_logits(logit, torch.nan_to_num(y), reduction="none")
    loss = torch.where(mask, loss, torch.zeros_like(loss))
    count = mask.sum(dim=0)
    per_h = loss.sum(dim=0) / count.clamp(min=1)
    return per_h[count > 0].mean() if (count > 0).any() else logit.sum() * 0.0


class TRGBatches(Batches):
    def __init__(self, data, device):
        super().__init__(data, device)
        self.risk_label = torch.as_tensor(data.transition[:, list(RISK_J)], device=device)

    def get_all(self, origins):
        x, z, y = self.get(origins)
        return x, z, y, self.risk_label[origins]


@torch.no_grad()
def predict(model: TRGNet, batches: TRGBatches, origins: np.ndarray, eval_batch: int = 256) -> dict:
    """{forecast (N, H), risk (N, 2), gate (N, H, branches), branch (N, H, branches)} as float32 numpy arrays."""
    model.eval()
    keys = ("forecast", "risk", "gate", "branch")
    out = {k: [] for k in keys}
    o = torch.as_tensor(origins, device=batches.device)
    for i in range(0, len(o), eval_batch):
        x, z, _, yr = batches.get_all(o[i:i + eval_batch])
        r = model(x, z, yr if model.oracle else None)
        for k in keys:
            out[k].append(r[k].float().cpu())
    n_h, n_b = len(HORIZON_NAMES), len(model.branch_names)
    empty = {"forecast": (0, n_h), "risk": (0, len(RISK_J)), "gate": (0, n_h, n_b), "branch": (0, n_h, n_b)}
    return {k: (torch.cat(out[k]).numpy() if out[k] else np.zeros(empty[k], dtype=np.float32)) for k in keys}


def gate_diagnostics(gate: np.ndarray, branches=BRANCHES) -> dict:
    """Per horizon: mean weight of each branch, mean entropy (nats; ln 3 = 1.099 is an even split), the share of
    samples where one branch has more than 0.9 of the weight, and whether the gate collapsed (one branch above 0.9 for
    more than half of the samples; model selection doc, gate diagnostics)."""
    out = {}
    if len(gate) == 0:
        return out
    for j, hn in enumerate(HORIZON_NAMES):
        w = gate[:, j, :].astype(float)
        ent = -(w * np.log(np.clip(w, 1e-12, None))).sum(axis=1)
        top = w.max(axis=1) > COLLAPSE_WEIGHT
        share = {b: float((top & (w.argmax(axis=1) == i)).mean()) for i, b in enumerate(branches)}
        out[hn] = {"mean weight": {b: float(w[:, i].mean()) for i, b in enumerate(branches)},
                   "mean entropy": float(ent.mean()), "share above 0.9": share,
                   "collapsed": any(v > COLLAPSE_SHARE for v in share.values())}
    return out


def risk_diagnostics(risk: np.ndarray, label: np.ndarray) -> dict:
    """ROC-AUC, PR-AUC, Brier score and positive rate of p(t, h) where the label is defined (diagnostic only; the
    paper's classifier scores come from the scoring step)."""
    from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

    out = {}
    for i, j in enumerate(RISK_J):
        y, p = label[:, i], risk[:, i]
        ok = np.isfinite(y)
        if ok.sum() == 0 or np.unique(y[ok]).size < 2:
            continue
        out[HORIZON_NAMES[j]] = {"ROC-AUC": float(roc_auc_score(y[ok], p[ok])),
                                 "PR-AUC": float(average_precision_score(y[ok], p[ok])),
                                 "Brier": float(brier_score_loss(y[ok], p[ok])), "positive rate": float(y[ok].mean()),
                                 "n": int(ok.sum())}
    return out


def fit(model: TRGNet, data, cfg: TrainConfig, device, lam: float, name: str = "trgnet", writer=None, log=print,
        deadline: float = None) -> dict:
    """pvtr.deep.train.fit with loss = masked MSE + lam * masked BCE; early stopping on the validation forecast loss."""
    set_seed(cfg.seed)
    model = model.to(device)
    batches = TRGBatches(data, device)
    tr_o, va_o = data.origins("train"), data.origins("val")
    if len(tr_o) == 0 or len(va_o) == 0:
        raise ValueError("no training or validation origins")
    va_label = data.transition[va_o][:, list(RISK_J)]
    opt = torch.optim.AdamW(model.parameters(), lr=cfg.lr, weight_decay=cfg.weight_decay)
    gen = torch.Generator().manual_seed(cfg.seed)
    day_rows = plot_day(data)
    cuda = torch.device(device).type == "cuda"
    if cuda:
        torch.cuda.reset_peak_memory_stats()
    best = {"loss": float("inf"), "epoch": 0, "state": None}
    history, epoch_seconds = [], []
    for epoch in range(1, cfg.max_epochs + 1):
        t0 = time.perf_counter()
        model.train()
        perm = torch.as_tensor(tr_o)[torch.randperm(len(tr_o), generator=gen)].to(device)
        tot_mse, tot_bce, nb = 0.0, 0.0, 0
        for i in range(0, len(perm), cfg.batch_size):
            x, z, y, yr = batches.get_all(perm[i:i + cfg.batch_size])
            r = model(x, z, yr if model.oracle else None)
            mse, bce = masked_mse(r["forecast"], y), masked_bce(r["risk logit"], yr)
            loss = mse + lam * bce
            opt.zero_grad(set_to_none=True)
            loss.backward()
            if cfg.grad_clip:
                torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.grad_clip)
            opt.step()
            tot_mse += float(mse.detach())
            tot_bce += float(bce.detach())
            nb += 1
            if cfg.limit_batches and nb >= cfg.limit_batches:
                break
        if cuda:
            torch.cuda.synchronize()
        train_seconds = time.perf_counter() - t0
        vp = predict(model, batches, va_o, cfg.eval_batch)
        val = scores(vp["forecast"], data, va_o)
        with torch.no_grad():
            val_bce = float(masked_bce(torch.logit(torch.as_tensor(vp["risk"]).clamp(1e-7, 1 - 1e-7)),
                                       torch.as_tensor(va_label)))
        gd = gate_diagnostics(vp["gate"], model.branch_names)
        epoch_seconds.append(time.perf_counter() - t0)
        improved = val["loss"] < best["loss"]
        if improved:
            best.update(loss=val["loss"], epoch=epoch, state=copy.deepcopy(model.state_dict()))
        row = {"epoch": epoch, "train loss": tot_mse / max(nb, 1), "train BCE": tot_bce / max(nb, 1),
               "val loss": val["loss"], "val BCE": val_bce, "train seconds": train_seconds,
               "epoch seconds": epoch_seconds[-1], **{f"val {k}": v for k, v in val.items() if k != "loss"}}
        for hn, g in gd.items():
            row[f"val gate entropy {hn}"] = g["mean entropy"]
            for b, v in g["mean weight"].items():
                row[f"val gate {b} {hn}"] = v
        history.append(row)
        mem = torch.cuda.max_memory_allocated() / 2**30 if cuda else 0.0
        left = (cfg.max_epochs - epoch) * float(np.mean(epoch_seconds))
        nr = " / ".join(f"{val.get(f'nRMSE {h}', float('nan')):.2f}" for h in HORIZON_NAMES)
        w4 = gd.get(HORIZON_NAMES[-1], {}).get("mean weight", {})
        log(f"[{name} seed {cfg.seed}] epoch {epoch:>3}/{cfg.max_epochs}  train {row['train loss']:.5f}  "
            f"val {val['loss']:.5f}{' *' if improved else '  '} best@{best['epoch']}  val BCE {val_bce:.3f}  "
            f"val nRMSE % 15m/1h/4h {nr}  gate 4h " + "/".join(f"{v:.2f}" for v in w4.values()) +
            f"  {epoch_seconds[-1]:.1f}s/epoch  at most {left / 60:.1f} min left  GPU {mem:.2f} GB")
        if writer is not None:
            writer.add_scalar("loss/train", row["train loss"], epoch)
            writer.add_scalar("loss/validation", val["loss"], epoch)
            writer.add_scalar("risk BCE/train", row["train BCE"], epoch)
            writer.add_scalar("risk BCE/validation", val_bce, epoch)
            for h in HORIZON_NAMES:
                writer.add_scalar(f"validation nRMSE %/{h} all daytime", val.get(f"nRMSE {h}", float("nan")), epoch)
                writer.add_scalar(f"validation nRMSE %/{h} transition windows",
                                  val.get(f"nRMSE transition {h}", float("nan")), epoch)
                for b, v in gd.get(h, {}).get("mean weight", {}).items():
                    writer.add_scalar(f"gate weight {h}/{b}", v, epoch)
            writer.add_scalar("time/seconds per epoch", epoch_seconds[-1], epoch)
            if len(day_rows) and (epoch == 1 or epoch % cfg.plot_every == 0 or improved):
                pred = predict(model, batches, day_rows, cfg.eval_batch)["forecast"]
                writer.add_figure("validation day", _figure(data, day_rows, pred, f"{name}, epoch {epoch}"), epoch)
            writer.flush()
        if deadline is not None and time.time() > deadline:
            raise TimeoutError(f"{name}: session time budget used up after epoch {epoch}; run discarded")
        if epoch - best["epoch"] >= cfg.patience:
            log(f"[{name} seed {cfg.seed}] early stop: no improvement for {cfg.patience} epochs; best epoch "
                f"{best['epoch']}")
            break
    return {"state": best["state"], "best epoch": best["epoch"], "best val loss": best["loss"], "history": history,
            "epochs run": len(history), "mean epoch seconds": float(np.mean(epoch_seconds)),
            "peak GPU GB": (torch.cuda.max_memory_allocated() / 2**30) if cuda else None}


def run_trg(task: dict) -> dict:
    """pvtr.deep.runner.run_one for a TRG-Net run (task['model'] is a name from pvtr.deep.trg_rules). Same task keys,
    same files and record, so pvtr.deep.runner.run_status and the import and scoring scripts treat it like any run."""
    import pandas as pd

    from ..provenance import sha256_file, write_manifest
    from .runner import RUN_FILES, TEST_FILE, _write_atomic, data_fingerprint, load_cache

    spec = planned_name(task["model"])
    torch.set_num_threads(int(task.get("threads", 1)))
    device = task["device"]
    if device.startswith("cuda"):
        torch.cuda.set_device(torch.device(device))
    out = Path(task["out"])
    out.mkdir(parents=True, exist_ok=True)
    name = f"{task['dataset']}/{task['model']}/seed{task['seed']}"
    log_file = open(out / "train.log", "w", encoding="utf-8")

    def log(msg):
        line = f"[{time.strftime('%H:%M:%S')}] {msg}"
        print(line, flush=True)
        log_file.write(line + "\n")
        log_file.flush()

    data = load_cache(task["cache"])
    cfg = TrainConfig(**{**task.get("train", {}), "seed": int(task["seed"])})
    set_seed(cfg.seed)  # initial weights depend on the seed only
    model = make_trgnet(task["model"], n_inputs=data.frame.shape[1], n_future=data.future.shape[1])
    writer = None
    try:
        from torch.utils.tensorboard import SummaryWriter

        writer = SummaryWriter(str(task["tb"]))
    except ImportError:
        log("tensorboard not installed: no live charts")
    t0 = time.perf_counter()
    res = fit(model, data, cfg, device, spec["lambda"], name=name, writer=writer, log=log,
              deadline=task.get("deadline"))
    if writer is not None:
        writer.close()
    model.load_state_dict(res["state"])
    Path(task["weights"]).parent.mkdir(parents=True, exist_ok=True)
    torch.save(res["state"], task["weights"])

    batches = TRGBatches(data, device)
    val_scores, diag = {}, {}
    for split in ("val", "test"):
        o = data.origins(split)
        p = predict(model, batches, o, cfg.eval_batch)
        arrays = dict(row=o, time=data.index.asi8[o], horizons=np.array(HORIZON_NAMES),
                      branches=np.array(model.branch_names), **p)
        if split == "val":
            np.savez_compressed(out / "val_predictions.npz", target=data.target[o], transition=data.transition[o],
                                **arrays)
            val_scores = scores(p["forecast"], data, o)
            diag = {"gate (validation)": gate_diagnostics(p["gate"], model.branch_names),
                    "risk head (validation)": risk_diagnostics(p["risk"], data.transition[o][:, list(RISK_J)])}
        else:
            np.savez_compressed(out / TEST_FILE, **arrays)  # forecasts only; not scored here
    hist = pd.DataFrame(res["history"])
    hist.to_csv(out / "history.csv", index=False)
    secs = hist["epoch seconds"].to_numpy()
    gpu = torch.cuda.get_device_name(torch.device(device)) if device.startswith("cuda") else "none (CPU)"
    summary = {"dataset": task["dataset"], "model": task["model"], "seed": int(task["seed"]),
               "lambda": spec["lambda"], "oracle": spec["oracle"], "branches": list(model.branch_names),
               "parameters": n_parameters(model), "best epoch": res["best epoch"], "epochs run": res["epochs run"],
               "best validation loss": res["best val loss"],
               "validation": {k: round(v, 4) for k, v in val_scores.items()}, **diag,
               "epoch seconds": {"median": float(np.median(secs)), "p10": float(np.percentile(secs, 10)),
                                 "p90": float(np.percentile(secs, 90)), "first": float(secs[0])},
               "wall seconds": round(time.perf_counter() - t0, 1), "device": device, "gpu": gpu,
               "runs sharing the GPU": int(task.get("runs_per_gpu", 1)), "peak GPU GB": res["peak GPU GB"],
               "train config": cfg.as_dict(), "data sha256": data_fingerprint(data),
               "files": {f: sha256_file(out / f) for f in RUN_FILES}}
    _write_atomic(out / "summary.json", json.dumps(summary, indent=2) + "\n")
    inputs = [tuple(i) for i in task.get("inputs", [])]
    write_manifest(out / "summary.json", inputs, {"run": name, "device": device, "gpu": gpu,
                                                  "threads": task.get("threads", 1),
                                                  "runs sharing the GPU": int(task.get("runs_per_gpu", 1)),
                                                  "data sha256": summary["data sha256"]})
    log(f"done: best epoch {res['best epoch']}, validation " +
        ", ".join(f"{k} {v:.2f}" for k, v in val_scores.items() if k != "loss") +
        (", gate collapsed at " + ", ".join(h for h, g in diag["gate (validation)"].items() if g["collapsed"])
         if any(g["collapsed"] for g in diag["gate (validation)"].values()) else ""))
    log_file.close()
    return summary
