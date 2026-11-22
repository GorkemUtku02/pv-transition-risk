"""Training loop shared by every deep model.

* Loss: mean over the three horizons (equal weights) of the MSE on usable targets; a horizon with no usable target in
  a batch is left out of that batch's mean.
* Early stopping on the same loss on the validation split; the weights of the best validation epoch are kept.
  The test split is never touched here.
* Progress is printed once per epoch and, if a TensorBoard writer is given, logged as charts: losses, validation nRMSE
  per horizon, validation nRMSE inside transition windows, and every few epochs a plot of one fixed validation day.
"""
import copy
import math
import os
import random
import time
from dataclasses import asdict, dataclass

import numpy as np
import torch

from .windows import HORIZON_NAMES, WindowData, window_offsets


@dataclass
class TrainConfig:
    max_epochs: int = 60
    patience: int = 8
    batch_size: int = 128  # Mamba in pure PyTorch keeps (batch x 128 x 128 x 16) states per layer; 256 nears 6 GB
    lr: float = 1e-3
    weight_decay: float = 1e-4
    grad_clip: float = 1.0
    seed: int = 0
    eval_batch: int = 256
    plot_every: int = 5
    limit_batches: int = 0  # >0 only for quick smoke tests: stop each epoch after this many batches

    def as_dict(self):
        return asdict(self)


def set_seed(seed: int) -> None:
    """Same seed -> same initial weights and batch order. GPU kernels can still differ in the last digits."""
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = False
    torch.use_deterministic_algorithms(True, warn_only=True)


def masked_mse(pred: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    mask = torch.isfinite(y)
    err = torch.where(mask, pred - torch.nan_to_num(y), torch.zeros_like(pred)) ** 2
    count = mask.sum(dim=0)
    per_h = err.sum(dim=0) / count.clamp(min=1)
    return per_h[count > 0].mean()


class Batches:
    """Holds the full time axis on the device and cuts input windows by index, so no DataLoader is needed."""

    def __init__(self, data: WindowData, device):
        self.data = data
        self.device = device
        self.frame = torch.as_tensor(data.frame, device=device)
        self.future = torch.as_tensor(data.future, device=device)
        self.target = torch.as_tensor(data.target, device=device)
        self.offsets = torch.as_tensor(window_offsets(), device=device)

    def get(self, origins: torch.Tensor):
        rows = origins[:, None] + self.offsets[None, :]
        return self.frame[rows], self.future[origins], self.target[origins]


@torch.no_grad()
def predict(model, batches: Batches, origins: np.ndarray, eval_batch: int = 256) -> np.ndarray:
    """Forecasts (N, H) in per unit for the given origin rows."""
    model.eval()
    out = []
    o = torch.as_tensor(origins, device=batches.device)
    for i in range(0, len(o), eval_batch):
        x, z, _ = batches.get(o[i:i + eval_batch])
        out.append(model(x, z).float().cpu())
    return torch.cat(out).numpy() if out else np.zeros((0, len(HORIZON_NAMES)), dtype=np.float32)


def scores(pred: np.ndarray, data: WindowData, origins: np.ndarray) -> dict:
    """Loss and nRMSE (% of capacity) per horizon, overall and inside transition windows."""
    y, tr = data.target[origins], data.transition[origins]
    out, per_h = {}, []
    for j, name in enumerate(HORIZON_NAMES):
        ok = np.isfinite(y[:, j])
        if ok.any():
            mse = float(np.mean((pred[ok, j] - y[ok, j]) ** 2))
            per_h.append(mse)
            out[f"nRMSE {name}"] = 100 * math.sqrt(mse)
        t = ok & (tr[:, j] == 1)
        if t.any():
            out[f"nRMSE transition {name}"] = 100 * math.sqrt(float(np.mean((pred[t, j] - y[t, j]) ** 2)))
    out["loss"] = float(np.mean(per_h)) if per_h else float("nan")
    return out


def plot_day(data: WindowData) -> np.ndarray:
    """Origins of one fixed validation day: the one whose daytime clear-sky index varies most (chosen from the
    inputs only, so it is the same day for every model and run)."""
    val = data.split == "val"
    k = data.frame[:, data.columns.index("k")]
    day = data.frame[:, data.columns.index("day")] > 0
    dates = data.index.normalize()
    best, best_std = None, -1.0
    for d in np.unique(dates[val]):
        m = val & day & (dates == d)
        if m.sum() >= 16:
            s = float(np.std(k[m]))
            if s > best_std:
                best, best_std = d, s
    if best is None:
        return np.zeros(0, dtype=int)
    rows = np.flatnonzero(val & (dates == best))
    return rows[rows >= len(window_offsets()) - 1]


def _figure(data: WindowData, rows: np.ndarray, pred: np.ndarray, title: str):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from .windows import HORIZON_STEPS

    t = data.index[rows]
    actual = data.frame[rows, data.columns.index("p")]
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.plot(t, actual, color="black", lw=1.6, label="measured power")
    for j, (name, h) in enumerate(zip(HORIZON_NAMES, HORIZON_STEPS)):
        if j == 0:
            continue
        shifted = data.index[np.minimum(rows + h, len(data.index) - 1)]
        ax.plot(shifted, pred[:, j], lw=1.2, label=f"forecast made {name} earlier")
    ax.set_ylabel("power / capacity")
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=8, loc="upper left")
    fig.autofmt_xdate()
    fig.tight_layout()
    return fig


def fit(model, data: WindowData, cfg: TrainConfig, device, name: str = "model", writer=None, log=print,
        deadline: float = None) -> dict:
    """Train with early stopping on validation. Returns the best weights, the history and timing.
    Call set_seed(cfg.seed) before building the model, so that its initial weights depend on the seed only.
    deadline: a time.time() value; if an epoch ends after it, TimeoutError is raised and nothing is kept, so the run
    is repeated in full later (used to end a time-limited session cleanly)."""
    set_seed(cfg.seed)
    model = model.to(device)
    batches = Batches(data, device)
    tr_o, va_o = data.origins("train"), data.origins("val")
    if len(tr_o) == 0 or len(va_o) == 0:
        raise ValueError("no training or validation origins")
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
        total, nb = 0.0, 0
        for i in range(0, len(perm), cfg.batch_size):
            x, z, y = batches.get(perm[i:i + cfg.batch_size])
            loss = masked_mse(model(x, z), y)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            if cfg.grad_clip:
                torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.grad_clip)
            opt.step()
            total += float(loss.detach())
            nb += 1
            if cfg.limit_batches and nb >= cfg.limit_batches:
                break
        if cuda:
            torch.cuda.synchronize()
        train_seconds = time.perf_counter() - t0
        val_pred = predict(model, batches, va_o, cfg.eval_batch)
        val = scores(val_pred, data, va_o)
        epoch_seconds.append(time.perf_counter() - t0)
        improved = val["loss"] < best["loss"]
        if improved:
            best.update(loss=val["loss"], epoch=epoch, state=copy.deepcopy(model.state_dict()))
        row = {"epoch": epoch, "train loss": total / max(nb, 1), "val loss": val["loss"],
               "train seconds": train_seconds, "epoch seconds": epoch_seconds[-1], **{f"val {k}": v for k, v in
                                                                                       val.items() if k != "loss"}}
        history.append(row)
        mem = torch.cuda.max_memory_allocated() / 2**30 if cuda else 0.0
        left = (cfg.max_epochs - epoch) * float(np.mean(epoch_seconds))
        nr = " / ".join(f"{val.get(f'nRMSE {h}', float('nan')):.2f}" for h in HORIZON_NAMES)
        log(f"[{name} seed {cfg.seed}] epoch {epoch:>3}/{cfg.max_epochs}  train {row['train loss']:.5f}  "
            f"val {val['loss']:.5f}{' *' if improved else '  '} best@{best['epoch']}  "
            f"val nRMSE % 15m/1h/4h {nr}  {epoch_seconds[-1]:.1f}s/epoch  at most {left / 60:.1f} min left  "
            f"GPU {mem:.2f} GB")
        if writer is not None:
            # One run per model: the same tag in several runs is drawn as one chart, so models can be compared.
            writer.add_scalar("loss/train", row["train loss"], epoch)
            writer.add_scalar("loss/validation", val["loss"], epoch)
            for h in HORIZON_NAMES:
                writer.add_scalar(f"validation nRMSE %/{h} all daytime", val.get(f"nRMSE {h}", float("nan")), epoch)
                writer.add_scalar(f"validation nRMSE %/{h} transition windows",
                                  val.get(f"nRMSE transition {h}", float("nan")), epoch)
            writer.add_scalar("time/seconds per epoch", epoch_seconds[-1], epoch)
            if len(day_rows) and (epoch == 1 or epoch % cfg.plot_every == 0 or improved):
                pred = predict(model, batches, day_rows, cfg.eval_batch)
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
