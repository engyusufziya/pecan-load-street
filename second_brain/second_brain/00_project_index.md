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

| Not | Açıklama |
|-----|----------|
| [[ana_not_defteri]] | Proje birincil hafızası — sonuçlar, kararlar, bağlam |
| [[architecture_decisions]] | ADR-001 (revize) → ADR-008: veri, UTC, Qdrant, PostgreSQL değerlendirmesi |
| [[is_akisi_plani]] | 6+ aşamalı iş akış planı (Aşama 1.5 Qdrant dahil, güncel) |
| [[thesis_outline]] | Tez bölüm başlıkları ve ana fikirler |
| [[experiment_notes]] | Hızlı deney gözlemleri |
| [[literature_notes]] | Kaynak özetleri ve bağlantılar |
| [[2026-05-11 - Bugünkü işler]] | 2026-05-11 tarihli günlük çalışma kaydı |

## Notebook → Çıktı Haritası

| Notebook | Girdi | Çıktı |
|----------|-------|-------|
| `01_schema_check.ipynb` | `15minute_data_austin.csv` | Keşif çıktıları (hücre içi) |
| `02_csv_to_parquet.ipynb` | `1min_*.csv`, `15min_*.csv` | `15min_clean.parquet` |
| `03_initial_eda.ipynb` | `15min_clean.parquet` | `reports/figures/*.png` |
| `04_qdrant_ingestion.ipynb` | `15min_clean.parquet` | Qdrant Cloud collections |
| `05_baseline_model.ipynb` | `15min_clean.parquet` | Baseline metrikler |
| `06_tft_prototype.ipynb` | `15min_clean.parquet` + Qdrant | CNN-TFT sonuçları |
