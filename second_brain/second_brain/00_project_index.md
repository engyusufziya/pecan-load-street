# Proje İndeksi

Son güncelleme: 2026-11-11

> **Okuma zinciri:** `.claude/CLAUDE.md` (anayasa + aktif faz) → bu indeks → [[ana_not_defteri]] (güncel durum) → `tasks/todo.md` (aktif görevler)
> **Aktif faz:** Faz 2 — CNN-TFT Doğrulama ve Mimari (bkz. ADR-012; teslim 5 Aralık 2026)

## Ana not defteri

Tüm önemli sonuçlar, kararlar ve bağlam: **[[ana_not_defteri]]**

## Teknik Altyapı Özeti

- **ETL motoru:** DuckDB (CSV → Parquet, GROUP BY, JOIN, UTC parse)
- **Birincil veri:** `1minute_data_austin.csv` (2.4 GB, tam yıl 2018) + `15minute_data_austin.csv` (165 MB)
- **Modelleme tablosu (altın tablo):** `data/parquet/15min_eda.parquet` (876k × 72) — `15min_clean.parquet` ara katmandır
- **Baseline şampiyonu:** XGBoost, test RMSE 0.361 / R² 0.970 (B_tight seti) — DL'in geçmesi gereken çıta
- **Split protokolü:** Tarih-bazlı kronolojik (ADR-009): train ≤ 2018-08-31, val ≤ 2018-10-15, test sonrası (UTC)
- **Planlanan model:** CNN-TFT hibrit, lookback=96, horizon=4, 15dk frekans (Faz 2 aktif, ADR-012)
- **Vektör katmanı:** ⏸️ Ertelendi (ADR-007) — `vector_store.py` yazılmadı, güncel kapsamda değil

## Kod ve veri (vault dışı yollar)

- Kod: `src/pecan_forecasting/` (`data.py`, `features.py`, `metrics.py`, `trainer.py`, `explainability.py`, `models/`)
- Veri: `data/raw/`, `data/parquet/`
- Notebook: `notebooks/` (01–06; 05-06 henüz boş)
- Testler: `tests/` (sızıntı guard + metrik doğruluk)
- Deney kaydı (SSoT): `experiments/experiment_log.md`
- Seed/ortam/adlandırma: `checkpoints/reproducibility.md`
- Görevler: `tasks/todo.md` + `tasks/lessons.md`
- Raporlar: `reports/` (figürler, tablolar)
- Bağlantı bilgileri: `.env` (asla commit edilmez)

## Vault içi notlar

| Klasör | Not | Açıklama |
|--------|-----|----------|
| `01_hafiza/` | [[ana_not_defteri]] | Proje birincil hafızası — sonuçlar, kararlar, bağlam |
| `01_hafiza/` | [[experiment_notes]] | Hızlı deney gözlemleri |
| `02_planlama/` | [[architecture_decisions]] | ADR-001 → ADR-012 (durum konvansiyonlu; 007 ertelendi, 010 geçersiz → 012; 011 hedef kararını bekliyor) |
| `02_planlama/` | [[is_akisi_plani]] | ⚠️ ARŞİV — tarihsel plan; güncel yol haritası `.claude/CLAUDE.md`'de |
| `03_veri/` | [[veri_sozlugu]] | `15min_eda.parquet` 72 kolonun tam açıklamalı sözlüğü |
| `03_veri/` | [[03_eda_dokumantasyon]] | EDA + Feature Audit detaylı dokümantasyonu (10 bölüm) |
| `04_denetim/` | [[project_audit_2026-07-04]] | Teknik proje denetim raporu |
| `04_denetim/` | [[project_audit_and_risk_analysis_v1]] | İş akışı + tutarlılık (T1-T12) + SWOT + risk (R1-R9) analizi |
| `04_denetim/` | [[faz1_sonu_degerlendirme_2026-07-05]] | Faz 1 sonu değerlendirmesi — **B1 (P0): net_load formül bulgusu**, plan/diyagram/tez-portföy eksikleri, aksiyon sırası |
| `05_tez/` | [[thesis_outline]] | Tez bölüm başlıkları (henüz boş şablon) |
| `05_tez/` | [[baseline_adequacy_assessment]] | Baseline model seti yeterlilik değerlendirmesi + SARIMA/SVR hariç tutma gerekçeleri (2026-07-05) |
| `05_tez/` | [[literature_notes]] | Kaynak özetleri (henüz boş şablon; `references.bib` dolu) |
| `06_gunluk/` | [[2026-05-11 - Bugünkü işler]] | 2026-05-11 tarihli günlük çalışma kaydı |
| *(kök)* | [[pecan_load_forecasting_technical_documentation]] | Kapsamlı teknik rapor — projeye yeni bakan biri için ana referans |

## Notebook → Çıktı Haritası

| Notebook | Girdi | Çıktı | Durum |
|----------|-------|-------|-------|
| `01_schema_check.ipynb` | `15minute_data_austin.csv` | Keşif çıktıları (hücre içi) | ✅ |
| `02_csv_to_parquet.ipynb` | `1min_*.csv`, `15min_*.csv`, Open-Meteo CSV | `15min_clean.parquet` + ara parquet'ler | ✅ |
| `03_initial_eda.ipynb` | `15min_clean.parquet` | `15min_eda.parquet` + `reports/figures/*` + tablolar | ✅ |
| `04_baseline_model.ipynb` | `15min_eda.parquet` | `model_benchmark.csv` + 3 checkpoint | ✅ |
| `05_tft_prototype.ipynb` | `15min_eda.parquet` | CNN-TFT sonuçları | ⏳ Boş (17–23 Kas, ADR-012) |
| `06_explainability_check.ipynb` | Eğitilmiş checkpoint | XAI figürleri | ⏳ Boş (24–28 Kas, ADR-012) |
