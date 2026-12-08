# UI Brief — Pecan CNN-TFT ürün arayüzü

Bu dal (`ui`) arayüz çalışmasının evidir. Codex tasarımı kullanıcıyla sohbet üzerinden yapar, kodu bu dala PR olarak açar.
Claude backend eklerini yazar ve her PR'ı API sözleşmesi, testler ve akademik dürüstlük kurallarına göre denetler.
`AGENTS.md` kuralları geçerlidir. **İlk adım plandır:** kullanıcı planı onaylamadan UI kodu yazılmaz.

## Hedef
Bu UI projenin vitrini. Kitle dörtlü: **enerji sektörü / potansiyel müşteri, konferans / akademik çevre, savunma jürisi, iş başvurusu (portföy)**.
"Veri bilimi ödevi" değil, ürün kalitesinde görünmeli; aynı zamanda akademik olarak dürüst kalmalı.

## Kullanıcı kararları (8 Ara 2026, ADR-017)
- **Teknoloji:** Next.js (App Router) + Tailwind. Klasör: `ui/`.
- **Yayın:** yerel canlı demo (savunmada dizüstünde, FastAPI'ye bağlı) + herkese açık **statik sürüm** (önceden hesaplanmış örneklerle). Aynı bileşenler iki veri kaynağıyla çalışmalı.
- **Süre:** savunmaya kadar 3–4 gün. Önce çalışan savunma demosu, sonra parlatma.
- **Dil:** TR + EN geçişli (tek düğme). TR'de ondalık virgül, EN'de nokta.
- **Özellikler:** (1) **Canlı tahmin + açıklama** ekranı, (2) **Proje hikâyesi (landing)**: problem → veri → mimari → sonuç. Ayrı model kıyası ekranı ve what-if yok.
- **Görsel ton ve ekran ayrıntıları:** kullanıcıyla birlikte planlanır; 2–3 seçenek öner.
- **Veri:** proje verisi ve model çıktıları bu repoda herkese açık (kullanıcı kararı).

## Akademik dürüstlük (zorunlu)
- CNN-TFT, LightGBM çıtasını **geçemedi** (negatif sonuç). Landing ve pazarlama metni bunu gizleyemez, "en iyi model" diyemez.
  Satılacak değer: sızıntı denetimli titiz protokol (persistence'a göre kazanç %47 → %17 düzeltmesi), belirsizlik bandı, yorumlanabilirlik.
- Sayılar yalnız `reports/tables/` CSV'lerinden alınır: `model_benchmark.csv`, `horizon_benchmark.csv`, `dl_metrics.csv`.
- VSN'de `lag_1` baskın; açıklama ekranı bunu olduğu gibi gösterir.

## API sözleşmesi
Kod `src/pecan_forecasting/api.py`, şema `docs/ui/examples/openapi.json`, kullanım README "Tahmin API'si".
- `GET /health` → run_id, 25 hane, val/test t0 aralıkları (val 31 Ağu–15 Eki, test 15 Eki–31 Ara 2018 UTC), `shap_windows` (2000).
- `POST /predict` `{"household_id": 8156, "t0": "2018-11-06T19:15:00+00:00"}` → h = 1…4 (15–60 dk) `target_times`, `q10_kw`/`q50_kw`/`q90_kw`, `actual_kw`, `persistence_kw`.
- `POST /explain` (aynı gövde) → `vsn` (45 öznitelik + `cnn_local`, toplam 1, büyükten küçüğe), `attention` (96 adım: `times` + `weights`), `shap_kw` (`h1` ve `pooled`, kW; yalnız 2000 kayıtlı test penceresinde dolu, değilse `null`).
- Geçersiz hane/t0 → 404 `{"detail": ...}`. Açılış ~6 sn, /predict ~8 ms, /explain ~14 ms. CORS: `http://localhost:3000`.
- `t0` son ölçülen adımdır; tahmin edilen adımlar t0 + 15 dk … t0 + 60 dk.

## Veri ve örnekler (bu dalda)
| Dosya | İçerik |
|---|---|
| `docs/ui/examples/*.json` | Gerçek API cevapları: `health`, `openapi`, `predict_*` / `explain_*` (`midday_solar` ve `evening`: tezdeki yerel SHAP örnekleri; `no_shap`: SHAP'sız pencere), `error_404`. Üretici: `scripts/export_ui_examples.py` |
| `data/outputs/DL-001/preds_{val,test}.parquet` | Tüm val/test pencerelerinin tahminleri (uzun biçim: `dataid`, `t0_utc`, `h`, `target_utc`, `y`, `y_persist`, `q10_raw`, `q50_raw`, `q90_raw`); zaman serisi grafikleri ve statik sürüm için |
| `data/outputs/DL-001/shap_values_test.npz` | 2000 test penceresinin SHAP değerleri (`values` [2000, 96, 45, 2], hedef ölçeğinde z; `anchors` panel indeksi) |
| `data/outputs/DL-001/eval_{val,test}.json` | Değerlendirme özeti |
| `data/parquet/15min_eda.parquet` | Modelleme tablosu (Pecan Street, 25 hane, 15 dk, 2018) |
| `data/parquet/weather_austin_2018.parquet` | Saatlik sıcaklık (Open-Meteo) |
| `reports/tables/*.csv`, `reports/figures/*.png` | Tez tabloları ve figürleri (renk ve içerik referansı) |

## İlk görev: plan (kod yok)
1. **Bilgi mimarisi:** rotalar, gezinme, dört kitlenin her biri için 30 saniyelik yol; savunma demosunun 3–5 dk'lık tıklama senaryosu.
2. **Görsel yön (2–3 seçenek):** ad, mood, renk paleti (HEX, açık + koyu tema), tipografi (Google Fonts), grafik dili, ana ekranın wireframe'i. Birini öner. WCAG AA kontrast.
3. **Canlı tahmin + açıklama ekranı:** bileşenler, etkileşimler (hane/zaman seçimi, SHAP'lı pencereye hızlı geçiş), grafikler (kuantil bandı, VSN, dikkat, SHAP), boş/hata durumları (null SHAP, 404, backend kapalı).
4. **Landing:** bölümler, her bölümün mesajı (TR + EN kısa taslak), mimari diyagram/animasyon fikri, dürüst "Sonuç" bölümünün kurgusu.
5. **Teknik plan:** Next.js yapısı, grafik kütüphanesi (gerekçeli), i18n, canlı API ↔ statik veri geçişi, test (birim + e2e) ve lint.
6. **Backend ihtiyaçları:** gereken ek uç/alan (ör. SHAP'lı pencere listesi, benchmark özeti, statik dışa aktarım). Yalnız liste + gerekçe; Claude yazar.
7. **Turlara bölünmüş uygulama (UI2, UI3, …):** her tur tek PR, bitti ölçütü, tahmini saat. İlk tur sonunda savunmada gösterilebilir demo. Süre yetmezse kesilecekler sırası.
8. **Riskler:** demo günü (Drive erişimi, açılış gecikmesi, internet yok), performans.

Sonda **"Kullanıcıya sorulacak kararlar"**: her karar için 2–3 seçenek, önerilen ilk sırada + 1 cümle gerekçe.
Doğrulayamadığın hiçbir şeyi uydurma; "UNKNOWN" yaz.
