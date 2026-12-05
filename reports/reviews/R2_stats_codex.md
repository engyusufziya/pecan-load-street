**EVAL-005 ve EVAL-007’nin kayıttaki kararları tablolarla tutarlı.** Birincil kare kayıpta CNN-TFT, dört ufukta da LightGBM direct’ten anlamlı biçimde kötü. Boosting karşılaştırmasında XGBoost her iki rakibinden de anlamlı biçimde kötü. LightGBM–CatBoost için \(p_{\text{Holm}}=0{,}7298\) eşit kayıp hipotezini reddetmeye yetmiyor. Bu sonuç iki modelin eşdeğerliğini kanıtlamıyor.

`dm_tests.csv` içindeki **19 satırın tamamında** kayıtlı DM istatistiği ve \(n\) üzerinden çift yönlü p-değerini, ardından aile içi Holm düzeltmesini, ret kararını ve yön etiketini yeniden ürettim. En büyük bağıl sayısal fark \(3{,}5\times10^{-16}\) oldu. Lisanslı verilere ve tahmin parquet’lerine erişmedim. Bu nedenle gerçek kayıp serisinden `mean_loss_diff` ve `dm_stat` sütunlarının baştan üretimi bu denetimde doğrulanmadı.

### R1 — Negatif varyans tahmini `p=0` ile kesin ret üretebiliyor

**Önem:** Yüksek  
**Tür:** hata  
**Kanıt:** [metrics.py:312](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/metrics.py:312), [test_metrics.py:177](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/tests/test_metrics.py:177)  
**Açıklama:** Dikdörtgen çekirdekle tahmin edilen varyans, değişken bir kayıp farkı serisinde de negatif çıkabilir. Kod `var_d <= 0` olduğunda ortalama fark sıfırsa `DM=0, p=1`, aksi halde işaretli sonsuz DM ve `p=0` döndürüyor. Sentetik \(d=(0,2,0,2)\), \(h=2\) örneğinde \(\hat\gamma_0=1\), \(\hat\gamma_1=-0{,}75\) ve \(\widehat{\mathrm{Var}}(\bar d)=-0{,}125\) elde ettim. Fonksiyon bu örnekte `DM=+∞, p=0` verdi.  
**Etki:** Yayımlanan 19 satırın tamamında DM sonlu ve sıfırdan farklı. Hata bu sonuçları etkilememiş.  
**Öneri:** Negatif varyansta testi açık bir hatayla durdurun. Sıfır varyans durumunu ayrı ele alın ve pozitif olmayan varyanstan anlamlılık çıkarmayın.  
**Güven:** yüksek

### R2 — \(h-1\) gecikmenin yeterliliği h=2–4 için sınanmamış

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** [ADR-013 §5](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/second_brain/second_brain/02_planlama/architecture_decisions.md:376), [metrics.py:313](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/metrics.py:313), [dm_tests.py:43](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/dm_tests.py:43), [dm_tests.csv:14](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/dm_tests.csv:14)  
**Açıklama:** \(h-1\) kesimi protokole uygun. Yeterliliği, **kayıp farkı serisinin** daha uzun gecikmelerdeki otokovaryanslarının ihmal edilebilmesine bağlı. h=1’de hiç gecikme kullanılmıyor, h=4’te en uzak gecikme 45 dakika. Günlük h=1 kontrolü gün içi bağımlılığa karşı anlamlı bir duyarlılık kontrolü sağlıyor, ancak 77 günlük seride günler arası otokovaryansı hesaba katmıyor.  
**Etki:** CNN-TFT–LightGBM için h=1 kararı günlük kontrolde korunuyor (`DM=4,14`, \(p=0{,}0000883\)). h=2–4’te daha uzun gecikmenin kararı değiştirip değiştirmeyeceği özetlerden belirlenemez. Farkın ölçeği için, diğer üç birincil p sabitken h=2 kararının değişmesi standart hatanın yaklaşık **3,49 katına** çıkmasını gerektirir.  
**Öneri:** Teze “Dört ufuktaki anlamlılık sonuçları \(h-1\) gecikmeli varyans tahminine dayanır. Günlük sağlamlık kontrolü birincil h=1 kararını destekledi. Daha uzun gecikmelere duyarlılık h=2–4 için değerlendirilmedi” cümlelerini ekleyin.  
**Güven:** yüksek

### R3 — Ortalama her damgada mevcut haneleri kapsıyor ve günlük kontrolde ağırlıklar değişiyor

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** [metrics.py:363](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/metrics.py:363), [horizon_benchmark.csv:37](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/horizon_benchmark.csv:37), [dm_tests.csv:2](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/dm_tests.csv:2), [EVAL-005 kaydı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:102)  
**Açıklama:** EVAL-005’te ufuk başına 184.335 hane-zaman gözlemi var. Her damgada 25 hane olsaydı \(7.389\times25=184.725\) gözlem olurdu. Birincil DM her gözlenen damgaya eşit ağırlık verirken günlük kontrol gün içindeki hane satırlarını doğrudan ortalıyor. Tamamen eksik damga seriye eklenmiyor. İç boşluk varsa HAC, boşluğun iki yanındaki gözlemleri ardışık sayıyor.  
**Etki:** h=1’de benchmark RMSE’lerinin kareleri arasındaki fark **0,0125166 kW²**, zaman damgası ağırlıklı DM farkı **0,0125280 kW²**, günlük fark **0,0125680 kW²**. Yön korunuyor. Tam testteki 7.392 ile ortak kümedeki 7.389 damga arasındaki fark, tek başına bir iç boşluk kanıtı oluşturmuyor.  
**Öneri:** Tezde “her hedef zamanında mevcut ortak haneler üzerinden ortalama” ifadesini kullanın. Günlük kontrolde önce gün içindeki tüm hane satırlarının ortalandığını, ardından her güne eşit ağırlık verildiğini belirtin.  
**Güven:** yüksek

### R4 — Tek modelde eksik tahmin, farklı hane kümelerinin karşılaştırılmasına izin veriyor

**Önem:** Orta  
**Tür:** hata  
**Kanıt:** [metrics.py:363](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/metrics.py:363), [dm_boosting.py:60](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/dm_boosting.py:60), [evaluate_baselines.py:210](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_baselines.py:210)  
**Açıklama:** `grouped_dm` iki kayıp sütununu ayrı ayrı ortalıyor. Bir modelin tahmini eksikse aynı zaman damgasında iki ortalamaya farklı haneler girebiliyor. İki damgalı sentetik örnekte eşleşmiş satırların kayıp farkı sıfırken fonksiyon **+2,5** verdi. Boosting betiği de zaman anahtarları için uzunluğu, CatBoost için hedef dizisini karşılaştırıyor. Bu kontroller `(dataid, ts_utc)` anahtarlarının aynı sırada olduğunu bağımsız olarak doğrulamıyor.  
**Etki:** EVAL-005’te tüm modeller için ortak maske uygulanıyor. EVAL-007’de yayımlanan RMSE’ler ve örneklem sayıları kıyasla tutarlı. Gerçek koşuda yanlış eşleşme olduğuna dair bulgu yok.  
**Öneri:** Grup ortalamasından önce hedef ve iki tahmin için ortak sonlu satır maskesi kullanın. Boosting değerlendirmesinde anahtarları model girdileriyle birlikte taşıyıp eşitliklerini doğrulayın.  
**Güven:** yüksek

### R5 — Holm işlevi tanımsız bir p-değerine anlamlı sonuç atayabiliyor

**Önem:** Orta  
**Tür:** hata  
**Kanıt:** [metrics.py:380](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/metrics.py:380), [dm_tests.py:76](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/dm_tests.py:76), [test_metrics.py:246](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/tests/test_metrics.py:246)  
**Açıklama:** `holm_adjust([0.001, NaN])` çağrısı `[0.002, 0.002]` döndürdü. Sıralamada sona gelen `NaN` için önceki birikimli maksimum korunuyor ve ikinci hipotez de `%5` düzeyinde reddediliyor.  
**Etki:** Tablodaki 19 ham p-değerinin tamamı sonlu ve geçerli. Kayıtlı Holm kararları doğru.  
**Öneri:** Holm düzeltmesinden önce ailedeki her p-değerinin sonlu ve \([0,1]\) aralığında olduğunu doğrulayın. Geçersiz girdi varsa aile için karar üretmeden durun.  
**Güven:** yüksek

### R6 — EVAL-007’de CSV’nin `family` sütunu gerçek Holm ailesini göstermiyor

**Önem:** Düşük  
**Tür:** belgeleme  
**Kanıt:** [dm_boosting.py:98](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/dm_boosting.py:98), [dm_tests.csv:15](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/dm_tests.csv:15)  
**Açıklama:** Betik her toplama düzeyinde üç model çiftini birlikte düzeltiyor, fakat `family` sütununa her çift için farklı bir ad yazıyor. CSV’yi bu sütuna göre gruplayan okuyucu altı tekil aile elde eder. Örneğin zaman damgası düzeyinde LGB–XGB için ham \(6{,}30\times10^{-8}\) değerinden yayımlanan \(1{,}89\times10^{-7}\) değerine ancak üç çifti birlikte düzelterek ulaşılır.  
**Etki:** Sayılar doğru. Aile üyeliğini yalnız sütun adından çıkarmak, bağımsız yeniden hesaplamada farklı sonuç veriyor.  
**Öneri:** Tablo açıklamasında EVAL-007 için Holm ailesinin her `aggregation` düzeyindeki üç model çiftinden oluştuğunu belirtin.  
**Güven:** yüksek

### Kontrol edilip doğru bulunanlar

- **DM ve HLN formülleri.** Kayıp farkı \(d_t=L_{1,t}-L_{2,t}\). Kod merkezlenmiş otokovaryansları \(n\)’e bölüyor ve \(\widehat{\mathrm{Var}}(\bar d)=(\hat\gamma_0+2\sum_{k=1}^{h-1}\hat\gamma_k)/n\) hesaplıyor. Bu, eşit ağırlıklı dikdörtgen çekirdektir. Pozitif varyansta HLN çarpanı \(\sqrt{[n+1-2h+h(h-1)/n]/n}\) ve çift yönlü \(t_{n-1}\) kullanımı doğru. Kare ve mutlak kayıpta h=1–4 için sekiz bağımsız sentetik hesap kodla uyuştu. [metrics.py:303](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/metrics.py:303), [Harvey, Leybourne ve Newbold (1997)](https://doi.org/10.1016/S0169-2070(96)00719-4), [forecast referans uygulaması](https://raw.githubusercontent.com/robjhyndman/forecast/master/R/DM2.R)
- **EVAL-005 hizalaması.** CNN-TFT tahminleri hane, çapa ve ufukla eşleniyor. Ortak maske tüm modellere uygulanıyor ve aynı satırda hedef zaman `t0_utc + h × 15 dk` olarak kuruluyor. DM her ufku ayrı işliyor. Dolayısıyla örneklem büyüklüğü ufuk başına 7.389 zaman damgası. [evaluate_hybrid.py:145](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_hybrid.py:145), [evaluate_baselines.py:237](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_baselines.py:237), [dm_tests.py:69](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/dm_tests.py:69)
- **Holm sırası ve aile seçimi.** Geçerli p-değerlerinde artan sıralama, \(m,m-1,\ldots,1\) çarpanları, birikimli maksimum, 1’de kırpma ve özgün sıraya dönüş doğru. EVAL-005’in aile büyüklükleri **4, 4, 4, 1**, EVAL-007’ninkiler **3, 3**. Birincil hipotez, ikincil karşılaştırmalar ve günlük sağlamlık kontrolü ADR’de ayrıldığı için bu seçim aile içi çıkarımlar açısından savunulabilir. %5 aile düzeyi hata kontrolü her aile için ayrı geçerli. [ADR-013 §5](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/second_brain/second_brain/02_planlama/architecture_decisions.md:378), [dm_tests.py:43](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/dm_tests.py:43), [dm_boosting.py:107](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/dm_boosting.py:107)
- **İşaret ve kayıt yorumu.** Çift yönlü test reddedildiğinde pozitif fark model 1’in daha kötü, negatif fark daha iyi olduğu anlamına geliyor. CNN-TFT–LightGBM için dört birincil ufukta \(p_{\text{Holm}}\le1{,}551\times10^{-11}\). Mutlak kayıpta CNN-TFT h=1–2’de daha iyi, h=3–4’te fark ayırt edilemiyor. Boosting’de XGBoost’un iki rakibinden de kötü olduğu kararı günlük kontrolde de korunuyor. Belirtilen iki dosyadaki **40 test geçti**. [EVAL-005 sonuçları](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:103), [EVAL-007 sonuçları](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:138)