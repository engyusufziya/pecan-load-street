# Mimari Kararlar (ADR Özeti)

Her karar: bağlam → seçenek → karar → gerekçe formatında tutulur.

**Durum konvansiyonu (2026-07-04):** Her ADR şu durumlardan birindedir: **Aktif** (varsayılan — durum satırı yoksa Aktif'tir) · **Ertelendi** (karar geçerli ama uygulaması ileri tarihe alındı) · **Geçersiz** (yerine geçen ADR belirtilir). ADR metni geriye dönük değiştirilmez; durum değişikliği tarihli not olarak eklenir. Erteleme/iptal dahil her kapsam değişikliği ADR gerektirir.

Bağlı notlar: [[ana_not_defteri]] | [[is_akisi_plani]]

Son güncelleme: 2026-11-11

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

> **Durum: Geçersiz (2026-11-11).** `grid` zaten net ölçümdür; bu tanım solar'ı iki kez çıkarıyordu. Yerine geçen: ADR-011.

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

**Not (2026-11-21) — VSN girdi düzeltmesi:**
Eski uygulama ham girdiyi tek `input_proj` ile [*, d_model]'e karıştırıp VSN'de `n_vars=n_features` parçaya bölüyordu → n_features > 1 iken RuntimeError (hibrit hiç koşmuyordu) ve ağırlıklar özniteliklere karşılık gelmiyordu. Düzeltme: her ham özniteliğe ayrı `Linear(1, d_model)` gömmesi; CNN çıktısı `cnn_proj` ile d_model'e eşlenip zamana yayılır ve VSN'e **tek ek değişken** olarak girer (n_vars = n_features + 1, son sütun CNN). VSN ağırlıkları `_vsn_weights` [batch, seq, n_vars] olarak saklanır (ADR-005 adım 1). Testler: `tests/test_model_shapes.py`.

---

## ADR-005: XAI Sıralaması (2026-05-11)

**Karar:**
1. TFT native VSN Variable Importance (built-in, ek maliyet yok)
2. Attention weight heatmap (zaman adımı bazlı yorumlama)
3. SHAP GradientExplainer (global feature importance)
4. SHAP Waterfall / Force plots (lokal, tez figürleri için)

**Gerekçe:**
SHAP `DeepExplainer` attention mekanizmalı modellerde tutarsız sonuç üretebilir. TFT'nin kendi VSN'i daha güvenilir ve hesaplama açısından daha ucuz bir başlangıç noktasıdır.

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

> **Durum: ⏸️ ERTELENDİ (2026-07-04).** Karar hiç uygulanmadı (`vector_store.py` ve ingestion notebook'u yazılmadı) ve güncel yol haritasında yer almıyor. Vektör katmanı, çekirdek tahmin motoru (CNN-TFT + SHAP) tamamlanmadan yeniden değerlendirilmeyecek. Kapsam yönetimi gerekçesi: ADR-010 ile aynı — kısıtlı oturum bütçesi çekirdeğe ayrılıyor.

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

## ADR-009: Tarih-Bazlı Kronolojik Split Protokolü (2026-07-04)

**Bağlam:**
Arşivlenen iş akışı planı DL için %70/15/15 oran-bazlı bölme öngörüyordu. Fiilen uygulanmış ve baseline benchmark'ında kullanılmış bölme ise `src/pecan_forecasting/data.py::chronological_split` içindeki **tarih-bazlı** kesimdir. Tez metodolojisinin tek ve çelişkisiz bir kaynağa ihtiyacı vardır.

**Karar:**
Tüm modeller (baseline ve DL) için bölme protokolü tarih-bazlıdır ve şu UTC sınırlarını kullanır:

| Bölme | Aralık (UTC, dahil) | Yaklaşık pay |
|---|---|---|
| Train | 2018-01-01 → 2018-08-31 23:59:59 | ~%65-70 |
| Validation | 2018-09-01 → 2018-10-15 23:59:59 | ~%12-13 |
| Test | 2018-10-16 → 2018-12-31 | ~%18-22 |

Kesim 25 hanelik panelin **global zaman çizelgesine** göre yapılır: tüm haneler aynı tarihte kesilir, hane karışımı yoktur. Baseline'da fiilen gerçekleşen satır sayıları: train=554.424, val=107.800, test=184.509 (lag NaN drop sonrası; `model_benchmark.csv`).

**Gerekçe:**
- Tarih-bazlı kesim, "modelin eğitimde geleceği görmemesi" garantisini oran-bazlı kesimden daha şeffaf verir; tezde tek cümleyle savunulur.
- Sabit tarihler tüm deneylerde birebir aynı bölmeyi üretir → deneyler arası adil karşılaştırma ve tam yeniden üretilebilirlik.
- Test aralığının Ekim ortası-Aralık olması, modelin yaz pikinden farklı (geçiş + kış) rejimde sınanmasını sağlar; bu kısıt tezde açıkça raporlanır.
- Baseline sonuçları bu protokolle üretilmiştir; DL de aynı protokolü kullanarak sonuçlar doğrudan kıyaslanabilir kalır.

**Uygulama:** `data.py::chronological_split` varsayılan parametreleri bu ADR'nin kaynağıdır; sınırlar `tests/test_leakage_guards.py` ile korunur.

---

## ADR-010: Derin Öğrenme Fazının Ertelenmesi — Önce Konsolidasyon (2026-07-04)

> **Durum: Geçersiz (2026-11-11).** Kullanıcının açık isteğiyle Faz 2 başladı; erteleme sona erdi. Yerine geçen: ADR-012.

**Bağlam:**
Tabular ML benchmark tamamlandı (en iyi: XGBoost, test RMSE 0.361). CNN-TFT kod iskeleti yazılmış ancak hiç çalıştırılmamış durumda. 2026-07-04 denetimleri, dokümantasyon katmanının kod katmanının gerisinde kaldığını, deney kaydının hiç işletilmediğini ve test altyapısının bulunmadığını gösterdi (bkz. [[project_audit_and_risk_analysis_v1]]). Proje sahibi günlük 1.5-2 saatlik kısıtlı oturumlarla çalışıyor.

**Seçenekler:**
1. DL eğitimine hemen geçmek (momentum avantajı; ama çürük temel üzerine: kayıtsız deneyler, testsiz kod, çelişkili planlar)
2. Önce konsolidasyon: SSoT senkronu + deney kaydı + sızıntı/metrik testleri + baseline repro doğrulaması; DL'e sağlam zeminde geçmek

**Karar:**
**Seçenek 2.** DL fazı (CNN-TFT doğrulama, eğitim, SHAP) açık kullanıcı kararıyla ileri tarihe ertelendi. Aktif faz: Konsolidasyon. DL'e geçiş ön koşulları `tasks/todo.md` "DL Fazı Ön Koşulları" başlığında bekliyor.

**Gerekçe:**
- Deney tekrar edilemezliği tez savunmasında ölümcül risktir (R1/P0); kayıt disiplini DL koşuları başlamadan kurulmalı — baseline'da kaydın atlandığına dair emsal var.
- Kısıtlı oturum bütçesinde, doğrulanmamış 1.692 satırlık DL kodunun hata ayıklaması kayıtsız/testsiz ortamda haftalar kaybettirir.
- Bu karar, projenin tutarlı kapsam yönetimi deseninin devamıdır: API/UI ertelemesi ve ADR-007 (Qdrant) ertelemesiyle aynı ilke — **çekirdek sağlamlaşmadan yeni katman açılmaz.**
- Tez açısından: konsolidasyon çıktıları (test güvencesi, repro doğrulaması, iz sürülebilir kayıtlar) metodoloji bölümünün doğrudan malzemesidir; kayıp iş değildir.

---

## ADR-011: Hedef Değişken = `grid`, B_tight Sızıntı Düzeltmeleri ve Erratum Listesi (2026-11-11)

**Bağlam:**
ADR-002 hedefi `net_load = grid − solar` olarak tanımlamıştı. Faz 2 geçiş denetimi, `grid` kolonunun zaten net ölçüm (tüketim − solar) olduğunu, dolayısıyla mevcut hedefin solar üretimini iki kez çıkardığını ("tüketim − 2 × solar") gösterdi. Aynı denetim, birincil öznitelik seti B_tight'ta hedefle aynı aralığın ya da test döneminin bilgisini taşıyan öznitelikler ve yanlış hesaplanmış hava gecikmeleri buldu (notebook 03 hücre 11, 25, 27, 29; notebook 02 hücre 10). Danışman 2026-11-11'de net yük istediğini bildirdi (solar etkisi hedefin içinde kalacak); kullanıcı aynı gün onayladı.

### A) Hedef değişken

**Seçenekler:**
1. `grid` — gerçek (işaretli) net yük
2. `grid + solar` — brüt tüketim. **Elendi:** solar etkisini hedeften siler; danışmanın istediği net yük değildir.
3. Mevcut tanım `grid − solar` + erratum. **Elendi:** solar iki kez çıkar; fiziksel olarak savunulamaz.

**Karar:**
**Hedef = `grid` kolonu.** ADR-002 geçersizdir (durum notu düşüldü, metni değişmedi).

**Kanıt** (yalnız train dönemi, `15min_clean.parquet`, salt okunur):

| Gözlem | Değer | Anlamı |
|---|---|---|
| solar +1 kW → `grid` | −0,97 kW | `grid` solar üretimini zaten içeriyor |
| solar +1 kW → `grid + solar` | 0,03 kW (değişmiyor) | `grid + solar` brüt tüketimdir |
| `grid` < 0 oranı, solarsız haneler | %0,00 | Negatif değer yalnız solar fazlasından doğuyor |
| `grid` < 0 oranı, solarlı haneler, güneşli anlar | %65 | Şebekeye enjeksiyon |
| `air1` > `grid`, güneşli anlar | %87 | Tek bir cihaz `grid`'i aşıyor → `grid` brüt tüketim olamaz |
| `air1` > `grid + solar`, güneşli anlar | %0 | Brüt tüketim cihaz yükünü her zaman kapsıyor |
| Güneşli an ortalaması (kW) | brüt 2,05 · solar 2,61 · `grid` −0,56 · eski hedef −3,17 | 2,05 − 2,61 = −0,56; eski hedef solar'ı ikinci kez çıkarıyor |
| Gece ortalaması (kW) | `grid` 1,37 · eski hedef 1,38 | Solar yokken iki tanım örtüşüyor; hata yalnız güneşli saatlerde |

**Gerekçe:**
- `grid`, sayacın gördüğü işaretli net yüktür; tezin "konut net yükü" (AS-1) ve prosumer anlatısıyla birebir örtüşür.
- Eski hedefin hatası gece görünmez, güneşli saatlerde ortalama 2,61 kW'a ulaşır; yani tam da solarlı hanelerin ayırt edici davranışını bozar.
- Hedefin bir bölümü negatiftir (geçiş raporu: train'de `grid` < 0 oranı %17,5); bu bir kusur değil, net yükün doğasıdır. Sıfır geçişlerinde şişen sMAPE'nin nasıl ele alınacağı ADR-013'e (karşılaştırma protokolü) bırakılır.

**Sonuçlar:**
- Eski çıta (XGBoost test RMSE 0,361) eski hedefe aittir ve **Bitirme 1 sonucu** olarak kalır; yeni hedefle kıyaslanamaz. Yeni çıta BASE-012+ koşularıyla kurulur.
- `grid` ve `solar` kolonları modelleme tablosunda kalır (öznitelik olarak değil); solarlı/solarsız segment analizi yapılır.

### B) B_tight sızıntı düzeltmeleri

**Karar:** Aşağıdaki düzeltmeler hedef değişikliğiyle birlikte **tek bir** 02 → 03 → 04 yeniden koşusunda uygulanır (BASE-012+).

| Öznitelik | Sorun | Karar |
|---|---|---|
| `solar_normalized` | Hedefle aynı aralığın solar değeri | Gecikmeli: 1 ve 96 adım, hane bazlı |
| `solar_capacity_proxy` | Tüm yılın p99'u (test dahil) | Yalnız train'den hesaplanır |
| `solar_owner`, `has_*` | Tüm yıldan türetiliyor | Yalnız train'den hesaplanır |
| `appliance_share` | O anki cihaz toplamı / o anki `grid` (hedefin kendisi) | Çıkarılır |
| `*_daily_kwh` | Aynı UTC gününün tamamı (gelecek saatler dahil) | Gecikmeli: önceki günün toplamı |
| `grid_1m_std`, `grid_1m_range` | Hedefle aynı 15 dakika | Gecikmeli: 1 adım, hane bazlı |
| `n_minutes_observed` | Hedefle aynı 15 dakika | Çıkarılır |
| `temperature_2m`, `CDD`, `HDD`, `is_extreme_hot` | O anki gerçek hava | Kalır; tezde "mükemmel hava tahmini" varsayımı olarak yazılır |
| `temp_lag_4h`, `temp_lag_24h`, `*_roll_24h` | Yanlış hesap (sızıntı değil; aşağıda) | Saatlik hava tablosunda hesaplanır, sonra birleştirilir |

**Hava gecikmesi hatası (notebook 03 hücre 25):** Tablo zamana göre sıralanıp satır kaydırılıyor; her zaman damgasında 25 hane bulunduğu için `shift(16)` 4 saat geriye gitmiyor. `temp_lag_4h` satırların %85'inde o anki sıcaklığa eşit ve gerçek 4 saatlik gecikmeden ortalama 2,8 °C sapıyor; `temp_lag_24h` fiilen yaklaşık 1 saatlik gecikme; `CDD_roll_24h` ve `HDD_roll_24h` fiilen son 1 saatin toplamı (o anki CDD ile korelasyon 0,996).

**Gerekçe:**
- Hedef artık `grid` olduğu için aynı aralığın `grid`'inden ya da `solar`'ından türeyen her öznitelik hedefi doğrudan ele verir; "ham `grid`/`solar` hariç" kuralı türevlerini de kapsamalıdır.
- Tüm yıldan hesaplanan statikler test dönemini eğitime taşır; etkisi küçük olsa da ADR-009'un "eğitim geleceği görmez" garantisini bozar.
- Düzeltmelerin hedef değişikliğiyle aynı koşuda yapılması, baseline'ın yalnız bir kez yeniden üretilmesini sağlar.

### C) Erratum listesi (Bitirme 2 metni)

1. **Eş. 4.1 — hedef tanımı:** `net_load = grid − solar` solar'ı iki kez çıkarıyordu; doğru hedef `grid`.
2. **Bitirme 1 sonuçları:** RMSE 0,361 dahil tüm metrikler eski hedef ve eski B_tight ile üretilmiştir; Bitirme 1 sonucu olarak sunulur, yeni sonuçlarla doğrudan kıyaslanmaz.
3. **B_tight değişikliği:** Bölüm B'deki tablo (çıkarılan, gecikmeli yapılan ve yalnız train'den hesaplanan öznitelikler).
4. **§6.2:** Korelasyonlar öznitelik önemi gibi sunulmuş; ayrım düzeltilir.
5. **Hava gecikmeleri:** `temp_lag_4h`, `temp_lag_24h`, `CDD_roll_24h`, `HDD_roll_24h` adlarının söylediği gecikmeyi taşımıyordu (Bölüm B).
6. **Negatif hedef oranı:** Metindeki negatif değer vurgusu (~%24) eski hedefe aittir; yeni hedefle yeniden hesaplanıp güncellenir (yeniden koşuda teyit edilir).

**Uygulama:**
- Bu ADR yalnız kararı kaydeder. Kod ve öznitelik değişikliği **ayrı kullanıcı onayıyla**, 14–16 Kas yeniden koşusunda yapılır; hedef kolonunun adı (`net_load` adının korunup korunmayacağı) o onayda netleşir.
- Onay bekleyen yapısal öneri: notebook 03 hesaplarının `features.py` içinde küçük, test edilebilir fonksiyonlara taşınması.
- `tests/test_leakage_guards.py` genişler: yasaklı kolon listesi, "gecikmeli öznitelik o anki değere eşit değil", "statik öznitelik yalnız train'den", "hava gecikmesi gerçekten 16/96 zaman adımı".
- Yeniden koşudan sonra `.claude/CLAUDE.md` (hedef + çıta satırları) ve `ana_not_defteri.md` yeni hedefe göre güncellenir.

> **Uygulama notu (2026-11-11):** Kullanıcı onayıyla hedef kolonunun adı `net_load` kalır (`net_load = grid`). Kod katmanı tamamlandı: `features.py::add_leakage_safe_features`, `data.py::FORBIDDEN_FEATURES`, genişletilmiş `tests/test_leakage_guards.py`. `A_wide` setinden `grid` çıkarıldı (artık hedefin kendisi). Yeni öznitelik adları: `solar_normalized_lag_1/96`, `*_prev_day_kwh`, `grid_1m_std_lag_1`, `grid_1m_range_lag_1`. Yeniden koşu bekliyor.

---

## ADR-012: Faz 2'ye Geçiş ve Sıkıştırılmış Takvim (2026-11-11)

> Not: ADR-011 numarası hedef değişken + B_tight düzeltmesi için ayrılmıştır; hedef kararı (kullanıcı + danışman, son gün 2026-11-13) geldikten sonra yazılır.

**Bağlam:**
Tez teslim tarihi 5 Aralık 2026'dır (24 gün). Faz 1 kapandı (41/41 test, REPRO-001 5/5 PASS). ADR-010, DL fazını "kullanıcı açıkça isteyene kadar" ertelemişti; kullanıcı 2026-11-11'de bu isteği açıkça bildirdi. Ayrıca 2026-07-05'te alınan "çekirdek modelleme fazları (2-4) bitmeden tez yazımı ve literatür taraması başlamaz" kararı yalnız `.claude/CLAUDE.md`'de duruyordu ve hiç ADR'ye işlenmemişti. Günlük çalışma süresi artık 5+ saattir (önceki varsayım: 1.5-2 saat).

**Karar:**
1. **Aktif faz: Faz 2.** ADR-010 geçersizdir (durum notu düşüldü, metni değişmedi).
2. **2026-07-05 kapsam kararı kaldırıldı.** Bu ADR o kararı ilk kez kayda geçirir ve geçersiz kılar: tez metni aktarımı ve yazımı modellemeyle paralel yürür.
3. **Faz 2-5 tek bir 24 günlük takvime iner:**

| Tarih | İş |
|---|---|
| 12–13 Kas | ADR-011 (hedef + B_tight), MPS cihaz seçimi, rapor şablonu kararı |
| 14–16 Kas | Öznitelik fonksiyonları + genişletilmiş sızıntı testleri; 02→03→04 tek yeniden koşu (BASE-012+); DM/HLN literatür notları; ADR-013 (karşılaştırma protokolü) |
| 17–23 Kas | Hane bazlı pencereleme, `tests/test_model_shapes.py`, bileşen testleri (GRN, VSN, attention), smoke run, CNN-TFT eğitimi (DL-001+), çok ufuklu baseline'lar; paralelde PDF metninin yeni kaynağa aktarımı |
| 24–28 Kas | ADR-005 sırasıyla dört açıklama katmanı (XAI-001+), karşılaştırma tablosu, DM, segment analizi |
| 29 Kas–4 Ara | Yazım: yeni bölümler + erratum + D1–D3 diyagramları; 1 gün tampon |
| 5 Ara | Teslim |

4. **Eğitim ortamı:** Önce yerel M4 (MPS). Colab, W&B ve Optuna yalnız gerekirse kullanılır; veri Colab'a veya Drive'a yüklenmeden önce kullanıcıya sorulur. *(2026-11-21: eğitim ortamı ADR-014 ile Colab GPU olarak değişti.)*
5. **Literatür:** Günlük mikro-doz kuralı kalkar. Yerine tarihli, hedefli liste gelir: 16 Kas'a kadar Diebold–Mariano (1995) ve Harvey–Leybourne–Newbold (1997); 24 Kas'a kadar Lundberg–Lee (2017) ve yorumlanabilirlik ölçütünü destekleyen doğrulanmış 1 kaynak. Her kaynak, kullanıldığı oturumda `05_tez/literature_notes.md`'ye 3–5 satırlık notla işlenir.
6. **Oturum kaydı:** `06_gunluk/` kaydı zorunlu kalır ama en çok 5 satırdır.
7. **Kapsam filtresi:** Yalnız AS-1, AS-2 ve AS-3'e hizmet eden işler yapılır. Qdrant (ADR-007) ve FastAPI + UI (Faz 5+) ertelenmiş kalır.
8. **Plan kayarsa tarih değil kapsam daralır**, şu sırayla: hiperparametre araması → ek ufuklar → pytorch-forecasting paritesi.

**Gerekçe:**
- Teslim tarihi sabittir; esnek olan tek değişken kapsamdır.
- Raporun düzenlenebilir kaynağı yoktur (yalnız PDF); metin aktarımı son haftaya bırakılırsa yazım yetişmez.
- Yerel MPS, 25 hanelik veri için yeterlidir ve ham verinin dışarı yüklenmesini gerektirmez.
- CNN-TFT gradient boosting'i geçemezse bu bir sonuçtur: "benzer doğruluk + yorumlanabilirlik" olarak dürüstçe raporlanır.

**Uygulama:** `.claude/CLAUDE.md`, `00_project_index.md` ve `01_hafiza/ana_not_defteri.md` aktif fazı Faz 2 olarak gösterir; takvim `tasks/todo.md`'dedir.

> **Not (2026-11-22) — otomode (kullanıcı kararı):** Kullanıcı yokken güvenli mikro görevler için proje içi `otomode` skill'i kuruldu (`.claude/skills/otomode/`). Başlatma "otomode 6h": görevler, bitiş kontrolleri ve izinler tek turda sorulur. Görevler **ana oturumda** yürür; subagent kullanılmaz, çünkü limit hızlı tükeniyor. Bayrak açıkken `guard.py` hook'ları soruları ve izin istemlerini reddedip `QUESTIONS.md`'ye yazar. Şunları engeller: push, silme, eğitim/GPU, paket kurulumu, mesaj/yayın, `mcp__ide__executeCode`, tez metni, ADR dosyası, `.env`. Her görev bitiş kontrolünden geçerse commit'lenir. 3 başarısızlıkta patch + stash yapılır ve görev atlanır. Kullanım %95'te yeni iş başlamaz (statusline → `~/.claude/usage.json`). Limit sonrası `autoContinueAtUsageLimit` devam ettirir, saatlik cron watchdog yedektir. "otomode off" ile önce hook kapanır, sonra kısa rapor gelir, ardından sorular sorulur. Otomode, "tek oturum = tek mikro görev" kuralının tek istisnasıdır. Teslimden önce yeni bir oturumda `otomode-test` dalında denenir.

> **Not (2026-11-22) — Graphify pilotu ve HTML dokümantasyonu (kullanıcı kararı):**
> - **Graphify pilotu kapsama alındı, sırası EVAL-001'den sonra.** Kod yalnız AST ile haritalanır (LLM yok): `src/`, `scripts/`, `tests/`. Veri, checkpoint, `runs/`, `.venv`, notebook'lar ve `second_brain/` kapsam dışıdır. `graphify-out/` `.gitignore`'a girer.
> - **Ölçüm:** 3 sabit soru, her biri iki ayrı temiz oturumda yanıtlanır (Graphify sorgusu / grep+Read).
> - **Kabul ölçütü:** iki yöntemle de doğru yanıt ve Graphify'da ≥ %30 daha az token. Ölçüt karşılanırsa entegrasyon yalnız CLAUDE.md okuma zincirine tek satır + kod commit'lerinden sonra `graphify --update` olur; ayrı bilgi katmanı ya da ek altyapı kurulmaz. Karşılanmazsa `graphify-out` silinir.
> - **HTML dokümantasyon hub'ı (PRD, TRD, Data Dictionary & Lineage, Evaluation & Benchmark Plan, ADR) teslimden sonraya (6 Ara+) ertelendi.** Gerekçeler: AS-1–3'e hizmet etmiyor; 29 Kas–4 Ara yazım süresini ve tamponu yer; PRD için doğrulanmış ürün gereksinimi yok; sonuçlar gelmeden yazılan değerlendirme belgesi eskir.
> - Teslimden sonra yapılınca: mevcut md/csv tek kaynaktır (SSoT), HTML yalnız sunum katmanıdır. PRD yerine "Proje Özeti" (AS-1–3 + kapsam) yazılır.

> **Not (2026-11-22, akşam) — MVP sırası, Graphify ertelemesi, FastAPI + UI (kullanıcı kararı):**
> - **İlke:** doğruluktan değil kapsamdan kesilir. Pazarlık konusu olmayanlar: seçim yalnız val'de yapılır, test bir kez kullanılır, bütün modeller aynı (hane, `t0`) kümesinde ölçülür, her koşu kayda geçer, "şampiyon" yalnız DM sonrası söylenir.
> - **Sıra:** ① çok ufuklu baseline'lar (persistence, SN_lag96, LightGBM direct h=1–4) **val ve testte**, `dl_metrics.csv` ile aynı sütunlarla ② val'de CNN-TFT ile LightGBM kıyası; DL-002 kararı yalnız burada verilir ③ final model dondurulur, bütün modeller için test bir kez ④ DM (birincil hipotez) ve segmentler ⑤ VSN, SHAP ve sadakat sınaması ⑥ yazım ⑦ FastAPI + UI.
> - **Tek adımlı baseline'lar yeniden eğitilmez.** BASE-012…023 h=1 için geçerlidir (ADR-013 §2). RF, XGBoost ve CatBoost çok ufuklu koşulmaz.
> - **Graphify pilotu teslimden sonraya ertelendi:** AS-1–3'e hizmet etmiyor. Aynı gerekçeyle otomode testi de teslimden sonraya kaldı.
> - **FastAPI + UI kapsama alındı (Faz 5+):** sunumda çalışan bir sistem gösterilecek. İç teslim tarihi 5 Ara olarak kalır (çekirdek + tez); FastAPI + UI 6–11 Ara'da yapılır. Başlama koşulu tez metninin 5 Ara'da bitmiş olmasıdır. Çekirdek iş gecikirse kapsam, `best.pt`'yi yükleyen bir demo betiğine iner (hane ve gün seçilir; tahmin, gerçek değer, %80 aralık ve önemler gösterilir). Paket kurulumu (fastapi, uvicorn vb.) kullanıcı onayıyla yapılır.

---

## ADR-013: Karşılaştırma Protokolü — CNN-TFT ve Baseline'lar (2026-11-15)

**Bağlam:**
Baseline'lar tek adımlı (h=1) nokta tahmini üretir; CNN-TFT `[H=4 × 3 kuantil]` çıktı verir. ADR-011 yeniden koşusu (BASE-012…023) üç konuyu bu ADR'ye devretti: naive satırlarda `n_test` farklı (184.643 / 184.559 / 184.509), boosting üçlüsünün RMSE farkı ≤ 0,003 ve Ridge `alpha` arama ızgarasının üst sınırında. ADR-011 ayrıca sıfır geçişlerinde şişen sMAPE'yi buraya bıraktı. Protokol, CNN-TFT eğitilmeden **önce** sabitlenir; böylece sonuçlar görüldükten sonra kural seçilemez. Kullanıcı 2026-11-15'te onayladı.

**Karar:**

### 1) Ufuk ve nokta tahmini
- H = 4 adım (1 saat). Tahmin başlangıcı `t0` = son ölçülen adım; hedefler `y(t0+1 … t0+4)`.
- CNN-TFT tek modelle dört adımı verir; nokta tahmini q50'dir.
- Çok ufuklu baseline'lar: persistence `ŷ(t0+h) = y(t0)`, SN_lag96 `ŷ(t0+h) = y(t0+h−96)`, **LightGBM direct** (ufuk başına bir model). XGBoost çok ufuklu koşulara alınmaz; çıtayı LightGBM koyuyor (BASE-018).

### 2) Bilgi kümesi
- İki model ailesi aynı B_tight satırlarını görür. Görülen son satır `t0+1` satırıdır; bu satırın ölçüm öznitelikleri en az 1 adım gecikmeli olduğundan `t0` sonrasına ait ölçüm içermez (ADR-011).
- LightGBM direct: `satır(t0+1) → y(t0+h)`. CNN-TFT: `satır(t0−94 … t0+1) → y(t0+1 … t0+4)` (lookback = 96).
- Sonuç: h=1 kesiti mevcut tek adımlı benchmark ile aynı kurulumdur; BASE-018 h=1 çıtası olarak geçerliliğini korur.
- Hiçbir model `t0+1` sonrasının hava verisini görmez. `t0+1` anındaki gerçek hava, ADR-011'deki "mükemmel hava tahmini" varsayımıyla iki aileye de açıktır.

### 3) Hizalama
- Ana tablo yalnız **ortak (hane, `t0`) kümesinde** hesaplanır: tüm modellerin h=1…4 için geçerli tahmini olan, hedefleri tümüyle test döneminde (ADR-009) kalan ve hane sınırını aşmayan pencereler.
- Naive satırlar da bu kümede yeniden hesaplanır; her tabloda `n` raporlanır.
- Lookback penceresi validation satırlarına yalnız **girdi** olarak uzanabilir; hedef olarak asla.
- Ortak kümede LightGBM h=1 RMSE'si 0,5051'den küçük farkla sapabilir; kıyas ortak kümedeki değerle yapılır, 0,5051 başlık çıtası olarak kalır.

### 4) Metrikler
- **Birincil:** RMSE (kW, ters ölçeklenmiş), ufuk başına ve dört ufkun havuzlanmış değeri.
- **İkincil:** MAE; persistence'a göre beceri puanı `1 − RMSE / RMSE_persistence`; WAPE `Σ|e| / Σ|y|`.
- sMAPE ve MAPE ana tablodan çıkar (CSV'de Bitirme 1 ile süreklilik için kalır, yorumlanmaz).
- Olasılıksal metrikler (pinball q10/q50/q90, %80 aralık kapsaması ve ortalama genişliği) yalnız CNN-TFT için **betimsel** raporlanır; baseline'ların kuantil çıktısı yoktur.

### 5) Diebold–Mariano testi
- Kayıp farkı her hedef zaman damgasında 25 hane üzerinden ortalanır (n ≈ 7.392); test bu seri üzerinde, HLN düzeltmesiyle ve h−1 gecikmeli varyansla çalıştırılır (`metrics.py::diebold_mariano`).
- **Birincil hipotez:** CNN-TFT ile LightGBM direct, kare kayıp, ufuk başına 4 test, Holm düzeltmesi, α = 0,05, çift yönlü.
- **İkincil:** mutlak kayıp; CNN-TFT ile persistence; boosting üçlüsü ikili kıyasları (h=1, Holm).
- **Sağlamlık kontrolü:** kayıp farkı UTC gününe ortalanır (n ≈ 77) ve DM h=1 ile yinelenir. İki sonuç çelişirse **tutucu olan** (reddetmeyen) yazılır.
- DM ile doğrulanmadan hiçbir model "şampiyon" olarak adlandırılmaz.

### 6) Segmentler
- Saat dilimi (Austin yerel saati: 00–06, 06–12, 12–18, 18–24), ay (Eki 16–31, Kas, Ara), solarlı/solarsız (19/6 hane; `solar_owner` yalnız train'den).
- Ek: hane başına RMSE dağılımı (25 değer; CNN-TFT'nin LightGBM'i geçtiği hane sayısı).
- Segment sonuçları betimseldir; segmentlerde DM uygulanmaz (çoklu test).

### 7) Yorumlanabilirlik ölçütü
- **(a) Sadakat — birincil, nicel:** Modelin en önemli dediği 5 öznitelik permüte edildiğinde oluşan RMSE artışı, rastgele seçilmiş 5 özniteliğin permütasyonundaki ortalama artıştan (10 rastgele çekim) büyük olmalıdır. Sıralama kaynağı: VSN ve ortalama |SHAP|, ayrı ayrı. Yeniden eğitim gerekmez.
- **(b) Tutarlılık — nicel, betimsel:** VSN sıralaması ile ortalama |SHAP| sıralaması arasındaki Spearman ρ raporlanır (eşik konmaz).
- **(c) Fiziksel akla yatkınlık — nitel:** günlük döngü, yakın geçmiş ve sıcaklığın önem sıralamasındaki yeri.
- Destekleyici kaynak 24 Kas'a kadar doğrulanıp `literature_notes.md`'ye işlenir (ADR-012 listesi); doğrulanmadan künye yazılmaz.

### 8) Seçim ve sonuç dili
- Model ve hiperparametre seçimi yalnız validation'da yapılır; test, final model başına bir kez kullanılır.
- Seed = 42 zorunlu; ek seed'ler (43, 44) yalnız zaman kalırsa ve ortalama ± std olarak raporlanır.
- Sonuç, birincil hipoteze göre üç kategoriden biriyle yazılır: **anlamlı daha iyi** / **ayırt edilemez** ("benzer doğruluk + yorumlanabilirlik") / **anlamlı daha kötü** (dürüstçe raporlanır; ADR-012).

**Gerekçe:**
- **Bilgi kümesi:** Aynı satırlar ve aynı `t0`, iki aile arasındaki farkın veri erişiminden değil modelden kaynaklandığını garanti eder; h=1 kesitinin mevcut benchmark ile örtüşmesi yeniden koşu gerektirmez.
- **sMAPE'nin çıkması:** Test hedefinin %17,3'ü negatif, %2,5'i sıfıra 0,1 kW'tan yakındır (`15min_eda.parquet`); yüzde metrikleri bu bölgede şişer. WAPE sıfır geçişinden etkilenmez.
- **Zaman damgası ortalaması:** 25 hane aynı zaman damgasını paylaşır ve hataları ilişkilidir; hane-satırlarını bağımsız gözlem saymak etkin örneklem büyüklüğünü şişirir.
- **Günlük sağlamlık kontrolü:** 15 dakikalık kayıp farkı serisi h−1 gecikmenin ötesinde otokorelasyon taşıyabilir; bu durumda yalnız h−1 gecikmeli DM fazla reddeder ve ≤ 0,003'lük farklar yanlışlıkla anlamlı çıkabilir.
- **q50 ve RMSE:** Medyan tahmini MAE'yi en küçükler, RMSE'yi değil; bu CNN-TFT'ye hafif dezavantajdır. Çıta RMSE ile tanımlı olduğu için birincil metrik değişmez; MAE ve mutlak kayıplı DM bunu dengeler ve tezde açıkça yazılır.
- **Sadakat ölçütü:** Önem sıralaması modelin gerçek davranışını yansıtmasa da grafik üretir; permütasyon sınaması iddiayı başarısız olabilen bir karşılaştırmaya indirir.

**Sınırlılıklar (tezde yazılır):**
- Ridge `alpha = 1000` arama ızgarasının üst sınırındadır; Ridge şampiyon adayı olmadığından yeniden koşulmaz.
- İlişkili öznitelikler (ör. `lag_1` ile `roll_mean_4`, r = 0,90) permütasyon etkisini bastırır; bu yüzden sınama tek tek değil 5'li grupla yapılır, yine de etki tam giderilmez.
- Tek seed; test dönemi yalnız Ekim ortası–Aralık (ADR-009).
- AS-1…AS-3 metinleri repoda bulunmadığından bu ADR'nin araştırma sorularıyla eşlemesi boş bırakılmıştır.

**Uygulama:**
- 17–23 Kas: hane bazlı pencereleme ortak (hane, `t0`) anahtarını üretir; çok ufuklu baseline'lar (persistence, SN_lag96, LightGBM direct) bu anahtarla kaydedilir.
- 24–28 Kas: karşılaştırma tablosu, DM (zaman damgası + günlük ortalama), segmentler, sadakat sınaması. Zaman damgası/gün ortalaması için `diebold_mariano` çağrılmadan önce kayıp farkı gruplanır; fonksiyonun kendisi değişmez.
- Her koşu `experiments/experiment_log.md`'ye işlenir.

> **Not (2026-11-22) — kuantil kesişmesi (kullanıcı onayı):** Model q10 ≤ q50 ≤ q90 sırasını garanti etmiyor. DL-001'in epoch 2'sinde kesişme oranı 0.119'du. Karar: raporlanan tüm metrikler (RMSE/MAE'nin q50'si, pinball, %80 kapsama ve genişlik) **çıkarım sonrası sıralanmış** kuantillerle hesaplanır (`metrics.py::sort_quantiles`). Sıralama, örnek başına toplam pinball kaybını artırmaz; bu testle doğrulandı. Kesişme oranı **ham** tahminden ayrıca raporlanır. Eğitim kaybı ve erken durdurma ölçütü değişmez; böylece DL-001 sonraki koşularla kıyaslanabilir kalır. Model içi monoton çıkış yeniden eğitim gerektirdiği için reddedildi. Tezde yöntem bölümünde not edilir; yeniden düzenleme literatürü (Chernozhukov vd.) künyesi doğrulanmadan yazılmaz.

> **Not (2026-11-22, akşam) — DL-002 yok, DL-001 dondurulur, çıta ölçütü testten önce sabitlenir (kullanıcı kararı):**
> - **DL-002 koşulmaz.** Önceden konan tetik (persistence'a göre beceri negatif) EVAL-001'de çalışmadı; beceri h1–h4 0,281 / 0,234 / 0,198 / 0,208. EVAL-002'de havuz val RMSE farkı (LGB 1,029 / CNN-TFT 1,031) 0,0014'tür. DL-001'in epoch 4–8 val RMSE oynaması (1,010–1,036, ≈ 0,02) bu farktan ≈ 14 kat büyüktür; val sıralaması gürültü bandı içindedir. LightGBM'i gördükten sonra koşu eklemek val'de çoklu deneme iyimserliği doğurur (§8). Reddedilen seçenekler: AdamW weight decay 0,01 (≈ 3,4–5,2 CU); weight decay + dropout 0,2 (≈ 4,6–7,4 CU). Aşırı uyum sinyali tezde sınırlılık olarak yazılır.
> - **Final model = DL-001 `best.pt` (0 tabanlı epoch 5; val kaybı 0,1201).** SHA256 `2578b074df2ff8c32bc16ca352bd1bb2a5bda16f02e0d28b1057367fd0491296`, `preprocess.joblib` SHA256 `3211bc30e055015bf682678fcf8c2bf63ce70841068ee32a1a3eaeaacc2805d7` (Drive `runs/DL-001/`). Test öncesi hash yeniden doğrulanır. Epoch 4'ün checkpoint'i yoktur (yalnız `best.pt` ve `last.pt` = epoch 8); testte değerlendirilemez.
> - **Çıta ölçütü (testten önce sabitlenir):** "Çıta aşıldı" iddiası yalnız **h=1, ortak test kümesi, birincil DM h=1 testi** (Holm'lu 4 testten biri) ile kurulur; havuz değeri çıta iddiasında kullanılmaz. Test koşusunda LightGBM h=1 tam test kümesinde 0,5051'i birebir üretmelidir (val'deki BASE-018 kontrolünün eşi). Tabloda iki satır: başlık çıtası 0,5051 ve ortak küme değeri, ikisi de `n` ile.
> - **Tez dili:** Val değerleri (1,03 kW) çıtayla aynı tabloya ya da cümleye konmaz; val'in yüksek RMSE'si klima yükünden gelir, ölçekten bağımsız beceri ve WAPE birlikte raporlanır. Epoch seçimi yöntemde "val kuantil kaybı (eğitim amacı, üç kuantil, eğitimden önce sabit)" diye yazılır; sonuçta tek satır: "val RMSE'de en iyi epoch 4'tür (1,010 / 1,031); kural gereği epoch 5 kullanıldı." Epoch'lar 0 tabanlıdır (dipnot).

---

## ADR-014: Eğitim Ortamı = Colab GPU ve Eğitim Öncesi Kullanıcı Görüşü (2026-11-21)

**Bağlam:**
ADR-012 madde 4 eğitim ortamını "önce yerel M4 (MPS), Colab yalnız gerekirse" olarak belirlemişti. Kullanıcı 2026-11-21'de, yerel donanımın uzun eğitim yüküyle yıpranmasını istemediğini ve Colab hesabındaki 63,5 işlem birimini (CU) kullanmak istediğini bildirdi. Ayrıca model eğitimlerinin kendisine danışılmadan başlatılmamasını istedi.

**Karar:**
1. **Eğitim ortamı:** Smoke run dahil tüm model eğitimleri Colab GPU'da (VS Code Colab bağlantısı) koşar. Yerel makinede yalnız testler (`pytest`) ve kısa CPU shape kontrolleri koşar. ADR-012 madde 4 bu kadarıyla geçersizdir; W&B ve Optuna "yalnız gerekirse" olarak kalır.
2. **Eğitim öncesi kullanıcı görüşü:** Her eğitim koşusundan önce Claude kısa bir öneri sunar: amaç, config, GPU tipi, tahmini süre ve CU. Kullanıcı görüş bildirmeden koşu başlatılmaz.
3. **Bütçe takibi:** Her koşunun GPU tipi ve harcadığı CU `experiments/experiment_log.md`'ye yazılır. CU oranları koşu öncesi Colab arayüzünden okunur.
4. **Veri:** ADR-012'deki "yüklemeden önce sor" kuralı geçerlidir. Yalnız modelleme için gereken dosya (`15min_eda.parquet`) Drive'a yüklenir; Pecan Street Dataport lisans koşulu yüklemeden önce kullanıcı tarafından kontrol edilir.
5. **Tekrarlanabilirlik:** Seed = 42 (`trainer.py::set_seed`, CuDNN deterministic). GPU tipi, CUDA ve torch sürümü kayda geçer. Checkpoint'ler Drive'a yazılır; oturum düşerse eğitim son checkpoint'ten sürer.

**Gerekçe:**
- Kullanıcı tercihi: yerel donanım korunur.
- CUDA'da CuDNN deterministik ayarı tanımlıdır; MPS'te aynı garanti yoktur.
- Eğitim kararları (config, bütçe) tez sahibinin onayına bağlanır; sonuçlar görüldükten sonra ayar değiştirme riski azalır (ADR-013 §8).

**Sınırlılıklar:**
- Yerel testler (CPU) ile eğitim (CUDA) farklı ortamda koşar; sürümler kayda geçirilerek izlenir.
- Ücretsiz/ücretli oturumlar düşebilir; GPU tipi her zaman garanti değildir.

**Uygulama:** `.claude/CLAUDE.md` faz tablosu ve ML kuralları, `tasks/todo.md` smoke run maddesi güncellendi.

**Güncelleme (2026-11-21, kullanıcı):** Madde 1 kesin şart değildir. Her koşunun ortamı (Colab GPU ya da yerel) ve Colab GPU tipi kullanıcının kararıdır; Colab GPU varsayılandır. Claude koşu önerisinde seçenekleri (ortam, GPU tipleri, tahmini süre, CU) sunar, seçim yapmaz.

---

## ADR-015: Teslim Öncesi Hakem Turu, Teknik Sprint ve Sunumun Sona Alınması (2026-12-06)

**Bağlam:**
Tez PDF'i biçimsel olarak tamamlandı (163 s., uyarı 0, facts 447/447). Kullanıcı, başka bir makalesinde danışmanından olumlu dönüş aldığı akademik revizyon yetenek setini (`claude_araclari/project_skills/AKADEMIK-REVIZYON-YETENEK-SETI.md`, kaynak kütüphane `claude_araclari/claude-skills/`) bu tezde kullanmak istedi. Gerçek teslim ≈ 12 Ara.

**Karar (kullanıcı, 6 Ara):**
1. **Sıra:** (1) tez hakem turu + düzeltmeler → (2) hakem turunda teknik eksik çıkarsa kapsamlı teknik sprint → (3) FastAPI + UI → (4) sunum en sonda (biçim o zaman seçilir).
2. **Hakem kapsamı:** B2 çekirdeği: B7–B10 + ÖZET/SUMMARY + Giriş'teki AS-1…AS-3. Yetenekler: `adversarial-reviewer` (3 jüri personası: metodoloji, yeniden üretilebilirlik, bilimsel bütünlük; BLOCK/CONCERNS/CLEAN), `statistical-analyst` + `senior-data-scientist` (DM/Holm, aralık, etki büyüklüğü, sızıntı), `zero-hallucination-coder` (KNOWN/INFERRED/UNKNOWN; UNKNOWN'a dayanan cümle yazılmaz), `self-eval` (tur puanı). `grill-me` jüri provası sunum aşamasına kalır.
3. **Öncelik:** Tez raporunun akademik ve teknik doğruluğu, tutarlılığı ve eksiksizliği; sunum hazırlığı rapor ve teknik işler bitince.
4. **Gizlilik:** `claude_araclari/` `.gitignore`'da; repo public olacak ve set dosyası başka yazarların makale bulgularını içerir.

**Gerekçe:** Teslim edilen belge önce sağlamlaşır; jüri yeni (B2) kısmı ilk görür; B1 bir kez kabul edildi. Self-review yanılgısına karşı persona tabanlı düşmanca inceleme.

**Sınırlılık:** Hakem turu yeni deney gerektiren bulgu üretirse eğitim kararları ADR-014'e (kullanıcı onayı, ortam seçimi) tabidir; kapsam kayarsa önce sunum süsü, sonra UI kapsamı daralır.

## ADR-016: Teslim Sonrası Uluslararası Konferans Bildirisi (2026-12-06)

**Bağlam:**
H1 hakem turu ve H2 düzeltmelerinden sonra tez teslime hazır (`reports/reviews/H1_hakem_turu.md`, H2 sonrası CLEAN). Kullanıcı, review makalesi ya da konferans bildirisi seçeneğini sordu. Tezin katkısı ampirik olduğu ve literatür bölümü bilerek dar tutulduğu için review elendi.

**Karar (kullanıcı, 6 Ara):**
1. **Sıra değişmez:** önce teslime hazır tez (ADR-015 sırası: FastAPI + UI + sunum dahil), sonra kalan sürede uluslararası konferans bildirisi.
2. **Hikâye:** "Sızıntı denetimli, önceden sabitlenmiş protokolde hibrit derin model gradyan artırmayı geçemiyor" (negatif sonuç + sızıntı vakası %47 → %17 + DM/Holm). XAI ana hikâye değil (sadakat sınaması `lag_1` baskın).
3. **Aşama 1 (asgari bildiri, ~3–4 hafta, ~25–30 CU):** CNN-TFT için 5 tohum; ablasyon (CNN'siz, dikkatsiz); yalnız gecikmeli hava varyantı; 1 standart derin baseline (özgün TFT ya da N-HiTS); İngilizce, IEEE biçimi 6–8 s.
4. **Aşama 2 (güçlü sürüm, +3–4 hafta):** kayan başlangıçlı (yaz dahil) değerlendirme, ek baseline'lar (LightGBM kuantil + TreeSHAP), genişletilmiş literatür.
5. **Mekan:** karar anında güncel CFP'lere göre; adaylar IEEE PES ISGT Europe, PowerTech, SIU/ELECO (Aşama 1); ACM e-Energy, Climate Change AI çalıştayı (Aşama 2). Danışmanla birlikte seçilir.

**Gerekçe:** Mevcut sonuçlar titiz bir negatif sonuç bildirisi için omurga sağlar; hakemlerin kesin soracağı eksikler (tek tohum, ablasyon, baseline, test dönemi, hava varsayımı) mevcut kodla kapatılabilir.

**Sınırlılık:** Tez teslimi ve savunmadan önce bildiri işi yapılmaz. Her eğitim ADR-014'e tabidir (kullanıcı onayı, ortam/GPU seçimi). Makalede yayıncının yapay zekâ kullanım beyanı kuralı uygulanır; tezde beyan olmaması kararı (6 Ara) ayrıdır.

---

## ADR-017: UI Kapsamı — Ürün Vitrini (2026-12-08)

**Bağlam:**
FastAPI backend bitti (647ff07). Önceki plan UI'a ~1,5 gün ayırıyordu (yalnız savunma demosu). Kullanıcı UI'ı projenin pazarlama vitrini olarak konumlandırdı.

**Karar (kullanıcı, 8 Ara):**
1. **Kitle:** enerji sektörü / potansiyel müşteri, konferans / akademik çevre, savunma jürisi, portföy.
2. **Teknoloji:** Next.js + Tailwind; FastAPI'ye CORS eklenir.
3. **Yayın:** yerel canlı demo + herkese açık statik yedek (önceden hesaplanmış örnekler). Statik yedekte yayınlanacak verinin kapsamı Pecan Street Dataport lisansına göre ayrıca karara bağlanır.
4. **Süre:** savunmaya kadar 3–4 gün; önce çalışan demo, sonra parlatma.
5. **Dil:** TR + EN geçişli.
6. **Özellikler:** canlı tahmin + açıklama ekranı, proje hikâyesi (landing). Ayrı model kıyası ekranı ve what-if yok.
7. **Görsel ton ve ekran ayrıntıları:** Codex ile planlanır (UI1), kullanıcı seçer.
8. **İş bölümü:** Codex tasarlar ve yazar (tek koşu, effort high); Claude backend eklerini yazar ve her turu denetler.

**Gerekçe:** UI dört farklı kitleye projenin tek görünür yüzü; ürün kalitesi pazarlama değerini belirler. Tez çıktıları donmuş olduğu için ek süre tez riskini artırmaz.

**Sınırlılık:** Landing'in "Sonuç" bölümü negatif sonucu (CNN-TFT, LightGBM çıtasını geçemedi) gizleyemez; sayılar yalnız `reports/tables/` CSV'lerinden alınır. UI onay kapısı sürer: her tur planı kullanıcı onayıyla başlar.

**Güncelleme (kullanıcı, 8 Ara akşam):** Kapsam genişledi — iki mod: hikâye modu (1 amaç, 2 sistem, 3 geçmiş ölçümler, 4 yerel değişimler = haneler arası + zamana bağlı, 5 tahmin + gün tekrarı, 6 açıklama, 7 ne başardık = dürüst model kıyası + sızıntı hikâyesi, 8 güvenilirlik) ve keşif modu (serbest panel). Madde 6'daki "ayrı model kıyası yok" kararı kaldırıldı. Tüm kapsam savunmadan önce; ayrıntı `docs/ui/UI1_brief.md` (ui dalı).
