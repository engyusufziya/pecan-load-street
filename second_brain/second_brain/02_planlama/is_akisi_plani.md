# Pecan Load Forecasting — İş Akış Planı

> ⚠️ **ARŞİV (2026-07-04):** Bu doküman tarihsel kayıttır ve artık yürütülmez. İçindeki Qdrant (Aşama 1.5), LazyPredict ve Colab-baseline planları geçersizdir (bkz. ADR-007 Ertelendi, ADR-010). **Güncel yol haritası: `.claude/CLAUDE.md` → "Yol Haritası ve Aktif Faz".** AI ajanları bu dosyadan görev türetmemelidir.

> Oluşturulma: 2026-05-11 | Son güncelleme: 2026-05-12
> Bağlantılı ADR: [[architecture_decisions]]
> Deney kaydı: `experiments/experiment_log.md`

---

## Genel Bakış

Bu plan, Pecan Street veri seti üzerinde CNN-TFT hibrit yük tahmini modeli geliştirip tez kapsamında raporlamak için uçtan uca iş akışını tanımlar.

**Birincil veri:** `1minute_data_austin.csv` (2.4 GB, tam yıl 2018) → DuckDB ile 15 dakikalık volatilite özellikleri çıkarılacak.
**Altın tablo:** `15minute_data_austin.csv` (165 MB, tam yıl 2018) → 1min agglarıyla birleştirilecek → `15min_clean.parquet`.
**Hedef değişken:** `net_load = grid - solar - solar2` (solar2 varsa)
**Modelleme frekansı:** 15 dakika
**Look-back window:** 96 adım (24 saat)
**Vektör katmanı:** Qdrant Cloud (`pecan_load_windows`, `pecan_household_profiles`)

---

## Aşama 1 — ETL ve Veri Hazırlığı (Lokal - M4 Mac)

> Araç: DuckDB | Notebook: `notebooks/02_csv_to_parquet.ipynb` (11 bölüm) | Çıktı: `data/parquet/`

### 1.0 Veri Kaynağı Kararı ✅ (ADR-001 revize)
- **1min (2.4 GB, tam yıl):** volatilite özellikleri (std, max, min, range, n_minutes_observed)
- **15min (165 MB, tam yıl):** altın tablo, native değerler
- 

### 1.1 Schema Check ✅
- [x] `notebooks/01_schema_check.ipynb` ile 15 dakikalık veri şeması, eksik değerler ve `dataid` analizi tamamlandı.
- Bulgular: 873,286 satır, 79 kolon, 25 benzersiz `dataid`.

### 1.2 CSV → Parquet Dönüşümü (Bölüm 2–3)
- [ ] **15min:** `local_15min` kolonu VARCHAR olarak okunur; `data/parquet/15min_austin.parquet` (ZSTD)
- [ ] **1min:** `localminute` kolonu VARCHAR olarak okunur; `data/parquet/1min_austin.parquet` (ZSTD)
- [ ] Satır tutarlılık kontrolü: 1min için ~13.1 M satır beklenir

### 1.3 DST / UTC Normalizasyonu (Bölüm 4) — ADR-006
```sql
-- Her iki kaynakta aynı pattern:
strptime(localminute, '%Y-%m-%d %H:%M:%S%z')::TIMESTAMPTZ AS ts_utc
-- CSV'deki -06/-05 offset'i sayesinde DST tekrarları farklı UTC'ye denk gelir
```
- [ ] Kasım 4 fall-back kontrolü: `ts_utc` distinct mi?
- [ ] Mart 11 spring-forward kontrolü: `n_minutes_observed < 15` artışı var mı?

### 1.4 1min → 15dk Agregasyon (Bölüm 5)
```sql
SELECT dataid,
    time_bucket(INTERVAL '15 minutes', ts_utc) AS ts_utc_15min,
    AVG(grid) AS grid_1m_mean, STDDEV(grid) AS grid_1m_std,
    MAX(grid) AS grid_1m_max,  MIN(grid) AS grid_1m_min,
    MAX(grid)-MIN(grid) AS grid_1m_range, COUNT(*) AS n_minutes_observed
FROM "1min_austin.parquet"
GROUP BY dataid, ts_utc_15min
```
Çıktı: `data/parquet/1min_agg_15min.parquet`

### 1.5 Cross-check (Bölüm 6)
- [ ] `|grid_native - grid_1m_mean| / grid_native` histogramı
- [ ] %5 üzeri sapma sayısı raporla → tezde veri güvenilirliği kanıtı

### 1.6 JOIN (Bölüm 7)
```sql
SELECT a.*, b.grid_1m_std, b.grid_1m_max, b.grid_1m_min, b.grid_1m_range, b.n_minutes_observed
FROM "15min_austin.parquet" a
LEFT JOIN "1min_agg_15min.parquet" b
    ON a.dataid = b.dataid
    AND time_bucket(INTERVAL '15 minutes', a.ts_utc) = b.ts_utc_15min
```
Çıktı: `data/parquet/15min_merged.parquet`

### 1.7 net_load + data_quality_flag (Bölüm 8)
- [ ] `net_load = grid - coalesce(solar,0) - coalesce(solar2,0)`
- [ ] `data_quality_flag`: 0=temiz, 1=n_minutes_observed<10, 2=doldurulamaz boşluk

### 1.8 Imputation (Bölüm 9)
- [ ] **Gap ≤3 bucket (≤45 dk):** lineer interpolasyon (`pandas interpolate(method='linear')`)
- [ ] **Gap 4–16 bucket (1–4 saat):** forward fill (`ffill(limit=16)`)
- [ ] **Gap >16 bucket:** `data_quality_flag=2`; `create_windows()` içinde atlanacak
- [ ] İmputation öncesi/sonrası eksik satır tablosu
- Çıktı: `data/parquet/15min_imputed.parquet`

### 1.9 Weather Entegrasyonu (Bölüm 10)
Birincil kaynak: `data/raw/open-meteo-30.26N97.69W157m.csv` (ağ / API anahtarı gerekmez). CSV yoksa notebook isteğe bağlı `fetch_weather_austin()` (Open-Meteo Archive REST, yine anahtarsız) dener.

```python
from pathlib import Path
from pecan_forecasting.features import (
    load_weather_from_openmeteo_export_csv,
    merge_weather_hourly_ts_utc,
)

weather_df = load_weather_from_openmeteo_export_csv(Path("data/raw/open-meteo-30.26N97.69W157m.csv"))
# weather_df → data/parquet/weather_austin_2018.parquet
# df_imputed ile: merge_weather_hourly_ts_utc(df_imputed, weather_df)
# CDD / HDD fonksiyon içinde
```
Çıktı: `data/parquet/weather_austin_2018.parquet` + `data/parquet/15min_clean.parquet`

---

## Aşama 1.5 — Qdrant Vektör Katmanı (Lokal - M4 Mac)

> Notebook: `notebooks/04_qdrant_ingestion.ipynb` | Araç: `qdrant-client` | ADR-007

### 1.5.1 Bağlantı ve Collection Kurulumu
- [ ] `.env` → `QDRANT_API_KEY`, `QDRANT_ENDPOINT` (eu-central-1)
- [ ] `src/pecan_forecasting/vector_store.py` → `QdrantStore` sınıfı
- [ ] `pecan_load_windows` collection: 96-dim, Cosine mesafe
- [ ] `pecan_household_profiles` collection: ~20-dim, Euclidean mesafe

### 1.5.2 Window Vektörleştirme
```python
from pecan_forecasting.features import create_windows, fit_and_save_scaler, chronological_split
# Scaler sadece train üzerine fit; val/test transform
# create_windows(lookback=96, horizon=4) → X[N, 96, F]
# X[:, :, net_load_idx] → 96-dim vektör
```

### 1.5.3 Batch Upsert
- [ ] Payload: `dataid`, `ts_start_utc`, `ts_end_utc`, `season`, `is_weekend`, `cdd_mean`, `split`, `data_quality_ok`
- [ ] Tahmini boyut: 25 hane × ~35,000 pencere ≈ 875,000 vektör
- [ ] `scripts/ingest_to_qdrant.py` → Colab/CLI için standalone script

### 1.5.4 Doğrulama
- [ ] `search_similar(query_window, k=5, filter={"season": "summer"})` örnek sorgu
- [ ] Collection info: nokta sayısı, vektör boyutu

---

## Aşama 2 — EDA ve Feature Engineering (Lokal - M4 Mac) ✅ TAMAMLANDI (2026-05-13)

> Notebook: `notebooks/03_initial_eda.ipynb` (10 bölüm, yeniden yazıldı) | Feature mantığı `src/pecan_forecasting/features.py`

**DURUM:** Tamamlandı. Girdi: `data/parquet/15min_clean.parquet` (876k × 94). Çıktı: `data/parquet/15min_eda.parquet` (876k × 72, 59 MB).

**Sonuçlar:**
- 65 kolon drop (42 cihaz ≥95% boş, 19 cihaz 50-95% boş, 3 hava NaN, solar2 NaN)
- solar_owner: 19 hane solar var, 6 yok
- lag_96 doluluk: %98.9 (hedef ≥98% ✓)
- corr(net_load, lag_96) = 0.71 (güçlü otokorelasyon ✓)
- Üretilen: missingness_bands.png, solar_segment_compare.png, seasonal_profiles.png, volatility_analysis.png, acf_pacf.png, solar_calibration.png, appliance_share.png, correlation_core.png
- Tablolar: eda_feature_catalog.csv, missingness_summary.csv, dataset_summary.csv

### 2.1 EDA — Bölüm 1: Kurulum ve Genel Bakış
- [ ] Raw `15minute_data_austin.csv` pandas ile oku (tüm veri, 165 MB → manageable)
- [ ] `net_load = grid - coalesce(solar,0) - coalesce(solar2,0)` hesapla
- [ ] `local_15min` → UTC'ye parse et, timestamp index yap
- [ ] `display(df.describe())`, dtype tablosu, boyut
- [ ] Eksik değer ısı haritası: hangi kolonlarda ne kadar eksik?

### 2.2 EDA — Bölüm 2: Hane Profili Tablosu
- [ ] Her `dataid` için: kayıt sayısı, `net_load` ortalaması/std, solar var mı, tarih aralığı, en uzun kesinti (konsekütif NaN sayısı)
- [ ] `display(household_profile_df.sort_values('net_load_mean', ascending=False))`

### 2.3 EDA — Bölüm 3: Zaman Serisi Görselleştirme
- [ ] 3 örnek hane için 2018 tam yıl `net_load` çizgi grafiği (üst üste veya subplots)
- [ ] DST geçiş tarihlerinde dikey kırmızı çizgi: `2018-03-11`, `2018-11-04`
- [ ] Çıktı: `reports/figures/ts_sample_households.png`

### 2.4 EDA — Bölüm 4: Mevsimsel Profil (Texas için kritik)
- [ ] Aylık ortalama `net_load` — bar chart (Temmuz piki bekleniyor)
- [ ] Saatlik ortalama `net_load` — hafta içi vs hafta sonu karşılaştırması
- [ ] `is_summer` (Haziran–Ağustos) vs diğer aylar kutu grafiği (boxplot)
- [ ] Çıktı: `reports/figures/seasonal_profile.png`

### 2.5 EDA — Bölüm 5: Hedef Değişken Dağılımı
- [ ] `net_load` histogram (KDE ile) — tüm haneler
- [ ] `net_load` boxplot dataid bazlı — haneler arası fark ne kadar?
- [ ] Negatif net_load sayısı ve oranı (solar enjeksiyon)
- [ ] Çıktı: `reports/figures/target_distribution.png`

### 2.6 EDA — Bölüm 6: ACF / PACF Analizi (lag seçimi için kritik)
- [ ] 2 örnek hane için `net_load` ACF (100 lag = 25 saat)
- [ ] PACF — hangi lag'ların istatistiksel olarak anlamlı olduğunu gösterir
- [ ] Güçlü korelasyon beklenen lag'lar: lag 96 (24h), lag 192 (48h), lag 672 (7d)
- [ ] Çıktı: `reports/figures/acf_pacf.png`

### 2.7 EDA — Bölüm 7: Korelasyon ve Özellik İlişkileri
- [ ] `grid`, `solar`, `solar2`, ana cihaz kolonları korelasyon matrisi (heatmap)
- [ ] `net_load` vs `lag_96` scatter (basit lag ilişkisi)
- [ ] `net_load` vs saat × gün heatmap (pivot table)
- [ ] Çıktı: `reports/figures/feature_correlation.png`, `reports/figures/load_hour_heatmap.png`

### 2.8 EDA — Bölüm 8: Veri Kalitesi
- [ ] Ay bazlı eksik `net_load` bucket sayısı (bar chart)
- [ ] Hane × ay eksiklik matrisi (heatmap)
- [ ] Çıktı: `reports/figures/data_quality_heatmap.png`

### 2.9 Feature Engineering — Tabular ML İçin Özellik Matrisi
`LazyPredict` ve diğer sklearn modelleri tabular format ister (satır = örnek, sütun = özellik). Pencere tensörü değil, düz özellik matrisi gerekli:

```
Her 15dk satır için özellikler:
 ├── lag_96        → net_load değeri tam 24 saat önce (hane bazlı)
 ├── lag_192       → 48 saat önce
 ├── lag_672       → 7 gün önce
 ├── rolling_mean_96  → geçmiş 24 saatin ortalaması
 ├── rolling_std_96   → geçmiş 24 saatin std'si (volatilite sinyali)
 ├── hour_sin/cos  → gün içi döngüsel konum
 ├── dow_sin/cos   → hafta içi döngüsel konum
 ├── month_sin/cos → yıllık döngüsel konum
 ├── is_weekend    → 0/1
 ├── is_holiday    → 0/1 (Texas takvimi)
 └── dataid        → haneler arası sabit etki için (LabelEncoded)
Hedef: net_load (t) → tek adım ileri tahmin
```

- [ ] `features.py`'deki `add_temporal_features()` ve `add_lag_features()` kullanılacak
- [ ] Lag üretimi hane bazlı (`groupby("dataid")`) — dataid sızıntısı olmayacak
- [ ] NaN satırlar dropna ile temizlenecek (lag nedeniyle başlangıç ~672 satır)
- [ ] Kronolojik split: train %80, test %20 (LazyPredict için val gerekmez)
- [ ] StandardScaler sadece train üzerine fit; `checkpoints/scaler_train.pkl`
- [ ] Çıktı: `X_train`, `X_test`, `y_train`, `y_test` (parquet olarak kaydet)

### 2.10 LazyPredict Baseline (notebooks/04_baseline_model.ipynb içinde)
- [ ] `pip install lazypredict` (requirements'a da ekle: `lazypredict>=0.2`)
- [ ] `LazyRegressor(verbose=0, ignore_warnings=True, custom_metric=None)`
- [ ] Tüm sklearn regressor modelleri otomatik dener (~25 model)
- [ ] Metrikler: R2, RMSE, MAE, eğitim süresi
- [ ] İlk 10 model tablo + bar chart görsel
- [ ] **Uyarı:** LazyPredict shuffle yapar → biz X_train/X_test'i kronolojik olarak önceden böleceğiz; `fit(X_train, X_test, y_train, y_test)` API'si ile doğrudan geçeceğiz
- [ ] En iyi 3 modeli manuel olarak hiperparametre tuning için not et
- [ ] Persistence baseline ile karşılaştır: `ŷ(t) = y(t-96)` — LAZYPREDİCT'in üzerine çıkamıyorsa özellik sorununa işaret eder
- [ ] Çıktı: `reports/figures/lazypredict_results.png`, `experiments/experiment_log.md`'e kayıt

### 2.11 Zamansal Özellikler + Tatil Takvimi (features.py)
- [ ] `add_temporal_features()` — zaten yazılmış, `ts_col="local_15min"` ile çağrılacak
- [ ] `add_lag_features()` — zaten yazılmış, `lags=[96, 192, 672]`, `rolling_windows=[96]`

### 2.12 Korelasyon / VIF Analizi
- [ ] Feature korelasyon matrisi → `reports/figures/feature_correlation.png`
- [ ] VIF > 10 olan özellikler çıkar veya birleştir

### 2.13 Kronolojik Bölme + Scaler Fit & Persist
- [ ] Train %70 / Val %15 / Test %15 (derin öğrenme için)
- [ ] StandardScaler sadece train'e fit; `checkpoints/scaler_train.pkl`

### 2.14 Pencereleme (Windowing) → Tensör
- [ ] `create_windows(lookback=96, horizon=4)` → `[batch, 96, n_features]`
- [ ] PyTorch `Dataset` sınıfı `src/pecan_forecasting/data.py` içine yazılacak

---

## Aşama 3 — Baseline Modelleme ve Colab Altyapısı (Colab Pro)

> GPU: V100 / A100 | Veri transferi: Google Drive → `/content/`

### 3.1 Veri Transferi ve Colab Altyapısı
- [ ] İşlenmiş Train/Val/Test Parquet dosyaları Google Drive'a yüklenecek.
- [ ] Colab başlangıç scripti: Drive → `/content/data/` kopyalama (I/O hızlandırması).
- [ ] Colab runtime kesintisi durumu için checkpoint her epoch kaydedilecek.

```python
# Colab başlangıç — drive_to_local.py
import shutil, os
shutil.copytree("/content/drive/MyDrive/pecan/data", "/content/data")
```

### 3.2 PyTorch Lightning DataModule
- [ ] `PecanDataModule(pl.LightningDataModule)` sınıfı yazılacak.
- [ ] `num_workers` optimize edilecek (Colab GPU'yu I/O için beklettirmemek için tipik: 4).
- [ ] `pin_memory=True` GPU transferini hızlandırır.

### 3.3 Baseline Sırası
Karmaşık modele geçmeden önce aşağıdaki sırayla taban metrikler oluşturulacak:

| # | Model | Açıklama |
|---|-------|----------|
| 1 | Persistence | `ŷ(t) = y(t-1)` — en basit |
| 2 | Seasonal Naive | `ŷ(t) = y(t - 96*7)` — aynı saat, geçen hafta — **en zorlu rakip** |
| 3 | Linear Regression | Lag features ile |
| 4 | XGBoost | Tree tabanlı, lag + temporal features ile |

- [ ] Her baseline için MAE, RMSE, MAPE hesaplanacak ve `experiments/experiment_log.md`'e kaydedilecek.

---

## Aşama 4 — Hibrit Mimari Eğitimi (Colab Pro)

### 4.1 CNN Feature Extractor (`src/pecan_forecasting/models/cnn.py`)
- [ ] `Conv1dBlock`: `Conv1d → BatchNorm → ReLU → MaxPool` yığını.
- [ ] Çıktı boyutu: `[batch, cnn_channels, reduced_seq]` → flatten → `[batch, cnn_out_dim]`.
- [ ] Yerel dalgalanmaları (ani enerji artışları) yakalamak için kernel_size: 3-7 arası.

### 4.2 Temporal Fusion Transformer (`src/pecan_forecasting/models/tft.py`)
- [ ] Variable Selection Network (VSN): her adım için özellik önem ağırlıkları.
- [ ] Encoder LSTM: geçmiş bağlamı kodlar.
- [ ] Multi-Head Attention: uzun vadeli bağımlılıkları yakalar.
- [ ] Gated Residual Network (GRN): gradient akışını dengeler.
- [ ] Quantile çıktı başlığı: q10, q50, q90.

### 4.3 Mimari Entegrasyon (`src/pecan_forecasting/models/hybrid.py`)
- [ ] `nn.Linear(cnn_out_dim, tft_d_model)` projeksiyon katmanı.
- [ ] CNN çıktısı + ham özellikler VSN'e birlikte verilecek.
- [ ] Boyut uyuşmazlığı projeksiyon üzerinden çözülür, gradient akışı korunur.

```python
class CNNTFTHybrid(nn.Module):
    def __init__(self, cnn_out_dim, tft_d_model, ...):
        self.cnn = Conv1dBlock(...)
        self.proj = nn.Linear(cnn_out_dim, tft_d_model)
        self.tft = TemporalFusionTransformer(d_model=tft_d_model, ...)

    def forward(self, x):
        cnn_feat = self.proj(self.cnn(x))   # [batch, d_model]
        return self.tft(x, cnn_feat)         # [batch, horizon, n_quantiles]
```

### 4.4 Model Eğitimi
- [ ] QuantileLoss (q10, q50, q90) ile eğitim.
- [ ] Learning rate warmup: cosine annealing veya linear warmup (ilk 5 epoch).
- [ ] Gradient clipping: `max_norm=1.0`.
- [ ] Early Stopping: Val loss 10 epoch iyileşmezse dur.
- [ ] W&B entegrasyonu: her run için config, metrikler ve model ağırlıkları loglanacak.
- [ ] Hyperparameter arama: W&B Sweeps veya Optuna ile `d_model`, `n_heads`, `dropout`, `lr` optimize edilecek.

---

## Aşama 5 — Model Yorumlanabilirliği / XAI (Colab Pro)

> Dosya: `src/pecan_forecasting/explainability.py`

### 5.1 TFT Native VSN Variable Importance
- [ ] VSN softmax ağırlıklarından değişken önemleri çıkarılacak (her zaman adımı için).
- [ ] Bar grafik: hangi feature'ın tahmine en çok katkı yaptığı.
- [ ] `reports/figures/vsn_importance.png` olarak kaydedilecek.

### 5.2 Attention Weight Heatmap
- [ ] Multi-Head Attention ağırlıkları `forward` hookları ile çıkarılacak.
- [ ] Heatmap: x ekseni = geçmiş adımlar, y ekseni = tahmin adımları.
- [ ] Hangi geçmiş saatin tahmine en çok baktığını gösterir.
- [ ] `reports/figures/attention_heatmap.png` olarak kaydedilecek.

### 5.3 SHAP Entegrasyonu
- [ ] `shap.GradientExplainer` ile global feature importance hesaplanacak (tüm test seti).
- [ ] Summary Plot: `reports/figures/shap_summary.png`.
- [ ] Waterfall / Force Plot: akşam pik saatindeki 3-5 örnek tahmin için lokal açıklama.
- [ ] `reports/figures/shap_waterfall_*.png` olarak kaydedilecek.

---

## Aşama 6 — Tez ve Dokümantasyon (Lokal / Obsidian)

### 6.1 Görselleştirme
- [ ] Tahmin vs gerçekleşen karşılaştırma grafikleri: 300 DPI, tez fontu (Times New Roman veya Latin Modern).
- [ ] Hata dağılım grafikleri (residual histogram, Q-Q plot).
- [ ] Tüm görseller `reports/figures/` altına kaydedilecek; kaynak notebook referansı eklenecek.

### 6.2 Obsidian Entegrasyonu
- [ ] Bulgu özeti `second_brain/ana_not_defteri.md`'e işlenecek.
- [ ] Her model deneyi için `second_brain/experiment_notes.md`'e ayrıntılı not eklenecek.
- [ ] Mimari kararlar `second_brain/architecture_decisions.md`'e kaydedilecek.

### 6.3 Reproducibility Paketi
- [ ] `checkpoints/reproducibility.md`: kullanılan seed listesi, W&B run ID'leri, model ağırlık dosya isimleri.
- [ ] Son `requirements_local.txt` ve `requirements_colab.txt` repoya commit edilecek.
- [ ] W&B artifact olarak model ağırlıkları ve scaler nesneleri versiyonlanacak.

### 6.4 LaTeX Çıktısı
- [ ] Üniversite tez şablonu (`.sty` / `.cls`) `reports/latex/` altına eklenecek.
- [ ] Formüller ve metrikler tez standartlarına uygun şekilde yazılacak.
- [ ] Görseller `\includegraphics` ile referans edilecek.

---

## Paket Bağımlılıkları

| Paket | Kullanım | Ortam |
|-------|----------|-------|
| `duckdb>=0.10` | 2.4 GB CSV ETL, GROUP BY, JOIN, Parquet I/O | Lokal |
| `qdrant-client>=1.9` | Vektör ingest + similarity search | Lokal |
| `python-dotenv>=1.0` | `.env` okuma (QDRANT_API_KEY vb.) | Lokal |
| `requests-cache>=1.2` | Open-Meteo API cache | Lokal |
| `retry-requests>=2.0` | Open-Meteo API retry | Lokal |
| `pytz>=2024.1` | Timezone yardımcısı | Lokal |
| `openmeteo-requests>=0.2` | Hava verisi API | Lokal |
| `seaborn>=0.13` | İstatistiksel görselleştirme | Lokal |
| `holidays>=0.46` | Tatil takvimi (Texas) | Her iki |
| `shap` | XAI global/lokal açıklama | Colab |
| `wandb` | Experiment tracking | Colab |
| `optuna` | Hyperparameter arama | Colab |
| `pytorch-lightning` | Eğitim döngüsü | Colab |
| `lazypredict>=0.2` | ~25 sklearn model otomatik karşılaştırma | Lokal |
| `statsmodels>=0.14` | ACF/PACF analizi | Lokal |
| `joblib>=1.3` | Scaler persist | Her iki |

---

## Açık Riskler

- [ ] Colab Pro 24 saat runtime limiti: her epoch checkpoint kaydedilmeli.
- [ ] Google Drive → `/content/` I/O: büyük parquet için `gcsfs` alternatifi değerlendirilmeli.
- [ ] SHAP DeepExplainer + attention mekanizması uyumsuzluğu: VSN importance önce uygulanacak.
- [ ] Open-Meteo API cache: `requests-cache` ile tekrar üretilebilirlik sağlanmalı; `.cache` klasörü `.gitignore`'a ekle.
- [ ] Cross-check sapması: %5 üzeri oranı yüksekse 1min ve 15min veri hizalamasını kontrol et.
- [ ] Qdrant `pecan_load_windows` ~875,000 vektör: ingestion batch boyutu 256, toplam süre ~5-10 dk.
- [ ] `data_quality_flag=2` olan pencereler `create_windows()` içinde atlanmalı; bu pencere sayısı modelin train set boyutunu etkiler.
