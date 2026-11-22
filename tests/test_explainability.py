"""explainability.vsn_variable_importance: ağırlık [batch, seq, n_vars] → değişken başına tek skor.

Düzeltilen hata (2026-11-22): `.mean(dim=0)` yalnız batch üzerinden ortalıyordu ([seq, n_vars]);
`[:n_features]` zaman adımlarını kesiyordu ve CNN sütunu (son değişken) düşüyordu.
Figür (XAI-001): `cnn_local` ayrı renkte, eşit pay çizgisi 1 / n_vars'ta.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")  # testte pencere açılmaz

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402
import torch  # noqa: E402
from matplotlib.colors import same_color  # noqa: E402

from pecan_forecasting.explainability import (  # noqa: E402
    CNN_COLOR,
    plot_vsn_importance,
    vsn_variable_importance,
)
from pecan_forecasting.models.hybrid import CNNTFTHybrid  # noqa: E402
from pecan_forecasting.trainer import set_seed  # noqa: E402

LOOKBACK = 96
N_FEATURES = 8
NAMES = [f"f{i}" for i in range(N_FEATURES)]


@pytest.fixture
def model() -> CNNTFTHybrid:
    set_seed(42)
    return CNNTFTHybrid(
        n_features=N_FEATURES, cnn_channels=[8, 16], cnn_out_dim=16, d_model=16,
        n_heads=2, n_lstm_layers=1, lookback=LOOKBACK, horizon=4,
    )


def test_one_score_per_feature_plus_cnn(model):
    imp = vsn_variable_importance(model, NAMES, torch.randn(3, LOOKBACK, N_FEATURES))
    assert list(imp) == NAMES + ["cnn_local"]
    assert all(isinstance(v, float) for v in imp.values())
    assert sum(imp.values()) == pytest.approx(1.0, abs=1e-5)   # her satır softmax


def test_scores_average_over_batch_and_time(model):
    imp = vsn_variable_importance(model, NAMES, torch.randn(3, LOOKBACK, N_FEATURES))
    expected = model.vsn_weights.mean(dim=(0, 1))   # aynı forward geçişinin ağırlıkları
    torch.testing.assert_close(torch.tensor(list(imp.values())), expected)


def test_wrong_number_of_names_raises(model):
    with pytest.raises(ValueError, match="değişken"):
        vsn_variable_importance(model, NAMES[:-2], torch.randn(2, LOOKBACK, N_FEATURES))


def test_plot_marks_cnn_and_uniform_share():
    imp = {"f0": 0.5, "f1": 0.3, "cnn_local": 0.2}
    spread = {k: (0.5 * v, 1.5 * v) for k, v in imp.items()}
    fig = plot_vsn_importance(imp, spread=spread, save=False)
    ax = fig.axes[0]
    cnn_bar = next(p for p in ax.patches if p.get_width() == pytest.approx(0.2))
    assert same_color(cnn_bar.get_facecolor(), CNN_COLOR)
    assert any(np.allclose(line.get_xdata(), 1 / 3) for line in ax.lines)   # eşit pay 1/n_vars
    plt.close(fig)
