# R7 triyaj — Metrik formülleri ve uygunluk (Codex gpt-6.2-astra high, 2026-12-05)

Ham rapor: `R7_metrics_codex.md`. Doğrulama: `metrics.py` 28–33 ve 134–137, `segments.py` 5, `segments_test.csv` 102–103, `household_rmse_test.csv` başlığı Claude tarafından okundu.
Genel sonuç: metrik formüllerinde, kW ölçeğinde ve ufuk hizasında hata yok. h=1 ortak test: CNN-TFT 0,517363 / LightGBM 0,505122 kW. **Hiçbir raporlanan sayı değişmiyor.**

| Bulgu | Sınıf | Doğrulama | Eylem |
|---|---|---|---|
| R1 "Eki 16–31" etiketi yerel tarihleri eksik gösteriyor | ✅ gerçek (etiket) | `segments_test.csv:102` n=38.850 > 16×96×25=38.400; test başı 16 Eki 00:00 UTC = 15 Eki 19:00 Austin. | Etiket "Ekim (test dönemi, yerel saat)" olarak düzeltilir (Tur 4: `segments.py` + CSV yeniden üretimi, yeniden eğitim yok). |
| R2 Havuz kapsama %79,91 kuantil/segment kalibrasyonunu göstermiyor | ⚠️ sınırlılık | `dl_metrics.csv`: test h=1 %78,37, h=3 %81,58; val→test genişlik ≈ yarıya iniyor. Alt/üst kuyruk ayrı yok. | Tezde kapsama + genişlik birlikte; `P(y<q10)`, `P(y>q90)` yeniden hesap betiğinden alınır. |
| R3 MAE'de CNN-TFT h1–2 üstün, RMSE'de değil | ⚠️ sınırlılık | `horizon_benchmark.csv:32–41`; q50 medyanı, L2 ortalamayı optimize eder. | **Birincil metrik RMSE kalır** (ADR-013'te testten önce sabit). MAE ikincil, h1–2 avantajı açıkça yazılır. |
| R4 `mape_eps` örneklemi `n`'den farklı | ⚠️ belgeleme | `metrics.py:192–205` yalnız \|y\|>0,1 kW. | MAPE/sMAPE ana tablodan çıkar (ADR-013); WAPE tutulur ("toplam mutlak hata / toplam mutlak net yük"). |
| R5 EVAL-002 "metrikleri aynı" yalnız yuvarlanmış sonuç için | ⚠️ belgeleme | `cnn_tft` n=184.336, `common` n=184.335 (val'de 2, testte 1 çapa farkı). | experiment_log EVAL-002 cümlesi düzeltilir. |
| R6 Hane RMSE tablosunda `n` yok | ⚠️ belgeleme | `household_rmse_test.csv` başlığında `n` yok; hane ortalaması 0,486 ≠ havuz 0,517. | Tez tanımı: havuz = tüm hane-tahmin satırları. `n` sütunu Tur 4'te isteğe bağlı. |
| R7 Persistence RMSE=0 iken `skill` ZeroDivisionError | ✅ gerçek (gizli) | `metrics.py:30–32` Python float → `1 - rmse_m / rmse_p` (136) bölme hatası. Yayımlanan satırlarda referans > 0. | Kod (Tur 4): sıfır paydada NaN + test. |

**İki LightGBM sayısı açıklandı:** 0,505132 = BASE-018, 184.509 tam test satırı (h=1). 0,505122 = aynı model, 184.335 ortak çapa. 0,668784 = h1–4 havuz. Çıta kararı için doğru ikili: 0,505122 / 0,517363.

**Bağımsız yeniden hesap:** Codex betiği `scratch/R7_recompute.py` (değiştirilmeden çıkarıldı). Yerelde yalnız `data/processed/preds_{val,test}_common.parquet` var; ham `preds_{val,test}.parquet` Drive koşu klasöründe. Ortak dosyalarla koşuldu (kullanıcı onayı, `.venv`, `scratch/R7_recompute.log`); kıyas `scratch/R7_compare.py` → `scratch/R7_compare.log`.
- **40/40 satır `horizon_benchmark.csv` ile eşleşti**; n birebir, tüm metriklerde en büyük fark 4,9e-15. Ham `dl_metrics.csv` (Drive dosyaları) kıyaslanmadı.
- **Yeni bulgu — asimetrik kalibrasyon:** havuz kapsama nominale yakın, ama kuyruklar dengesiz. Test havuz `P(y<q10)`=%5,99, `P(y>q90)`=%14,10 (nominal %10 / %10); val %6,87 / %13,66. En uç: test h=3 %1,89 / %16,53. Yani q90 üst kuyruğu sistematik olarak düşük, q10 fazla temkinli; %80 kapsama iki hatanın birbirini dengelemesinden geliyor. Tezde R2 bulgusunun nicel karşılığı olarak raporlanmalı.

Tur 4 kod listesine eklenecek: R1 segment etiketi, R7 skill/WAPE sıfır payda.
