"""Veri sızıntısı guard testleri — tezin ana metodolojik iddialarını korur.

Korunan sözleşmeler:
    1. ADR-009 kronolojik split sınırları (train ≤ 2018-08-31, val ≤ 2018-10-15 UTC)
    2. B_tight birincil feature setinde ham şebeke/solar ölçümü bulunmaz
    3. Scaler yalnızca train verisine fit edilir
    4. Lag özellikleri hane bazlı üretilir (haneler arası taşma yok)
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from pecan_forecasting.data import DROP_ALWAYS, FEATURE_SETS, TARGET, chronological_split
from pecan_forecasting.features import add_lag_features, fit_and_save_scaler

TRAIN_END = pd.Timestamp("2018-08-31 23:59:59", tz="UTC")
VAL_END = pd.Timestamp("2018-10-15 23:59:59", tz="UTC")

LEAKAGE_COLUMNS = ["grid", "grid_1m_mean", "solar"]


# ─────────────────────────────────────────────
# 1. ADR-009: kronolojik split
# ─────────────────────────────────────────────

class TestChronologicalSplit:
    def test_boundaries_respect_adr009(self, panel_df):
        train, val, test = chronological_split(panel_df)
        assert train["ts_utc"].max() <= TRAIN_END
        assert val["ts_utc"].min() > TRAIN_END
        assert val["ts_utc"].max() <= VAL_END
        assert test["ts_utc"].min() > VAL_END

    def test_no_row_lost_or_duplicated(self, panel_df):
        train, val, test = chronological_split(panel_df)
        assert len(train) + len(val) + len(test) == len(panel_df)

    def test_splits_are_disjoint_in_time(self, panel_df):
        train, val, test = chronological_split(panel_df)
        assert train["ts_utc"].max() < val["ts_utc"].min()
        assert val["ts_utc"].max() < test["ts_utc"].min()

    def test_all_households_cut_at_same_date(self, panel_df):
        """Panel kesimi global zaman çizelgesine göre: her hane aynı tarihte kesilir."""
        train, _, _ = chronological_split(panel_df)
        per_household_max = train.groupby("dataid")["ts_utc"].max()
        assert per_household_max.nunique() == 1


# ─────────────────────────────────────────────
# 2. Feature seti sözleşmeleri
# ─────────────────────────────────────────────

class TestFeatureSets:
    def test_b_tight_excludes_leakage_columns(self):
        for col in LEAKAGE_COLUMNS:
            assert col not in FEATURE_SETS["B_tight"], (
                f"Sızıntı riski: '{col}' birincil B_tight setinde bulunamaz"
            )

    def test_a_wide_is_b_tight_plus_leakage_reference(self):
        """A_wide, B_tight + sızıntı referans kolonları olmalı (kasıtlı üst sınır)."""
        extra = set(FEATURE_SETS["A_wide"]) - set(FEATURE_SETS["B_tight"])
        assert extra == set(LEAKAGE_COLUMNS)

    def test_target_never_a_feature(self):
        for name, cols in FEATURE_SETS.items():
            assert TARGET not in cols, f"Hedef '{TARGET}' feature olarak kullanılamaz ({name})"

    def test_raw_time_and_appliance_columns_always_dropped(self):
        for col in ("ts_utc", "local_15min", "hour", "month"):
            assert col in DROP_ALWAYS


# ─────────────────────────────────────────────
# 3. Scaler yalnız train'e fit
# ─────────────────────────────────────────────

class TestScalerTrainOnly:
    def test_scaler_statistics_come_from_train_only(self, tmp_path, monkeypatch):
        import pecan_forecasting.features as feats

        monkeypatch.setattr(feats, "CHECKPOINTS", tmp_path)

        rng = np.random.default_rng(42)
        X_train = rng.normal(loc=0.0, scale=1.0, size=(200, 3))
        X_test = rng.normal(loc=10.0, scale=1.0, size=(50, 3))  # kasıtlı farklı dağılım

        scaler = fit_and_save_scaler(X_train, save_name="pytest_scaler.pkl")

        np.testing.assert_allclose(scaler.mean_, X_train.mean(axis=0), atol=1e-9)
        # Test dağılımı (ort≈10) fit'e sızmış olsaydı mean_ 0'dan uzaklaşırdı
        assert np.all(np.abs(scaler.mean_) < 1.0)
        combined_mean = np.vstack([X_train, X_test]).mean(axis=0)
        assert not np.allclose(scaler.mean_, combined_mean, atol=0.5)

    def test_invalid_scaler_type_rejected(self, tmp_path, monkeypatch):
        import pecan_forecasting.features as feats

        monkeypatch.setattr(feats, "CHECKPOINTS", tmp_path)
        with pytest.raises(ValueError):
            fit_and_save_scaler(np.zeros((10, 2)), scaler_type="robust")


# ─────────────────────────────────────────────
# 4. Lag özellikleri hane bazlı
# ─────────────────────────────────────────────

class TestLagFeaturesGrouped:
    def test_lag_does_not_bleed_across_households(self, two_household_series):
        out = add_lag_features(
            two_household_series, lags=[1], rolling_windows=[2], group_col="dataid"
        )
        # Her hanenin ilk satırında lag NaN olmalı (önceki haneden değer taşmamalı)
        first_rows = out.groupby("dataid", observed=True).head(1)
        assert first_rows["lag_1"].isna().all()

        # Hane 2'nin lag değerleri kendi bandında (2000'ler) kalmalı
        h2 = out[out["dataid"] == 2].dropna(subset=["lag_1"])
        assert (h2["lag_1"] >= 2000).all()

    def test_lag_values_match_own_history(self, two_household_series):
        out = add_lag_features(
            two_household_series, lags=[1], rolling_windows=[2], group_col="dataid"
        )
        h1 = out[out["dataid"] == 1].reset_index(drop=True)
        expected = h1["net_load"].shift(1)
        pd.testing.assert_series_equal(h1["lag_1"], expected, check_names=False)
