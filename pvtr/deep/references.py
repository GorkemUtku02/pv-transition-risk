"""Reference forecasters, standalone only (not TRG-Net branches). Same input window, same targets, same training loop
and the same form of head as the experts (pvtr/deep/experts.py): an encoder followed by one linear layer from the
encoder output plus the known-future vector to the three horizons. In the paper each is named after its encoder.

* PatchTST     - Time-Series-Library encoder over the power series only: PatchTST is channel-independent by design,
                 so each channel's forecast uses that channel's history alone. Patches of 16 steps, stride 8.
* iTransformer - Time-Series-Library: every input column becomes one variate token; the power token after the encoder
                 is the representation (weather reaches it through attention between variate tokens).
* DLinear      - Time-Series-Library: trend/remainder split of the power series and two linear maps to the next 16
                 steps; those 16 values go into the shared head. Power history only, as in DLinear's design.
* CNN-BiLSTM-Attention - our own reference implementation, not a reproduction of one paper: two 1-D convolutions
                 and a bidirectional LSTM, the CNN-BiLSTM hybrid of Nadour et al. 2026 (Energy Reports, DOI
                 10.1016/j.egyr.2026.109119), followed by additive attention over time steps, which is our choice.
                 Sizes are ours.
* TCN-BiLSTM   - the network part of Zhang M. et al. 2024 (Applied Energy 375, 124085, DOI
                 10.1016/j.apenergy.2024.124085; DKASC data): residual units of two (dilated causal convolution,
                 weight normalisation, ReLU, dropout) with a 1x1 convolution shortcut (their Fig. 3), then a
                 bidirectional LSTM. Not taken over: their ICEEMDAN decomposition and similar-day clustering, their
                 fully connected output layers (the shared head instead) and their sizes.

The Time-Series-Library models run without their instance normalisation, as TimeXer does (inputs have fixed
physical scales; the shared head could not undo it). Third-party code: pvtr/third_party/tsl (SOURCE.md).
"""
from types import SimpleNamespace

import torch
from torch import nn

from ..third_party.tsl.DLinear import Model as _DLinear
from ..third_party.tsl.iTransformer import Model as _ITransformer
from ..third_party.tsl.PatchTST import Model as _PatchTST
from .experts import Expert
from .windows import INPUT_STEPS


def _tsl_config(n_inputs, **kw):
    base = dict(task_name="long_term_forecast", features="MS", seq_len=INPUT_STEPS, pred_len=16, enc_in=n_inputs,
                d_model=64, n_heads=4, e_layers=2, d_ff=128, dropout=0.1, factor=3, activation="gelu",
                embed="timeF", freq="t", moving_avg=25)
    base.update(kw)
    return SimpleNamespace(**base)


class PatchTSTRef(Expert):
    def __init__(self, n_inputs, n_future, n_out=3, patch_len=16, stride=8):
        super().__init__(n_future, n_out)
        m = _PatchTST(_tsl_config(1), patch_len=patch_len, stride=stride)
        del m.head  # replaced by the shared head
        self.m = m
        self.rep_dim = 64 * int((INPUT_STEPS - patch_len) / stride + 2)
        self._make_head()

    def encode(self, x):
        # Same steps as PatchTST.forecast (no normalisation) on the power column, up to its output head.
        enc, _ = self.m.patch_embedding(x[:, :, -1:].permute(0, 2, 1))  # (B * 1, patches, d_model)
        enc, _ = self.m.encoder(enc)
        return enc.flatten(start_dim=1)


class ITransformerRef(Expert):
    def __init__(self, n_inputs, n_future, n_out=3):
        super().__init__(n_future, n_out)
        m = _ITransformer(_tsl_config(n_inputs))
        del m.projection  # replaced by the shared head
        self.m = m
        self.rep_dim = 64
        self._make_head()

    def encode(self, x):
        # Same steps as iTransformer.forecast (no normalisation): one token per input column; keep the power token.
        enc = self.m.enc_embedding(x, None)  # (B, n_inputs, d_model)
        enc, _ = self.m.encoder(enc, attn_mask=None)
        return enc[:, -1]


class DLinearRef(Expert):
    def __init__(self, n_inputs, n_future, n_out=3):
        super().__init__(n_future, n_out)
        self.m = _DLinear(_tsl_config(1))
        self.rep_dim = 16
        self._make_head()

    def encode(self, x):
        return self.m.encoder(x[:, :, -1:])[:, :, 0]  # DLinear's 16-step forecast of power from its own history


class CNNBiLSTMAttention(Expert):
    def __init__(self, n_inputs, n_future, n_out=3, channels=32, hidden=32):
        super().__init__(n_future, n_out)
        self.conv = nn.Sequential(nn.Conv1d(n_inputs, channels, 3, padding=1), nn.ReLU(),
                                  nn.Conv1d(channels, channels, 3, padding=1), nn.ReLU())
        self.lstm = nn.LSTM(channels, hidden, batch_first=True, bidirectional=True)
        self.score = nn.Sequential(nn.Linear(2 * hidden, hidden), nn.Tanh(), nn.Linear(hidden, 1))
        self.rep_dim = 2 * hidden
        self._make_head()

    def encode(self, x):
        h, _ = self.lstm(self.conv(x.transpose(1, 2)).transpose(1, 2))  # (B, T, 2 * hidden)
        w = torch.softmax(self.score(h), dim=1)  # attention weights over time
        return (w * h).sum(dim=1)


class _CausalBlock(nn.Module):
    """Residual unit of Zhang M. et al. 2024, Fig. 3: two (dilated causal convolution, weight normalisation, ReLU,
    dropout) and a 1x1 convolution shortcut, added. The TCN itself is Bai et al. 2018."""

    def __init__(self, c_in, c_out, kernel, dilation, dropout=0.1):
        super().__init__()
        wn = nn.utils.parametrizations.weight_norm
        self.pad = (kernel - 1) * dilation
        self.c1 = wn(nn.Conv1d(c_in, c_out, kernel, dilation=dilation))
        self.c2 = wn(nn.Conv1d(c_out, c_out, kernel, dilation=dilation))
        self.drop = nn.Dropout(dropout)
        self.skip = nn.Conv1d(c_in, c_out, 1)

    def forward(self, x):  # x: (B, C, T); left padding keeps every output causal
        y = self.drop(torch.relu(self.c1(nn.functional.pad(x, (self.pad, 0)))))
        y = self.drop(torch.relu(self.c2(nn.functional.pad(y, (self.pad, 0)))))
        return y + self.skip(x)


class TCNBiLSTM(Expert):
    def __init__(self, n_inputs, n_future, n_out=3, channels=32, hidden=32, kernel=3, dilations=(1, 2, 4, 8)):
        super().__init__(n_future, n_out)
        blocks, c = [], n_inputs
        for d in dilations:
            blocks.append(_CausalBlock(c, channels, kernel, d))
            c = channels
        self.tcn = nn.Sequential(*blocks)
        self.lstm = nn.LSTM(channels, hidden, batch_first=True, bidirectional=True)
        self.rep_dim = 2 * hidden
        self._make_head()

    def encode(self, x):
        h, _ = self.lstm(self.tcn(x.transpose(1, 2)).transpose(1, 2))
        return h[:, -1]


REFERENCES = {"patchtst": PatchTSTRef, "itransformer": ITransformerRef, "dlinear": DLinearRef,
              "cnn_bilstm_att": CNNBiLSTMAttention, "tcn_bilstm": TCNBiLSTM}
