# Baseline Model Seti Yeterlilik Değerlendirmesi

Tarih: 2026-07-05 · Kaynak inceleme: `notebooks/04_baseline_model.ipynb` (29 hücre), `src/pecan_forecasting/data.py` (FEATURE_SETS), `reports/tables/model_benchmark.csv`, ADR-001…010
Bağlı notlar: [[ana_not_defteri]] | [[architecture_decisions]] | [[thesis_outline]] | [[literature_notes]]

> **Ana hüküm:** Mevcut baseline seti (2 naive + Ridge/ElasticNet/RF/LightGBM/XGBoost/CatBoost, A/B senaryoları) model ailesi kapsamı açısından **yeterlidir**. Yeni bir klasik ML modeli eklemek bilimsel katkı değil tekrar üretir. Tespit edilen eksikler model değil **metodoloji** düzeyindedir: günlük seasonal naive (lag_96), istatistiksel anlamlılık testi (Diebold-Mariano) ve hariç tutulan yöntemler için yazılı gerekçe.

---

## 1. Aile bazında kapsam analizi

| Model ailesi | Durum | Not |
|---|---|---|
| Naive referanslar | ✅ Persistence(lag_1) + haftalık SN(lag_672) | Eksikti: **günlük SN (lag_96)** — konut yükünde baskın mevsimsellik günlüktür; bu değerlendirmeyle eklendi |
| Lineer / regularize | ✅ Ridge (L2) + ElasticNet (L1+L2) | OLS ve saf Lasso ayrıca gereksiz (ElasticNet l1_ratio taraması kapsıyor) |
| Lineer otoregresif (ARX) | ✅ **örtük olarak** | Ridge, lag_1…lag_672 + ekzojen değişkenler (hava, takvim) üzerinde çalışır = **regularize ARX eşdeğeri**. SARIMA'nın temsil ettiği lineer-AR ailesi tabloda zaten var (Ridge_B, RMSE 0.632) |
| Bagging ağaçlar | ✅ RandomForest | |
| Boosting | ✅ LightGBM + XGBoost + CatBoost | Aynı ailenin 3 implementasyonu — tekrarın sınırında; jüriye "tek implementasyona bağlı sonuç değil" sağlamlık kanıtı olarak sunulur. Ek GBM = saf tekrar |
| SARIMA / ETS | ⚠️ Yok — gerekçeli hariç tutma (Bölüm 2) | |
| SVR / kNN / Prophet | ✅ Hariç tutulması doğru (Bölüm 3) | |
| MLP / LSTM / GRU | ⏸️ Faz 2 kapsamı (ADR-010) | Bölüm 5'e bakınız |

## 2. SARIMA/ETS hariç tutma gerekçesi (tez metodolojisi için)

Klasik istatistiksel baseline'ın (SARIMA/SARIMAX, ETS/Holt-Winters) ana benchmark'a dahil edilmemesi dört gerekçeyle savunulur:

1. **Problem formülasyonu uyumsuzluğu.** Bu çalışma **global (panel) model** paradigmasındadır: 25 hanelik panel tek modelle öğrenilir. SARIMA seri-başına univariate bir yöntemdir; adil univariate klasik referanslar tam olarak persistence ve seasonal naive'dir — ikisi de benchmark'ta mevcuttur. Global modellerin seri-başına yerel modellere üstünlüğü literatürde gösterilmiştir (Montero-Manso & Hyndman, 2021, *IJF* — "Principles and algorithms for forecasting groups of time series"; Januschowski ve ark., 2020, *IJF*; M4/M5 yarışma sonuçları: Makridakis ve ark., 2022).
2. **ARX eşdeğerliği.** Benchmark'taki Ridge modeli lag_1/4/96/192/672 + ekzojen değişkenler üzerinde çalışan **regularize bir ARX regresyonudur**. SARIMA'nın katkısı olan lineer-otoregresif yapı bu satırla zaten temsil edilir; SARIMA'nın MA bileşeni, güçlü AR + rolling-mean feature'ları varken marjinal bilgi taşır.
3. **Hesaplama fizibilitesi.** 15 dk çözünürlükte günlük mevsimsellik m=96, haftalık m=672'dir. Statsmodels state-space SARIMA'da durum boyutu m ile ölçeklenir; m=96'da hane-başına saatler, m=672'de günler sürer ve sayısal kararlılık sorunları belgelidir. 25 hane × tam yıl için pratik değildir.
4. **Ampirik literatür.** Hane düzeyi (tekil konut) yük tahmininde ARIMA-ailesi yöntemlerin ağaç-tabanlı ve derin modellere sistematik kaybettiği raporlanmıştır (ör. Haben ve ark., 2019, *IJF* düşük-voltaj yük tahmini incelemesi; Hong & Fan, 2016, *IJF* probabilistic load forecasting tutorial; Kong ve ark., 2019, LSTM vs klasik, tekil hane düzeyi). Hane düzeyi seriler yüksek volatilite/çoklu mevsimsellik nedeniyle univariate lineer modellerin zayıf olduğu rejimdedir.

> **Opsiyonel risk azaltıcı (karar: kullanıcı):** Jüri profili klasik zaman serisi ağırlıklıysa, saatlik agregatta 1–3 temsili hane üzerinde SARIMA koşusu tez **eki** düzeyinde eklenebilir (~1 oturum). Çözünürlük farklı olduğundan ana benchmark tablosuna girmez; yalnızca "denendi ve beklendiği gibi zayıf" kanıtı sağlar.

## 3. Diğer hariç tutmalar

- **SVR (kernel):** Eğitim kümesi n=554.424; kernel SVR O(n²)–O(n³) ölçeklenir, bu boyutta fiilen çalıştırılamaz. LinearSVR ise Ridge'in ε-insensitive loss'lu varyantıdır; Ridge/ElasticNet varken ayrı bilgi üretmez. (SVR'nin STLF literatüründeki yeri büyük ölçüde küçük-n, saatlik/sistem-düzeyi çalışmalardır — Hong & Fan, 2016.)
- **kNN:** 40+ boyutlu feature uzayında mesafe temelli yöntemler zayıftır (curse of dimensionality); 554k satırda tahmin maliyeti yüksektir; modern yük tahmini benchmark'larında standart değildir.
- **Prophet:** Günlük/iş-serisi verisi için tasarlanmıştır; 15 dk çözünürlüklü çoklu-mevsimsel yükte hem benchmark literatüründe hem yarışma sonuçlarında zayıf performans belgelidir. Ekzojen değişken desteği sınırlıdır.
- **Ek GBM'ler (HistGradientBoosting, NGBoost vb.):** Boosting ailesi 3 implementasyonla zaten temsil ediliyor; ek implementasyon yalnızca tekrar.

## 4. Kritik bulgu — şampiyon belirsizliği

`model_benchmark.csv`'de **CatBoost_B RMSE = 0.3608 < XGBoost_B RMSE = 0.3611** (fark 0.0003). Dokümantasyon genelinde "XGBoost şampiyon" ifadesi geçiyor; tablo ise CatBoost'u nominal olarak önde gösteriyor. Bu büyüklükte bir fark neredeyse kesin istatistiksel gürültüdür ve tez savunmasında "fark anlamlı mı?" sorusuna kanıtsız yakalanma riskidir.

**Çözüm:** Diebold-Mariano testi (Diebold & Mariano, 1995; Harvey-Leybourne-Newbold küçük örneklem düzeltmesi) top modeller + naive'ler arasında uygulanır → sonuç `reports/tables/dm_tests.csv`. Beklenti: GBM üçlüsü istatistiksel olarak eşdeğer, "GBM ailesi şampiyon; DL çıtası RMSE < 0.361" ifadesine geçilir. *(Sonuç bölümü: uygulama sonrası güncellenecek — bkz. `experiments/experiment_log.md` BASE-012/013.)*

## 5. Faz 2 karşılaştırma protokolüne devredilen maddeler (ADR taslak girdisi)

Bu değerlendirmede tespit edilen ancak ADR-010 gereği Faz 2'ye ait olan maddeler — karşılaştırma protokolü ADR'si yazılırken zorunlu içerik:

1. **Ufuk (horizon) hizalaması:** Baseline'lar 1-adım (15 dk ileri) tahmindir; CNN-TFT çok-adımlı (horizon=4) quantile tahmin üretecek. Adil karşılaştırma için ya baseline'lar çok-adımlı (recursive/direct) koşulmalı ya da CNN-TFT'nin 1-adım kesiti raporlanmalı — protokol ADR'sinde netleştirilecek.
2. **Basit sinir ağı baseline'ı:** CNN-TFT kazancının "sinir ağı olmasından" değil "mimarisinden" geldiğini kanıtlamak için en az bir basit NN (MLP veya vanilla LSTM) karşılaştırma setine girmeli (TFT orijinal makalesi Lim ve ark., 2021 ile tutarlı).
3. **Olasılıksal baseline:** TFT pinball loss/quantile çıktısıyla kıyas için LightGBM-quantile (q=0.1/0.5/0.9) gerekir; `metrics.py::pinball_loss` hazır.

## 6. Karar özeti

| Madde | Karar | Maliyet |
|---|---|---|
| Yeni klasik ML modeli (SVR/kNN/Prophet/ek GBM) | ❌ Eklenmez — tekrar | — |
| SARIMA/ETS | ❌ Ana benchmark'a girmez; yazılı gerekçe (Bölüm 2) tez metodolojisine taşınır | 0 |
| Günlük Seasonal Naive (lag_96) | ✅ Eklendi — naive süiti tamamlar | ~0 (mevcut lag feature) |
| Diebold-Mariano testleri | ✅ Eklendi — şampiyon belirsizliğini çözer, tez savunma kanıtı | düşük (checkpoint'lerden inference) |
| MLP/LSTM/quantile baseline, ufuk hizalama | ⏸️ Faz 2 protokol ADR'sine devredildi | — |
