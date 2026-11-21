"""Eğitim döngüsü testleri (`trainer.train_epoch`, `trainer.evaluate`).

Sentetik veri + minik model; CPU'da birkaç batch. Gerçek eğitim değildir (ADR-014).

Korunan sözleşmeler:
    1. max_batches ve start_batch (checkpoint'ten devam) doğru sayıda batch işler
    2. NaN kayıp sessizce sürmez: FloatingPointError
    3. evaluate: RMSE kW cinsinden (hedef ölçeği geri alınır), kesişme oranı [0, 1]
    4. Checkpoint yüklenince model ağırlıkları birebir geri gelir
"""

from __future__ import annotations

import numpy as np
import pytest
import torch

from pecan_forecasting.models.hybrid import CNNTFTHybrid
from pecan_forecasting.sequences import WindowDataset
from pecan_forecasting.trainer import evaluate, load_checkpoint, set_seed, train_epoch

LOOKBACK = 8
HORIZON = 2
QUANTILES = [0.1, 0.5, 0.9]
N_FEATURES = 3
CPU = torch.device("cpu")


@pytest.fixture(autouse=True)
def _seed() -> None:
    set_seed(42)


def _tiny_model() -> CNNTFTHybrid:
    return CNNTFTHybrid(
        n_features=N_FEATURES, cnn_channels=[4], cnn_out_dim=8, d_model=8,
        n_heads=2, n_lstm_layers=1, lookback=LOOKBACK, horizon=HORIZON, quantiles=QUANTILES,
    )


def _loader(target: np.ndarray | None = None, batch_size: int = 16) -> torch.utils.data.DataLoader:
    rng = np.random.default_rng(0)
    features = rng.normal(size=(200, N_FEATURES)).astype("float32")
    if target is None:
        target = rng.normal(size=200).astype("float32")
    anchors = np.arange(LOOKBACK - 1, 200 - HORIZON + 1)
    ds = WindowDataset(features, target, anchors, LOOKBACK, HORIZON)
    return torch.utils.data.DataLoader(ds, batch_size=batch_size, shuffle=False)


class TestTrainEpoch:
    def test_max_and_start_batch(self):
        model = _tiny_model()
        seen = []
        result = train_epoch(
            model, _loader(), torch.optim.Adam(model.parameters()), QUANTILES, CPU,
            max_batches=4, start_batch=1, on_batch_end=lambda i, loss: seen.append(i),
        )
        assert seen == [1, 2, 3]
        assert result["n_batches"] == 3 and result["end_batch"] == 4
        assert np.isfinite(result["loss"]) and result["sec_per_batch"] > 0

    def test_nan_loss_raises(self):
        model = _tiny_model()
        target = np.full(200, np.nan, dtype="float32")
        with pytest.raises(FloatingPointError):
            train_epoch(model, _loader(target), torch.optim.Adam(model.parameters()), QUANTILES, CPU, max_batches=1)


class TestEvaluate:
    def test_metrics_and_target_rescaling(self):
        model = _tiny_model()
        base = evaluate(model, _loader(), QUANTILES, CPU, max_batches=3)
        scaled = evaluate(model, _loader(), QUANTILES, CPU, max_batches=3, target_mean=5.0, target_std=2.0)
        assert base["n_samples"] == 48
        assert 0.0 <= base["crossing_rate"] <= 1.0
        assert scaled["rmse_kw"] == pytest.approx(2.0 * base["rmse_kw"], rel=1e-5)


class TestCheckpoint:
    def test_roundtrip_restores_weights(self, tmp_path):
        model = _tiny_model()
        optimizer = torch.optim.Adam(model.parameters())
        train_epoch(model, _loader(), optimizer, QUANTILES, CPU, max_batches=2)
        path = tmp_path / "last.pt"
        torch.save({"model_state": model.state_dict(), "optim_state": optimizer.state_dict(), "epoch": 0, "batch": 2}, path)

        restored = _tiny_model()
        ckpt = load_checkpoint(path, restored, torch.optim.Adam(restored.parameters()))
        assert ckpt["batch"] == 2
        for p_old, p_new in zip(model.parameters(), restored.parameters()):
            assert torch.equal(p_old, p_new)
