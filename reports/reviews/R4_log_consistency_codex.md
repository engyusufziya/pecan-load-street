**Tezde h=1 sonucunu ortak test kümesiyle verin.** Aynı 184.335 tahmin başlangıcında CNN‑TFT RMSE’si **0,517363 kW**, LightGBM RMSE’si **0,505122 kW**. Fark **+0,012241 kW** ve CNN‑TFT kare kayıpta anlamlı biçimde daha kötü. Birincil Holm düzeltilmiş p-değeri **1,55×10⁻¹¹**, günlük sağlamlık kontrolünde **8,83×10⁻⁵**. BASE‑018’in **0,505132 kW** değeri ise 184.509 satırlık tam test kümesine ait. Kayıt bu ayrımı doğru yapıyor. [Deney kaydı](experiments/experiment_log.md#L89) · [Tam test, satır 8](reports/tables/model_benchmark.csv#L8) · [Ortak test, satır 32 ve 37](reports/tables/horizon_benchmark.csv#L32) · [DM sonuçları](reports/tables/dm_tests.csv#L2)

## Sayı ve iddia uyuşmazlıkları

### R1 — Veri sözlüğü eski hedefi güncel formül olarak gösteriyor

**Önem:** Yüksek  
**Tür:** belgeleme  
**Kanıt:** `reports/tables/veri_sozlugu.csv:10,32`, `src/pecan_forecasting/features.py:45,199`, `src/pecan_forecasting/data.py:48`, `experiments/experiment_log.md:60–64`, `README.md:3`.  
**Açıklama:** Sözlükte `net_load = grid - solar` ve `solar_owner` için yıllık ortalama yazıyor. Güncel kod hedefe `grid` atıyor ve sahipliği eğitim döneminden hesaplıyor. Kayıttaki “tüm koşular 876k × 72” ve “A_wide ham grid içerir” ifadeleri de yalnız eski sürüme uyuyor. Güncel özet 876.000 × 74 ve güncel `A_wide` ek sütunları `grid_1m_mean` ile `solar`.  
**Etki:** Sözlükten hareket eden bir okuyucu hedefi ikinci kez solar çıkararak kurabilir. README eski 0,361 çıtasını veya yanlış formülü yazmıyor, ancak “Pecan Street benzeri veri” açıklaması güncel veri kaynağını ve deney sürümünü tanıtmıyor.  
**Öneri:** Güncel sözlükte “Hedef, kW cinsinden işaretli şebeke net yükü `grid`’dir” yazın. 72 sütunlu şemayı ve 0,3611 çıtasını Bitirme 1 olarak etiketleyin.  
**Güven:** yüksek

### R2 — %47’den %17’ye düşüş, giderilen sızıntının büyüklüğünü ölçmüyor

**Önem:** Yüksek  
**Tür:** sınırlılık  
**Kanıt:** `experiments/experiment_log.md:63–66`, ADR‑011 §B, `model_benchmark.csv` arşiv sürümü `e5c378d` içindeki `XGBoost_B` ve `Persistence_lag1_B`, güncel `reports/tables/model_benchmark.csv:2,8`.  
**Açıklama:** Yaklaşık %47 ve %17, ilgili dönemlerin RMSE’lerinden elde ediliyor. Ancak hedef tanımı, öznitelik seti ve karşılaştırılan lider model birlikte değişti. Ayrıca bu yüzdelerde persistence ile boosting modellerinin test satır sayıları farklı.  
**Etki:** İki tarihsel kazanç raporlanabilir. Aradaki yaklaşık 30 yüzde puanı sızıntıya atfedilemez.  
**Öneri:** “Hedef ve öznitelik düzeltmeleri birlikte uygulandığında persistence’a göre raporlanan RMSE kazancı yaklaşık %47’den %17’ye indi. Değişikliklerin ayrı katkıları ölçülmedi.”  
**Güven:** yüksek

### R3 — CatBoost’un sMAPE birinciliği ve boosting farkının üst sınırı yanlış

**Önem:** Orta  
**Tür:** hata  
**Kanıt:** `experiments/experiment_log.md:29–31,66`, `reports/tables/model_benchmark.csv:7–10`, ADR‑013 giriş paragrafı.  
**Açıklama:** B_tight modellerinde en düşük MAE CatBoost’a ait (**0,260375 kW**), en düşük sMAPE ise **RandomForest’a** ait (**33,5661**). CatBoost’un sMAPE’si **33,7387** ve yalnız boosting üçlüsü içinde en düşük. Üçlünün en büyük RMSE farkı da `0,508349 − 0,505132 = 0,003217 kW`, kayıttaki `≤ 0,003` sınırını aşıyor.  
**Etki:** İkincil metrik lideri ve farkın üst sınırı düzelir. LightGBM’in RMSE birinciliği ile LightGBM–CatBoost DM sonucu korunur.  
**Öneri:** CatBoost için “boosting üçlüsünde en düşük MAE ve sMAPE” yazın. En büyük farkı **0,003217 kW** olarak verin.  
**Güven:** yüksek

### R4 — Val farkı, Spearman ρ ve bir sadakat farkı ara değerlerden yuvarlanmış

**Önem:** Düşük  
**Tür:** hata  
**Kanıt:** `experiments/experiment_log.md:49,84,87,127,130`, `horizon_benchmark.csv:16,21`, `shap_importance.csv:2–46`, `fidelity.csv:3,15`, `scripts/explain_shap.py:152–156`.  
**Açıklama:** Üç fark doğrudan yayımlanmış CSV’lerden yeniden hesaplanabiliyor.

| İfade | Kayıt | CSV’den hesaplanan | Aynı hassasiyette doğru değer |
|---|---:|---:|---:|
| EVAL‑002 havuz val RMSE farkı | 0,0014 | 0,0014956298 kW | **0,0015** |
| SHAP havuz sırası ile VSN Spearman ρ | 0,666 | 0,665480896 | **0,665** |
| VSN–SHAP top‑5 ΔRMSE farkı, h=1 | 0,024 | 0,953191 − 0,928668 = 0,024523 kW | **0,025** |

“EVAL‑001 ile aynı” ifadesi de yalnız gösterim hassasiyetinde geçerli. Örneğin h=1 CNN val RMSE’si tüm pencerelerde **0,8534255**, ortak kümede **0,8534333**.  
**Etki:** Model sıralaması, ρ’nun yorumu ve iki sadakat sınamasının “geçti” hükmü değişmez.  
**Öneri:** Farkları tam hassasiyetli sütunlardan hesaplayıp en son yuvarlayın. Val karşılaştırmasında “üç ondalıkta aynı” yazın.  
**Güven:** yüksek

### R5 — Ekim segmentinin tarih etiketi ve segment tablosunun satır sayısı yanıltıcı

**Önem:** Orta  
**Tür:** belgeleme  
**Kanıt:** `experiments/experiment_log.md:132–137`, `src/pecan_forecasting/data.py:17`, `src/pecan_forecasting/segments.py:15,20–23`, `reports/tables/segments_test.csv:102`, `tests/test_segments.py:21`.  
**Açıklama:** Kod Austin yerel ayını alıyor ve bütün Ekim satırlarına `Eki 16–31` etiketi veriyor. Test başlangıcı 16 Ekim 00.00 UTC, Austin’de **15 Ekim 19.00**. CSV’de Ekim h=1 için **38.850** gözlem var, oysa 16 tam yerel gün × 96 adım × 25 hane en fazla **38.400** eder. Ayrıca **737.340** girdi tahmini sayısıdır. `segments_test.csv` 180, `household_rmse_test.csv` 125 sonuç satırı içerir.  
**Etki:** Aylık RMSE’nin kapsadığı dönem yanlış etiketlenmiş. **06–18’de açık yoğunlaşıyor** iddiası destekleniyor. Segmentlerin `n × RMSE²` değerlerinden, h=1 toplam kare hata farkının yaklaşık **%92’si** bu saatlere düşüyor. Güneş üretimi oynaklığının buna neden olduğu ayrıca ölçülmemiş.  
**Öneri:** “Ekim, test dönemine düşen Austin yerel saatleri” ve “737.340 girdi tahmini” ifadelerini kullanın. Güneş oynaklığını olası açıklama olarak verin.  
**Güven:** yüksek

## Açıklanabilirlik ve tekrarlanabilirlik

### R6 — SHAP korelasyonu tamlık hatasını ölçmüyor

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** `experiments/experiment_log.md:124–131`, `scripts/explain_shap.py:119–127`, `tests/test_explainability.py:95–106`, `reports/tables/shap_local_examples.csv:2–3`, `src/pecan_forecasting/explainability.py:433–435`.  
**Açıklama:** Kayıttaki **0,992**, toplam atıf ile arka plana göre çıktı farkının korelasyonu. Toplam atıflar iki kat büyük olsa bile korelasyon 1 olabilir. “Completeness” adlı test de sentetik örneklerde yalnız `corr > 0.9` arıyor. Yerel CSV’de `base + ΣSHAP − tahmin` öğle örneğinde **+0,120817 kW**, akşam örneğinde **−0,116371 kW**.  
**Etki:** İki yerel örnek kayıttaki yaklaşık 0,12 kW farkı doğruluyor. Tüm örneklerde yaklaşık toplamsal eşitlik ve farkın yalnız örnekleme gürültüsünden geldiği gösterilmiyor. Ayrıca SHAP ham q50 çıkışını açıklıyor, ana RMSE ise sıralanmış kuantillerin medyanını kullanıyor.  
**Öneri:** “Ham q50 için toplam atıf ile çıktı farkının korelasyonu 0,992 olarak kaydedildi. İki yerel örnekte mutlak toplamsal sapma yaklaşık 0,12 kW’tı.”  
**Güven:** yüksek

### R7 — Sadakat ölçütü geçiyor, iki sıralama arasındaki gürültü büyüklüğü bilinmiyor

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** `experiments/experiment_log.md:117–119,127,130`, `reports/tables/fidelity.csv:2–25`, `reports/tables/shap_importance.csv:8–9,14,36,39`, `scripts/explain_shap.py:90–92`, `scripts/fidelity.py:149–161`.  
**Açıklama:** VSN ve SHAP top‑5 havuz artışları **0,697275** ve **0,693242 kW**. On rastgele grubun ortalaması **0,125367 kW** ve hiçbir grup top‑5’e ulaşmıyor. Her top‑5 için tek permütasyon olduğu için aradaki farkın “permütasyon gürültüsü içinde” kaldığı ölçülemiyor. SHAP sıralamasını üreten 2.000 test penceresi de sadakatin ölçüldüğü tam test kümesinin içinde.  
**Etki:** Her iki **“§7a geçti”** hükmü doğru. İki yöntemin sadakat üstünlüğü, SHAP için bağımsız doğrulama ve `lag_1`’in tek başına katkısı bu sonuçlardan çıkarılamaz. “En büyük sıra ayrışmaları” listesinde de `grid_1m_range_lag_1` yalnız 5 sıra oynarken `lag_672` **23**, `has_refrigerator1` **22** sıra oynuyor.  
**Öneri:** İki geçişi ve gözlenen Δ değerlerini koruyun. Sıralama farkları için ya mutlak sıra farkına göre liste verin ya da mevcut listeyi “örnek ayrışmalar” olarak adlandırın.  
**Güven:** yüksek

### R8 — “5/5 PASS” denetimi eksik metrik ve satır sayısı sapmasını kaçırabiliyor

**Önem:** Yüksek  
**Tür:** hata  
**Kanıt:** `scripts/reproduce_baseline.py:39–40,111–117,125,138–150`, `src/pecan_forecasting/metrics.py:229–238`, `scripts/dm_boosting.py:81–86`, `experiments/experiment_log.md:22,35,65,138`.  
**Açıklama:** `compare()` yalnız dört metrik farkının toleransı aşıp aşmadığına bakıyor. Sentetik kontrolde dört sonuç da `NaN`, dört beklenen değer de `1,0` iken gerçek fonksiyon **`(True, [])`** döndürdü. `regression_report` geçerli satır sayısını üretiyor, ancak `compare()` bu sayıyı karşılaştırmıyor. EVAL‑007’nin “altı hanede eşleşmeseydi betik dururdu” iddiasında da gerçek durdurma eşiği **0,001 kW**.  
**Etki:** Kayıtlı 5/5 sonucunun yanlış olduğuna dair kanıt yok. Ancak PASS tek başına sonlu metrikleri, birebir satır sayısını veya altı ondalık eşitliği kanıtlamıyor. REPRO‑001’deki 184.509 sayısı da beş modelin ortak sayısı değil. Arşivde persistence için `n_test=184643`.  
**Öneri:** Tezde “bildirilen toleranslarda beş karşılaştırma geçti” yazın. Denetleyicide sonluluk ve modele özgü `n_test` eşitliği için sentetik regresyon testi kullanılabilir.  
**Güven:** yüksek

### R9 — Dondurulmuş dosya hash’leri tutarlı, ana değerlendirmede kontrol elle yapılmış

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** `experiments/experiment_log.md:87–88,110`, ADR‑013 dondurma notu, `scripts/fidelity.py:55–57,90–95`, `scripts/evaluate_hybrid.py:162–175`, `scripts/explain_vsn.py:116–126`, `tests/test_multihorizon.py:231–255`.  
**Açıklama:** `best.pt` ve `preprocess.joblib` için iki SHA‑256 sabiti kod, ADR ve deney kaydında karakter karakter aynı. Sadakat, attention ve SHAP betikleri `check_frozen` çağırıyor. EVAL‑003 ve VSN girişleri ise dosyaları yükleyip öznitelik ve scaler kontrolü yapıyor. Bu iki yol için hash doğrulamasının dayanağı kayıttaki harici kontroldür.  
**Etki:** Sentetik testler hizalama, ters ölçekleme ve örnek bir BASE‑018 karşılaştırmasını koruyor. Gerçek DL‑001 dosyasının kimliğini veya tarihsel test erişiminin yalnız bir kez gerçekleştiğini doğrulamıyor. Bu denetimde checkpoint açılmadı ve dosya hash’i yeniden hesaplanmadı.  
**Öneri:** Yöntemde “EVAL‑003 öncesinde iki dosya `shasum -c` ile doğrulandı” yazın. Otomatik hash kontrolünü yalnız bunu çağıran betiklere bağlayın.  
**Güven:** yüksek

### R10 — Seed ve temel ortam kayıtlı, tam eğitim ortamı ile tekrar komutları eksik

**Önem:** Orta  
**Tür:** belgeleme  
**Kanıt:** `checkpoints/reproducibility.md:10–16,26–52`, `experiments/experiment_log.md:39–40,47,50,80`, `src/pecan_forecasting/trainer.py:34–41`, `scripts/train_hybrid.py:80–90,147–154,205–209`, `scripts/fidelity.py:62–66`, `tests/test_trainer.py:54`.  
**Açıklama:** Seed **42**, Python/NumPy/PyTorch seed çağrıları, `cudnn.deterministic=True`, `benchmark=False` ve epoch’a göre veri karıştırma kodda mevcut. Kayıt eğitim için T4, Python **3.13.16**, Torch **2.14.1+cu130** ve yerel çıkarım sürümlerini veriyor. Ancak belgede tarif edilen `checkpoints/requirements_frozen_*.txt` bulunmuyor. Belgedeki scaler ve checkpoint adları da DL‑001’in `preprocess.joblib`, `best.pt`, `last.pt` adlarıyla uyuşmuyor.  
**Etki:** Aynı eğitim ortamını bit düzeyinde kurma iddiası desteklenmiyor. Seed testi yalnız CPU’da aynı Torch rastgele dizisini kontrol ediyor. Ayrıca XAI‑002/005 satırlarındaki `--source` örneklerinde zorunlu `--run-dir` ve `--ranking` argümanları eksik.  
**Öneri:** Tekrarlanabilirlik belgesine gerçekleşen ortamı, dosya adlarını ve tam tarihsel komutları yazın. Sklearn’in eğitimde **1.6.1**, yerel çıkarımda **1.8.0** olduğunu koruyun.  
**Güven:** yüksek

### R11 — EVAL‑008 kuyruk yüzdeleri mevcut sonuç CSV’lerinden doğrulanamıyor

**Önem:** Orta  
**Tür:** belgeleme  
**Kanıt:** `experiments/experiment_log.md:54,143`, `reports/tables/horizon_benchmark.csv:1,21,39,41`.  
**Açıklama:** CSV toplam `coverage_80` veriyor, alt ve üst kuyruk sayılarını ayrı vermiyor. Kayıttaki test **%5,99 / %14,10**, val **%6,87 / %13,66** ve test h=3 **%1,89 / %16,53** oranlarının toplamları CSV kapsamalarıyla uyumlu. Ancak aynı toplamı birçok farklı kuyruk çifti verebilir. “40 satır eşleşti, en büyük fark 4,9×10⁻¹⁵” için de CSV’de bağımsız karşılaştırma sütunu yok.  
**Etki:** Nominale yakın toplam kapsama doğrulanıyor. Asimetrinin yönü ve büyüklüğü, izin verilen sonuç tablolarından bağımsız olarak yeniden üretilemiyor.  
**Öneri:** Mevcut analiz çıktısından `split`, `horizon`, `n`, `n_below_q10`, `n_above_q90` alanlarını yayımlayın. Tezde o zamana kadar kuyruk oranlarının kaynağını EVAL‑008 hesaplama kaydı olarak gösterin.  
**Güven:** yüksek

## Kayıt–CSV eşleme dökümü

Aşağıdaki aralıklar CSV başlığını 1. satır sayar. “CSV dışı” sütunu, yanlış sayı ile yalnız koşu günlüğünde kayıtlı sayıyı ayırır.

| Kayıt | Eşleşen satırlar ve sonuçlar | CSV dışı veya kapsam farkı |
|---|---|---|
| BASE‑001…011, REPRO‑001 | `e5c378d:reports/tables/model_benchmark.csv`, model adına göre 11 satır. RMSE, MAE, R², sMAPE ve sürelerin tamamı kayıt hassasiyetinde eşleşti. Eski XGBoost RMSE **0,361117**. | Güncel CSV aynı model adlarıyla yeni hedefi içeriyor. Eski checkpoint’lerin üzerine yazıldığı kayıtta belirtilmiş. 5/5 ve 8,4 sn koşu kaydı. Eski CatBoost’un RMSE’si **0,360799** olduğundan XGBoost’un tarihsel “şampiyon” etiketi tek başına RMSE birinciliği anlamına gelmiyor. |
| BASE‑012…023, REPRO‑002 | `model_benchmark.csv:2–13`, kayıt sırasıyla 12 satır. Dört metrik ve sürelerin tamamı eşleşti. Naive `n_test` değerleri **184.643 / 184.509 / 184.559**. | 5/5 ve 4,9 sn sonuç CSV’sinde yok. Güncel betiğin çıktısındaki başlık hâlâ `REPRO-001`. |
| SMOKE‑000/001a/001b, DL‑001 | 45 girdili modeli ağırlık yüklemeden kurunca **1.323.112** parametre çıktı. `dl_metrics.csv:2–11` değerlendirme epoch’unu **5**, val/test pencere sayılarını **107.533 / 184.336** olarak doğruluyor. | Smoke kayıpları ve RMSE’leri, dokuz epoch’un eğitim/val dizileri, **0,1201** seçim kaybı, **552.961** train penceresi, süre/batch ve CU koşu JSON/loglarına ait. Üç başarılı smoke satırının süre toplamı **185,1 sn**. Notta geçen **≈197 sn** için başarısız denemenin süresi ayrı verilmemiş. |
| BASE‑024, EVAL‑001…004 | `dl_metrics.csv:2–6` val, `7–11` test. `horizon_benchmark.csv:2–21` ortak val, `22–41` ortak test. Ufuk ve havuz RMSE, MAE, WAPE, skill, pinball, kapsama, genişlik ve ham kesişmeler kayıt hassasiyetinde eşleşiyor. | Ham q50 RMSE’leri **1,030651 / 0,710740**, h2–h4 `best_iter` **1110/515/598**, h4 train çifti **554.292**, tahmin farkı **0**, hedef/persistence farkı **6,0×10⁻⁷** ve düşen çapaların özellikle SN’den kaynaklandığı JSON/log düzeyinde. CSV’ler düşen çapa sayısını doğruluyor: val **2**, test **1**. |
| EVAL‑005 ve EVAL‑007 | `dm_tests.csv:2–14` CNN karşılaştırmaları, `15–20` boosting. **19 satırın tamamında** ham p-değerlerinden aile içi Holm değerleri yeniden elde edildi. Kayıttaki DM istatistikleri, ortalama kayıp farkları, yönler ve `n=7.389 / 7.392 / 77` eşleşiyor. | EVAL‑007’deki üç checkpoint’in yeni tahmin metrikleri DM CSV’sinde yer almıyor. Yazılan üç RMSE, `model_benchmark.csv:8–10` ile eşleşiyor. |
| XAI‑001 ve XAI‑003 | `vsn_importance.csv:2–47`, `attention_profile.csv:2–97`, `attention_by_hour.csv:2–25`. VSN’de eşit pay üstünde **12/46**, ilk beş gerçek girdinin toplamı **0,433011**, `cnn_local` **3/46**. Attention’da eşit pay üstünde **29/96**, yakın 16 adımın payı **0,181277**, en eski sekiz adımın payı **0,190993**. | Altı ondalıklı VSN satırları **1,000002** topluyor. Bu, günlükteki tam hassasiyetli **1,000000** ile yuvarlama düzeyinde uyumlu. Her pencerenin toplamı, **107.533** pencerenin hepsinin işlendiği ve `season_fall`’ın split bazında sıklığı bu özetlerden doğrulanamıyor. Gece taban yükü yorumu hipotez. |
| XAI‑002, XAI‑004…006 | `fidelity.csv:2–13,14–25`, `shap_importance.csv:2–46`, `shap_local_examples.csv:2–3`. Rastgele havuz Δ ortalaması **0,125367**, örneklem std’si **0,241319**. SHAP h=1 sıra korelasyonu **0,745**, havuz p-değeri **6,11×10⁻⁷**, ilk beş kesişimi **4/5**. Yerel örneklerin haneleri, **199/242** aday, tahminleri, gerçekleri ve yazılan atıfları eşleşiyor. | **186.941** permütasyon satırı ve **0,992** tamlık korelasyonu CSV’de yok. **200** arka plan, **2.000** açıklama, **200** `nsamples` ve **100** grup boyutu kod/kayıt parametreleri. Yerel saat `ts[a]`, yani ilk hedef zamanıdır. ADR’deki tahmin başlangıcı `t0` bundan 15 dakika öncedir. |
| EVAL‑006, EVAL‑008 | `segments_test.csv:2–181`, `household_rmse_test.csv:2–126`, `dataset_summary.csv:8–9`. Saat, ay, solar, **19/6** hane ve **4/25 – 1/25** kazanım sayıları eşleşiyor. EVAL‑008 ortak val/test büyüklükleri **430.124 / 737.340**. | Segmentlerde ayrı anlamlılık testi yok. Kuyruk oranları için R11 geçerli. |

Kayıttaki **64/64, 155/155 ve 175/175** tarihsel test sayıları ile donanım süreleri ilgili günlerin koşu kayıtlarıdır. Ayrıca “iki ailenin val iyimserliği **aynı ölçüde**” cümlesi ölçülmüş bir sonuç değildir. Her iki ailenin de val üzerinden seçim yaptığı doğrulanıyor, iyimserliğin büyüklüğü ayrı ayrı tahmin edilmemiş. [Deney kaydı, satır 63](experiments/experiment_log.md#L63) · [Val seçimi, satır 85](experiments/experiment_log.md#L85)

## Test koşusu

İstenen `.venv/bin/python -m pytest -q` çalıştırıldı. **Tam paket için geçti sonucu alınamadı.** Pytest çıktı yakalamak için geçici dosya açamadı. Otomatik onay incelemesi, testleri geçici dosya erişimiyle çalıştırma isteğini reddetti. Dosya tabanlı çıktı yakalama kapatılınca iki modül Matplotlib’in yazılabilir önbellek gereksiniminde durdu. Bu iki modül hariç koşuda **149 geçti, 2 başarısız, 9 kurulum hatası** görüldü. İki başarısızlıktan ikincisi temiz süreçte tek başına da geçici dizin hatasına indi. Bunları proje hatası olarak saymadım. **Hiçbir proje dosyası değiştirilmedi, gerçek veri veya checkpoint açılmadı.**

## Kontrol edilip doğru bulunanlar

- **Adil çıta kıyası.** Kod CNN tahminini kW’a geri çeviriyor. Aynı `(hane, t0)` maskesini ve aynı hedef dizisini her modele uyguluyor. Sentetik testler ters ölçekleme, ufuk hizalaması ve eksik çapanın bütün modellerden düşmesini denetliyor. [Ters ölçekleme](scripts/evaluate_hybrid.py#L123) · [Ortak maske ve rapor](scripts/evaluate_baselines.py#L210) · [Hizalama testi](tests/test_evaluate_hybrid.py#L52)
- **DM hükümleri.** CNN‑TFT kare kayıpta LightGBM’den dört ufukta da anlamlı daha kötü. Mutlak kayıpta h1–h2’de anlamlı daha iyi, h3–h4’te fark saptanmıyor. LightGBM–CatBoost için “ayırt edilemez” ifadesi protokoldeki *fark saptanmadı* anlamıyla doğru. XGBoost ikisinden de anlamlı daha kötü. [DM tablosu](reports/tables/dm_tests.csv#L2)
- **Açıklanabilirlik ve segmentlerin betimsel sonuçları.** İki top‑5 grubu da önceden tanımlı sadakat ölçütünü geçti. En büyük gündüz RMSE açığı **12–18** bandında. CNN‑TFT, h=1’de **4/25**, havuzda **1/25** hanede LightGBM’i geçti. [Sadakat tablosu](reports/tables/fidelity.csv#L2) · [Saat segmentleri](reports/tables/segments_test.csv#L42) · [Hane sonuçları](reports/tables/household_rmse_test.csv#L2)