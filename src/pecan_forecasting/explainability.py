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
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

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


# VSN figürü renkleri: dataviz referans paleti, açık yüzey (validate_palette.js: tüm denetimler geçti)
FEATURE_COLOR = "#2a78d6"   # öznitelik çubukları (kategorik slot 1)
CNN_COLOR     = "#eb6834"   # cnn_local vurgusu (kategorik slot 2)
INK_PRIMARY   = "#0b0b0b"   # öznitelik adları, değer etiketleri
INK_SECONDARY = "#52514e"   # eksen yazısı, p10–p90 ve eşit pay çizgileri
GRID_COLOR    = "#e1e0d9"
AXIS_COLOR    = "#c3c2b7"


def _comma(value: float, digits: int) -> str:
    """Türkçe ondalık virgül (tez metniyle aynı yazım)."""
    return f"{value:.{digits}f}".replace(".", ",")


def plot_vsn_importance(
    importance: dict[str, float],
    spread: dict[str, tuple[float, float]] | None = None,
    subtitle: str | None = None,
    n_label: int = 5,
    save: bool = True,
    filename: str = "vsn_importance.png",
) -> plt.Figure:
    """VSN değişken önemlerini sıralı yatay çubuklarla çizer; en önemli en üstte.

    `cnn_local` (CNN dalının payı) ayrı renktedir. Kesikli çizgi eşit paydır (1 / n_vars): ağırlık
    bunun üstündeyse değişken ortalamadan fazla seçilmiştir. `spread` verilirse her çubuğa
    pencereler arası p10–p90 çizilir. Değer etiketi en önemli `n_label` özniteliğe (ADR-013 §7a
    top-5) ve `cnn_local`'a yazılır; diğer değerler eksenden ve CSV'den okunur.
    """
    names = sorted(importance, key=lambda n: importance[n])   # barh alttan çizer → en önemli üstte
    scores = np.array([importance[n] for n in names])
    is_cnn = np.array([n == "cnn_local" for n in names])
    y = np.arange(len(names))
    uniform = 1 / len(names)

    fig, ax = plt.subplots(figsize=(7, max(4, len(names) * 0.2)))
    ax.barh(y, scores, height=0.6, color=[CNN_COLOR if c else FEATURE_COLOR for c in is_cnn], zorder=2)
    ends = scores
    if spread is not None:
        lo = np.array([spread[n][0] for n in names])
        hi = np.array([spread[n][1] for n in names])
        ax.hlines(y, lo, hi, color=INK_SECONDARY, linewidth=1, zorder=3)
        ends = np.maximum(scores, hi)
    ax.axvline(uniform, color=INK_SECONDARY, linewidth=1, linestyle="--", zorder=3)

    top = [i for i in np.argsort(-scores) if not is_cnn[i]][:n_label]
    pad = 0.01 * ends.max()
    for i in [*top, *np.flatnonzero(is_cnn)]:
        ax.text(ends[i] + pad, y[i], _comma(scores[i], 3), va="center", fontsize=7, color=INK_PRIMARY)

    ax.set_yticks(y, names)
    ax.set_ylim(-0.7, len(names) - 0.3)
    ax.set_xlim(0, ends.max() * 1.12)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: _comma(v, 2)))
    ax.tick_params(axis="y", length=0, labelsize=7, labelcolor=INK_PRIMARY)
    ax.tick_params(axis="x", length=0, labelsize=7, labelcolor=INK_SECONDARY)
    ax.grid(axis="x", color=GRID_COLOR, linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS_COLOR)
    ax.set_xlabel("Ortalama VSN ağırlığı (pencere ve zaman adımı ortalaması)", fontsize=8, color=INK_SECONDARY)
    ax.set_title(
        "CNN-TFT — VSN değişken önemi" + (f"\n{subtitle}" if subtitle else ""),
        loc="left", fontsize=9, color=INK_PRIMARY,
    )

    handles = [
        Patch(color=FEATURE_COLOR, label="Öznitelik"),
        Patch(color=CNN_COLOR, label="CNN dalı (cnn_local)"),
        Line2D([], [], color=INK_SECONDARY, linewidth=1, linestyle="--",
               label=f"Eşit pay 1/{len(names)} ≈ {_comma(uniform, 4)}"),
    ]
    if spread is not None:
        handles.insert(2, Line2D([], [], color=INK_SECONDARY, linewidth=1, label="p10–p90 (pencereler arası)"))
    ax.legend(handles=handles, loc="lower right", frameon=False, fontsize=7)
    fig.tight_layout()

    if save:
        fig.savefig(FIGURES_DIR / filename, dpi=200)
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
