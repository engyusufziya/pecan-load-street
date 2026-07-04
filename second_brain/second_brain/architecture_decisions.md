# Mimari Kararlar (ADR Özeti)

Her karar: bağlam → seçenek → karar → gerekçe formatında tutulur.

Bağlı notlar: [[ana_not_defteri]] | [[is_akisi_plani]]

Son güncelleme: 2026-05-12

---

## ADR-001: Birincil Veri Kaynağı Seçimi (revize 2026-05-12)

**Bağlam:**
Projede üç farklı zaman çözünürlüğünde veri mevcuttur:
- `data/raw/15minute_data_austin.csv` → 873,286 satır, 25 hane, 79 kolon, 15 dakikalık çözünürlük, tam yıl 2018 (165 MB)
- `data/raw/1minute_data_austin.csv` → ~13.1 M satır, tam yıl 2018 (2.4 GB)
- `data/raw/1s_data_austin_file1.csv` → ~38 GB, 1 saniyelik çözünürlük, **yalnızca Q1 2018** (Ocak 10 – Mart 31)

**Karar (revize):**
**1min (tam yıl 2018) birincil kaynak; 15min çapraz-doğrulama ve altın tablo; 1s dışarıda.**

- `1minute_data_austin.csv` → 15 dakikalık bucket'lara GROUP BY ile agregasyon → volatilite özellikleri (std, max, min, range, n_minutes_observed)
- `15minute_data_austin.csv` → native değerler, 1min agglarıyla JOIN → `15min_merged.parquet` (altın tablo)
- `1s_data_austin_file1.csv` → Q1 only + 38 GB → proje dışında bırakıldı

**Gerekçe:**
- 1s verisi yalnızca Q1 2018'i kapsar; tam yıl mevsimsellik (Texas yazı) için yetersiz.
- 1min tam yıl → volatilite özellikleri için yeterli granülerite.
- 15min native değerler ile 1min aggregation cross-check → tezde veri güvenilirliği kanıtı.
- DuckDB ile 2.4 GB diskten işlenir, RAM sorun olmaz.

**Uygulama:**
- `notebooks/02_csv_to_parquet.ipynb` (11 bölüm, DuckDB) ile dönüşüm yapılır.
- Tüm timestamp'ler `strptime(..., '%Y-%m-%d %H:%M:%S%z')` ile UTC'ye çevrilir (ADR-006).

---

## ADR-002: Hedef Değişken Tanımı (2026-05-11)

**Bağlam:**
`grid` kolonu şebekeden çekilen veya enjekte edilen net enerjiyi temsil eder. Bazı hanelerde `solar` / `solar2` kolonları mevcuttur ve bu hanelerde `grid` negatif değer alabilir (solar fazlası şebekeye enjeksiyon).

**Karar:**
`net_load = grid - solar` olarak tanımlanacak. `solar2` varsa `net_load = grid - solar - solar2`.

**Gerekçe:**
- Gross load (solar olmadan) modelleme hedefi için daha kararlı bir sinyal verir.
- Negatif `grid` değerlerinin modeli yanıltmasını önler.
- Tez kapsamında solar entegrasyonu ayrıca analiz edilebilir.

---

## ADR-003: Resampling Frekansı (2026-05-11)

**Karar:** Birincil modelleme frekansı **15 dakika** olacak.

**Gerekçe:**
- Enerji piyasalarında ve FERC raporlamada 15 dakikalık çözünürlük standarttır.
- Mevcut `15minute_data_austin.csv` ile doğrudan karşılaştırma imkânı sağlar.
- TFT ve CNN mimarileri için look-back window 96 adım = 24 saat, makul bellekte tutulabilir.

---

## ADR-004: CNN → TFT Entegrasyon Stratejisi (2026-05-11)

**Bağlam:**
CNN çıktısı `[batch, cnn_channels, seq_len]` boyutundadır. TFT encoder girdi boyutu `d_model` olarak tanımlanmıştır. Boyut uyuşmazlığı olmadan birleştirme gerekir.

**Karar:**
`nn.Linear(cnn_out_dim, tft_d_model)` projeksiyon katmanı ile CNN çıktısı TFT encoder girdi boyutuna eşlenir. CNN ve ham özellikler VSN'e birlikte verilir.

**Gerekçe:**
- Projeksiyon katmanı öğrenilebilir ve boyutsuz bir arayüz oluşturur.
- CNN'in yerel dalgalanma özelliklerini TFT'nin global bağımlılık modellemesine aktarmak için en sade yaklaşımdır.
- Gradient akışı projeksiyon üzerinden korunur.

---

## ADR-006: DST / UTC Hizalama Kuralı (2026-05-12)

**Bağlam:**
Austin (America/Chicago timezone) 2018'de iki DST geçişi yaşandı:
- Mart 11: saatler ileri → yerel 02:00–02:59 yaşanmadı (spring-forward boşluğu)
- Kasım 4: saatler geri → yerel 01:00–01:59 iki kez yaşandı (fall-back tekrarı)

CSV'deki timestamp stringleri UTC offset içeriyor: `2018-01-10 07:54:17-06`

**Karar:**
Tüm zaman damgaları ilk okunuşta `strptime(col, '%Y-%m-%d %H:%M:%S%z')::TIMESTAMPTZ` ile parse edilir, doğrudan UTC'ye çevrilir. Tüm JOIN ve bucket işlemleri UTC üzerinden yapılır.

**Gerekçe:**
- Offset-aware parse ile fall-back tekrarları farklı UTC değerine denk gelir (çakışma yok).
- Spring-forward boşluğu sadece `n_minutes_observed < 15` olarak görünür, satır kaybı yok.
- DuckDB'nin kendi `strptime` fonksiyonu numerik offset'i (`-06`, `-05`) pytz olmadan işler.

**Uygulama:**
```sql
strptime(localminute, '%Y-%m-%d %H:%M:%S%z')::TIMESTAMPTZ AS ts_utc
time_bucket(INTERVAL '15 minutes', ts_utc) AS ts_utc_15min
```

---

## ADR-007: Vektör Katmanı — Qdrant Cloud (2026-05-12)

**Bağlam:**
`15min_clean.parquet` üzerinden feature engineering yapıldıktan sonra zaman serisi pencereleri benzerlik araması için saklanmalı; bu model inference'ında context retrieval ve household clustering için kullanılacak.

**Karar:**
Qdrant Cloud (eu-central-1) iki collection ile:
- `pecan_load_windows`: 96-dim normalize `net_load` penceresi, Cosine mesafe
- `pecan_household_profiles`: ~20-dim aylık istatistik profili, Euclidean mesafe

**Gerekçe:**
- DuckDB SQL aggregation için → Qdrant vektör benzerlik araması için; iki araç farklı katmanlarda çalışır, biri diğerinin yerini almaz.
- Qdrant: model inference'ında "bu 24 saate en benzer 5 geçmiş pencere" retrieval ile tahmin kalitesini artırır.
- pgvector (PostgreSQL extension) alternatif olabilirdi, ancak Qdrant dedicated vector DB olarak daha iyi performans ve filtreleme sunar.

**Uygulama:**
- `src/pecan_forecasting/vector_store.py` → `QdrantStore` sınıfı
- `notebooks/04_qdrant_ingestion.ipynb` → ingestion pipeline
- Bağlantı bilgileri `.env` içinde (`QDRANT_API_KEY`, `QDRANT_ENDPOINT`)

---

## ADR-008: PostgreSQL Değerlendirmesi — Kullanılmıyor (2026-05-12)

**Karar:** PostgreSQL bu projede kullanılmayacak. DuckDB ETL katmanında kalır.

**Gerekçe:**

| Kriter | DuckDB | PostgreSQL |
|--------|--------|------------|
| CSV/Parquet doğrudan okuma | Native (`read_csv`, `COPY TO parquet`) | Import zorunlu (`COPY`), dosya içe aktarılmalı |
| 2.6 GB agregasyon hızı | Columnar motor: GROUP BY 10-100x hızlı | Row-based: analitik iş yükü için yavaş |
| Kurulum | Sıfır — in-process Python kütüphanesi | Sunucu, pg_hba.conf, port yönetimi |
| Colab uyumu | `pip install duckdb` | Sunucu ayaklandırmak pratik değil |
| Parquet çıktısı | Native (`COPY (...) TO 'file.parquet'`) | `pg_parquet` extension gerekir |

PostgreSQL'in avantajları (ACID, concurrent writes, TimescaleDB, pgvector) bu projenin single-user batch-ETL analitik pipeline'ında gereksizdir. Vektör ihtiyacı Qdrant ile karşılanmaktadır.

---

## ADR-005: XAI Sıralaması (2026-05-11)

**Karar:**
1. TFT native VSN Variable Importance (built-in, ek maliyet yok)
2. Attention weight heatmap (zaman adımı bazlı yorumlama)
3. SHAP GradientExplainer (global feature importance)
4. SHAP Waterfall / Force plots (lokal, tez figürleri için)

**Gerekçe:**
SHAP `DeepExplainer` attention mekanizmalı modellerde tutarsız sonuç üretebilir. TFT'nin kendi VSN'i daha güvenilir ve hesaplama açısından daha ucuz bir başlangıç noktasıdır.
