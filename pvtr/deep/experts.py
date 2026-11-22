"""The three expert forecasters: xLSTM, Mamba and TimeXer, as used both standalone and later as TRG-Net branches.

Each architecture is used as a sequence encoder over the same 24-h input window (pvtr/deep/windows.py). One head of
the same form follows every encoder: a linear layer from the encoder output plus the known-future vector (clear-sky
envelope and time of day at the three target times) to the three forecasts (direct multi-horizon). The original
output heads are not used, so all three models produce their forecasts the same way and differ only in the encoder.

Architecture code is third-party and unchanged apart from marked import fixes (pvtr/third_party/*/SOURCE.md):

* xLSTM  - official NX-AI block stack, mLSTM blocks with one sLSTM block, pure-PyTorch sLSTM backend.
* Mamba  - mamba.py (pure PyTorch, parallel scan); same computation as the official CUDA kernel.
* TimeXer - Time-Series-Library: power is the endogenous series (patched, with a global token); every other input
            column is an exogenous variate token. Its instance normalisation is off, because the inputs already have
            fixed physical scales and the replaced head could not undo it. In the paper this is 'the TimeXer encoder
            with the shared head', not the original full TimeXer model.

Sizes are set so that the three models have a similar number of parameters (about 110-130 thousand). The heads differ in
size because the encoder outputs do (TimeXer flattens 7 tokens of 64 values: 1,374 head parameters against 222 for the
others), which is under 1.5 % of any model.
"""
from types import SimpleNamespace

import torch
from torch import nn

from ..third_party.mambapy.mamba import Mamba, MambaConfig
from ..third_party.tsl.TimeXer import Model as _TimeXer
from ..third_party.xlstm import (FeedForwardConfig, mLSTMBlockConfig, mLSTMLayerConfig, sLSTMBlockConfig,
                                 sLSTMLayerConfig, xLSTMBlockStack, xLSTMBlockStackConfig)
from .windows import INPUT_STEPS


class Expert(nn.Module):
    """encode(x) -> (B, rep_dim); forward(x, z) -> (B, n_out)."""

    rep_dim: int

    def __init__(self, n_future: int, n_out: int):
        super().__init__()
        self.n_future, self.n_out = n_future, n_out

    def _make_head(self):
        self.head = nn.Linear(self.rep_dim + self.n_future, self.n_out)

    def encode(self, x: torch.Tensor) -> torch.Tensor:
        raise NotImplementedError

    def forward(self, x: torch.Tensor, z: torch.Tensor) -> torch.Tensor:
        return self.head(torch.cat([self.encode(x), z], dim=-1))


class XLSTMExpert(Expert):
    def __init__(self, n_inputs, n_future, n_out=3, d_model=64, num_blocks=4, num_heads=4, slstm_at=(1,)):
        super().__init__(n_future, n_out)
        self.inp = nn.Linear(n_inputs, d_model)
        cfg = xLSTMBlockStackConfig(
            mlstm_block=mLSTMBlockConfig(mlstm=mLSTMLayerConfig(conv1d_kernel_size=4, qkv_proj_blocksize=4,
                                                                num_heads=num_heads)),
            slstm_block=sLSTMBlockConfig(slstm=sLSTMLayerConfig(backend="vanilla", num_heads=num_heads,
                                                                conv1d_kernel_size=4,
                                                                bias_init="powerlaw_blockdependent"),
                                         feedforward=FeedForwardConfig(proj_factor=1.3, act_fn="gelu")),
            context_length=INPUT_STEPS, num_blocks=num_blocks, embedding_dim=d_model, slstm_at=list(slstm_at))
        self.stack = xLSTMBlockStack(cfg)  # ends with a layer norm (post_blocks_norm)
        self.rep_dim = d_model
        self._make_head()

    def encode(self, x):
        return self.stack(self.inp(x))[:, -1]


class MambaExpert(Expert):
    def __init__(self, n_inputs, n_future, n_out=3, d_model=64, n_layers=4, d_state=16):
        super().__init__(n_future, n_out)
        self.inp = nn.Linear(n_inputs, d_model)
        self.mamba = Mamba(MambaConfig(d_model=d_model, n_layers=n_layers, d_state=d_state))
        self.norm = nn.LayerNorm(d_model)  # mamba.py returns the residual stream without a final norm
        self.rep_dim = d_model
        self._make_head()

    def encode(self, x):
        return self.norm(self.mamba(self.inp(x))[:, -1])


class TimeXerExpert(Expert):
    def __init__(self, n_inputs, n_future, n_out=3, d_model=64, e_layers=2, n_heads=4, d_ff=128, patch_len=16,
                 dropout=0.1):
        super().__init__(n_future, n_out)
        cfg = SimpleNamespace(task_name="long_term_forecast", features="MS", seq_len=INPUT_STEPS, pred_len=1,
                              use_norm=False, patch_len=patch_len, enc_in=n_inputs, d_model=d_model, embed="timeF",
                              freq="t", dropout=dropout, factor=3, n_heads=n_heads, e_layers=e_layers, d_ff=d_ff,
                              activation="gelu")
        tx = _TimeXer(cfg)
        del tx.head  # replaced by the shared head
        self.tx = tx
        self.rep_dim = d_model * (INPUT_STEPS // patch_len + 1)
        self._make_head()

    def encode(self, x):
        # Same steps as TimeXer.forecast (features 'MS', no normalisation) up to its output head.
        en_embed, _ = self.tx.en_embedding(x[:, :, -1].unsqueeze(-1).permute(0, 2, 1))
        ex_embed = self.tx.ex_embedding(x[:, :, :-1], None)
        enc_out = self.tx.encoder(en_embed, ex_embed)  # (B, patches + 1, d_model)
        return enc_out.flatten(start_dim=1)


EXPERTS = {"xlstm": XLSTMExpert, "mamba": MambaExpert, "timexer": TimeXerExpert}


def all_models() -> dict:
    """Every trainable deep model: the three experts and the references (pvtr/deep/references.py)."""
    from .references import REFERENCES

    return {**EXPERTS, **REFERENCES}


def make_expert(name: str, n_inputs: int, n_future: int, n_out: int = 3) -> Expert:
    models = all_models()
    if name not in models:
        raise ValueError(f"unknown model {name!r}; choose from {list(models)}")
    return models[name](n_inputs, n_future, n_out)


def n_parameters(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)
