"""Tahmin metrikleri ve baseline modeller.

Metrikler:
    mae, rmse, mape, smape, pinball_loss

Baseline modeller:
    persistence_forecast      — ŷ(t) = y(t-1)
    seasonal_naive_forecast   — ŷ(t) = y(t - season_period)
"""

from __future__ import annotations

import numpy as np
import pandas as pd


# ─────────────────────────────────────────────
# Nokta tahmin metrikleri
# ─────────────────────────────────────────────

def mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Mean Absolute Error."""
    return float(np.mean(np.abs(y_true - y_pred)))


def rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Root Mean Squared Error."""
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


def mape(y_true: np.ndarray, y_pred: np.ndarray, eps: float = 1e-8) -> float:
    """Mean Absolute Percentage Error (%).

    Sıfıra yakın gerçek değerlerde kararsızlığı önlemek için `eps` kullanılır.
    """
    return float(np.mean(np.abs((y_true - y_pred) / (np.abs(y_true) + eps))) * 100)


def smape(y_true: np.ndarray, y_pred: np.ndarray, eps: float = 1e-8) -> float:
    """Symmetric Mean Absolute Percentage Error (%).

    Pozitif ve negatif yönde simetrik hata ölçer.
    """
    denom = (np.abs(y_true) + np.abs(y_pred)) / 2 + eps
    return float(np.mean(np.abs(y_true - y_pred) / denom) * 100)


# ─────────────────────────────────────────────
# Olasılıksal metrik
# ─────────────────────────────────────────────

def pinball_loss(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    quantile: float = 0.5,
) -> float:
    """Pinball (Quantile) Loss.

    Args:
        y_true:   Gerçek değerler.
        y_pred:   Tahmin değerleri.
        quantile: Hedef quantile (0 < q < 1). q=0.5 → MAE/2.

    Returns:
        Ortalama pinball kaybı.
    """
    errors = y_true - y_pred
    return float(np.mean(np.where(errors >= 0, quantile * errors, (quantile - 1) * errors)))


def r2_score_manual(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """R² (coefficient of determination).

    Yüksek lag korelasyonu nedeniyle şişkin görünebilir; yorumda dikkat.
    """
    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
    return float(1 - ss_res / ss_tot) if ss_tot > 0 else 0.0


def mape_filtered(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    eps: float = 0.1,
) -> float:
    """MAPE yalnızca |y_true| > eps olan satırlar üzerinde (%).

    net_load sıfıra yakın / negatif olabildiği için tam setten hesaplanan
    MAPE yanıltıcıdır; bu fonksiyon yalnızca anlamlı değer aralığını kullanır.
    """
    mask = np.abs(y_true) > eps
    if mask.sum() == 0:
        return float("nan")
    return float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / np.abs(y_true[mask]))) * 100)


def regression_report(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    label: str = "",
    mape_eps: float = 0.1,
) -> dict:
    """Tüm benchmark metriklerini tek sözlükte döner.

    Kullanım:
        rpt = regression_report(y_test, y_hat, label="LightGBM_B")
        pd.DataFrame([rpt])

    Metrikler:
        rmse, mae, r2, mape_eps (|y|>eps kümesinde), smape.

    Not:
        R² lag güçlü feature'lar nedeniyle yüksek çıkabilir; sızıntı
        kontrolü için Senaryo B (grid/solar hariç) birincil karşılaştırmadır.
    """
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    mask = ~(np.isnan(y_true) | np.isnan(y_pred))
    yt, yp = y_true[mask], y_pred[mask]
    return {
        "model":     label,
        "n_test":    int(mask.sum()),
        "rmse":      round(rmse(yt, yp), 6),
        "mae":       round(mae(yt, yp), 6),
        "r2":        round(r2_score_manual(yt, yp), 6),
        "mape_eps":  round(mape_filtered(yt, yp, eps=mape_eps), 4),
        "smape":     round(smape(yt, yp), 4),
    }


def make_time_series_splits(n_samples: int, n_splits: int = 5):
    """TimeSeriesSplit nesnesi döner (sklearn sarmalayıcısı).

    Kullanım:
        tscv = make_time_series_splits(len(X_train), n_splits=5)
        cross_val_score(model, X_train, y_train, cv=tscv, scoring="neg_root_mean_squared_error")
    """
    from sklearn.model_selection import TimeSeriesSplit
    return TimeSeriesSplit(n_splits=n_splits)


def all_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    label: str = "",
) -> dict[str, float]:
    """Tüm nokta metriklerini tek sözlükte döner."""
    return {
        "label": label,
        "MAE"  : mae(y_true, y_pred),
        "RMSE" : rmse(y_true, y_pred),
        "MAPE" : mape(y_true, y_pred),
        "SMAPE": smape(y_true, y_pred),
    }


# ─────────────────────────────────────────────
# Baseline modeller
# ─────────────────────────────────────────────

def persistence_forecast(series: pd.Series) -> pd.Series:
    """Persistence baseline: ŷ(t) = y(t-1).

    En basit baseline. Gerçek değerin bir adım öncesini tahmin olarak kullanır.

    Args:
        series: Zaman damgasına göre indekslenmiş hedef serisi.

    Returns:
        Bir adım ötelenmiş tahmin serisi (ilk değer NaN).
    """
    return series.shift(1)


def seasonal_naive_forecast(
    series: pd.Series,
    season_period: int = 672,
) -> pd.Series:
    """Seasonal Naive baseline: ŷ(t) = y(t - season_period).

    Yük tahmininde en zorlu rakip baseline'dır (aynı saat, geçen hafta).

    Args:
        series:        Zaman damgasına göre indekslenmiş hedef serisi.
        season_period: Mevsim uzunluğu (adım sayısı).
                       15 dakikalık frekansta varsayılan = 672 (7 gün × 96 adım/gün).

    Returns:
        season_period adım ötelenmiş tahmin serisi.
    """
    return series.shift(season_period)


def evaluate_baselines(
    series: pd.Series,
    season_period: int = 672,
    split_index: int | None = None,
) -> pd.DataFrame:
    """Persistence ve Seasonal Naive baseline metriklerini hesaplar.

    Args:
        series:       Tam zaman serisi (train + test birleşik).
        season_period: Mevsim uzunluğu (Seasonal Naive için).
        split_index:  Testen başladığı indeks (None ise son %15 alınır).

    Returns:
        Her baseline için metrik satırları içeren DataFrame.
    """
    if split_index is None:
        split_index = int(len(series) * 0.85)

    y_test = series.iloc[split_index:].values

    # Persistence
    persist_pred = persistence_forecast(series).iloc[split_index:].values
    mask_p = ~np.isnan(persist_pred) & ~np.isnan(y_test)

    # Seasonal Naive
    snaive_pred = seasonal_naive_forecast(series, season_period).iloc[split_index:].values
    mask_s = ~np.isnan(snaive_pred) & ~np.isnan(y_test)

    rows = [
        all_metrics(y_test[mask_p], persist_pred[mask_p], label="Persistence"),
        all_metrics(y_test[mask_s], snaive_pred[mask_s], label="Seasonal Naive"),
    ]
    return pd.DataFrame(rows).set_index("label")
