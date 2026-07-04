# Proje İndeksi

Son güncelleme: 2026-05-12

## Ana not defteri

Tüm önemli sonuçlar, kararlar ve bağlam: **[[ana_not_defteri]]**

## Teknik Altyapı Özeti

- **ETL motoru:** DuckDB (CSV → Parquet, GROUP BY, JOIN, UTC parse)
- **Vektör katmanı:** Qdrant Cloud eu-central-1 (`pecan_load_windows`, `pecan_household_profiles`)
- **Birincil veri:** `1minute_data_austin.csv` (2.4 GB, tam yıl 2018) + `15minute_data_austin.csv` (165 MB)
- **Altın tablo:** `data/parquet/15min_clean.parquet`
- **Model:** CNN-TFT hibrit, lookback=96, horizon=4, 15dk frekanslı

## Kod ve veri (vault dışı yollar)

- Kod: `src/pecan_forecasting/` (`features.py`, `vector_store.py`, `data.py`, `models/`)
- Veri: `data/raw/`, `data/parquet/`, `data/processed/`
- Notebook: `notebooks/` (01–06)
- Bağlantı bilgileri: `.env` (asla commit edilmez)
- Deneyler: `experiments/experiment_log.md`
- Raporlar: `reports/`

## Vault içi notlar

| Klasör | Not | Açıklama |
|--------|-----|----------|
| `01_hafiza/` | [[ana_not_defteri]] | Proje birincil hafızası — sonuçlar, kararlar, bağlam |
| `01_hafiza/` | [[experiment_notes]] | Hızlı deney gözlemleri |
| `02_planlama/` | [[architecture_decisions]] | ADR-001 (revize) → ADR-008: veri, UTC, Qdrant, PostgreSQL değerlendirmesi |
| `02_planlama/` | [[is_akisi_plani]] | 6+ aşamalı iş akış planı (⚠️ CLAUDE.md'deki güncel 5 fazlı yol haritasıyla karşılaştırılıp senkronize edilmeli) |
| `03_veri/` | [[veri_sozlugu]] | `15min_eda.parquet` 72 kolonun tam açıklamalı sözlüğü |
| `03_veri/` | [[03_eda_dokumantasyon]] | EDA + Feature Audit detaylı dokümantasyonu (10 bölüm) |
| `04_denetim/` | [[project_audit_2026-07-04]] | 2026-07-04 tarihli teknik proje denetim raporu |
| `05_tez/` | [[thesis_outline]] | Tez bölüm başlıkları ve ana fikirler (henüz boş şablon) |
| `05_tez/` | [[literature_notes]] | Kaynak özetleri ve bağlantılar (henüz boş şablon) |
| `06_gunluk/` | [[2026-05-11 - Bugünkü işler]] | 2026-05-11 tarihli günlük çalışma kaydı |
| *(kök)* | [[pecan_load_forecasting_technical_documentation]] | Kapsamlı teknik rapor — projeye yeni bakan biri için ana referans |

> **Not:** Aşağıdaki "Notebook → Çıktı Haritası" tablosu 2026-05-12 tarihli ve güncelliğini yitirmiş görünüyor (`04_qdrant_ingestion.ipynb` diskte yok; gerçek notebook'lar `01_schema_check…06_explainability_check`, Qdrant henüz `src/`'de uygulanmadı — bkz. [[project_audit_2026-07-04]] §4.2). İçerik güncellemesi ayrı bir görev olarak ele alınmalı.

## Notebook → Çıktı Haritası

| Notebook | Girdi | Çıktı |
|----------|-------|-------|
| `01_schema_check.ipynb` | `15minute_data_austin.csv` | Keşif çıktıları (hücre içi) |
| `02_csv_to_parquet.ipynb` | `1min_*.csv`, `15min_*.csv` | `15min_clean.parquet` |
| `03_initial_eda.ipynb` | `15min_clean.parquet` | `reports/figures/*.png` |
| `04_qdrant_ingestion.ipynb` | `15min_clean.parquet` | Qdrant Cloud collections |
| `05_baseline_model.ipynb` | `15min_clean.parquet` | Baseline metrikler |
| `06_tft_prototype.ipynb` | `15min_clean.parquet` + Qdrant | CNN-TFT sonuçları |
