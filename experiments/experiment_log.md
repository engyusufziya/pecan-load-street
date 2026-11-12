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
| BASE-012 | 2026-11-12 | Persistence (lag_1) | B_tight (ADR-011) | ADR-009 | — | `ŷ(t)=y(t-1)` | Lokal M4 | 0.0 | 0.6102 | 0.2793 | 0.7890 | 34.14 | `model_benchmark.csv` | Hedef=`grid`; n_test=184,643 |
| BASE-013 | 2026-11-12 | SeasonalNaive (lag_672) | B_tight (ADR-011) | ADR-009 | — | `ŷ(t)=y(t-672)` | Lokal M4 | 0.0 | 1.3639 | 0.7710 | -0.0542 | 69.36 | `model_benchmark.csv` | 7 gün mevsimsel naive |
| BASE-014 | 2026-11-12 | SeasonalNaive (lag_96) | B_tight (ADR-011) | ADR-009 | — | `ŷ(t)=y(t-96)` | Lokal M4 | 0.0 | 1.2796 | 0.6891 | 0.0719 | 63.21 | `model_benchmark.csv` | Yeni satır (SN_lag96); n_test=184,559 |
| BASE-015 | 2026-11-12 | Ridge | B_tight (ADR-011) | ADR-009 | 42 | `alpha=1000.0` | Lokal M4 | 15.8 | 0.6091 | 0.3255 | 0.7897 | 42.24 | `model_benchmark.csv` | alpha arama sınırında |
| BASE-016 | 2026-11-12 | ElasticNet | B_tight (ADR-011) | ADR-009 | 42 | `alpha=0.0144, l1=0.10` | Lokal M4 | 18.1 | 0.6044 | 0.3245 | 0.7929 | 39.80 | `model_benchmark.csv` | — |
| BASE-017 | 2026-11-12 | RandomForest | B_tight (ADR-011) | ADR-009 | 42 | `n_est=200, max_depth=20, min_leaf=50` | Lokal M4 | 236.9 | 0.5297 | 0.2661 | 0.8410 | 33.57 | `model_benchmark.csv` | — |
| BASE-018 | 2026-11-12 | **LightGBM** ⭐ | B_tight (ADR-011) | ADR-009 | 42 | `best_iter=1637, early_stopping` | Lokal M4 | 23.1 | **0.5051** | 0.2618 | **0.8554** | 34.07 | `model_benchmark.csv` + `checkpoints/lgb_B.pkl` | **Yeni çıta (RMSE)**; CatBoost ile fark 0.0002 |
| BASE-019 | 2026-11-12 | CatBoost | B_tight (ADR-011) | ADR-009 | 42 | `best_iter=1512, early_stopping` | Lokal M4 | 90.9 | 0.5053 | **0.2604** | 0.8553 | **33.74** | `model_benchmark.csv` + `checkpoints/catboost_B.cbm` | MAE ve sMAPE'de en iyi |
| BASE-020 | 2026-11-12 | XGBoost | B_tight (ADR-011) | ADR-009 | 42 | `best_iter=499, early_stopping` | Lokal M4 | 7.7 | 0.5083 | 0.2672 | 0.8535 | 34.64 | `model_benchmark.csv` + `checkpoints/xgb_B.ubj` | Eski şampiyon, şimdi 3. |
| BASE-021 | 2026-11-12 | Ridge | A_wide (ADR-011) | ADR-009 | 42 | `alpha=0.01` | Lokal M4 | 0.0 | 0.0322 | 0.0011 | 0.9994 | 0.24 | `model_benchmark.csv` | ⚠️ Sızıntı referansı |
| BASE-022 | 2026-11-12 | LightGBM | A_wide (ADR-011) | ADR-009 | 42 | `best_iter=436` | Lokal M4 | 9.8 | 0.0567 | 0.0129 | 0.9982 | 2.39 | `model_benchmark.csv` | ⚠️ Sızıntı referansı |
| BASE-023 | 2026-11-12 | CatBoost | A_wide (ADR-011) | ADR-009 | 42 | `best_iter=1046` | Lokal M4 | 68.3 | 0.0545 | 0.0123 | 0.9983 | 2.16 | `model_benchmark.csv` | ⚠️ Sızıntı referansı |
| REPRO-002 | 2026-11-12 | Persistence + SeasonalNaive + XGB/LGB/CatBoost (checkpoint) | B_tight (ADR-011) | ADR-009 | — (inference) | tolerans: rmse/mae/r2 ≤1e-3, sMAPE ≤0.05 | Lokal M4 | 4.9 | — | — | — | — | `scripts/reproduce_baseline.py` | ✅ **5/5 PASS** — BASE-012/013/018/019/020 checkpoint'lerden yeniden üretildi |

## Notlar

- **Geriye dönük doldurma (2026-07-04):** BASE-001…011 satırları, 2026-05-13'te `notebooks/04_baseline_model.ipynb` ile üretilmiş `reports/tables/model_benchmark.csv`'den geriye dönük işlendi. Seed=42 (`RANDOM_STATE`, notebook hücre 2) tüm sklearn/boosting modellerinde `random_state`/`random_seed` olarak doğrulandı. Ortam: lokal M4 Mac, `.venv` (Python 3.13.10, sklearn 1.8.0 — bkz. `06_gunluk/2026-05-11`).
- **CSV mükerrer temizliği (2026-07-04):** `model_benchmark.csv`'de `Ridge_A` ve `LightGBM_A` satırları 2'şer kez kayıtlıydı (notebook'un tekrar koşulmasından). İlk kayıtlar tutuldu, mükerrerler silindi (ikinci `LightGBM_A` yalnız `fit_seconds` ile farklıydı: 38.6 vs 36.0).
- **Veri:** Tüm koşular `15min_eda.parquet` (876k × 72), satır sayıları train=554,424 / val=107,800 / test=184,509 (naive baseline'larda lag drop farkı nedeniyle küçük sapmalar — CSV'deki `n_*` kolonlarına bakınız).
- **A_wide satırları** kasıtlı sızıntı üst-sınır ölçümüdür (ham `grid`/`grid_1m_mean`/`solar` dahil); sızıntı denetiminin kanıtı olarak tezin metodoloji bölümünde ayrıca raporlanır, model karşılaştırma tablosuna girmez.
- **REPRO-001 kapsam notu (2026-07-04):** Ridge / ElasticNet / RandomForest checkpoint'lenmediği için yeniden üretim kapsamı dışındadır (doğrulamaları yeniden eğitim gerektirir). Tezin ana iddiası olan boosting şampiyonları (XGB/LGB/CatBoost) ve naive alt/üst sınırlar checkpoint'ten doğrulanmıştır. Tekrar koşmak için: `.venv/bin/python scripts/reproduce_baseline.py`
- **BASE-012…023 — ADR-011 yeniden koşusu (2026-11-12):** Notebook 02 → 03 → 04 `nbconvert --execute` ile sırayla koşuldu (toplam 8 dk 51 sn; log: `logs/rerun_2026-11-12.log`). Hedef `net_load = grid`, yeni B_tight (sızıntı düzeltmeli), parquet 876k × 74. Ortam: `.venv` (Python 3.13.10, sklearn 1.8.0, xgboost 3.2.0, lightgbm 4.6.0, catboost 1.2.10). 64/64 test geçti. Satır sayıları train=554,424 / val=107,800 / test=184,509 (naive satırlar hariç).
- **BASE-001…011 eski hedefe aittir** (`grid − solar`, ADR-011 ile geçersiz). Yeni satırlarla kıyaslanamaz; Bitirme 1 sonucu olarak arşivde kalır. Eski çıta 0.3611 → yeni çıta **0.5051 (LightGBM, BASE-018)**. Modellerin persistence'a göre RMSE kazancı %47'den %17'ye indi; bu düşüş giderilen sızıntının boyutunu gösterir.
- **REPRO-001 → REPRO-002:** Notebook 04, `checkpoints/` altındaki modellerin üzerine yazdı; REPRO-001 eski checkpoint'lere aittir. Betik, XGBoost `best_iter` değerini sabit 1472 olarak tuttuğu için ilk denemede çöktü. Değer artık `model_benchmark.csv`'deki `best_params` kaydından okunuyor; düzeltmeden sonra 5/5 PASS (log: `logs/repro_2026-11-12.log`).
- **ADR-013'e devredilenler:** (1) Naive satırlarda n_test farklı (184,643 / 184,559 / 184,509); karşılaştırma ortak zaman damgalarına hizalanmalı. (2) LightGBM, CatBoost ve XGBoost arasındaki RMSE farkı ≤0.003; sıralama DM testiyle doğrulanmadan "şampiyon" iddia edilmez. (3) Ridge `alpha=1000` arama ızgarasının üst sınırında.
