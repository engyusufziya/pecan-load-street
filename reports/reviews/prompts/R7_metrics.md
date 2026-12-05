# Denetim R7 — Metrik formülleri, uygunluk ve bağımsız yeniden hesap

AGENTS.md kurallarına uy. Bu oturumda YALNIZ değerlendirme metriklerini ve raporlanan metrik tablolarını denetle.
Model dondurulmuş (DL-001); bulgular yeniden eğitim önerisi değil, hata ya da tezde yazılacak sınırlılık olarak raporlanır.
Sentetik girdiyle Python çalıştırarak formülleri sınayabilirsin (dosya yazmadan). Gerçek veri, parquet ve checkpoint yükleme.

Okunacaklar: `src/pecan_forecasting/metrics.py`, `scripts/{evaluate_hybrid,evaluate_baselines,segments}.py`,
`tests/test_metrics.py`, ADR-011 ve ADR-013 (architecture_decisions.md),
`reports/tables/{dl_metrics,horizon_benchmark,model_benchmark,household_rmse_test,segments_test}.csv`,
`experiments/experiment_log.md` içindeki EVAL-001…EVAL-007 kayıtları, `reports/reviews/R2_triage.md`.

Sorular:
1. **Formüller:** RMSE, MAE, WAPE, skill (`1 - RMSE_model / RMSE_ref`; referans hangisi, aynı satırlarda mı hesaplanıyor?), pinball (q10/q50/q90), `coverage_80`, `width_80`, `crossing_rate_raw` doğru mu? Metrikler kW (ters ölçeklenmiş) mi yoksa ölçekli uzayda mı? Havuzlanmış (tüm satırlar) mı, hane ortalaması mı? Ufuk h için hedef zamanı ve persistence referansı hizalı mı?
2. **Uygunluk:** Hedef işaretli net yük (negatif değerler var). MAPE/sMAPE/`mape_eps` bu hedefte neden yorumlanmamalı; tabloda tutulması yanıltıcı mı? WAPE işaretli hedefte anlamlı mı?
3. **Adil kıyas:** Olasılıklı CNN-TFT'nin q50'si ile nokta tahmin ağaç modelleri RMSE/MAE üzerinden kıyaslanıyor. q50 MAE'yi, ortalama tahmini RMSE'yi optimize eder; bu, R2'de görülen "MAE'de CNN-TFT h1–2'de daha iyi, RMSE'de değil" sonucunu nasıl açıklar? Tezde hangi metrik birincil olmalı, gerekçesiyle söyle.
4. **Kalibrasyon:** Raporlanan `coverage_80` nominal %80'e göre nasıl; val ile test arasında, ufuklar arasında ve (varsa) segmentlerde fark var mı? Ham kuantil kesişme oranı ve `sort_quantiles` sonrası metriklerin hangisinin raporlandığı açık mı? Eksik kalibrasyon ölçütü var mı (ör. q10 ve q90 için ayrı tek taraflı kapsama)?
5. **Tablolar arası tutarlılık:** `dl_metrics.csv` ile `horizon_benchmark.csv` aynı satır kümesi (`anchor_set`, `n`) üzerinde mi? `model_benchmark.csv`'deki 0.5051 çıtası ile ufuk tablosundaki LightGBM sayıları neden farklı (küme/hedef/ufuk)?
6. **Bağımsız yeniden hesap betiği:** Kayıtlı tahmin dosyalarının şemasını koddan çıkar (`evaluate_hybrid.py` → `predictions_frame(...).to_parquet`, `evaluate_baselines.py` → `preds_{split}_common.parquet`). `metrics.py`'yi İÇE AKTARMADAN, yalnız numpy/pandas ile bu dosyalardan RMSE, MAE, skill, pinball (q10/q50/q90), coverage_80, width_80'i model × ufuk × split için hesaplayan tek bir Python betiği yaz. Betik dosya yolunu argüman olarak alsın, sonucu stdout'a CSV olarak bassın; raporuna tam kod bloğu olarak koy. Betiği sen ÇALIŞTIRMA (veriye erişimin yok); Claude onu değiştirmeden yerelde koşup tablolarla kıyaslayacak.

Raporu AGENTS.md biçiminde, son mesaj olarak ver. Yeniden hesap betiğini ayrı başlık altında ekle.
