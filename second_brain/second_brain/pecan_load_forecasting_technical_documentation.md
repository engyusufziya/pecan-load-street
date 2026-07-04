---
title: Pecan Load Forecasting — Teknik Dokümantasyon
project: pecan-load-forecasting
data_source: Pecan Street Dataport (Austin, TX)
hedef_degisken: net_load (kW, 15 dk)
veri_yili: 2018
hane_sayisi: 25
durum: Aşama 1–3 tamamlandı (ETL + EDA + Tabular ML Benchmark)
son_guncelleme: 2026-05-13
tags: [pecan-street, load-forecasting, time-series, cnn-tft, eda, baseline, lightgbm, catboost]
---

# Pecan Load Forecasting — Kapsamlı Teknik Dokümantasyon

> **Hedef kitle:** Projeyi hiç bilmeyen ama makine öğrenmesi / zaman serisi tahminine aşina bir teknik kişi.
> **Stil:** Engineering notebook + teknik rapor karışımı. Her bölümde "ne yapıldı?" sorusunun yanında **"neden bu şekilde yapıldı?"** sorusu yanıtlanır.
> **Repo kökü:** `/pecan-load-forecasting/`
> **Birincil hafıza:** [[ana_not_defteri]]
> **EDA detayları:** [[03_eda_dokumantasyon]] · **Veri sözlüğü:** [[veri_sozlugu]] · **Plan:** [[is_akisi_plani]] · **ADR:** [[architecture_decisions]]

---

## İçindekiler

1. [Project Overview](#1-project-overview)
2. [Repository & Project Structure](#2-repository--project-structure)
3. [Data Understanding](#3-data-understanding)
4. [Exploratory Data Analysis (EDA)](#4-exploratory-data-analysis-eda)
5. [Feature Engineering](#5-feature-engineering)
6. [Baseline Models](#6-baseline-models)
7. [Model Training Pipeline](#7-model-training-pipeline)
8. [Evaluation](#8-evaluation)
9. [Current Project Status](#9-current-project-status)
10. [Future Improvements](#10-future-improvements)
11. [Ek — Komut Hızlı Referansı](#11-ek--komut-h%C4%B1zl%C4%B1-referans%C4%B1)

---

## 1. Project Overview

### 1.1 Amaç

Bu proje, **Pecan Street Dataport** veri seti üzerinden Austin (Teksas) bölgesindeki **hane bazlı kısa-vadeli elektrik yük tahmini** (Short-Term Load Forecasting — STLF) için uçtan uca bir pipeline ve **CNN + Temporal Fusion Transformer (TFT)** hibrit mimarisinin tez kapsamında raporlanmasını amaçlar.

Bütün çalışma şu üç ana hedefe hizmet eder:

1. **Mühendislik:** 2.5 GB+ ham CSV verisinin tekrar üretilebilir biçimde tablo şemasına ve ML-hazır feature matrisine dönüştürülmesi.
2. **Bilimsel rapor:** Akademik tez için yeniden çalıştırılabilir EDA, baseline benchmark ve ileri model (CNN-TFT) sonuçlarının üretilmesi.
3. **Açıklanabilirlik:** Tahminlerin **neden** ortaya çıktığını gösteren XAI (VSN importance, attention heatmap, SHAP) çıktıları.

### 1.2 Problem Tanımı

- **Tip:** Tek-değişkenli (univariate) çoklu-hane panel zaman serisi tahmini, **çok-değişkenli özelliklerle** (multivariate features).
- **Hedef (target):** `net_load = grid - solar` (kW; bir hanenin şebekeden net çekişi).
- **Frekans:** 15 dakika.
- **Look-back window:** 96 adım = 24 saat.
- **Tahmin ufku (horizon):** 4 adım = 1 saat (CNN-TFT için planlanan; tabular ML şu an 1-adım tahmin yapıyor).
- **Panel:** 25 farklı `dataid` (hane), tam yıl 2018.

`net_load` özellikle güneş paneli sahibi hanelerde **negatif** olabilir (PV fazlası şebekeye enjekte edilir) — bu, sıradan tüketim tahmininden farklı bir dağılım üretir ve model tasarımını etkiler.

### 1.3 Veri Seti

| Özellik                | Değer                                                                             |
| ---------------------- | --------------------------------------------------------------------------------- |
| Kaynak                 | Pecan Street Dataport — Austin, TX                                                |
| Yıl                    | 2018 (tam yıl, 365 gün)                                                           |
| 15-dk CSV              | `15minute_data_austin.csv` (165 MB, 873 286 satır, 79 ham kolon)                  |
| 1-dk CSV               | `1minute_data_austin.csv` (2.4 GB, ~13.1 M satır)                                 |
| 1-s CSV                | `1s_data_austin_file1.csv` (38 GB, **proje dışı** — yalnızca Q1 2018)             |
| Hane sayısı (`dataid`) | 25                                                                                |
| Çekirdek kolonlar      | `dataid`, `local_15min`, `grid`, `solar`, `leg1v`, `leg2v` + ~60 cihaz alt-ölçümü |
| Zaman dilimi           | Yerel CST/CDT (offset bilgisi string içinde: `2018-01-10 07:54:17-06`)            |
| Hava verisi            | Open-Meteo Archive **yerel CSV** (`open-meteo-30.26N97.69W157m.csv`, 8 760 saat)  |

> **Neden 1s verisi dışlandı?** 1-saniye dosyası sadece Q1 2018'i (Oca 10 – Mar 31) kapsıyor; tam yıl mevsimsellik (Texas yazı, Kasım/Mart DST geçişleri) için yetersiz. 38 GB → işlem maliyeti yüksek, kazanım düşük. Bkz. ADR-001 revize ([[architecture_decisions]]).

### 1.4 Forecasting Hedefi

- **Birincil senaryo (`B_tight`):** `grid`, `solar`, `grid_1m_mean` **hariç** sadece türetilmiş feature'larla 1-adım ileri tahmin → **sızıntı (leakage) riski minimum**, üretim koşuluna en yakın senaryo.
- **Karşılaştırma senaryosu (`A_wide`):** `grid` ve `solar` anlık değerleri **dahil** → sızıntı büyüklüğünü görmek için referans (`grid` zaten `net_load = grid - solar` formülünde yer aldığından **trivially leak** olur; tez için bilinçli olarak yan yana gösterilir).
- **Çok-quantile (CNN-TFT):** q10 / q50 / q90 (pinball kaybı). Tabular ML'de tek nokta tahmini (q50 eşdeğeri) yapıldı; çok-quantile yalnızca CNN-TFT aşamasında devreye girer.

### 1.5 Kullanılan Teknolojiler

| Katman | Araç | Sürüm / Not |
|---|---|---|
| ETL / SQL | DuckDB | `duckdb>=0.10`, in-process, columnar, Parquet native |
| Veri | pandas, pyarrow, parquet (ZSTD) | `pandas>=2.0`, `pyarrow>=14.0` |
| Görselleştirme | matplotlib, seaborn | `seaborn>=0.13` |
| Klasik ML | scikit-learn, LightGBM, XGBoost, CatBoost | `scikit-learn>=1.3`, `lightgbm>=4.3`, `xgboost>=2.0`, `catboost>=1.2` |
| Zaman serisi | statsmodels (ACF/PACF) | `statsmodels>=0.14` |
| Derin öğrenme | PyTorch (CNN, TFT, hibrit iskelet) | `torch>=2.0` |
| Tatil takvimi | `holidays` (US/TX) | `holidays>=0.46` |
| Hava verisi | Open-Meteo CSV + Archive REST API (anahtarsız) | `openmeteo-requests`, `requests-cache`, `retry-requests` |
| Vektör (planlanan) | Qdrant Cloud (eu-central-1) | `qdrant-client>=1.9` (ADR-007) |
| Notebook | Jupyter, ipykernel | Python 3.13.10 |
| Diğer | joblib (scaler persist), python-dotenv | — |

Donanım: M4 Mac (lokal ETL + EDA + tabular ML); Colab Pro GPU planlanan (CNN-TFT eğitimi için).

---

## 2. Repository & Project Structure

### 2.1 Klasör Hiyerarşisi

```
pecan-load-forecasting/
├── data/
│   ├── raw/            # Orijinal CSV'ler — asla değiştirilmez, git'e girmez
│   ├── parquet/        # ETL çıktıları (15min_*, 1min_*, weather)
│   ├── processed/      # Feature mühendisliği sonrası ileri çıktılar (rezerv)
│   └── samples/        # Hızlı testler için küçük örnekler (rezerv)
├── notebooks/
│   ├── 01_schema_check.ipynb       # Şema kontrolü ve ilk veri keşfi
│   ├── 02_csv_to_parquet.ipynb     # ETL pipeline (DuckDB)
│   ├── 03_initial_eda.ipynb        # EDA + Feature Audit
│   ├── 04_baseline_model.ipynb     # Tabular ML Benchmark
│   ├── 05_tft_prototype.ipynb      # (placeholder) CNN-TFT prototip
│   └── 06_explainability_check.ipynb  # (placeholder) XAI
├── src/pecan_forecasting/
│   ├── data.py            # load_eda_dataset, chronological_split, FEATURE_SETS
│   ├── features.py        # Lag, rolling, temporal, weather entegrasyonu
│   ├── metrics.py         # MAE/RMSE/MAPE/SMAPE/Pinball + baselines
│   ├── trainer.py         # set_seed, save/load_checkpoint
│   ├── explainability.py  # VSN importance, attention heatmap, SHAP
│   └── models/
│       ├── cnn.py         # LocalCNNExtractor
│       ├── tft.py         # TemporalFusionTransformer (VSN + LSTM + MHA + GRN)
│       └── hybrid.py      # CNNTFTHybrid + quantile_loss
├── scripts/
│   ├── convert_csv_to_parquet.py
│   ├── create_sample.py
│   ├── train_baseline.py
│   ├── train_hybrid.py
│   └── train_tft.py
├── checkpoints/        # Eğitilmiş modeller + scaler dosyaları
│   ├── lgb_B.pkl
│   ├── catboost_B.cbm
│   ├── xgb_B.ubj
│   ├── scaler_train.pkl
│   └── reproducibility.md
├── experiments/        # Deney günlüğü
├── reports/
│   ├── figures/        # 27 PNG çıktısı (EDA + benchmark)
│   ├── tables/         # model_benchmark.csv, eda_feature_catalog.csv, …
│   └── thesis_notes.md
├── logs/
├── second_brain/
│   ├── second_brain/   # Obsidian vault (ana_not_defteri, ADR, plan, EDA dokümantasyonu, veri sözlüğü)
│   └── obsidian/       # Bu dosya (kapsamlı teknik dokümantasyon)
├── .cursor/rules/      # agent.md, data_rules.md, modeling_rules.md, thesis_rules.md
├── .cursorrules
├── requirements_local.txt
├── requirements_colab.txt
└── README.md
```

### 2.2 Klasör ve Notebook Rolleri

| Klasör / Dosya | Rol | Neden? |
|---|---|---|
| `data/raw/` | **Salt-okunur** ham CSV'ler | Reproducibility için orijinali korumak şarttır; ETL hatasında geri dönüş noktası. |
| `data/parquet/` | Tüm türetilmiş tablolar (Parquet, ZSTD) | CSV'den 5–10× daha küçük, sütun bazlı okuma, dtype korunur. |
| `notebooks/` | İnsan-okunabilir adım adım pipeline | Tezde figür/tablo kaynağı; her notebook tek bir aşamayı kapsar. |
| `src/pecan_forecasting/` | Tekrar kullanılan kütüphane kodu | Notebook'lar bu modülü import eder → DRY ilkesi (`agent.md`). |
| `scripts/` | CLI'dan çalıştırılabilir tek-amaçlı script'ler | Colab veya batch koşu için. |
| `checkpoints/` | Eğitilmiş model + scaler artefaktları | Tahmin tekrarı + W&B alternatifi yerel kayıt. |
| `experiments/` | `experiment_log.md` — koşulan deneylerin tarihçesi | Tezde referans + ablation tablosu. |
| `reports/figures/` | 300 DPI PNG → tez figürleri | Notebook çıktıları otomatik buraya yazılır. |
| `reports/tables/` | CSV özet tabloları | Tez tablolarına doğrudan kaynak. |
| `second_brain/second_brain/` | Obsidian vault (Türkçe notlar, ADR, plan, EDA dokümantasyonu) | Proje hafızası; `agent.md` kuralı uyarınca her oturum başında okunur. |
| `.cursor/rules/` | Cursor AI agent kuralları | `data_rules.md`, `modeling_rules.md` agent davranışını sınırlar. |

### 2.3 Notebook → Çıktı Haritası

| Notebook | Girdi | Çıktı | Durum |
|---|---|---|---|
| `01_schema_check.ipynb` | `15minute_data_austin.csv` | Hücre içi keşif çıktıları | ✅ Tamamlandı (2026-05-11) |
| `02_csv_to_parquet.ipynb` | 1min + 15min + weather CSV | `15min_clean.parquet` (876k × 94) | ✅ Tamamlandı (2026-05-12) |
| `03_initial_eda.ipynb` | `15min_clean.parquet` | `15min_eda.parquet` (876k × 72) + 9 figür + 4 tablo | ✅ Tamamlandı (2026-05-13) |
| `04_baseline_model.ipynb` | `15min_eda.parquet` | `model_benchmark.csv` + 3 figür + 3 checkpoint | ✅ Tamamlandı (2026-05-13) |
| `05_tft_prototype.ipynb` | `15min_eda.parquet` | CNN-TFT metrikleri | ⏳ Planlanan |
| `06_explainability_check.ipynb` | Eğitilmiş TFT + test set | VSN importance + attention heatmap + SHAP | ⏳ Planlanan |

---

## 3. Data Understanding

### 3.1 Pecan Street — Veri Seti Yapısı

Pecan Street Dataport, Austin (TX) ve çevresindeki hanelerden toplanan **devre bazlı** enerji tüketim verisini içerir. Her hane için:

- **`grid` (kW):** Şebekeden çekilen anlık güç (devre giriş ölçüm cihazı).
- **`solar`, `solar2` (kW):** Çatı tipi PV panellerden alınan üretim. `solar2` ikinci dizi içindir (bu veri setinde **%100 NaN**, kalıcı olarak drop edildi).
- **`leg1v`, `leg2v` (V):** İki fazın hat gerilimleri. Modelde feature olarak kullanılmaz.
- **Cihaz kolonları (~60 adet):** `air1` (klima), `furnace1`, `dishwasher1`, `refrigerator1`, `microwave1`, `oven1`, `pool1`, … her cihazın anlık güç tüketimi.

Cihaz sütunlarının çoğunda %50+ NaN bulunur; çünkü her hanede her cihaz alt-ölçer kurulu değildir. EDA'da bu durum sistematik biçimde adreslenir (Bölüm 4).

### 3.2 Zaman Çözünürlüğü ve UTC Hizalama

| Veri | Frekans | Boyut | Zaman kolonu |
|---|---|---|---|
| `1minute_data_austin.csv` | 1 dakika | ~13.1 M satır | `localminute` (string, offset içerir) |
| `15minute_data_austin.csv` | 15 dakika | 873 286 satır | `local_15min` (string, offset içerir) |
| Open-Meteo CSV | 1 saat | 8 760 satır | `time` (UTC) |

**Kritik karar — UTC hizalama (ADR-006):** CSV timestamp stringleri offset içerir (örn. `2018-01-10 07:54:17-06`). DuckDB'nin doğrudan `TIMESTAMPTZ`'a çevirme girişimi pytz tabanlı hatalara yol açtığı için aşağıdaki **manuel offset aritmetiği** kullanıldı:

```sql
ts_utc = strptime(substr(col, 1, 19), '%Y-%m-%d %H:%M:%S')
         - (CAST(substr(col, 20) AS INT) * INTERVAL '1 hour')
```

Bu yaklaşım:

- **Kasım 4 fall-back (saatler 1 saat geri alındı):** Yerel 01:00–01:59 iki kez yaşanır. CSV'de `-05` ve `-06` offsetli iki farklı kayıt olduğundan UTC değerleri farklıdır → çakışma yoktur (notebook'ta `nunique == count` ile doğrulandı).
- **Mart 11 spring-forward (saatler 1 saat ileri alındı):** Yerel 02:00–02:59 hiç yaşanmaz. UTC tarafında bu yalnızca `n_minutes_observed < 15` olarak görünür.

### 3.3 Hedef Değişken: `net_load`

```
net_load(t) = grid(t) - solar(t) - solar2(t, fillna=0)
```

- `solar2` veri setinde tamamen NaN olduğundan etkin formül: `net_load = grid - solar`.
- **Pozitif net_load:** Hane şebekeden çeker (klasik tüketim).
- **Negatif net_load:** Hane şebekeye besler (PV fazlası enjeksiyonu) — solar sahibi 19 hanede yaygın.

**Tezde `net_load` (gross load değil, *net*) seçildi (ADR-002):**
- `grid` üzerinden tahmin yapılırsa solar sahibi hanelerde işaret değişkenliği modeli karıştırır.
- Solar üretimini ayrı tahmin etmek yerine, son kullanıcı için anlamlı olan `net` değeri doğrudan modellenir.

### 3.4 Eksik Veri Analizi (ETL Sonrası Özeti)

ETL pipeline'ı tamamlandıktan sonra `15min_clean.parquet` üzerinde `data_quality_flag` dağılımı:

| Flag | Anlam | Pay |
|---|---|---|
| `0` | Temiz orijinal veri | **%99.10** |
| `1` | Küçük gap (≤ 3 bucket = 45 dk) → lineer interpolasyon | dağıtık (`n_minutes_observed < 10`) |
| `2` | Büyük gap (> 16 bucket = 4 saat) → doldurulamadı, model pencerelerinde atlanır | **%0.90** |

> Veri kalitesi son derece yüksek; baseline ve CNN-TFT eğitimi için `flag == 2` satırları `load_eda_dataset(drop_flag2=True)` ile düşürülür.

### 3.5 Boyut Özeti

| Aşama | Satır | Kolon | Disk |
|---|---|---|---|
| Ham 1-dk CSV | ~13.1 M | 80+ | 2.4 GB |
| Ham 15-dk CSV | 873 286 | 79 | 165 MB |
| `15min_austin.parquet` (ts_utc eklenmiş) | 873 286 | 80 | 13.7 MB |
| `1min_agg_15min.parquet` (volatilite agg) | ~876 k | 8 | 16.7 MB |
| `15min_merged.parquet` (JOIN sonrası) | 876 000 | 86 | 29.3 MB |
| `15min_imputed.parquet` | 876 000 | 87 | 33.8 MB |
| **`15min_clean.parquet` (ETL final)** | **876 000** | **94** | **35.2 MB** |
| **`15min_eda.parquet` (ML hazır)** | **876 000** | **72** | **61.6 MB** |
| `weather_austin_2018.parquet` | 8 760 | 5 | 83 KB |

> `15min_eda.parquet` ham `15min_clean.parquet`'ten **daha büyük** çünkü 18+ türetilmiş feature (lag, rolling, sin/cos, has_*, daily_kwh, …) eklendi; ancak dtype optimizasyonu (float64 → float32, int8 bayraklar) ile %35 bellek kazanımı sağlandı.

### 3.6 Örnek Veri Yapısı

`15min_eda.parquet` ilk satırlar (kısaltılmış, 72 kolondan 12'si):

| ts_utc | dataid | net_load | grid | solar | lag_1 | lag_96 | hour_sin | temperature_2m | CDD | solar_owner | data_quality_flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2018-01-01 06:00 UTC | 661 | 0.32 | 0.32 | 0.0 | 0.28 | NaN | -0.866 | 4.1 | 0.0 | 0 | 0 |
| 2018-01-01 06:15 UTC | 661 | 0.41 | 0.41 | 0.0 | 0.32 | NaN | -0.793 | 4.0 | 0.0 | 0 | 0 |
| … | … | … | … | … | … | … | … | … | … | … | … |
| 2018-07-15 18:00 UTC | 661 | 4.82 | 4.82 | 0.0 | 4.55 | 4.13 | -0.500 | 36.2 | 17.9 | 0 | 0 |

> NaN'lar `lag_96` için yalnızca yılın **ilk 24 saatinde** beklenir (sızıntı önleme için shift). Doluluk oranı **%98.9** → hedef eşik (≥%98) sağlandı.

---

## 4. Exploratory Data Analysis (EDA)

> Notebook: `notebooks/03_initial_eda.ipynb` (37 hücre, 10 bölüm)
> Detaylı dokümantasyon: [[03_eda_dokumantasyon]]
> Veri sözlüğü: [[veri_sozlugu]]

### 4.1 EDA'nın Amacı ve Akışı

EDA'nın **iki** amacı vardır:
1. **Veri kalite kararları**: 94 ham kolondan kaçı gerçekten kullanılabilir? Hangileri drop edilmeli?
2. **Feature mühendisliği** için bilimsel temel: hangi lag'lar otokorelasyona göre anlamlı, hangi cihaz türevleri faydalı, solar sahipliği nasıl segmentlenmeli?

Bu notebook ETL çıktısı `15min_clean.parquet`'i (94 kolon) alır, 65 kolon drop eder, 18+ yeni feature türetir ve ML-hazır `15min_eda.parquet`'i (72 kolon) üretir.

### 4.2 Bölüm 1–2: Eksiklik Denetimi (Missingness Audit)

Eksik değerler için **4-bantlı eksiklik analizi**:

| Bant | Aralık | Kolon Sayısı | Karar |
|---|---|---|---|
| `<5%` (tam dolu) | 0–5 % | **19** | `keep_core` (doğrudan tutulur) |
| `5–50%` (kısmi) | 5–50 % | **10** | `keep_appliance_flag` (büyük cihazlar) |
| `50–95%` (yoğun) | 50–95 % | **23** | büyük çoğunluk drop, 1 kolon flag |
| `≥95%` (boş) | ≥ 95 % | **42** | tümü drop |

**Görsel:** `reports/figures/missingness_bands.png` (4 panelde her bandın kolon listesi)

```python
miss = (df_raw.isna().mean() * 100).round(4).sort_values(ascending=False)

def miss_band(m):
    if m < 5:   return '<5% (tam dolu)'
    if m < 50:  return '5-50% (kısmi)'
    if m < 95:  return '50-95% (yoğun eksik)'
    return '>=95% (neredeyse boş)'
```

### 4.3 Bölüm 3: Kolon Karar Tablosu — 65 Kolon Drop

| Grup | Sayı | Açıklama |
|---|---|---|
| Hava verisi (CSV'de yok) | 3 | `relative_humidity_2m`, `shortwave_radiation`, `wind_speed_10m` (Open-Meteo CSV yalnızca sıcaklık ihraç eder) |
| `solar2` | 1 | %100 NaN; Pecan hanelerinde ikinci PV dizisi yok |
| Cihaz `≥95%` boş | 42 | Havuz, jakuzi, ısıtıcı2, çamaşır kurutucu (gas), ek araba şarjı, vb. — yalnızca 0–1 hanede mevcut |
| Cihaz `50–95%` boş, haneye özgü | 19 | Yatak odası, garaj, ofis devreleri — model genelleme yapamaz |

**Korunan 29 ham kolon:**

| Karar | Kolonlar |
|---|---|
| `keep_core` (18) | `ts_utc`, `dataid`, `local_15min`, `data_quality_flag`, `net_load`, `grid`, `solar`, `leg1v`, `leg2v`, `grid_1m_mean/std/min/max/range`, `n_minutes_observed`, `temperature_2m`, `CDD`, `HDD` |
| `keep_appliance_flag` (11) | `air1`, `furnace1`, `dishwasher1`, `clotheswasher1`, `refrigerator1`, `microwave1`, `disposal1`, `drye1`, `kitchenapp1`, `kitchenapp2`, `oven1` |

> Karar tablosu CSV olarak `reports/tables/eda_feature_catalog.csv` dosyasına yazılır (94 satır).

### 4.4 Bölüm 4: Hane Segmentasyonu — `solar_owner`

```python
solar_mean_per_hh = df.groupby('dataid')['solar'].mean()
solar_owner_ids   = set(solar_mean_per_hh[solar_mean_per_hh >= 0.05].index)
df['solar_owner'] = df['dataid'].isin(solar_owner_ids).astype('int8')
```

| Segment | Hane sayısı |
|---|---|
| `solar_owner=1` | **19** |
| `solar_owner=0` | **6** |

**Neden 0.05 kW eşiği?** Çok küçük pozitif değerler sensör gürültüsü; 0.05 kW gerçek PV üretimi olan haneleri gürültüden ayırır.

**Bulgular:**
- Solar sahiplerinde `net_load` ortalaması ≈ **0.0** kW (gündüz enjeksiyon, akşam tüketim dengelenir).
- Solar olmayan hanelerde ortalama **1.30** kW.
- Yaz aylarında segmentler arası fark en büyük (öğle saatleri solar üretim piki).

Çıktı: `reports/figures/solar_segment_compare.png`

### 4.5 Bölüm 5: `net_load` Betimleyici İstatistikler

| İstatistik | Tüm haneler | Solar yok (6) | Solar var (19) |
|---|---|---|---|
| Ortalama (kW) | 0.295 | 1.295 | -0.021 |
| Std | 2.411 | 1.209 | 2.601 |
| Medyan | 0.529 | 0.789 | 0.436 |
| Min | -16.337 | (pozitif) | -16.337 |
| Maks | 15.593 | 3.627 (p95) | 15.593 |
| p5 | (kümeye göre) | 0.290 | -5.575 |
| p95 | (kümeye göre) | 3.627 | 3.863 |
| `net_load < 0` oranı | **%24.37** | ~0% | ~%32 |

**Yorum:**
- Dağılım **sağa çarpık** (long right tail): ani yüksek tüketim olayları (klima açılışı, fırın).
- Sıfır civarında yoğun küme: gece ve düşük tüketim saatleri.
- Q-Q plot normalden belirgin sapma → modelleme öncesi **robust scaling / log transform** değerlendirilmeli (özellikle lineer modeller için).

Çıktı: `reports/figures/net_load_distribution.png`

### 4.6 Bölüm 6: Mevsimsel Profil — Texas Yazı

```python
# Aylık ortalama
monthly = df_clean.groupby('month')['net_load'].mean()

# Saat × Ay ısı haritası
pivot = df_clean.pivot_table(values='net_load', index='hour', columns='month', aggfunc='mean')
```

**Bulgular:**
- **Temmuz–Ağustos**: yılın en yüksek aylık ortalamaları (klima yükü).
- **Ocak**: ikinci zirve (ısıtma).
- **Nisan–Mayıs**: en düşük tüketim (ılıman hava).
- Isı haritasında (Saat × Ay): Tem-Ağu öğleden sonra (14–20 yerel) en kırmızı bölge.

**CDD/HDD overlay paneli (önemli):**
- **Aylık** CDD ile `net_load` ortalaması güçlü pozitif korelasyon (Texas yaz piki).
- **15-dk** düzeyinde global Pearson korelasyonu zayıf (≈ 0.1–0.2) çünkü solar sahibi hanelerde CDD artarken `net_load` gündüz negatife düşer → sinyal **sönümlenir**.
- Bu yüzden CDD modelde **`CDD_roll_24h` (24h kümülatif) + `solar_owner` segment** ile birlikte verilir.

Çıktı: `reports/figures/seasonal_profiles.png`

### 4.7 Bölüm 7: Volatilite Analizi — 1-dk Türevleri

Pecan Street'in eşsiz avantajı: 1-dakika ölçümlerinden türetilen **alt-bucket volatilite** sinyalleri:

| Feature | Tanımı | Anlamı |
|---|---|---|
| `grid_1m_mean` | 15-dk bucket içindeki 1-dk ortalaması | Cross-check ile `grid`'in neredeyse aynısı |
| `grid_1m_std` | 1-dk değerlerinin std'si | Yüksek = büyük cihaz açılıp kapandı |
| `grid_1m_max` / `min` / `range` | Genlik bilgisi | Klima kompresörü gibi geçici pikler |
| `n_minutes_observed` | Bucket içinde geçerli 1-dk sayı (max 15) | Veri kalite göstergesi |

`grid_1m_std` vs `net_load` scatter: **pozitif korelasyon** — yüksek tüketen evler aynı zamanda daha volatil. Yaz aylarında medyan `grid_1m_std` belirgin yükselir (AC duty cycle).

Çıktı: `reports/figures/volatility_analysis.png`

### 4.8 Bölüm 8: ACF / PACF Analizi — Lag Seçimi İçin Bilimsel Temel

> Bu adım, **`lag_96`, `lag_192`, `lag_672` ve `roll_mean_96` gibi feature'ların neden seçildiğini** istatistiksel olarak haklı çıkarır.

**ACF (Otokorelasyon):** Zaman serisinin kendi gecikmeli versiyonlarıyla korelasyonu. ACF'de yüksek pikler hangi gecikmenin gelecek değeri tahmin etmek için "doğal seçim" olduğunu gösterir.

**PACF (Kısmi ACF):** Aradaki gecikme etkileri sıyrıldıktan sonra kalan doğrudan korelasyon — model için **kaç bağımsız lag** gerekir sorusunun cevabı.

```python
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

top3 = df_clean.groupby('dataid')['net_load'].count().nlargest(3).index.tolist()
for did in top3:
    ts = df_clean[df_clean['dataid']==did].set_index('ts_utc')['net_load']
    plot_acf(ts, lags=192)
    plot_pacf(ts, lags=96, method='ywm')
```

**Beklenen ve gözlemlenen pikler (3 örnek hane için doğrulandı):**

| Lag | Saat eşdeğeri | ACF Davranışı | Neden Önemli? |
|---|---|---|---|
| 1 | 15 dk | Çok güçlü pik | En kısa vadede yük sürekliliği |
| 4 | 1 saat | Güçlü pik | Saatlik bağımlılık |
| 96 | **24 saat** | **En güçlü mevsimsel pik** | Günlük döngü (sabah/akşam piki her gün) |
| 192 | 48 saat | Güçlü pik (96'dan biraz düşük) | İki günlük örüntü |
| 672 | **7 gün** | Belirgin pik | Haftalık döngü (hafta içi vs hafta sonu) |

Bu doğrulama, `LAG_STEPS = [1, 4, 96, 192, 672]` setinin **veriye dayalı** olduğunu gösterir; rastgele seçim değildir.

Çıktı: `reports/figures/acf_pacf.png`

### 4.9 Bölüm 10: Korelasyon Haritası — Hangi Feature En Çok Bilgi Taşıyor?

Çekirdek + türetilmiş 22 feature için Pearson korelasyon matrisi (`reports/figures/correlation_core.png`).

**`net_load` ile en yüksek |korelasyonlar|:**

| Feature | \|r\| | Yorum |
|---|---|---|
| `grid` | 0.922 | Trivial (formülün parçası) — `B_tight` setinde dışlanır |
| `lag_1` | 0.899 | 15 dk öncesi → en güçlü ML sinyali |
| `roll_mean_4` | 0.895 | Son 1 saatin ortalaması |
| `lag_4` | 0.807 | 1 saat önceki değer |
| `lag_96` | **0.712** | Dünün aynı saati — günlük döngü |
| `lag_192` | 0.676 | Evvelki günün aynı saati |
| `hour_sin` | 0.476 | Günlük döngü konumu |
| `appliance_share` | 0.400 | Cihaz katkı oranı |
| `roll_mean_96` | 0.384 | Günlük ortalama seviye |
| `solar_owner` | 0.233 | Segment etkisi |
| `month_sin` | 0.114 | Yıllık döngü |

> **Önemli not:** `grid`, `solar`, `grid_1m_mean` `B_tight` setinde **dışlanır** (sızıntı). `lag_1` ve `roll_mean_4` lag-yapısal olduğundan sızıntı sayılmaz — yalnızca geçmiş değerleri kullanır. (Bkz. [Bölüm 6 — Senaryo A vs B](#6-baseline-models).)

---

## 5. Feature Engineering

> Kod modülü: `src/pecan_forecasting/features.py` + `notebooks/03_initial_eda.ipynb` Bölüm 9
> Final çıktı: `data/parquet/15min_eda.parquet` (876 k × **72** kolon, 61.6 MB)

Feature mühendisliği EDA notebook'unun **9. bölümünde** 5 alt grupta üretildi.

### 5.1 Zamansal / Döngüsel Features (Temporal)

```python
df['hour']       = df['ts_utc'].dt.hour
df['dayofweek']  = df['ts_utc'].dt.dayofweek
df['month']      = df['ts_utc'].dt.month
df['weekofyear'] = df['ts_utc'].dt.isocalendar().week.astype(int)
df['is_weekend'] = (df['dayofweek'] >= 5).astype('int8')

# Sinüs / kosinüs döngüsel kodlama
df['hour_sin']  = np.sin(2 * np.pi * df['hour']  / 24)
df['hour_cos']  = np.cos(2 * np.pi * df['hour']  / 24)
df['dow_sin']   = np.sin(2 * np.pi * df['dayofweek'] / 7)
df['dow_cos']   = np.cos(2 * np.pi * df['dayofweek'] / 7)
df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)

# Texas resmi tatil günleri (holidays paketi)
import holidays as hol
TX_HOLIDAYS = set(hol.country_holidays('US', subdiv='TX', years=2018).keys())
df['is_holiday'] = df['ts_utc'].dt.normalize().map(
    lambda d: int(d.date() in TX_HOLIDAYS) if not pd.isnull(d) else 0
).astype('int8')

# Mevsim kategorisi
df['season'] = df['month'].map(
    lambda m: 'winter' if m in [12,1,2] else 'spring' if m in [3,4,5]
              else 'summer' if m in [6,7,8] else 'fall'
).astype('category')
```

**Neden sin/cos kodlama?**
Düz sayısal kodlamada saat 23 ile saat 0 arasındaki "mesafe" 23 görünür; oysa gerçekte 1 saattir. Sin/cos dönüşümü saati birim çembere taşıyarak bu sürekliliği korur:
- (sin(23·2π/24), cos(23·2π/24)) ≈ (-0.26, 0.97)
- (sin(0), cos(0)) = (0, 1) → öklid mesafesi ≈ 0.26 ✓

Aynı mantık `dayofweek` (7) ve `month` (12) için uygulanır.

### 5.2 Lag + Rolling Features (Hane Bazlı)

**Önemli kural:** Her lag/rolling hesaplaması `groupby('dataid')` içinde yapılır → **haneler arası sızıntı yok**.

```python
LAG_STEPS    = [1, 4, 96, 192, 672]
ROLL_WINDOWS = [4, 96, 672]

frames = []
for did, grp in df.groupby('dataid'):
    g = grp.copy()
    nl = g['net_load']
    for lag in LAG_STEPS:
        g[f'lag_{lag}'] = nl.shift(lag).astype('float32')
    for w in ROLL_WINDOWS:
        # shift(1) → tahmin anındaki değere bakmaz (leakage önleme)
        g[f'roll_mean_{w}'] = nl.shift(1).rolling(w, min_periods=w//2).mean().astype('float32')
        g[f'roll_std_{w}']  = nl.shift(1).rolling(w, min_periods=w//2).std().astype('float32')
    frames.append(g)
df = pd.concat(frames, ignore_index=True)
```

| Feature | Adım | Saat | Anlam | Neden Seçildi? |
|---|---|---|---|---|
| `lag_1` | 1 | 15 dk | Bir önceki ölçüm | Çok yüksek otokorelasyon (\|r\| = 0.899) |
| `lag_4` | 4 | 1 saat | Saat öncesi | ACF'de güçlü pik |
| `lag_96` | 96 | **24 saat** | Dünün aynı saati | ACF'de **mevsimsel pik** — Bölüm 4.8'de doğrulandı |
| `lag_192` | 192 | 48 saat | İki gün öncesi | İkinci mevsimsel pik (insan davranış kalıbı) |
| `lag_672` | 672 | **7 gün** | Geçen haftanın aynı saati | Haftalık döngü; **seasonal naive baseline** |
| `roll_mean_4` | 4 | 1 saat | Son 1 saatin ortalaması | Kısa vadeli seviye |
| `roll_std_4` | 4 | 1 saat | Son 1 saatin std'si | Kısa vadeli değişkenlik |
| `roll_mean_96` | 96 | 24 saat | Günlük ortalama seviye | Gün-tipinin baz hattını verir |
| `roll_std_96` | 96 | 24 saat | Günlük değişkenlik | Volatilite sinyali |
| `roll_mean_672` | 672 | 7 gün | Haftalık baz seviye | Uzun dönem seviye |
| `roll_std_672` | 672 | 7 gün | Haftalık değişkenlik | Anomali tespiti için |

**Neden `shift(1)` rolling içinde?**
`rolling(w).mean()` varsayılan olarak **mevcut adımı dahil** eder → modelin tahmin anındaki değere bakmasına izin verirsek **sızıntı** olur. `shift(1)` ile geleceği görmediğimizden emin oluruz. Bu, tabular ML'de en sık yapılan hatadır; özellikle aceleci feature mühendisliğinde sessizce kullanıma sızar.

**Doğrulama:** `lag_96` doluluk = **%98.89** (≥ %98 hedefi sağlandı; sadece yılın ilk 24 saati boş).

### 5.3 Hava Türevleri (Weather Derived)

Hava etkisi anlık değil **gecikmeli** görünür: sabah açılan klima, geceden biriken sıcaklık nedeniyle daha fazla çalışır.

```python
df['temp_lag_4h']  = df['temperature_2m'].shift(16)   # 16 × 15dk = 4 saat
df['temp_lag_24h'] = df['temperature_2m'].shift(96)   # 24 saat

df['CDD_roll_24h'] = df['CDD'].shift(1).rolling(96, min_periods=48).sum()
df['HDD_roll_24h'] = df['HDD'].shift(1).rolling(96, min_periods=48).sum()

df['is_extreme_hot'] = (df['temperature_2m'] > 32).astype('int8')
```

| Feature | Tanım | Neden? |
|---|---|---|
| `temp_lag_4h`, `temp_lag_24h` | 4h / 24h önceki sıcaklık | Termal inertia — bina ısısı saatlerce kalır |
| `CDD = max(0, T - 18.3)` | Soğutma derece-gün | Klima talebinin doğrusal göstergesi (18.3°C = 65°F endüstri eşiği) |
| `HDD = max(0, 18.3 - T)` | Isıtma derece-gün | Isıtma talebi |
| `CDD_roll_24h`, `HDD_roll_24h` | 24h kümülatif CDD/HDD | Anlık değil **biriken** termal yük |
| `is_extreme_hot` | T > 32°C bayrağı | Austin yazı eşik etkisi — non-lineer talep sıçraması |

**İstatistik:** `is_extreme_hot=1` oranı **%9.1** (~33 sıcak gün eşdeğeri).

### 5.4 Cihaz Türevleri (Appliance Derived)

Ham cihaz kolonlarını doğrudan vermek yerine **üç tip** özet feature türetildi:

#### Tip 1 — `has_*` Bayrakları (Hane Sabit)

```python
TOP_APPLIANCES = ['air1', 'furnace1', 'dishwasher1', 'clotheswasher1', 'refrigerator1', 'microwave1']
hh_presence = df.groupby('dataid')[TOP_APPLIANCES].apply(
    lambda g: (g.notna().mean() >= 0.05).astype('int8')
).reset_index()
hh_presence.columns = ['dataid'] + [f'has_{a}' for a in TOP_APPLIANCES]
df = df.merge(hh_presence, on='dataid', how='left')
```

Sonuç: `has_air1`, `has_furnace1`, `has_dishwasher1`, `has_clotheswasher1`, `has_refrigerator1`, `has_microwave1`.

| Cihaz | Hane kapsamı |
|---|---|
| `has_air1` | 24/25 |
| `has_furnace1` | 24/25 |
| `has_dishwasher1` | **25/25** |
| `has_clotheswasher1` | 24/25 |
| `has_refrigerator1` | 23/25 |
| `has_microwave1` | 22/25 |

#### Tip 2 — `*_daily_kwh` (Günlük Toplam)

```python
df['ts_date'] = df['ts_utc'].dt.date
for appl in ['air1', 'furnace1', 'refrigerator1']:
    daily_kwh = (
        df.groupby(['dataid', 'ts_date'])[appl]
          .sum(min_count=1)
          .mul(0.25)        # 15 dk × 0.25 saat = kWh dönüşümü
          .rename(f'{appl}_daily_kwh')
          .reset_index()
    )
    df = df.merge(daily_kwh, on=['dataid', 'ts_date'], how='left')
```

#### Tip 3 — `appliance_share` (Cihaz Katkı Oranı)

```python
appl_total = df[TOP_APPLIANCES].sum(axis=1, skipna=True, min_count=1)
df['appliance_share'] = (appl_total / df['grid'].replace(0, np.nan)).clip(0, 1).astype('float32')
```

Medyan **0.271** → izlenen 6 büyük cihaz şebeke çekişinin ortalama **%27**'sini oluşturur.

> Not: Bu feature `grid` kullandığı için A/B senaryo karşılaştırmasında dikkatli yorumlanmalı. `B_tight`'ta yer alır çünkü oran `grid`'in anlık değeri değildir; ham `grid`'in dışlanması yeterli kabul edildi.

### 5.5 Solar Kalibrasyonu

```python
solar_capacity = (
    df[df['solar_owner'] == 1]
    .groupby('dataid')['solar']
    .quantile(0.99)
    .rename('solar_capacity_proxy')
    .reset_index()
)
df = df.merge(solar_capacity, on='dataid', how='left')
df['solar_capacity_proxy'] = df['solar_capacity_proxy'].fillna(0).astype('float32')

df['solar_normalized'] = np.where(
    (df['solar_owner'] == 1) & (df['solar_capacity_proxy'] > 0),
    (df['solar'] / df['solar_capacity_proxy']).clip(0, 1),
    0.0
).astype('float32')
```

**Neden p99?** p100 (maksimum) bir tek outlier (örn. yansıma anomalisi) tüm normalize değerleri sıkıştırır. p99 daha sağlam bir kapasite tahminidir.

### 5.6 Final Feature Seti (`B_tight`) — `src/pecan_forecasting/data.py`

```python
_CORE_FEATURES = [
    # kimlik & segment
    "dataid_enc", "solar_owner",
    # zamansal bayraklar
    "is_weekend", "is_holiday",
    # döngüsel temporal
    "hour_sin", "hour_cos", "dow_sin", "dow_cos", "month_sin", "month_cos",
    # kategorik (one-hot veya CatBoost native)
    "season",
    # hava
    "temperature_2m", "CDD", "HDD",
    "temp_lag_4h", "temp_lag_24h", "CDD_roll_24h", "HDD_roll_24h", "is_extreme_hot",
    # 1dk volatilite (anlık grid HARİÇ)
    "grid_1m_std", "grid_1m_range", "n_minutes_observed",
    # lag / rolling
    "lag_1", "lag_4", "lag_96", "lag_192", "lag_672",
    "roll_mean_4", "roll_std_4", "roll_mean_96", "roll_std_96",
    "roll_mean_672", "roll_std_672",
    # cihaz türevleri
    "has_air1", "has_furnace1", "has_dishwasher1", "has_refrigerator1",
    "air1_daily_kwh", "furnace1_daily_kwh", "refrigerator1_daily_kwh",
    "appliance_share", "solar_capacity_proxy", "solar_normalized",
]

FEATURE_SETS = {
    "B_tight": _CORE_FEATURES,                          # Birincil
    "A_wide":  _CORE_FEATURES + ["grid", "grid_1m_mean", "solar"],  # Sızıntı referansı
}
```

Toplam `B_tight`: **~40 feature** (season one-hot sonrası ~43).

### 5.7 Train/Val/Test Bölme — Kronolojik, Global Zaman Çizelgesi

`src/pecan_forecasting/data.py::chronological_split`:

| Set | Tarih aralığı | Oran (yaklaşık) |
|---|---|---|
| Train | 2018-01-01 → 2018-08-31 | ~%70 |
| Val | 2018-09-01 → 2018-10-15 | ~%12 |
| Test | 2018-10-16 → 2018-12-31 | ~%18 |

**Neden global zaman çizelgesi (kuru takvim bölmesi)?**
25 hane paneli için **tüm haneler aynı tarihte kesilir**. Alternatif olarak hane-bazlı kesim yapılırsa:
- Modelde "geleceği gören" hane karışımı oluşur (bir hanenin testi başka bir hanenin train'ine sızabilir).
- Texas yazı (Tem-Ağu) train'de olur, sonbahar/kış test'te → mevsimsel **dağılım kayması** modelin genelleme yeteneğini test eder.

**Neden shuffle yok?**
Tahmin anında geleceği bilemeyiz; rastgele shuffle hipnotik bir lookahead oluşturur. `TimeSeriesSplit` (`scikit-learn`) walk-forward CV ile uyumludur.

### 5.8 Leakage Önleme — Toplu Kontroller

| Risk | Önlem |
|---|---|
| Aynı haneden geleceğe sızma | Tüm lag/rolling `groupby('dataid').shift(...)` ile |
| `rolling().mean()` mevcut adımı dahil | `shift(1)` ile pencere geçmişe sürüklendi |
| `grid`, `solar` anlık değerleri trivially leak (target formülünde) | `B_tight` setinden çıkarıldı |
| Kronolojik karışım | Global tarih kesimi (`chronological_split`) |
| Scaler future istatistikleriyle fit | StandardScaler **yalnızca train**'e fit, val/test'te transform |
| Imputer future medyanıyla doldurur | `SimpleImputer(strategy='median')` train'e fit, val/test'te transform |

---

## 6. Baseline Models

> Notebook: `notebooks/04_baseline_model.ipynb` (29 hücre, 12 bölüm)
> Çıktı: `reports/tables/model_benchmark.csv`, `reports/figures/model_benchmark_B.png`, `reports/figures/scenario_A_vs_B.png`, `reports/figures/best_model_pred_vs_true.png`

### 6.1 Strateji — Senaryo A vs B


| Senaryo | Feature seti | Amaç |
|---|---|---|
| **`B_tight`** (Birincil) | ~40 türetilmiş feature; **`grid`, `solar`, `grid_1m_mean` hariç** | Üretim koşulu; sızıntısız |
| `A_wide` (Referans) | `B_tight` + `grid`, `solar`, `grid_1m_mean` | **Sızıntı büyüklüğü** ölçer; tezde bilinçli yan yana |

> `A_wide`'da `grid` doğrudan `net_load`'un parçası olduğundan **tüm modellerde R² → 0.999** beklenir; bu beklendiği gibi gerçekleşti. Tezde bu fark *sızıntı bilincinin önemi* olarak raporlanır.

### 6.2 Baseline 1 — Persistence (`lag_1`)

```
ŷ(t) = net_load(t - 1)
```

**Gerekçe:** 1 adımlık tahmin için doğal alt sınır. Model en azından "bir önceki değeri tekrar et" heuristiğini aşmalı.

```python
test_with_lags = test_df.dropna(subset=['lag_1', 'net_load'])
y_hat_p1 = test_with_lags['lag_1'].values
y_true   = test_with_lags['net_load'].values
rpt_p1   = regression_report(y_true, y_hat_p1, label='Persistence_lag1_B')
```

| Metrik | Değer |
|---|---|
| RMSE | **0.679** |
| MAE | 0.331 |
| R² | 0.892 |
| MAPE (\|y\|>0.1) | 36.98 % |

### 6.3 Baseline 2 — Seasonal Naive (`lag_672`)

```
ŷ(t) = net_load(t - 672)   # aynı saat, 7 gün önce
```

**Gerekçe:** ML literatüründe haftalık seasonal naive en zorlu basit rakiptir. Model bunu net aşmalı.

| Metrik | Değer |
|---|---|
| RMSE | 1.837 |
| MAE | 1.010 |
| R² | 0.212 |

> **Bulgu:** Pecan paneli için **Persistence çok daha güçlü** (RMSE 0.68) çünkü `lag_1` (15 dk) korelasyonu 0.90, `lag_672` (7 gün) korelasyonu 0.30 civarı. Bu da Senaryo B için **gerçek hedefin Persistence'i aşmak** olduğunu gösterir.

### 6.4 Linear Modeller — Ridge + ElasticNet

`StandardScaler` + `SimpleImputer(median)` ile pipeline.

```python
ridge = RidgeCV(alphas=np.logspace(-2, 3, 12), cv=TimeSeriesSplit(5))
ridge.fit(X_train_Bsc, y_train_sc)

enet = ElasticNetCV(l1_ratio=[0.1, 0.5, 0.9], n_alphas=20, cv=TimeSeriesSplit(5),
                    max_iter=5000, random_state=42)
```

| Model | RMSE | MAE | R² | best params | Süre |
|---|---|---|---|---|---|
| Ridge_B | 0.632 | 0.399 | 0.907 | `alpha=351.12` | 17.4 s |
| ElasticNet_B | 0.653 | 0.407 | 0.900 | `alpha=0.0227, l1=0.10` | 20.2 s |

Persistence'i RMSE'de geçer ancak MAE'de geçemez → lineer model uçlardaki sıçramaları yakalayamıyor.

### 6.5 Tree-based — Random Forest

```python
best_rf = RandomForestRegressor(
    n_estimators=200, max_depth=20, min_samples_leaf=50,
    n_jobs=-1, random_state=42,
)
```

| Model | RMSE | MAE | R² | Süre |
|---|---|---|---|---|
| RandomForest_B | **0.413** | 0.207 | 0.960 | 311.3 s |

> RF, lineer modelleri önemli farkla geçer. Eğitim süresi diğerlerinden çok daha uzun (~5 dakika) — boosting modelleri için iyi bir bench.
> Feature importance grafiği: `reports/figures/rf_feature_importance.png` (Top-15).

### 6.6 Gradient Boosting — LightGBM

```python
lgb_params = dict(
    objective='regression', metric='rmse',
    learning_rate=0.05, num_leaves=63, min_data_in_leaf=200,
    feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1,
    lambda_l2=1.0, n_jobs=-1, random_state=42, verbose=-1,
)
lgb_model = lgb.train(
    lgb_params, lgb_train, num_boost_round=2000,
    valid_sets=[lgb_val],
    callbacks=[lgb.early_stopping(50, verbose=False), lgb.log_evaluation(200)],
)
```

| Model | RMSE | MAE | R² | best_iter | Süre |
|---|---|---|---|---|---|
| LightGBM_B | **0.370** | **0.187** | **0.968** | 2000 (early stop sınırı) | 28.4 s |

> Eğitim süresi RF'in **1/10**'u, performans **daha iyi**. LightGBM tabular ML'de hâlâ son derece güçlü.

### 6.7 Gradient Boosting — CatBoost (Native Categorical)

CatBoost'un avantajı: **`season` sütununu native string kategorik** olarak işleyebilir; one-hot gerekmez.

```python
def prepare_catboost(data, feat_cols_base, fit_imputer=None):
    # season string, num_feat float32 + imputer
    ...

cb_model = CatBoostRegressor(
    iterations=2000, depth=8, learning_rate=0.05,
    l2_leaf_reg=3, random_seed=42,
    verbose=200, early_stopping_rounds=50,
)
cb_model.fit(X_tr_cb, y_tr_cb, cat_features=['season'],
             eval_set=(X_val_cb, y_val_cb), use_best_model=True)
```

| Model | RMSE | MAE | R² | best_iter | Süre |
|---|---|---|---|---|---|
| CatBoost_B | 0.361 | 0.187 | **0.970** | 1999 | 107.0 s |

### 6.8 Gradient Boosting — XGBoost

```python
xgb_params = dict(
    objective='reg:squarederror', eval_metric='rmse',
    max_depth=8, eta=0.05, subsample=0.8, colsample_bytree=0.8,
    min_child_weight=10, lambda_=1.0, n_jobs=-1,
    random_state=42, tree_method='hist',
)
xgb_model = xgb.train(xgb_params, dtrain, num_boost_round=2000,
                     evals=[(dval, 'val')], early_stopping_rounds=50,
                     verbose_eval=200)
```

| Model | RMSE | MAE | R² | best_iter | Süre |
|---|---|---|---|---|---|
| **XGBoost_B** | **0.361** | **0.186** | **0.970** | 1472 | 17.8 s |

> En hızlı boosting + en iyi RMSE. `tree_method='hist'` CPU üzerinde önemli ivme verir.

### 6.9 Senaryo A (Sızıntı Referansı)

`B_tight` + `grid` + `grid_1m_mean` + `solar` ile 3 model (Ridge, LightGBM, CatBoost):

| Model | RMSE | MAE | R² |
|---|---|---|---|
| Ridge_A | 0.050 | 0.0018 | **0.9994** |
| LightGBM_A | 0.063 | 0.013 | 0.9991 |
| CatBoost_A | 0.052 | 0.013 | 0.9994 |

> **Yorum:** `grid` zaten `net_load = grid - solar` formülünün parçası — yani Senaryo A'daki "iyileşme" gerçek bir model becerisi değil, **basit aritmetik sızıntıdır**. Bu farkı tezde göstermek, feature seçimindeki disiplinin önemini vurgular.

### 6.10 Sonuç Karşılaştırması — Senaryo B Test Metrikleri

```
[reports/figures/model_benchmark_B.png]
3 panel: RMSE | MAE | R² karşılaştırması
```

| Sıralama | Model                  |  RMSE |       MAE |    R² | MAPE (\|y\|>0.1) |       SMAPE |
| -------: | ---------------------- | ----: | --------: | ----: | ---------------: | ----------: |
|       🥇 | **CatBoost_B**         | 0.361 |     0.187 | 0.970 |          21.55 % |     22.51 % |
|       🥈 | **XGBoost_B**          | 0.361 | **0.186** | 0.970 |      **21.12 %** | **22.07 %** |
|       🥉 | LightGBM_B             | 0.370 |     0.187 | 0.968 |          21.13 % |     22.31 % |
|        4 | RandomForest_B         | 0.413 |     0.207 | 0.960 |          22.58 % |     23.44 % |
|        5 | Ridge_B                | 0.632 |     0.399 | 0.907 |          53.81 % |     52.34 % |
|        6 | ElasticNet_B           | 0.653 |     0.407 | 0.900 |          53.43 % |     50.58 % |
|        7 | **Persistence_lag1_B** | 0.679 |     0.331 | 0.892 |          36.98 % |     32.88 % |
|        8 | SeasonalNaive_lag672_B | 1.837 |     1.010 | 0.212 |         118.39 % |     67.07 % |

(Aynı tablo: `reports/tables/model_benchmark.csv`.)

**Önemli yorumlar:**
- En iyi 3 model (XGBoost / CatBoost / LightGBM) **birbirine çok yakın** — gradient boosting'in tabular zaman serisinde altın standart olduğu doğrulanır.
- RMSE'de Persistence baseline'ı **%47** ile aşıldı (0.679 → 0.361). MAE'de **%44** iyileşme.
- Seasonal Naive (`lag_672`) en zayıf — Pecan veri setinde haftalık örüntü düşük, günlük (lag_96) çok daha güçlü.
- Lineer modeller MAE'de Persistence'ten **kötü** — kısa-vadeli tüketim sıçramalarını yakalayamıyor.

---

## 7. Model Training Pipeline

### 7.1 Veri Hazırlama Pipeline (Genel Akış)

```
data/raw/*.csv
   ↓ (02 — DuckDB ETL)
data/parquet/{15min_austin, 1min_austin, 1min_agg_15min, 15min_merged,
              15min_imputed, weather_austin_2018, 15min_clean}.parquet
   ↓ (03 — EDA + Feature Engineering)
data/parquet/15min_eda.parquet  (876k × 72)
   ↓ (04 — Tabular ML)
checkpoints/{lgb_B.pkl, catboost_B.cbm, xgb_B.ubj, scaler_train.pkl}
reports/tables/model_benchmark.csv
   ↓ (05 — CNN-TFT — planlanan)
checkpoints/cnn_tft_*.pt
   ↓ (06 — Explainability — planlanan)
reports/figures/{vsn_importance, attention_heatmap, shap_summary}.png
```

### 7.2 ETL Pipeline — Notebook 02 Detayı

Notebook 11 bölümden oluşur ve DuckDB SQL motoru üzerinde çalışır:

| Bölüm | İşlem | Sonuç |
|---|---|---|
| 1 | Kurulum | `duckdb.connect()`, dizin yolları |
| 2 | `15minute_data_austin.csv` → `15min_austin.parquet` (VARCHAR timestamp) | 873 286 satır, 13.7 MB |
| 3 | `1minute_data_austin.csv` → `1min_austin.parquet` | 13.1 M satır, ~141.6 MB |
| 4 | UTC normalizasyonu + DST doğrulama (Kasım 4, Mart 11) | `ts_utc` kolonu eklendi |
| 5 | 1min → 15dk volatilite agregasyonu (`GROUP BY time_bucket`) | `1min_agg_15min.parquet`: mean/std/min/max/range/n_minutes_observed |
| 6 | Cross-check (15min native vs 1min agg) | Medyan sapma **%0.0**; %5 üzeri çok az |
| 7 | LEFT JOIN | `15min_merged.parquet` |
| 8 | `net_load` + `data_quality_flag` hesaplama | flag dağılımı: 0/1 yüzdeleri |
| 9 | Imputation (≤3 → linear, ≤16 → ffill, >16 → flag=2) | `15min_imputed.parquet` |
| 10 | Weather entegrasyonu (yerel CSV veya Archive API) | `weather_austin_2018.parquet` + JOIN |
| 11 | Final temizlik + eksiklik haritası | **`15min_clean.parquet`** (876 000 × 94) |

**Imputation kodu (kritik):**

```python
for did in dataids:
    sub = (df_merged[df_merged['dataid']==did]
           .set_index('ts_utc')
           .reindex(full_grid)        # tam zaman ızgarası
           .rename_axis('ts_utc').reset_index())
    sub['dataid'] = did
    sub['data_quality_flag'] = sub['data_quality_flag'].fillna(0).astype(int)

    # Gap büyüklüğü
    is_na = sub['net_load'].isna()
    gap_id = (is_na != is_na.shift()).cumsum()
    gap_sizes = is_na.groupby(gap_id).transform('sum')

    # flag=2: büyük boşluk
    large_gap = is_na & (gap_sizes > 16)
    sub.loc[large_gap, 'data_quality_flag'] = 2

    # Lineer interpolasyon (≤3 bucket)
    sub['net_load'] = sub['net_load'].interpolate(method='linear', limit=3, limit_direction='forward')
    # Forward fill (4–16 bucket)
    sub['net_load'] = sub['net_load'].ffill(limit=16)
```

### 7.3 Feature Hazırlık Pipeline (Notebook 04)

```python
def prepare_features(data, feat_cols, fit_imputer=None):
    """Feature matrisi hazırla: season one-hot, impute (sadece sklearn modelleri)."""
    # 1. Season one-hot
    if 'season' in feat_cols:
        dummies = pd.get_dummies(data['season'], prefix='season', dtype='float32')
        data = pd.concat([data, dummies], axis=1)
        feat_adjusted = [c for c in feat_cols if c != 'season'] + list(dummies.columns)

    # 2. lag_672 / roll_mean_672 NaN ilk ~7 günü düşür
    data = data.dropna(subset=[c for c in ['lag_672', 'roll_mean_672'] if c in data.columns])

    X = data[feat_adjusted].astype('float32')
    y = data[TARGET].astype('float32')

    # 3. Median imputation (train'e fit, val/test'te transform)
    if fit_imputer is None:
        imputer = SimpleImputer(strategy='median')
        X_imp = imputer.fit_transform(X)
    else:
        imputer = fit_imputer
        X_imp = imputer.transform(X)

    return X_imp, y.values, feat_adjusted, imputer


def prepare_scaled(data, feat_cols, fit_imputer=None, fit_scaler=None):
    """+ StandardScaler (lineer modeller için)."""
    X_imp, y, feat_adjusted, imputer = prepare_features(data, feat_cols, fit_imputer)
    if fit_scaler is None:
        scaler = StandardScaler()
        X_sc = scaler.fit_transform(X_imp)
    else:
        X_sc = fit_scaler.transform(X_imp)
    return X_sc, y, feat_adjusted, imputer, fit_scaler or StandardScaler().fit(X_imp)
```

**Pipeline kuralları:**
1. **`SimpleImputer(strategy='median')`** — train'e fit, val/test'te transform.
2. **`StandardScaler`** — sadece Ridge/ElasticNet için; tree-based modeller scale gerektirmez.
3. **`season` one-hot** — Ridge/RF/LightGBM/XGBoost için; CatBoost native string kategorik kullanır.
4. **`dropna(subset=['lag_672', 'roll_mean_672'])`** — ilk 7 gün her hane için NaN; düşülür.

### 7.4 Hiperparametre Ayarları (Mevcut Aşama)

| Model | Ana parametreler | Strateji |
|---|---|---|
| Ridge | `alphas=np.logspace(-2, 3, 12)` + `TimeSeriesSplit(5) CV` | Otomatik α seçimi |
| ElasticNet | `l1_ratio=[0.1, 0.5, 0.9]`, `n_alphas=20` + CV | Otomatik α + L1/L2 oranı |
| RF | `n_estimators=200, max_depth=20, min_samples_leaf=50` | Manuel — TimeSeriesSplit GridSearch yapılmadı (süre kısıtı) |
| LightGBM | `num_leaves=63, min_data_in_leaf=200, lr=0.05, bagging+feature 0.8` | Early stopping ile ağaç sayısı otomatik |
| XGBoost | `max_depth=8, eta=0.05, subsample=0.8, min_child_weight=10` | Aynı |
| CatBoost | `depth=8, lr=0.05, l2_leaf_reg=3, iterations=2000` | Aynı |

**Not:** Optuna / W&B Sweeps **CNN-TFT** aşamasında devreye alınacak (Bölüm 9).

### 7.5 Early Stopping

LightGBM / XGBoost / CatBoost'ta `early_stopping_rounds=50` ile validation RMSE 50 round iyileşmezse durdurulur. Bu hem süre tasarrufu hem overfitting koruması sağlar.

- LightGBM: 2000 round → kullanıldı (early stop bulunamadı çünkü hâlâ iyileşiyordu)
- XGBoost: 1472 round'da durdu
- CatBoost: 1999 round'da durdu

### 7.6 Validation Stratejisi — `TimeSeriesSplit`

Tabular ML'de **shuffle yok**. `sklearn.model_selection.TimeSeriesSplit(n_splits=5)`:

```
Fold 1: train [0..n/6]      val [n/6..2n/6]
Fold 2: train [0..2n/6]     val [2n/6..3n/6]
Fold 3: train [0..3n/6]     val [3n/6..4n/6]
...
```

Bu yapı **walk-forward** validasyon ilkesini gerçekleştirir: model hep geçmişten geleceğe öğrenir.

### 7.7 Checkpoint Mantığı

| Model | Dosya | Boyut | Format |
|---|---|---|---|
| LightGBM | `checkpoints/lgb_B.pkl` | 11.9 MB | `joblib` pickle |
| CatBoost | `checkpoints/catboost_B.cbm` | 8.5 MB | CatBoost native |
| XGBoost | `checkpoints/xgb_B.ubj` | 19.4 MB | UBJSON (XGBoost önerisi) |
| StandardScaler | `checkpoints/scaler_train.pkl` | <1 KB | `joblib` |

CNN-TFT için `src/pecan_forecasting/trainer.py::save_checkpoint` şeması: `{model}_{date_range}_epoch{epoch:03d}_mae{mae:.4f}.pt` (PyTorch `state_dict` + optimizer state + metrik).

**Reproducibility:** `set_seed(42)` Python random + NumPy + PyTorch CPU/CUDA + `cudnn.deterministic=True`.

---

## 8. Evaluation

### 8.1 Metrikler — Tanımlar

`src/pecan_forecasting/metrics.py::regression_report` her model için aşağıdaki metrikleri döner:

| Metrik | Formül | Ne Anlatır? |
|---|---|---|
| **RMSE** | √(Σ(y - ŷ)² / n) | Mutlak hata; **büyük hatalara duyarlı**, kW cinsinden yorumlanabilir |
| **MAE** | Σ\|y - ŷ\| / n | Mutlak hata; outlier'a daha az duyarlı |
| **R²** | 1 - SS_res / SS_tot | Açıklanan varyans oranı; **lag güçlü olunca şişer**, dikkatli yorum |
| **MAPE (eps>0.1)** | mean(\|y-ŷ\| / \|y\|) × 100, sadece \|y\|>0.1 | Yüzde hata; **negatif/sıfır net_load** içeren satırlar hariç (kararlılık için) |
| **SMAPE** | 2·\|y-ŷ\| / (\|y\| + \|ŷ\|) × 100 | Simetrik MAPE; ölçek-bağımsız, %0–200 aralığı |
| **Pinball Loss** | q·(y-ŷ) if y≥ŷ else (q-1)·(y-ŷ) | Quantile tahmin için (CNN-TFT) |

**Neden MAPE filtreli?**
`net_load` sıfıra çok yakın veya negatif olabilir (solar enjeksiyonu). Filtresiz MAPE → bölme patlar veya yanıltıcı yüksek değerler. `mape_eps=0.1` eşik **kW** cinsinden, anlamlı değer aralığını korur.

**Neden R² yüksek görünüyor?**
`lag_1` ve `roll_mean_4` `net_load`'la 0.89+ korelasyon yapıyor → modelin "geçmişi tekrar etmesi" bile R²'yi 0.89'a çıkarır. **R² karşılaştırması için Persistence baseline'a göre delta** daha bilgilendirici. Tezde RMSE / MAE öncelikli kullanılır.

### 8.2 Model Karşılaştırma — Senaryo B (Test Seti)

```
[reports/figures/model_benchmark_B.png]
3 panel: RMSE / MAE / R² yatay çubuk grafiği (modeller RMSE'ye göre sıralı)
```

| Model | RMSE | MAE | R² | MAPE_eps | SMAPE | Fit (s) |
|---|---:|---:|---:|---:|---:|---:|
| Persistence_lag1_B | 0.679 | 0.331 | 0.892 | 36.98 | 32.88 | 0.0 |
| SeasonalNaive_lag672_B | 1.837 | 1.010 | 0.212 | 118.39 | 67.07 | 0.0 |
| Ridge_B | 0.632 | 0.399 | 0.907 | 53.81 | 52.34 | 17.4 |
| ElasticNet_B | 0.653 | 0.407 | 0.900 | 53.43 | 50.58 | 20.2 |
| RandomForest_B | 0.413 | 0.207 | 0.960 | 22.58 | 23.44 | 311.3 |
| LightGBM_B | 0.370 | 0.187 | 0.968 | 21.13 | 22.31 | 28.4 |
| CatBoost_B | 0.361 | 0.187 | 0.970 | 21.55 | 22.51 | 107.0 |
| **XGBoost_B** | **0.361** | **0.186** | **0.970** | 21.12 | **22.07** | **17.8** |

**En iyi tahmin vs gerçek grafiği:**
```
[reports/figures/best_model_pred_vs_true.png]
Test setinin ilk 2000 adımı için y_true ve y_pred (XGBoost_B) overlay.
Genel olarak yakın takip; pik anlarında küçük gecikme / sigara dumanı tarzı dalgalanma.
```

### 8.3 Senaryo A vs B — Sızıntı Etkisi

```
[reports/figures/scenario_A_vs_B.png]
Bar chart: 3 model (Ridge, LightGBM, CatBoost) × 2 senaryo (A_wide, B_tight)
```

| Model | RMSE (A_wide) | RMSE (B_tight) | Δ (sızıntı katkısı) |
|---|---:|---:|---:|
| Ridge | 0.050 | 0.632 | **12.6 ×** |
| LightGBM | 0.063 | 0.370 | 5.9 × |
| CatBoost | 0.052 | 0.361 | 6.9 × |

> Senaryo A'daki çarpıcı iyileşme (R² ≈ 0.9994) **kesinlikle aritmetik sızıntı kaynaklıdır**. Tezde bu fark, "feature seçiminin doğru yapılmaması durumunda model performansı yapay olarak şişer" tezini destekleyen kanıt olarak sunulur.

### 8.4 Hata Analizi — XGBoost (En İyi Model)

| Hata göstergesi | Değer | Yorum |
|---|---:|---|
| Test gözlem sayısı | 184 509 | Tüm test (Eki 16 – Ara 31) |
| RMSE / MAE oranı | 1.95 | Outlier baskısı orta düzeyde |
| MAE / mean(\|y\|) | ~%14 | Mutlak terimle güzel |
| SMAPE | 22.07 % | Sıfır/negatif değerlere göre uyumlu |

**Underfitting/overfitting:**
- LightGBM ve XGBoost'ta best_iter == max_iter (2000) yakınında — `num_boost_round` artırılırsa biraz daha iyileşme olabilir (zaman maliyeti var).
- CatBoost best_iter = 1999 (yine sınırda).
- Random Forest yüksek `max_depth=20` ile sığ değil; ama LightGBM'in altında — **tabular gradient boosting tree-based modellere üstünlük sağlıyor**.

**Tahmin grafiği gözlemi:**
- Düşük tüketim saatleri (gece): model çok iyi.
- Akşam tüketim piki (18:00-21:00): biraz altta tahmin (under-predict).
- Solar sahiplerinde öğle saatleri: negatif çukurları doğru yakalıyor.

### 8.5 Notebook Çıktı Görselleri (`reports/figures/`)

| Dosya | İçerik | Notebook |
|---|---|---|
| `final_missing_heatmap.png` | Eksiklik haritası (hane × ay) — ETL sonu | 02 |
| `crosscheck_diff.png` | 15min native vs 1min agg fark histogramı | 02 |
| `missingness_bands.png` | 94 kolon eksiklik analizi (4 bant) | 03 |
| `solar_segment_compare.png` | Solar var/yok boxplot + haftalık trend | 03 |
| `net_load_distribution.png` | Histogram + segment + Q-Q plot | 03 |
| `seasonal_profiles.png` | Saatlik / aylık / ısı haritası / CDD-HDD overlay | 03 |
| `volatility_analysis.png` | 1-dk volatilite dağılımları + scatter | 03 |
| `acf_pacf.png` | 3 hane için ACF + PACF (lag seçimi gerekçesi) | 03 |
| `solar_calibration.png` | Solar kapasite proxy + normalize trend | 03 |
| `appliance_share.png` | Top-6 cihaz aylık katkı (stacked bar) | 03 |
| `correlation_core.png` | Çekirdek + türev feature korelasyon matrisi | 03 |
| `rf_feature_importance.png` | Random Forest Top-15 önem | 04 |
| `model_benchmark_B.png` | Senaryo B 3 metrik karşılaştırma | 04 |
| `scenario_A_vs_B.png` | Sızıntı büyüklüğü karşılaştırması | 04 |
| `best_model_pred_vs_true.png` | XGBoost_B tahmin vs gerçek (ilk 2000) | 04 |

---

## 9. Current Project Status

### 9.1 Tamamlanan Aşamalar

| Aşama | Tarih | Notebook | Çıktı |
|---|---|---|---|
| ✅ Aşama 0 — Repo + ortam + skill'ler | 2026-05-11 | — | `.venv`, Cursor skills, ADR-001..005 |
| ✅ Aşama 1.1 — Şema kontrolü | 2026-05-11 | 01 | 873 286 satır, 79 kolon, 25 dataid teyit |
| ✅ Aşama 1 — ETL Pipeline | 2026-05-12 | 02 (11 bölüm) | `15min_clean.parquet` (876k × 94) + 2 figür |
| ✅ Aşama 2 — EDA + Feature Engineering | 2026-05-13 | 03 (10 bölüm) | `15min_eda.parquet` (876k × 72) + 9 figür + 4 tablo |
| ✅ Aşama 3 — Tabular ML Benchmark | 2026-05-13 | 04 (12 bölüm) | `model_benchmark.csv` + 3 figür + 3 checkpoint |

### 9.2 Eksik / Devam Eden Aşamalar

| Aşama | Notebook | Durum | Açıklama |
|---|---|---|---|
| ⏳ Aşama 1.5 — Qdrant Vektör Katmanı | `04_qdrant_ingestion.ipynb` (henüz yok) | Plan hazır | `pecan_load_windows` (96-d, Cosine) + `pecan_household_profiles` (~20-d, Euclidean) |
| ⏳ Aşama 4 — CNN-TFT Eğitimi | `05_tft_prototype.ipynb` (placeholder) | Model iskeleti hazır | `src/pecan_forecasting/models/hybrid.py::CNNTFTHybrid` |
| ⏳ Aşama 5 — Explainability | `06_explainability_check.ipynb` (placeholder) | Yardımcı kod hazır | VSN importance, attention heatmap, SHAP (`explainability.py`) |
| ⏳ Aşama 6 — Tez ve Dokümantasyon | — | Kısmen başladı | Bu doküman; tez LaTeX şablonu eklenecek |

### 9.3 Planlanan Deep Learning Aşaması — CNN-TFT Roadmap

#### 9.3.1 Mimari (ADR-004)

```
Girdi: [batch=64, lookback=96, n_features≈40]
   ↓
LocalCNNExtractor (Conv1D blokları)
   - Conv1D → BatchNorm → ReLU → MaxPool (3 blok)
   - Çıktı: [batch, cnn_out_dim=128]
   ↓
nn.Linear(cnn_out_dim=128, d_model=64)  ← ADR-004 projeksiyon
   ↓
Zaman boyutuna yayma: [batch, lookback, d_model]
   ↓
Concat (raw, cnn_features): [batch, lookback, n_features + d_model]
   ↓
TemporalFusionTransformer:
   - Variable Selection Network (VSN)
   - Encoder LSTM (2 katman)
   - Multi-Head Attention (n_heads=4)
   - Gated Residual Network (GRN)
   - Quantile head (q10, q50, q90)
   ↓
Çıktı: [batch, horizon=4, n_quantiles=3]
```

#### 9.3.2 Eğitim Konfigürasyonu (Planlanan)

| Parametre | Değer | Gerekçe |
|---|---|---|
| Batch size | 256 | A100 GPU 40 GB için optimal |
| Lookback | 96 (24 saat) | ACF günlük pik |
| Horizon | 4 (1 saat) | İlk denemede; çok-adım için 16 (4 saat) genişletilebilir |
| Quantiles | `[0.1, 0.5, 0.9]` | Olasılıksal tahmin için minimum set |
| Loss | Multi-quantile pinball | `hybrid.py::quantile_loss` |
| Optimizer | AdamW, `lr=1e-3` | Cosine annealing veya linear warmup ilk 5 epoch |
| Grad clipping | `max_norm=1.0` | LSTM gradient patlama koruması |
| Early stop | val loss 10 epoch iyileşmezse | Çoğu TFT literatüründeki pratik |
| Tracking | W&B | Run ID + config + ağırlıklar artifact'lar |
| Hyperparameter | W&B Sweeps veya Optuna | `d_model`, `n_heads`, `dropout`, `lr` |

#### 9.3.3 Qdrant Entegrasyonu (ADR-007)

CNN-TFT inference'ında **context retrieval** için:

- `pecan_load_windows` collection — her 96-adım pencerenin normalize `net_load` vektörü (96-dim, Cosine).
- `pecan_household_profiles` — hane bazlı aylık istatistik profili (~20-dim, Euclidean).
- Beklenen büyüklük: 25 hane × ~35 000 pencere ≈ **875 000 vektör**.
- Filtreli sorgu örneği:
  ```python
  store.search_similar(query_window, k=5, filter={"season": "summer", "solar_owner": 1})
  ```

### 9.4 SHAP Explainability Planı (ADR-005)

Sıralama:
1. **TFT native VSN Variable Importance** — built-in, ek maliyet yok. `explainability.py::vsn_variable_importance` ile `register_forward_hook` aracılığıyla VSN softmax ağırlıklarından çekilir.
2. **Attention Weight Heatmap** — `model.attn_weights` üzerinden head ortalaması; hangi geçmiş saatin tahmine en çok katkı yaptığını gösterir.
3. **SHAP GradientExplainer** — global feature importance (tüm test seti); summary plot.
4. **SHAP Waterfall / Force** — akşam pik tahmini gibi kritik anlar için lokal açıklama.

**Neden bu sıra?** SHAP DeepExplainer attention mekanizmalı modellerde tutarsız çıkabilir; VSN ve attention ücretsiz ve güvenilir başlangıç.

---

## 10. Future Improvements

### 10.1 Model İyileştirme Fikirleri

| Fikir | Beklenen Kazanım | Maliyet |
|---|---|---|
| **Optuna hyperparameter arama** (LightGBM/XGBoost) | RMSE 0.36 → 0.32 olasılığı | 1-2 saat M4, paralel |
| **Stacking** (LightGBM + CatBoost + XGBoost → meta-Ridge) | %3-5 RMSE düşüşü | Düşük |
| **Hane-spesifik fine-tuning** (her dataid için son hidden layer) | Bireysel hane MAE %10-20 ↓ | Orta |
| **Quantile boosting** (LightGBM `objective='quantile'`) | Olasılıksal aralıklar; tez için zengin görsel | Düşük |
| **Stationarity testleri + differencing** | Lineer modellerde RMSE düşüşü | Düşük |
| **Random Forest hyperparameter tuning (GridSearchCV)** | %5-10 iyileşme | Yüksek (saatler) |

### 10.2 Multi-horizon Forecasting

Şu an tabular ML **tek-adım** (15 dk) tahmin yapar. Genişletmeler:

| Horizon | Adım | Uygulama |
|---|---|---|
| 1 adım (15 dk) | 1 | Mevcut |
| 1 saat | 4 | CNN-TFT'in ilk hedefi |
| 6 saat | 24 | Day-ahead için ön mesafe |
| 24 saat (gün-ahead) | 96 | Enerji piyasası standardı |
| 1 hafta | 672 | Talep planlama |

**Yöntemler:**
- **Direct strategy:** Her horizon için ayrı model.
- **Recursive strategy:** Tek model, çıktısını bir sonraki girdi olarak besleme (hata birikir).
- **Sequence-to-sequence:** TFT'nin doğal yapısı; **encoder-decoder** + future-known covariates (tatil, hava tahmini).

### 10.3 Attention Mekanizmaları — Geliştirmeler

- **Sparse attention** (Longformer / BigBird stilinde) — uzun lookback (672 = 7 gün) için bellek tasarrufu.
- **Cross-household attention** — bir hanenin tahmininde benzer hanelerin (Qdrant retrieval) penceresine de bakma.
- **Decoder cross-attention** — gelecek hava tahmini gibi exogenous değişkenlere doğru.

### 10.4 Exogenous Variables (Dış Değişkenler)

Şu an dış veriden yalnızca **sıcaklık** + türevleri (CDD/HDD) kullanılıyor. Genişletilebilir:

| Veri | Kaynak | Beklenen Etki |
|---|---|---|
| Bağıl nem (`relative_humidity_2m`) | Open-Meteo (yeni indirme) | Klima etkinliği — yaz pikine ek bilgi |
| Kısa dalga radyasyonu (`shortwave_radiation`) | Open-Meteo | Solar üretim tahmini için **kritik** |
| Rüzgâr hızı | Open-Meteo | Hava kalitesi proxy |
| Elektrik fiyatı (ERCOT) | ERCOT public API | Talep-yanıt davranışı |
| Yerel etkinlik takvimi | El ile | Tatil dışı zirveler (futbol, festival) |
| Yağış / fırtına | NOAA | Olağandışı dönemler |

### 10.5 Weather Integration — İleri Strateji

- **Hava tahmini (future-known covariates):** Open-Meteo `forecast` API — model inference'ında "yarın için sıcaklık tahmini" verilebilir.
- **Multi-station ensemble:** Austin'deki birden çok hava istasyonunun ortalaması — gürültü azaltır.
- **Sıcaklık anomalisi:** Aylık ortalamadan sapma — mevsim-bağımsız ekstrem etkilerini izole eder.

### 10.6 Production Pipeline Fikirleri

| Bileşen | Teknoloji |
|---|---|
| Periyodik veri çekme | Apache Airflow / Prefect — saatlik ETL |
| Online inference | FastAPI + Pydantic + Uvicorn |
| Model serving | TorchServe veya ONNX Runtime |
| Vektör retrieval | Qdrant Cloud (zaten mimarinin parçası) |
| Monitoring | Evidently AI (data drift) + Prometheus |
| Logging | Loguru + JSON sink |
| Deployment | Docker → Railway / Fly.io / AWS Lambda (small ölçek) |
| CI/CD | GitHub Actions (test + lint + nbconvert sanity check) |

### 10.7 Diğer İyileştirmeler

- **Çok-hane jointed öğrenme:** Tek bir CNN-TFT'in tüm 25 hane için ortak gövde + hane-bazlı head — meta-learning yaklaşımı.
- **Anomaly detection:** Isolation Forest / Autoencoder ile sensör arızası tespiti → otomatik `data_quality_flag` güncelleme.
- **Federated learning prototipi:** Hane verilerinin gizliliği için gradient agregasyon (akademik prototip).
- **Tez LaTeX şablonu** (`reports/latex/`) — formüller, figürler, kaynakça otomatize.

---

## 11. Ek — Komut Hızlı Referansı

### 11.1 Ortam Kurulumu

```bash
cd /Users/yusufziyademirel/Desktop/pecan-load-forecasting
python -m venv .venv
source .venv/bin/activate
pip install -r requirements_local.txt
```

### 11.2 Notebook'ları Sırayla Çalıştırma

```bash
# 02 — ETL (15-30 dk, çoğunluk 1-dk CSV okuma)
jupyter nbconvert --to notebook --execute --inplace notebooks/02_csv_to_parquet.ipynb

# 03 — EDA + Feature Engineering (5-10 dk)
jupyter nbconvert --to notebook --execute --inplace notebooks/03_initial_eda.ipynb

# 04 — Tabular ML Benchmark (10-20 dk, RF en uzun)
jupyter nbconvert --to notebook --execute --inplace notebooks/04_baseline_model.ipynb
```

### 11.3 Kod Modülünden Hızlı Kullanım

```python
from pecan_forecasting.data import load_eda_dataset, chronological_split, FEATURE_SETS, TARGET
from pecan_forecasting.metrics import regression_report, make_time_series_splits

df = load_eda_dataset(drop_flag2=True)
train_df, val_df, test_df = chronological_split(df)
features = FEATURE_SETS["B_tight"]
```

### 11.4 Tek Komutla Yeniden Üretim

```bash
# Tüm pipeline'ı sıfırdan çalıştır (data/raw'a CSV'ler konmuş olmalı)
for nb in 02_csv_to_parquet 03_initial_eda 04_baseline_model; do
    jupyter nbconvert --to notebook --execute --inplace notebooks/${nb}.ipynb
done
```

### 11.5 Önemli Dosya Yolları

| Amaç | Yol |
|---|---|
| Ham veri | `data/raw/15minute_data_austin.csv`, `data/raw/1minute_data_austin.csv` |
| ETL final | `data/parquet/15min_clean.parquet` |
| ML hazır | `data/parquet/15min_eda.parquet` |
| Hava | `data/parquet/weather_austin_2018.parquet` |
| En iyi model | `checkpoints/xgb_B.ubj` |
| Scaler | `checkpoints/scaler_train.pkl` |
| Benchmark tablosu | `reports/tables/model_benchmark.csv` |
| Veri sözlüğü | `reports/tables/veri_sozlugu.csv` |
| Ana not defteri | `second_brain/second_brain/ana_not_defteri.md` |
| Bu doküman | `second_brain/obsidian/pecan_load_forecasting_technical_documentation.md` |

---

## Bağlantılı Notlar

- [[ana_not_defteri]] — Proje birincil hafızası (sonuçlar, kararlar, kaynak özet)
- [[00_project_index]] — Tüm not dosyalarına indeks
- [[is_akisi_plani]] — 6+ aşamalı iş akış planı (Qdrant + CNN-TFT dahil)
- [[architecture_decisions]] — ADR-001..008 (veri kaynağı, UTC, Qdrant, PostgreSQL, ...)
- [[03_eda_dokumantasyon]] — EDA + Feature Audit detaylı dökümantasyon (10 bölüm)
- [[veri_sozlugu]] — `15min_eda.parquet` 72 kolonun tam açıklamalı sözlüğü
- [[thesis_outline]] — Tez başlık taslağı
- [[experiment_notes]] — Hızlı deney gözlemleri
- [[literature_notes]] — Kaynak özetleri

---

*Bu doküman, projeyi hiç bilmeyen ama makine öğrenmesi / zaman serisi tahminine aşina bir teknik kişinin tek bir dosyadan tüm pipeline'ı, kararları ve sonuçları anlayabilmesi için yazılmıştır. Tüm sayılar `model_benchmark.csv`, `dataset_summary.csv`, `eda_feature_catalog.csv` ve `missingness_summary.csv` kaynaklı; tüm kararlar `architecture_decisions.md` (ADR-001..008) ile uyumlu.*
