"""Model açıklanabilirliği (XAI).

ADR-005 sırasına göre:
    1. TFT native VSN Variable Importance   — ücretsiz, güvenilir
    2. Attention weight heatmap             — zaman adımı bazlı yorum
    3. SHAP GradientExplainer               — global feature importance
    4. SHAP Waterfall / Force plots         — lokal tez figürleri

Kullanım:
    model = CNNTFTHybrid(...)
    # ... eğitim ...

    # 1. VSN importance (son anahtar `cnn_local`: CNN özelliğinin payı)
    imp = vsn_variable_importance(model, feature_names, x_sample)

    # 2. Attention heatmap
    fig = plot_attention_heatmap(model, x_sample, feature_names)

    # 3-4. SHAP (Colab ortamında, shap kurulu ise)
    explainer, shap_vals = compute_shap_values(model, X_background, X_test)
    plot_shap_summary(shap_vals, feature_names)
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import matplotlib.pyplot as plt
import numpy as np
import torch

if TYPE_CHECKING:
    from pecan_forecasting.models.hybrid import CNNTFTHybrid

PROJECT_ROOT  = Path(__file__).resolve().parents[2]
FIGURES_DIR   = PROJECT_ROOT / "reports" / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


# ─────────────────────────────────────────────
# 1. TFT Native VSN Variable Importance
# ─────────────────────────────────────────────

def vsn_variable_importance(
    model: "CNNTFTHybrid",
    feature_names: list[str],
    x_sample: torch.Tensor,
    device: str = "cpu",
) -> dict[str, float]:
    """VSN softmax ağırlıklarından değişken önem skorlarını çıkarır.

    Ağırlıklar [batch, seq, n_vars] şeklindedir; önem, batch ve zaman adımları üzerinden ortalamadır.
    Hibritte n_vars = n_features + 1 ve son sütun CNN özelliğidir (ADR-004 notu); payı
    `cnn_local` adıyla raporlanır.

    Args:
        model:         Eğitilmiş CNNTFTHybrid modeli.
        feature_names: Özellik isim listesi (n_features uzunluğunda).
        x_sample:      Örnek girdi tensörü [batch, lookback, n_features].
        device:        Hesaplama cihazı.

    Returns:
        Özellik ismi (+ `cnn_local`) → ortalama önem skoru sözlüğü (toplamı 1.0; her satır softmax).
    """
    model.eval()
    x_sample = x_sample.to(device)

    # VSN ağırlıklarını forward hook ile çek
    vsn_weights: list[torch.Tensor] = []

    def hook(module, inp, out):
        if isinstance(out, tuple):
            _, weights = out
            vsn_weights.append(weights.detach().cpu())

    handle = model.tft.vsn.register_forward_hook(hook)

    with torch.no_grad():
        model(x_sample)

    handle.remove()

    if not vsn_weights:
        raise RuntimeError("VSN forward hook boş döndü; model mimarisi kontrol edilmeli.")

    weights = vsn_weights[0]                                        # [batch, seq, n_vars]
    weights_mean = weights.reshape(-1, weights.shape[-1]).mean(dim=0)  # [n_vars]

    names = list(feature_names)
    if len(weights_mean) == len(names) + 1:
        names.append("cnn_local")
    if len(weights_mean) != len(names):
        raise ValueError(f"VSN {len(weights_mean)} değişken veriyor, {len(names)} isim verildi.")

    return dict(zip(names, weights_mean.numpy().tolist()))


def plot_vsn_importance(
    importance: dict[str, float],
    save: bool = True,
    filename: str = "vsn_importance.png",
) -> plt.Figure:
    """VSN değişken önemlerini bar grafik olarak çizer."""
    names  = list(importance.keys())
    scores = list(importance.values())
    sorted_idx = np.argsort(scores)[::-1]

    fig, ax = plt.subplots(figsize=(10, max(4, len(names) * 0.35)))
    ax.barh([names[i] for i in sorted_idx[::-1]], [scores[i] for i in sorted_idx[::-1]])
    ax.set_xlabel("Ortalama VSN Ağırlığı")
    ax.set_title("TFT Variable Selection Network — Değişken Önemi")
    fig.tight_layout()

    if save:
        fig.savefig(FIGURES_DIR / filename, dpi=150)
    return fig


# ─────────────────────────────────────────────
# 2. Attention Weight Heatmap
# ─────────────────────────────────────────────

def plot_attention_heatmap(
    model: "CNNTFTHybrid",
    x_sample: torch.Tensor,
    feature_names: list[str] | None = None,
    device: str = "cpu",
    save: bool = True,
    filename: str = "attention_heatmap.png",
) -> plt.Figure:
    """Son forward geçişinin attention ağırlıklarını heatmap olarak çizer.

    Args:
        model:    Eğitilmiş model (forward çağrısı yapılmış olmalı veya burada yapılır).
        x_sample: [1, lookback, n_features] şeklinde tek örnek tensörü.
        device:   Hesaplama cihazı.

    Returns:
        Matplotlib Figure.
    """
    model.eval()
    x_sample = x_sample.to(device)
    with torch.no_grad():
        model(x_sample)

    attn = model.attn_weights  # [1, n_heads, seq, seq] veya [1, seq, seq]
    if attn is None:
        raise RuntimeError("Attention ağırlıkları bulunamadı. Önce model.forward() çalıştırın.")

    if attn.dim() == 4:
        attn = attn.mean(dim=1)  # Baş ortalaması → [1, seq, seq]

    attn_np = attn.squeeze(0).cpu().numpy()  # [seq, seq]

    fig, ax = plt.subplots(figsize=(10, 8))
    im = ax.imshow(attn_np, cmap="viridis", aspect="auto")
    ax.set_title("Multi-Head Attention Ağırlıkları\n(Satır: sorgu adımı, Sütun: anahtar adımı)")
    ax.set_xlabel("Anahtar (Key) Zaman Adımı")
    ax.set_ylabel("Sorgu (Query) Zaman Adımı")
    fig.colorbar(im, ax=ax, label="Ağırlık")
    fig.tight_layout()

    if save:
        fig.savefig(FIGURES_DIR / filename, dpi=150)
    return fig


# ─────────────────────────────────────────────
# 3-4. SHAP Entegrasyonu
# ─────────────────────────────────────────────

def compute_shap_values(
    model: "CNNTFTHybrid",
    X_background: torch.Tensor,
    X_test: torch.Tensor,
    device: str = "cpu",
    quantile_idx: int = 1,
) -> tuple:
    """SHAP GradientExplainer ile feature importance hesaplar.

    Not: Attention mekanizmalı modellerde SHAP yaklaşık değerler verir.
    Önce VSN importance ve attention heatmap kullanılması önerilir (ADR-005).

    Args:
        model:        Eğitilmiş model.
        X_background: Referans (background) veri [n_bg, lookback, n_features].
        X_test:       Açıklanacak veri [n_test, lookback, n_features].
        quantile_idx: Açıklanacak quantile indeksi (0=q10, 1=q50, 2=q90).

    Returns:
        (explainer, shap_values) tuple.
    """
    try:
        import shap
    except ImportError as exc:
        raise ImportError("SHAP kurulu değil: pip install shap") from exc

    model.eval()
    model.to(device)

    def model_wrapper(x_np: np.ndarray) -> np.ndarray:
        x_t = torch.tensor(x_np, dtype=torch.float32, device=device)
        with torch.no_grad():
            out = model(x_t)  # [batch, horizon, n_quantiles]
        return out[:, -1, quantile_idx].cpu().numpy()

    explainer  = shap.GradientExplainer(
        (model, X_background.to(device)),
        X_background.to(device),
    )
    shap_values = explainer.shap_values(X_test.to(device))
    return explainer, shap_values


def plot_shap_summary(
    shap_values: np.ndarray,
    X_test: np.ndarray,
    feature_names: list[str],
    save: bool = True,
    filename: str = "shap_summary.png",
) -> None:
    """SHAP Summary (Beeswarm) plot — global feature importance."""
    try:
        import shap
    except ImportError as exc:
        raise ImportError("SHAP kurulu değil: pip install shap") from exc

    # shap_values: [n_test, lookback, n_features] → son zaman adımı alınır
    sv = shap_values[:, -1, :] if shap_values.ndim == 3 else shap_values

    fig, ax = plt.subplots(figsize=(10, 6))
    shap.summary_plot(
        sv,
        X_test[:, -1, :] if X_test.ndim == 3 else X_test,
        feature_names=feature_names,
        show=False,
    )
    if save:
        plt.savefig(FIGURES_DIR / filename, dpi=150, bbox_inches="tight")
    plt.close()


def plot_shap_waterfall(
    explainer,
    X_single: np.ndarray,
    feature_names: list[str],
    sample_idx: int = 0,
    save: bool = True,
    filename: str | None = None,
) -> None:
    """Tek bir tahmin için SHAP Waterfall plot (lokal açıklama)."""
    try:
        import shap
    except ImportError as exc:
        raise ImportError("SHAP kurulu değil: pip install shap") from exc

    sv = explainer(X_single)
    fname = filename or f"shap_waterfall_sample{sample_idx}.png"
    shap.waterfall_plot(sv[sample_idx], show=False)
    plt.savefig(FIGURES_DIR / fname, dpi=150, bbox_inches="tight")
    plt.close()
