# R6b triyaj — ML baseline modelleri (Codex gpt-6.2-astra xhigh, 2026-12-05)

Ham rapor: `R6b_ml_baselines_codex.md`. Doğrulama: `reproduce_baseline.py` 39–117 ve 157–172, `multihorizon.py` 54 ve 112–127, `data.py` 24, `experiment_log.md` 28–30, 63, 65 Claude tarafından okundu.
Genel sonuç: ortak test kümesinde h=1 farkı yeniden üretildi (LightGBM 0,505122 / CNN-TFT 0,517363 kW). Naive hizası ve direct LightGBM zaman kayması doğru. **Hiçbir raporlanan sayı değişmiyor.**

| Bulgu | Sınıf | Doğrulama | Eylem |
|---|---|---|---|
| R1 Ana rakip, h=1 test sonuçları bilindikten sonra seçildi | ⚠️ sınırlılık | BASE-018–020 12 Kas, ADR-013 15 Kas. CNN-TFT epoch seçimi val'de. EVAL-007: LightGBM–CatBoost ayırt edilemez. | Teze Codex'in önerdiği cümle (rakip seçiminin zamanlaması). |
| R2 Aynı B_tight ≠ eşit girdi geçmişi / ayar emeği | ⚠️ sınırlılık | LightGBM tek satır (`t0+1`), CNN-TFT 96 satır geçmiş; kayıp ve seçim ölçütü farklı. h=1 MAE CNN-TFT lehine (0,2565 / 0,2618). | Yöntemde "iki sabit kurulumun kıyası" cümlesi; R7'de metrik seçimiyle birlikte ele alınır. |
| R3 `reproduce_baseline.compare` NaN ve `n_test` farkında PASS verebiliyor | ✅ gerçek (gizli) | `reproduce_baseline.py:111–116`: `abs(nan - x) > tol` False → sorun yok sayılır; `n_test` sınanmıyor. TOL 1e-3 > LightGBM–CatBoost farkı (0,000208). | Kod (Tur 4): sonlu metrik + `n_test` eşitliği koşulu + test. Tezde gözlenen eşleşme ile kabul toleransı ayrı yazılır. |
| R4 XGBoost/CatBoost/RF özgün ayarları betikten doğrulanamıyor | ⚠️ belgeleme | `train_baseline.py` yalnız seed; özgün eğitim `notebooks/04_baseline_model.ipynb`. CatBoost `predict` ağaç kırpmasını sınamıyor (`reproduce_baseline.py:169–172`); EVAL-007 puanları destekliyor. | Yöntemde kaynak = notebook; kayıtta olmayan ayar "kullanıldı" diye yazılmaz. R1'deki "ilk eğitimler doğrulanamıyor" açığıyla birleşik sınırlılık. |
| R5 `dataid_enc` sayısal girdi (CatBoost dahil) | ⚠️ sınırlılık | `data.py:24` B_tight'ta `dataid_enc`; CatBoost'ta yalnız `season` kategorik. | Yöntemde tek cümle; yeni haneye genelleme ölçülmedi. |
| R6 "%47 → %17 = sızıntının boyutu" yorumu fazla güçlü | ⚠️ belgeleme | `experiment_log.md:63`: aynı koşuda hedef, öznitelik hattı ve hava gecikmeleri birlikte değişti. | experiment_log cümlesi düzeltilir; tezde Codex'in önerdiği ifade. |
| R7 `anchor_arrays` (dataid, t0) eşitliğini sınamıyor | ✅ gerçek (gizli) | `multihorizon.py:118–120` yalnız `h` deseni 1…H sınanıyor. EVAL-002/004'te gerçekleştiğine dair kanıt yok. | Kod (Tur 4): grup başına anahtar eşitliği kontrolü + iki haneli ayırt edici test. |
| R8 `season` one-hot dönem başına; düz metinde sütun kayar | ⚠️ sınırlılık | `multihorizon.py:54` `get_dummies` dönem başına. Kayıtlı koşular etkilenmedi (Categorical). | reproducibility.md'ye dört kategorili şema notu. |
| R9 CatBoost sMAPE "en iyi" ve "fark ≤0,003" ifadeleri | ⚠️ belgeleme | `experiment_log.md:30` vs RF sMAPE 33,57 < 33,74; boosting aralığı 0,003217. | experiment_log: "boosting üçlüsünde" + "≈0,0032 kW". |

Doğru bulunanlar (Codex): persistence `y(t0)` ve günlük seasonal naive `y(t0+h−96)` hizası; direct LightGBM hedef kaydırma ve sınır; imputer yalnız train'de fit; LightGBM L2 + val RMSE erken durdurma + `best_iteration`; XGBoost `iteration_range` dönüşümü; RF'nin dört ufuklu kıyas dışında kalması kapsam kararı; ufuk tablosu RMSE'leri yeniden hesaplandı; 57 test geçti.

Tur 4 kod listesine eklenecek (bekleyen 5'e ek): R3 `compare` sıkılaştırma, R7 `anchor_arrays` anahtar kontrolü.
