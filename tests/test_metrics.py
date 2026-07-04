"""Metrik doğruluk testleri — benchmark tablosundaki sayıların matematiksel güvencesi.

Her metrik, elle hesaplanmış küçük örneklerle doğrulanır.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from pecan_forecasting.metrics import (
    mae,
    mape_filtered,
    persistence_forecast,
    pinball_loss,
    r2_score_manual,
    rmse,
    seasonal_naive_forecast,
    smape,
)


class TestPointMetrics:
    def test_mae_hand_computed(self):
        # |1-2| + |2-2| + |3-5| = 3 → /3 = 1.0
        assert mae(np.array([1.0, 2.0, 3.0]), np.array([2.0, 2.0, 5.0])) == pytest.approx(1.0)

    def test_rmse_hand_computed(self):
        # (9 + 16) / 2 = 12.5 → sqrt
        assert rmse(np.array([0.0, 0.0]), np.array([3.0, 4.0])) == pytest.approx(math.sqrt(12.5))

    def test_rmse_perfect_prediction_is_zero(self):
        y = np.array([1.5, -2.0, 0.3])
        assert rmse(y, y) == 0.0

    def test_smape_hand_computed(self):
        # |1-3| / ((1+3)/2) = 1.0 → %100
        assert smape(np.array([1.0]), np.array([3.0])) == pytest.approx(100.0, rel=1e-6)

    def test_smape_symmetric(self):
        a, b = np.array([1.0]), np.array([3.0])
        assert smape(a, b) == pytest.approx(smape(b, a))

    def test_r2_perfect_and_mean_predictor(self):
        y = np.array([1.0, 2.0, 3.0, 4.0])
        assert r2_score_manual(y, y) == pytest.approx(1.0)
        assert r2_score_manual(y, np.full_like(y, y.mean())) == pytest.approx(0.0)

    def test_mape_filtered_ignores_near_zero_truth(self):
        # |y|<=0.1 satırları dışarıda: yalnız y=2 satırı sayılır → |2-3|/2 = %50
        y_true = np.array([0.0, 0.05, 2.0])
        y_pred = np.array([5.0, 5.0, 3.0])
        assert mape_filtered(y_true, y_pred, eps=0.1) == pytest.approx(50.0)


class TestPinballLoss:
    def test_median_quantile_is_half_mae(self):
        y_true = np.array([2.0, -1.0, 4.0])
        y_pred = np.array([0.0, 0.0, 7.0])
        assert pinball_loss(y_true, y_pred, quantile=0.5) == pytest.approx(
            mae(y_true, y_pred) / 2
        )

    def test_high_quantile_penalizes_underprediction_more(self):
        y_true, under, over = np.array([10.0]), np.array([8.0]), np.array([12.0])
        # q=0.9: gerçeğin altında kalmak (under) daha pahalı olmalı
        assert pinball_loss(y_true, under, 0.9) > pinball_loss(y_true, over, 0.9)
        # q=0.1: tersi
        assert pinball_loss(y_true, under, 0.1) < pinball_loss(y_true, over, 0.1)


class TestNaiveBaselines:
    def test_persistence_is_one_step_shift(self):
        s = pd.Series([10.0, 20.0, 30.0])
        pred = persistence_forecast(s)
        assert math.isnan(pred.iloc[0])
        assert pred.iloc[1] == 10.0 and pred.iloc[2] == 20.0

    def test_seasonal_naive_shifts_by_period(self):
        s = pd.Series(np.arange(10, dtype=float))
        pred = seasonal_naive_forecast(s, season_period=3)
        assert pred.iloc[:3].isna().all()
        assert pred.iloc[3] == 0.0 and pred.iloc[9] == 6.0

    def test_seasonal_naive_default_period_is_one_week(self):
        """15dk frekansta varsayılan periyot 672 = 7 gün × 96 adım (ADR/plan sözleşmesi)."""
        s = pd.Series(np.arange(700, dtype=float))
        pred = seasonal_naive_forecast(s)
        assert pred.iloc[:672].isna().all()
        assert pred.iloc[672] == 0.0
