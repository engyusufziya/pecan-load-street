# Ana not defteri (second_brain)

Bu dosya projenin **birincil hafızasıdır**: sonuçlar, kararlar, bağlam ve "unutmamak" istediğin her şey burada tutulur. Özel konular büyürse [[literature_notes]], [[architecture_decisions]] gibi yan dosyalara taşınabilir; burada yalnızca özet + bağlantı bırak.

## Son güncelleme

- Tarih: 2026-11-22
- Not: **Test bir kez + DM tamamlandı (EVAL-003…005).** DL-001 (CNN-TFT, epoch 5, SHA256 doğrulandı) ortak test kümesinde (184,335 çapa) h=1'de RMSE 0.5174 verdi, LightGBM direct 0.5051. Başlık çıtası BASE-018 tam testte birebir yeniden üretildi (0.505132, n 184,509). Birincil DM (kare kayıp, zaman damgası ortalamalı, Holm): CNN-TFT dört ufukta da anlamlı daha kötü; günlük sağlamlık h=1 aynı → **çıta aşılmadı** (ADR-013 §8, dürüstçe raporlanır). Mutlak kayıpta CNN-TFT h1–h2'de anlamlı daha iyi. Kayıt: `experiment_log.md`.
- Önceki not (2026-11-12): **ADR-011 yeniden koşusu tamamlandı (BASE-012…023 + REPRO-002).** Hedef `grid`, yeni B_tight. Yeni çıta: **LightGBM test RMSE 0.5051 / R² 0.855** (BASE-018). CatBoost (0.5053) ve XGBoost (0.5083) çok yakın; sıralama DM testine (ADR-013) bırakıldı. Modellerin persistence'a göre RMSE kazancı %47'den %17'ye indi; bu düşüş giderilen sızıntının boyutunu gösterir. 64/64 test, REPRO-002 5/5 PASS.
- Önceki not (2026-11-11): **Faz 2 başladı (ADR-012).** Teslim 5 Aralık 2026; takvim `tasks/todo.md`'de. ADR-010 geçersiz. Bekleyen karar: hedef değişken (`grid` mi `grid + solar` mı; ADR-011, danışmanla, son gün 13 Kas). Salt okunur incelemede doğrulananlar: mevcut `net_load = grid − solar` solar'ı iki kez çıkarıyor (B1, yalnız train'de de geçerli); B_tight'ta eşzamanlı/tüm-yıl öznitelikleri var; hava gecikme öznitelikleri (`temp_lag_4h`, `temp_lag_24h`, `*_roll_24h`) yanlış hesaplanmış. Bu yüzden 0.361 Bitirme 1 sonucu olarak kalır; yeni çıta BASE-012+ ile kurulur. DM testi commit'lendi (41/41 test).
- Önceki not (2026-07-04): **Faz 1 — Konsolidasyon başladı** (ADR-010: DL bilinçli ertelendi). Baseline benchmark 2026-05-13'te tamamlanmıştı: en iyi model **XGBoost, test RMSE 0.361 / R² 0.970** (B_tight). 2026-07-04'te iki denetim raporu yazıldı ([[project_audit_2026-07-04]], [[project_audit_and_risk_analysis_v1]]), vault tematik klasörlere reorganize edildi, git hijyeni + `tasks/` kurulumu + SSoT senkronizasyonu yapıldı. Güncel yol haritası: `.claude/CLAUDE.md`.

---

## Aktif hedefler (Faz 2; güncel liste ve takvim: `tasks/todo.md`)

Aşağıdaki maddeler Faz 1'in tamamlanan işleridir.

- [x] `notebooks/02_csv_to_parquet.ipynb` → 11 bölüm ETL pipeline tamamlandı (2026-05-12)
- [x] `notebooks/03_initial_eda.ipynb` → EDA + Feature Audit; 65 kolon drop, 72 kolon `15min_eda.parquet` üretildi (2026-05-13)
- [x] Weather: yerel CSV `open-meteo-30.26N97.69W157m.csv` → `weather_austin_2018.parquet` + `15min_clean` birleşimi (API anahtarı yok)
- [x] `notebooks/04_baseline_model.ipynb` → tabular benchmark tamamlandı: 7 model + 2 naive; XGBoost şampiyon (2026-05-13)
- [x] Denetim + SSoT senkronizasyonu: ADR-009/010, arşiv bandı, indeks düzeltmeleri (2026-07-04)
- [x] Deney kaydı SSoT: `experiment_log.md` şablon + BASE-001…011 geriye dönük loglandı (2026-07-04)
- [x] Test iskeleti: sızıntı guard + metrik doğruluk testleri — pytest 24/24 yeşil (2026-07-04)
- [x] Baseline yeniden üretilebilirlik doğrulaması — REPRO-001: 5/5 PASS (2026-07-04)
- ⏸️ ~~Qdrant ingestion + `vector_store.py`~~ → **Ertelendi** (ADR-007 durum notu, 2026-07-04)

---

## Sonuçlar özeti (sayılar, koşular)

| Tarih | Ne yaptık | Veri / aralık | Model | Önemli metrik / gözlem |
|-------|-----------|---------------|-------|-------------------------|
| 2026-05-11 | `notebooks/01_schema_check.ipynb` veri keşfi | `15minute_data_austin.csv` | Yok | 873,286 satır, 79 ham kolon, 25 dataid. |
| 2026-05-11 | Proje kökünde `.venv` kuruldu; model iskeletleri yazıldı; ADR-001–005 belgelendi. | Yerel ortam | Yok | Python 3.13.10, pandas 3.0.2, torch 2.11.0. |
| 2026-05-12 | Veri stratejisi revize: 1s verisi dışarıda, 1min + 15min seçildi. | 2.4 GB + 165 MB CSV | Yok | 1min: ~13.1 M satır tam yıl 2018. |
| 2026-05-12 | DST/UTC kuralı (ADR-006), imputation stratejisi, Qdrant (ADR-007), PostgreSQL red (ADR-008) kararları alındı. | — | — | UTC offset aritmetiği (`substr col -offset h`) ile pytz olmadan DST çözüldü. |
| 2026-05-12 | **ETL pipeline tamamlandı** (`02_csv_to_parquet.ipynb` — 11 bölüm) | `15min_clean.parquet` | Yok | 876,000 satır × 94 kolon. Hava: yerel Open-Meteo CSV (8760 saat); `temperature_2m` eşleşme %100; CDD/HDD türetildi. |
| 2026-05-13 | **EDA + Feature Audit tamamlandı** (`03_initial_eda.ipynb` — 10 bölüm) | `15min_eda.parquet` | Yok | 65 kolon drop, 72 kolon kaldı. solar_owner: 19/6 hane. lag_96 doluluk %98.9. corr(net_load, lag_96)=0.71. 8 figür + 4 tablo üretildi. |
| 2026-05-13 | **Tabular ML benchmark tamamlandı** (`04_baseline_model.ipynb`) | `15min_eda.parquet`, split ADR-009 | Ridge/EN/RF/LGB/XGB/CatBoost + 2 naive | **XGBoost şampiyon: test RMSE 0.361, MAE 0.186, R² 0.970, sMAPE 22.1** (B_tight). A_wide sızıntı referansı R²≈0.999 → sızıntı denetimi kanıtı. Kayıt: `model_benchmark.csv` + 3 checkpoint. |
| 2026-07-04 | **Denetim + Konsolidasyon başlangıcı** | Tüm repo + vault | Yok | 2 denetim raporu (T1-T12 tutarsızlık, R1-R9 risk). ADR-009 (split) + ADR-010 (DL erteleme). Vault reorganizasyonu, `tasks/` kurulumu, git hijyeni. |
| 2026-07-04 | **Faz 1 Konsolidasyon TAMAMLANDI** | `15min_eda.parquet` + checkpoint'ler | XGB/LGB/CatBoost (inference) | **REPRO-001: 5/5 PASS** — baseline metrikleri checkpoint'lerden ≤1e-3 toleransla yeniden üretildi. pytest 24/24 (sızıntı guard + metrik). Deney logu SSoT: BASE-001…011 + REPRO-001. |
| 2026-11-12 | **ADR-011 yeniden koşusu** (nb 02 → 03 → 04, `nbconvert --execute`) | `15min_eda.parquet` (876k × 74), hedef `grid`, split ADR-009 | Ridge/EN/RF/LGB/XGB/CatBoost + 3 naive (SN_lag96 yeni) | **Yeni çıta: LightGBM RMSE 0.5051, MAE 0.262, R² 0.855** (B_tight). CatBoost 0.5053, XGBoost 0.5083, persistence 0.6102. Eski 0.361 kıyaslanamaz (eski hedef). REPRO-002 5/5 PASS. Kayıt: BASE-012…023. |
| 2026-11-22 | **Test bir kez + DM** (EVAL-003…005; DL-001 donduruldu, DL-002 yok) | Test (ADR-009), ortak (hane, `t0`) kümesi 184,335 çapa | CNN-TFT (DL-001 epoch 5), LightGBM direct, persistence, SN_lag96 | h=1 RMSE: LightGBM 0.5051 / CNN-TFT 0.5174 (çıta BASE-018 tam testte birebir: 0.505132, n 184,509). DM (kare kayıp, Holm): CNN-TFT h1–h4 anlamlı daha kötü, günlük h=1 aynı → **çıta aşılmadı**. Mutlak kayıpta h1–h2 anlamlı daha iyi; persistence'tan her ufukta iyi. |
| 2026-11-22 | **XAI-001: VSN değişken önemi** (ADR-005 adım 1) | Val, 107,533 pencere (yalnız girdi) | CNN-TFT (DL-001 epoch 5) | `lag_1` tek başına baskın (0.241, eşit payın 11 katı). Top-5 öznitelik (§7a girdisi): lag_1, grid_1m_range_lag_1, solar_normalized_lag_1, hour_cos, hour_sin. CNN dalı (`cnn_local`) 0.053, 3/46. Kayıt: `experiment_log.md`. |

---

## Kararlar (kısa)

- **EDA feature seti (2026-05-13):** 94 kolon → 72 kolon (`15min_eda.parquet`). Drop edilen 65 kolon: hava %100 NaN (3), solar2 %100 NaN, cihaz ≥95% boş (42), cihaz 50-95% boş (haneye özgü, 19). Korunan çekirdek + 6 cihaz (bayrak+agg). ML final feature: `net_load` (hedef), lag_1/4/96/192/672, roll_mean/std_4/96, grid_1m_std/range, temperature_2m/CDD/HDD/CDD_roll_24h, temporal sin/cos, solar_owner, has_air1, dataid_enc.
- **Veri kaynağı:** 1min (tam yıl, volatilite kaynağı) + 15min (altın tablo, cross-check). 1s dışarıda. (ADR-001 revize)
- **UTC hizalama:** Tüm timestamp'ler `strptime('%Y-%m-%d %H:%M:%S%z')` ile UTC'ye parse edilir; JOINlar UTC üzerinden yapılır. (ADR-006)
- **Imputation:** Gap ≤3 bucket → lineer interpolasyon; 4–16 → ffill(limit=16); >16 → flag=2 (model pencerelerinde atlanır).
- **Weather:** Birincil kaynak `data/raw/open-meteo-*.csv` (Open-Meteo dışa aktarımı; API anahtarı yok). `load_weather_from_openmeteo_export_csv` + `merge_weather_hourly_ts_utc` ile 15 dk tabloya JOIN; `CDD`/`HDD` aynı formül. İsteğe bağlı yedek: `fetch_weather_austin()` (Archive REST, yine anahtarsız).
- **Vektör katmanı:** Qdrant Cloud — `pecan_load_windows` (96-dim, Cosine), `pecan_household_profiles` (~20-dim, Euclid). (ADR-007)
- **PostgreSQL:** Kullanılmıyor — DuckDB ETL, Qdrant vektör ihtiyacını karşılar. (ADR-008)
- **Ham CSV keşfi:** `N_ROWS = 50` varsayılan; kapsamlı analizde yalnızca gerekli kolon okunur.
- **Vault:** Tek Obsidian vault yolu `second_brain/second_brain/`.

---

## Açık sorular / riskler

- Cihaz kolonlarındaki yüksek eksiklik **çözüldü**: 65 kolon kalıcı drop; 6 cihaz (air1, furnace1, dishwasher1, clotheswasher1, refrigerator1, microwave1) `has_*` bayrak + günlük kWh ile tutuldu.
- Cross-check (15min native vs 1min agg): %5 üzeri sapma oranı yüksekse araştır.
- `n_minutes_observed < 15` olan bucket'ların ay dağılımı: belirli hanelerde sistematik mi?
- Hava verisi: birincil kaynak sabit CSV; tekrar üretilebilirlik dosya sürümüyle sağlanır. `fetch_weather_austin` yedek yolunda `requests-cache` kullanılabilir.
- CNN-TFT model iskeletleri henüz gerçek eğitim koşusu ile doğrulanmadı.
- Qdrant `pecan_load_windows` collection boyutu: 25 hane × ~35,000 pencere/hane ≈ 875,000 vektör (manageable).

---

## Diğer not dosyalarına köprü

- Baseline yeterlilik değerlendirmesi: [[baseline_adequacy_assessment]] (2026-07-05 — model seti yeterli; SARIMA/SVR hariç tutma gerekçeleri; DM testi + SN_lag96 eklendi)
- Mimari ADR: [[architecture_decisions]] (ADR-001 revize, ADR-006 DST/UTC, ADR-007 Qdrant, ADR-008 PostgreSQL)
- İş akışı planı: [[is_akisi_plani]] (güncel — 6 aşama + Qdrant)
- Literatür: [[literature_notes]]
- Tez taslağı: [[thesis_outline]]
- Deney notları: [[experiment_notes]]
- Tez yazımı notları: `reports/thesis_notes.md` (vault dışı)
- Deney tablosu: `experiments/experiment_log.md` (vault dışı)
