"""Temporal Fusion Transformer (TFT) — PyTorch iskelet.

Mimari bileşenler:
    GatedLinearUnit (GLU)
    GatedResidualNetwork (GRN)
    VariableSelectionNetwork (VSN)
    TemporalFusionTransformer (ana model)

Referans: Lim et al. (2021) "Temporal Fusion Transformers for Interpretable
Multi-horizon Time Series Forecasting"
https://arxiv.org/abs/1912.09363
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


# ─────────────────────────────────────────────
# Temel bileşenler
# ─────────────────────────────────────────────

class GLU(nn.Module):
    """Gated Linear Unit: σ(Wx + b) ⊙ (Vx + c)."""

    def __init__(self, input_dim: int) -> None:
        super().__init__()
        self.linear = nn.Linear(input_dim, input_dim * 2)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out = self.linear(x)
        a, b = out.chunk(2, dim=-1)
        return a * torch.sigmoid(b)


class GatedResidualNetwork(nn.Module):
    """GRN: ELU aktivasyonlu iki doğrusal katman + GLU + Layer Norm + artık bağlantı.

    Args:
        input_dim:   Giriş boyutu.
        hidden_dim:  Gizli katman boyutu.
        output_dim:  Çıkış boyutu (input_dim ≠ output_dim ise projeksiyon eklenir).
        dropout:     Dropout oranı.
        context_dim: Opsiyonel bağlam vektörü boyutu.
    """

    def __init__(
        self,
        input_dim: int,
        hidden_dim: int,
        output_dim: int,
        dropout: float = 0.1,
        context_dim: int | None = None,
    ) -> None:
        super().__init__()
        self.fc1 = nn.Linear(input_dim, hidden_dim)
        self.fc2 = nn.Linear(hidden_dim, output_dim)
        self.context_proj = nn.Linear(context_dim, hidden_dim, bias=False) if context_dim else None
        self.glu  = GLU(output_dim)
        self.norm = nn.LayerNorm(output_dim)
        self.skip = nn.Linear(input_dim, output_dim) if input_dim != output_dim else nn.Identity()
        self.dropout = nn.Dropout(dropout)

    def forward(
        self,
        x: torch.Tensor,
        context: torch.Tensor | None = None,
    ) -> torch.Tensor:
        residual = self.skip(x)
        h = self.fc1(x)
        if context is not None and self.context_proj is not None:
            h = h + self.context_proj(context)
        h = F.elu(h)
        h = self.fc2(h)
        h = self.dropout(h)
        h = self.glu(h)
        return self.norm(h + residual)


class VariableSelectionNetwork(nn.Module):
    """VSN: Her özellik için GRN + Softmax ile değişken önem ağırlıkları.

    Args:
        input_dim:    Her bir özelliğin boyutu.
        n_vars:       Özellik (değişken) sayısı.
        hidden_dim:   GRN gizli boyutu.
        dropout:      Dropout oranı.
        context_dim:  Bağlam vektörü boyutu.
    """

    def __init__(
        self,
        input_dim: int,
        n_vars: int,
        hidden_dim: int,
        dropout: float = 0.1,
        context_dim: int | None = None,
    ) -> None:
        super().__init__()
        self.n_vars = n_vars
        self.var_grns = nn.ModuleList([
            GatedResidualNetwork(input_dim, hidden_dim, hidden_dim, dropout)
            for _ in range(n_vars)
        ])
        self.selection_grn = GatedResidualNetwork(
            input_dim * n_vars, hidden_dim, n_vars, dropout, context_dim=context_dim
        )

    def forward(
        self,
        x: torch.Tensor,
        context: torch.Tensor | None = None,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """
        Args:
            x:       [batch, seq, n_vars * input_dim] veya [batch, n_vars * input_dim]
            context: Bağlam vektörü

        Returns:
            combined:    Seçim ağırlıklı birleşik özellik [batch, (seq,) hidden_dim]
            weights:     Softmax önem ağırlıkları [batch, (seq,) n_vars]
        """
        per_var = [grn(x[..., i * x.shape[-1] // self.n_vars : (i + 1) * x.shape[-1] // self.n_vars])
                   for i, grn in enumerate(self.var_grns)]
        var_stack = torch.stack(per_var, dim=-2)           # [..., n_vars, hidden_dim]

        weights = self.selection_grn(x, context)           # [..., n_vars]
        weights = torch.softmax(weights, dim=-1).unsqueeze(-1)  # [..., n_vars, 1]

        combined = (var_stack * weights).sum(dim=-2)        # [..., hidden_dim]
        return combined, weights.squeeze(-1)


# ─────────────────────────────────────────────
# Ana model
# ─────────────────────────────────────────────

class TemporalFusionTransformer(nn.Module):
    """TFT: VSN → Encoder LSTM → Multi-Head Attention → GRN → Quantile Head.

    Args:
        n_features:   Girdi özellik sayısı.
        d_model:      Dahili temsil boyutu.
        n_heads:      Multi-head attention baş sayısı.
        n_lstm_layers: LSTM katman sayısı.
        lookback:     Geri bakış penceresi (adım sayısı).
        horizon:      Tahmin ufku (adım sayısı).
        quantiles:    Tahmin edilecek quantile listesi.
        dropout:      Dropout oranı.
    """

    def __init__(
        self,
        n_features: int,
        d_model: int = 64,
        n_heads: int = 4,
        n_lstm_layers: int = 2,
        lookback: int = 96,
        horizon: int = 4,
        quantiles: list[float] | None = None,
        dropout: float = 0.1,
    ) -> None:
        super().__init__()
        if quantiles is None:
            quantiles = [0.1, 0.5, 0.9]
        self.quantiles = quantiles
        self.n_quantiles = len(quantiles)
        self.horizon = horizon

        self.input_proj = nn.Linear(n_features, d_model)

        self.vsn = VariableSelectionNetwork(
            input_dim=d_model,
            n_vars=n_features,
            hidden_dim=d_model,
            dropout=dropout,
        )

        self.encoder = nn.LSTM(
            input_size=d_model,
            hidden_size=d_model,
            num_layers=n_lstm_layers,
            batch_first=True,
            dropout=dropout if n_lstm_layers > 1 else 0.0,
        )

        self.attn = nn.MultiheadAttention(
            embed_dim=d_model,
            num_heads=n_heads,
            dropout=dropout,
            batch_first=True,
        )
        self.attn_norm = nn.LayerNorm(d_model)

        self.decoder_grn = GatedResidualNetwork(d_model, d_model, d_model, dropout)
        self.decoder_norm = nn.LayerNorm(d_model)

        # Quantile çıkış başlığı: son time adımından horizon × n_quantiles tahmin
        self.quantile_head = nn.Linear(d_model, horizon * self.n_quantiles)

        self._attn_weights: torch.Tensor | None = None  # XAI için kayıt

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: [batch, lookback, n_features]

        Returns:
            out: [batch, horizon, n_quantiles]
        """
        batch, seq, n_feat = x.shape

        # Projeksiyon: [batch, seq, d_model]
        x_proj = self.input_proj(x)

        # VSN: [batch, seq, d_model]
        x_flat = x_proj.reshape(batch * seq, -1)
        vsn_out, _ = self.vsn(x_flat)
        vsn_out = vsn_out.reshape(batch, seq, -1)

        # LSTM encoder
        enc_out, _ = self.encoder(vsn_out)  # [batch, seq, d_model]

        # Multi-Head Attention + residual
        attn_out, attn_weights = self.attn(enc_out, enc_out, enc_out)
        self._attn_weights = attn_weights.detach()  # XAI hook
        attn_out = self.attn_norm(attn_out + enc_out)

        # GRN decoder
        dec_out = self.decoder_grn(attn_out)
        dec_out = self.decoder_norm(dec_out + attn_out)

        # Son zaman adımından tahmin
        last = dec_out[:, -1, :]  # [batch, d_model]
        out  = self.quantile_head(last)  # [batch, horizon * n_quantiles]
        return out.reshape(batch, self.horizon, self.n_quantiles)
