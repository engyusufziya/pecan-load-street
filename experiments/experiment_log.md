# Deney Günlüğü (Single Source of Truth)

> **Kural (CLAUDE.md):** Her eğitim/değerlendirme koşusu buraya bir satır olarak işlenir — tezde rapor edilen her sayının kaynağı bu dosyadır.
> Seed/ortam/adlandırma kuralları: `checkpoints/reproducibility.md` · Split protokolü: ADR-009 · Ham metrik tabloları: `reports/tables/`
> Deney ID formatı: `{KATEGORI}-{NNN}` (BASE=tabular baseline, REPRO=yeniden üretim, DL=derin öğrenme, XAI=açıklanabilirlik)

## Koşu Kayıtları

| ID | Tarih | Model | Feature seti | Split | Seed | Config | Ortam | Süre (s) | RMSE | MAE | R² | sMAPE | Kaynak / Artefakt | Not |
|----|-------|-------|--------------|-------|------|--------|-------|----------|------|-----|-----|-------|-------------------|-----|
| BASE-001 | 2026-05-13 | Persistence (lag_1) | B_tight | ADR-009 | — | `ŷ(t)=y(t-1)` | Lokal M4 | 0.0 | 0.6792 | 0.3308 | 0.8922 | 32.88 | `model_benchmark.csv` | Naive alt sınır |
| BASE-002 | 2026-05-13 | SeasonalNaive (lag_672) | B_tight | ADR-009 | — | `ŷ(t)=y(t-672)` | Lokal M4 | 0.0 | 1.8367 | 1.0103 | 0.2120 | 67.07 | `model_benchmark.csv` | 7 gün mevsimsel naive |
| BASE-003 | 2026-05-13 | Ridge | B_tight | ADR-009 | 42 | `alpha=351.1192` | Lokal M4 | 17.4 | 0.6319 | 0.3993 | 0.9067 | 52.34 | `model_benchmark.csv` | Lineer referans |
| BASE-004 | 2026-05-13 | ElasticNet | B_tight | ADR-009 | 42 | `alpha=0.0227, l1=0.10, max_iter=5000` | Lokal M4 | 20.2 | 0.6535 | 0.4067 | 0.9002 | 50.58 | `model_benchmark.csv` | — |
| BASE-005 | 2026-05-13 | RandomForest | B_tight | ADR-009 | 42 | `n_est=200, max_depth=20, min_leaf=50` | Lokal M4 | 311.3 | 0.4128 | 0.2074 | 0.9602 | 23.44 | `model_benchmark.csv` | En yavaş eğitim |
| BASE-006 | 2026-05-13 | LightGBM | B_tight | ADR-009 | 42 | `best_iter=2000, early_stopping` | Lokal M4 | 28.4 | 0.3696 | 0.1874 | 0.9681 | 22.31 | `model_benchmark.csv` + `checkpoints/lgb_B.pkl` | — |
| BASE-007 | 2026-05-13 | **XGBoost** ⭐ | B_tight | ADR-009 | 42 | `best_iter=1472, early_stopping` | Lokal M4 | 17.8 | **0.3611** | **0.1855** | **0.9695** | **22.07** | `model_benchmark.csv` + `checkpoints/xgb_B.ubj` | **Şampiyon — DL çıtası** |
| BASE-008 | 2026-05-13 | CatBoost | B_tight | ADR-009 | 42 | `best_iter=1999, early_stopping` | Lokal M4 | 107.0 | 0.3608 | 0.1866 | 0.9696 | 22.51 | `model_benchmark.csv` + `checkpoints/catboost_B.cbm` | RMSE'de XGB ile başa baş, sMAPE'de geride |
| BASE-009 | 2026-05-13 | Ridge | A_wide | ADR-009 | 42 | `alpha=15.1991` | Lokal M4 | 0.0 | 0.0503 | 0.0018 | 0.9994 | 0.35 | `model_benchmark.csv` | ⚠️ Sızıntı referansı — tez ana tablosuna girmez |
| BASE-010 | 2026-05-13 | LightGBM | A_wide | ADR-009 | 42 | `best_iter=1995` | Lokal M4 | 36.0 | 0.0626 | 0.0134 | 0.9991 | 2.17 | `model_benchmark.csv` | ⚠️ Sızıntı referansı |
| BASE-011 | 2026-05-13 | CatBoost | A_wide | ADR-009 | 42 | `best_iter=1844` | Lokal M4 | 119.8 | 0.0524 | 0.0128 | 0.9994 | 1.94 | `model_benchmark.csv` | ⚠️ Sızıntı referansı |
| REPRO-001 | 2026-07-04 | Persistence + SeasonalNaive + XGB/LGB/CatBoost (checkpoint) | B_tight | ADR-009 | — (inference) | tolerans: rmse/mae/r2 ≤1e-3, sMAPE ≤0.05 | Lokal M4 | 8.4 | — | — | — | — | `scripts/reproduce_baseline.py` | ✅ **5/5 PASS** — BASE-001/002/006/007/008 metrikleri checkpoint'lerden yeniden üretildi; satır sayıları birebir (train=554,424 / test=184,509) |

## Notlar

- **Geriye dönük doldurma (2026-07-04):** BASE-001…011 satırları, 2026-05-13'te `notebooks/04_baseline_model.ipynb` ile üretilmiş `reports/tables/model_benchmark.csv`'den geriye dönük işlendi. Seed=42 (`RANDOM_STATE`, notebook hücre 2) tüm sklearn/boosting modellerinde `random_state`/`random_seed` olarak doğrulandı. Ortam: lokal M4 Mac, `.venv` (Python 3.13.10, sklearn 1.8.0 — bkz. `06_gunluk/2026-05-11`).
- **CSV mükerrer temizliği (2026-07-04):** `model_benchmark.csv`'de `Ridge_A` ve `LightGBM_A` satırları 2'şer kez kayıtlıydı (notebook'un tekrar koşulmasından). İlk kayıtlar tutuldu, mükerrerler silindi (ikinci `LightGBM_A` yalnız `fit_seconds` ile farklıydı: 38.6 vs 36.0).
- **Veri:** Tüm koşular `15min_eda.parquet` (876k × 72), satır sayıları train=554,424 / val=107,800 / test=184,509 (naive baseline'larda lag drop farkı nedeniyle küçük sapmalar — CSV'deki `n_*` kolonlarına bakınız).
- **A_wide satırları** kasıtlı sızıntı üst-sınır ölçümüdür (ham `grid`/`grid_1m_mean`/`solar` dahil); sızıntı denetiminin kanıtı olarak tezin metodoloji bölümünde ayrıca raporlanır, model karşılaştırma tablosuna girmez.
- **REPRO-001 kapsam notu (2026-07-04):** Ridge / ElasticNet / RandomForest checkpoint'lenmediği için yeniden üretim kapsamı dışındadır (doğrulamaları yeniden eğitim gerektirir). Tezin ana iddiası olan boosting şampiyonları (XGB/LGB/CatBoost) ve naive alt/üst sınırlar checkpoint'ten doğrulanmıştır. Tekrar koşmak için: `.venv/bin/python scripts/reproduce_baseline.py`
