**Ortak test kümesinde h=1 sonucu doğrulanıyor.** Aynı 184.335 tahmin başlangıcında LightGBM direct RMSE’si **0,505122 kW**, CNN-TFT RMSE’si **0,517363 kW**. Persistence, günlük seasonal naive ve direct LightGBM’in dört ufkunda zaman kayması bulmadım. En önemli sınırlılık, LightGBM’in ana rakip olarak seçildiği sırada tek adımlı test sonuçlarının zaten bilinmesidir. [Ortak test tablosu, LightGBM](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/horizon_benchmark.csv:32) · [CNN-TFT](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/horizon_benchmark.csv:37)

### R1 — Ana rakip, baseline test sonuçları görüldükten sonra seçildi

Önem: Yüksek  
Tür: sınırlılık  
Kanıt: [BASE-018–020, 12 Kasım](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:29) · [ADR-013, ana rakip kararı, 15 Kasım](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/second_brain/second_brain/02_planlama/architecture_decisions.md:346) · [EVAL-007 sonucu](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:137)  
Açıklama: LightGBM, CatBoost ve XGBoost’un h=1 test RMSE’leri 12 Kasım’da biliniyordu. Üç gün sonra ADR-013, BASE-018’in koyduğu çıtaya dayanarak LightGBM’i çok ufuklu ana rakip seçti. CNN-TFT’nin epoch seçimi doğrulama kümesinde yapıldı, ancak ana rakibin seçimi önceki test sıralamasından bağımsız değildi.  
Etki: Ortak kümedeki **0,012241 kW** fark geçerlidir. Bu fark, aynı test döneminde en düşük RMSE’yi vermiş ağaca karşı ölçülmüştür. Ayrıca EVAL-007, LightGBM ile CatBoost arasında anlamlı fark saptamamıştır (`p_Holm=0,73`).  
Öneri: Tezde “CNN-TFT test değerlendirmesinden önce donduruldu. Ana rakip LightGBM, aynı test dönemindeki önceki tek adımlı baseline sonuçlarına dayanarak seçildi” yazılmalı.  
Güven: yüksek

### R2 — Ortak B_tight öznitelikleri, eşit girdi geçmişi veya ayar bütçesi anlamına gelmiyor

Önem: Orta  
Tür: sınırlılık  
Kanıt: [ADR-013, girdi pencereleri](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/second_brain/second_brain/02_planlama/architecture_decisions.md:358) · [LightGBM eğitim kodu](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_baselines.py:105) · [DL-001 epoch seçimi](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:69) · [EVAL-002’nin “aynı ölçüde iyimser” yorumu](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:84)  
Açıklama: İki aile B_tight kullanıyor ve son girdi satırı ikisinde de `t0+1`. LightGBM bu tek satırdaki gecikme ve özetleri kullanırken CNN-TFT, aynı özniteliklerin 96 satırlık geçmişini görüyor. LightGBM her ufukta ayrı bir L2 modelini doğrulama RMSE’siyle durduruyor. CNN-TFT dört ufuk ve üç kuantil için tek model kullanıyor ve epoch’u doğrulama kuantil kaybıyla seçiyor.  
Etki: İkisi için de açık ayarlar ve doğrulamada seçim var. Kayıtlar eşit hiperparametre arama bütçesini veya eşit seçim iyimserliğini göstermiyor. Ölçüt seçimi de sonucu etkiliyor: ortak testte h=1 RMSE LightGBM lehineyken MAE CNN-TFT lehine (**0,256502 / 0,261792 kW**).  
Öneri: “Karşılaştırma, aynı tahmin başlangıçlarında iki sabit model kurulumunun performansını ölçer. Girdi geçmişi, eğitim kaybı ve doğrulamada seçim ölçütü aileler arasında farklıdır” yazılmalı.  
Güven: yüksek

### R3 — Yeniden üretim betiği yanlış örnek sayısıyla veya `NaN` metrikle `PASS` verebiliyor

Önem: Orta  
Tür: hata  
Kanıt: [Toleranslar](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/reproduce_baseline.py:39) · [`compare`](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/reproduce_baseline.py:111) · [Eksik tahminlerin metrikten düşürülmesi](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/metrics.py:227) · [EVAL-007 RMSE kontrolü](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/dm_boosting.py:81)  
Açıklama: `compare`, mutlak farkı RMSE, MAE ve R² için `0,001`, sMAPE için `0,05` yüzde puanla sınar. `n_test`, MAPE ve metriklerin sonlu olması kontrol edilmiyor. Sentetik denemede dört gözlemden ikisinin tahminini `NaN` yaptığımda kalan iki gözlem aynı metrikleri verdi ve kontrol geçti. Yalnız yeniden hesaplanan RMSE’yi `NaN` yaptığımda da kontrol geçti.  
Etki: REPRO-002’nin **5/5 PASS** kaydı, persistence, **haftalık** seasonal naive ve üç boosting modeli için toleranslı çıkarım doğrulamasıdır. Günlük `lag_96` ve RF bu beşe dahil değildir. EVAL-007 üç boosting RMSE’sinin altı ondalıkta eşleştiğini kaydediyor, ancak betiğin durma eşiği yine `0,001` kW. Bu eşik, LightGBM–CatBoost farkından (**0,000208 kW**) büyüktür.  
Öneri: Tezde koşuda gözlenen eşleşme ile betiğin kabul toleransı ayrı verilmeli. Doğrulama kodunda `n_test` eşitliği ve sonlu metrik koşulu açıkça sınanmalı.  
Güven: yüksek

### R4 — XGBoost, CatBoost ve RF’nin özgün eğitim ayarları, incelenen eğitim betiğinden doğrulanamıyor

Önem: Orta  
Tür: belgeleme  
Kanıt: [`train_baseline.py`](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/train_baseline.py:15) · [Özgün notebook ve yeniden koşu kaydı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:57) · [XGBoost, LightGBM ve CatBoost çıkarımı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/reproduce_baseline.py:152) · [Yeniden üretilebilirlik belgesinin kapsamı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/checkpoints/reproducibility.md:3)  
Açıklama: `train_baseline.py` yalnızca seed’i 42 yapıyor. Günlük, özgün eğitimin kaynağını `notebooks/04_baseline_model.ipynb` olarak gösteriyor. Bu denetimin izin verilen kaynakları XGBoost ve CatBoost için erken durdurma kullanıldığını kaydediyor, ancak özgün amaç fonksiyonunu, izlenen kümeyi, ölçütü, sabrı ve tam hiperparametre sözlüklerini bağımsız olarak doğrulamaya yetmiyor. RF için de bölünme ölçütü ve ayar araması bu kaynaklarda belirtilmemiş.  
Etki: XGBoost çıkarımında CSV’deki sıfır tabanlı `best_iter=499` doğru biçimde `(0,500)` aralığına çevriliyor. CatBoost’ta `best_iter=1512` kayıtlı, ancak `predict` kaydedilmiş ağaçların tamamını kullanıyor ve betik modelin 1.513 ağaca kırpıldığını sınamıyor. EVAL-007 bu iki modelin kayıtlı tahmin puanlarını destekliyor.  
Öneri: Yöntemde özgün eğitim kaynağı notebook olarak gösterilmeli. XGBoost, CatBoost ve RF için kayıtta bulunmayan ayarlar, kütüphane varsayımlarından hareketle “kullanıldı” diye yazılmamalı.  
Güven: yüksek

### R5 — Hane kimliği, CatBoost dahil incelenebilen ağaç yollarında sayısal girdi

Önem: Orta  
Tür: sınırlılık  
Kanıt: [B_tight içinde `dataid_enc`](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/data.py:24) · [Sayısal matris ve CatBoost hazırlığı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/reproduce_baseline.py:64) · [LightGBM veri kümesinin kurulumu](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_baselines.py:109)  
Açıklama: Ham `dataid` zaman eşleştirmesinde anahtar, `dataid_enc` ise tahmin girdisidir. LightGBM ve XGBoost hazırlığında `season` one-hot kodlanıyor ve hane kodu `float32` kalıyor. CatBoost hazırlığında yalnız `season` metin olarak korunuyor. Sentetik girdide de CatBoost’a giden `dataid_enc` sütununun `float32` olduğunu doğruladım.  
Etki: Ağaçlar haneleri kodun sayısal sırasına göre eşiklerle bölebilir. Puanlar aynı hanelerin ileri tarihlerini kapsar. Kimliği yerleşik kategorik olarak işlemenin veya yeni bir haneye genellemenin etkisi ölçülmemiştir.  
Öneri: “Hane kimliği sayısal kod olarak kullanıldı. CatBoost’un yerleşik kategorik girdisi mevsimdi” yazılmalı.  
Güven: yüksek

### R6 — %47’den %17’ye düşen kazanç, sızıntının büyüklüğünü tek başına ölçmüyor

Önem: Orta  
Tür: belgeleme  
Kanıt: [Deney günlüğündeki nedensel yorum](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:63) · [ADR-011’in tek koşuda uygulanan değişiklikleri](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/second_brain/second_brain/02_planlama/architecture_decisions.md:251)  
Açıklama: Günlük, persistence’a göre RMSE kazancındaki düşüşü “giderilen sızıntının boyutu” olarak yorumluyor. Aynı koşuda hedef `grid−solar` yerine `grid` oldu, sızıntılı öznitelikler değişti ve hava gecikmeleri düzeltildi. Hedef değişince persistence hatası da değişti.  
Etki: İki yüzde kendi deneyleri için raporlanabilir. Aradaki yaklaşık 30 yüzde puanın ne kadarının sızıntıdan geldiği bu tasarımla ayrıştırılamaz.  
Öneri: “Hedef ve öznitelik hattı birlikte düzeltildikten sonra persistence’a göre RMSE kazancı yaklaşık %17 oldu. Önceki kurulumda yaklaşık %47 olan kazançla farkın bileşenleri ayrı ölçülmedi” yazılmalı.  
Güven: yüksek

### R7 — Çok ufuklu tablo okuyucusu farklı hanelerin eksik ufuklarını tek çapa kabul edebiliyor

Önem: Düşük  
Tür: hata  
Kanıt: [`anchor_arrays`](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/multihorizon.py:117) · [Sonraki hedef ve persistence kontrolü](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_baselines.py:210) · [Mevcut eksik ufuk testi](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/tests/test_multihorizon.py:181)  
Açıklama: Okuyucu sıralanmış tablonun her dört satırında `h=[1,2,3,4]` arıyor, ancak bu satırların `(dataid,t0)` anahtarlarının eşitliğini sınamıyor. Sentetik örnekte h=1’i hane 11’e, h=2–4’ü hane 22’ye verdim. Gerçek yükler eşitken iki fark kontrolü de sıfır çıktı, ortak maske geçti ve dört tahmin hane 11’e bağlandı.  
Etki: Bozuk bir tahmin tablosu sessizce yanlış eşleşmeye yol açabilir. Kayıtlı EVAL-002/004 koşularında bunun gerçekleştiğine dair kanıt bulmadım.  
Öneri: Her `(dataid,t0)` grubunda dört ufkun tam birer kez bulunduğu doğrulanmalı. Eksik ufukları birbirini tamamlayan iki hane, ayırt edici test örneğidir.  
Güven: yüksek

### R8 — Mevsim sütunlarının dönemler arasında sabit kalması girdi tipine bağlı

Önem: Düşük  
Tür: sınırlılık  
Kanıt: [Dönem başına one-hot üretimi](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/multihorizon.py:52) · [Test verisinde dört kategorinin önceden tanımlanması](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/tests/test_multihorizon.py:76) · [Doğrulama döneminin tamamının `fall` olması](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:85)  
Açıklama: `prepare_features` ve `prepare_rows`, `get_dummies` işlemini her dönem için ayrı yapıyor. Mevcut test, dört mevsimi önceden taşıyan `Categorical` kullanıyor. Aynı senaryoyu düz metin mevsimlerle denediğimde, eğitimde bulunmayan `fall` doğrulama sütunlarını değiştirdi ve iki fonksiyon da sütun adı hatası verdi.  
Etki: Kayıtlı koşular tamamlanmış. Yeniden üretim, mevsim kategorilerinin veri aktarımında korunmasına bağlı.  
Öneri: Yeniden üretim tarifine dört kategorili `season` şeması eklenmeli.  
Güven: yüksek

### R9 — CatBoost’un sMAPE sırası ve boosting RMSE aralığı özette fazla geniş ifade edilmiş

Önem: Düşük  
Tür: belgeleme  
Kanıt: [BASE-019 notu](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:30) · [“Fark ≤0,003” kaydı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:65) · [RF ve boosting satırları](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/model_benchmark.csv:7)  
Açıklama: BASE-019, CatBoost’u MAE ve sMAPE’de en iyi olarak tanıtıyor. CatBoost sMAPE’si **%33,7387**, aynı 184.509 test satırındaki RF sMAPE’si **%33,5661**. Ayrıca üç boosting modeli arasındaki en büyük RMSE farkı, CSV hassasiyetinde `0,508349 − 0,505132 = 0,003217 kW`.  
Etki: CatBoost’un sMAPE birinciliği boosting üçlüsü için geçerli. Ana RMSE sonucu ve EVAL-007’nin istatistiksel yorumu korunuyor.  
Öneri: Özette “boosting üçlüsünde en düşük MAE ve sMAPE CatBoost’ta” ve “boosting RMSE aralığı yaklaşık 0,0032 kW” ifadeleri kullanılmalı.  
Güven: yüksek

### Kontrol edilen ve doğru bulunanlar

- **Naive hizalaması.** Dört ufukta da persistence son gözlem `y(t0)` olarak sabit. Günlük seasonal naive her hedef için `y(t0+h−96)` kullanıyor. Sentetik panelde `y(t0)=99` iken hedefler `[100,101,102,103]`, günlük tahminler `[4,5,6,7]` çıktı. Tek adımlı tabloda günlük `lag_96` ve haftalık `lag_672` ayrı satırlar. [Uygulama](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/multihorizon.py:130) · [Tek adımlı tablo](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/model_benchmark.csv:2)
- **Direct LightGBM.** Dört model de `t0+1` öznitelik satırını kullanıyor. Hedef aynı hanede satır zamanından `h−1` adım ileride aranıyor. Sentetik sınır kontrolünde eğitimin son satırı h=1’de kaldı, h=2–4’te dışarıda bırakıldı. Medyan doldurucu yalnız eğitimde fit ediliyor. İki ailede de `t0+1` gerçek havasının kullanılması, ADR’de açıklanan mükemmel hava tahmini varsayımına uyuyor. [Hedef ve dönem kontrolü](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/multihorizon.py:93) · [Doldurucu](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_baselines.py:174) · [Hava varsayımı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/second_brain/second_brain/02_planlama/architecture_decisions.md:362)
- **LightGBM kurulumu ve en iyi tur.** Amaç L2 (`regression`), izlenen ölçüt doğrulama RMSE’si. Öğrenme oranı `0,05`, yaprak sayısı `63`, yaprak başına asgari gözlem `200`, öznitelik ve satır örnekleme oranları `0,8`, `bagging_freq=1`, L2 cezası `1`, seed `42`, üst sınır `2000` tur ve sabır `50`. h=1–4 için en iyi turlar **1637 / 1110 / 515 / 598**. Testte kayıtlı modeller kendi `best_iteration` değerleriyle tahmin veriyor. h=1’in BASE-018 ile tam testte azami tahmin farkı **0**, RMSE’si **0,505132 kW** olarak kaydedilmiş. [Parametreler](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/multihorizon.py:25) · [Tahmin çağrısı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_baselines.py:204) · [BASE-024 ve EVAL-004 kayıtları](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:41)
- **Random Forest’ın yeri.** Güncel hedefteki BASE-017, B_tight ile **554.424** eğitim satırı, seed **42**, **200 ağaç**, azami derinlik **20**, yaprak başına en az **50** gözlem ve **236,9 sn** eğitim süresi bildiriyor. h=1 test RMSE’si **0,529663 kW**. RF tek adımlı benchmark’ta yer alıyor. Ana dört ufuklu karşılaştırmanın dışında kalması açık bir kapsam kararı. Checkpoint saklanmaması ise REPRO-002 dışında kalmasının ayrı gerekçesi. [BASE-017](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:28) · [RF tablo satırı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/model_benchmark.csv:7) · [Kapsam kararı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/second_brain/second_brain/02_planlama/architecture_decisions.md:340)
- **Sayısal ve sentetik doğrulama.** Tablodaki dört model için doğrulama ve test havuz RMSE’lerini ufuk satırlarından yeniden hesapladım. Örnek sayıları ve RMSE’ler yuvarlama hassasiyetinde eşleşti. İstenen üç test dosyasından dosya yazan betik kontrolleri hariç **57 test geçti**. Salt okunur ortamda Matplotlib önbelleği oluşturulamadığı için koşuda isteğe bağlı çizim içe aktarımı kapatıldı. Gerçek veri ve checkpoint’ler açılmadı. Gerçek test tahminlerinin yeniden üretimine ilişkin kanıt, REPRO-002 ve EVAL-004/007 kayıtlarıdır. [Ufuk tablosu](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/horizon_benchmark.csv:2) · [REPRO-002](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:35) · [EVAL-007](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:53)