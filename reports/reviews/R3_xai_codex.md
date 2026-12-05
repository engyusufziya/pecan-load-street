**Tezde önce üç ifadeyi düzeltin:** Ekim segmentini “test döneminin yerel Ekim satırları” diye adlandırın, sadakat için “ADR-013 §7a’nın betimsel ölçütü karşılandı” deyin ve yerel SHAP şekillerinde katkı toplamının tahminden sapmasını kW olarak verin. Bu üç düzeltme mevcut CSV’lerle yapılabilir.

### R1 — “Eki 16–31” etiketi test tablosundaki satırları yanlış tanımlıyor

**Önem:** Orta  
**Tür:** hata  
**Kanıt:** `src/pecan_forecasting/segments.py:15,20–23,34`, `scripts/segments.py:39`, `reports/tables/segments_test.csv:102`, `tests/test_segments.py:21–25`.  
**Açıklama:** Kod Austin saatine doğru çeviriyor, fakat günü kontrol etmeden yerel Ekim ayının tamamına `Eki 16–31` yazıyor. Sentetik kontrolde `2018-10-16 00:00 UTC`, Austin’de **15 Ekim 19:00** olduğu halde bu etiketi aldı. Gerçek özet tablosu da uyuşmazlığı kanıtlıyor: 16 tam gün × 96 çeyrek saat × 25 hane, h=1 için en fazla **38.400** gözlem ederken tabloda **38.850** var. Ayrıca betiğin desteklediği `--split val` yolunda Eylül `NaN` olup ay gruplamasından düşüyor, Ekim başı yine `Eki 16–31` yazılıyor.  
**Etki:** EVAL-006’daki Ekim h=1 RMSE’leri 0,511539 ve 0,500110 kW mevcut grubun doğru özetleri. Bunları yalnız **yerel 16–31 Ekim** sonuçları diye aktarmak hatalı.  
**Öneri:** Mevcut tez tablosunda etiketi **“Ekim — test dönemindeki yerel hedef zamanları”** yapın. Betikte ayı gerçek yerel yıl-aydan üretmek hem test hem val yolunu düzeltir.  
**Güven:** yüksek

### R2 — Öğle örneğinde SHAP toplamı, tahminin referansa göre yönünü ters gösteriyor

**Önem:** Yüksek  
**Tür:** sınırlılık  
**Kanıt:** `reports/tables/shap_local_examples.csv:2–3`, `scripts/explain_shap_local.py:75–95`, `scripts/explain_shap.py:90–110,119–127`, `tests/test_explainability.py:95–106`, `experiments/experiment_log.md:125,131`.  
**Açıklama:** Öğle örneğinde model, 0,815783 kW referansın **0,076383 kW altında** tahmin veriyor, oysa katkılar **+0,044434 kW** topluyor. `base + ΣSHAP − tahmin` öğlede **+0,120817**, akşamda **−0,116371 kW**. Yerel tahmin, arka plan tahmini ve SHAP aynı **ham q50** çıktısını kullandığından kuantil sıralaması bu açıkları açıklamıyor. Sonlu beklenen-gradyan örneklemesi makul bir açıklama, ancak tek koşu nedenini veya büyüklüğünün kararlılığını belirlemiyor.  
**Etki:** Kayıttaki 0,992 korelasyon, açıklamaların tahminle birlikte değiştiğini gösteriyor. Yerel toplamın doğru büyüklüğü veya yönü verdiğini göstermiyor. Sentetik test üç pencereyi ve iki çıktıyı tek korelasyonda birleştiriyor. Tüm katkılar iki katına çıksa bile bu test geçebilir.  
**Öneri:** İki şekle yukarıdaki **işaretli toplama hatalarını** ekleyin. Tezde “200 eğitim penceresi referans olarak seçildi ve her açıklama için `nsamples=200` kullanıldı. Arka plan seçimine ve örnek sayısına duyarlılık ölçülmedi” yazın. Eğitimden seçim uygun, ancak tek rastgele örneklem hane ve saat temsili açısından 200’ün yeterliliğini göstermiyor.  
**Güven:** yüksek

### R3 — SHAP’ın “havuz” çıktısı ile sadakatin “havuz” RMSE’si farklı nicelikler

**Önem:** Orta  
**Tür:** belgeleme  
**Kanıt:** `src/pecan_forecasting/explainability.py:426–435`, `src/pecan_forecasting/fidelity.py:46–51`, `scripts/explain_shap.py:102,133–140`, `scripts/fidelity.py:98–102`, `reports/tables/shap_importance.csv:2–8`, `reports/tables/fidelity.csv:15`.  
**Açıklama:** `_Q50Outputs`, tanımlandığı iki çıktıyı doğru seçiyor: ham q50’nin h=1 değeri ve dört ham q50’nin aritmetik ortalaması. Sadakat ise kuantilleri her ufukta sıralıyor ve dört ayrı tahmin hatasının karelerini havuzluyor. Bir girdinin iki ufka zıt etkileri, ortalama tahminde birbirini götürürken her iki ufkun karesel hatasını artırabilir. Ayrıca XAI-005’in **h=1** sütununda da permüte edilen grup, SHAP’ın **ufuk ortalaması** sıralamasından seçilmiş.  
**Etki:** XAI-005’in h=1 için verdiği **+0,928668 kW**, SHAP’ın h=1 ilk beşlisinin sadakat sonucu olarak aktarılamaz. CSV’de **h=1 SHAP ilk beşi ile VSN ilk beşi 5/5 aynı**. Kayıttaki 4/5, ufuk ortalaması SHAP sıralaması için doğru.  
**Öneri:** Tablo başlıklarında **“açıklanan çıktı: dört ham q50’nin ortalaması”** ve **“bozma ölçütü: sıralı q50’nin havuz RMSE’si”** ifadelerini kullanın. h=1 sonucuna hangi beşlinin permüte edildiğini ekleyin.  
**Güven:** yüksek

### R4 — Sadakat ölçütü karşılanıyor, fakat on çekim istatistiksel üstünlük kurmuyor

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** `src/pecan_forecasting/fidelity.py:40–43,54–63`, `scripts/fidelity.py:145–163`, `reports/tables/fidelity.csv:3–15,16–25`, `experiments/experiment_log.md:117–119,130`, ADR-013 §7a.  
**Açıklama:** Havuz ΔRMSE’si VSN için **0,697275**, SHAP için **0,693242**, rastgele ortalama **0,125367 kW**. Rastgele grupların ilk beşten eleman içerebilmesi, “45 girdiden rastgele beş seç” karşılaştırması için adil. On grubun altısı VSN, dördü SHAP ilk beşiyle kesişiyor. `lag_1` içeren iki rastgele grubun ortalama artışı **0,581374**, kalan sekizinin **0,011365 kW**. Bunlar grup sonuçları olduğundan `lag_1`’in tekil etkisi ayrıştırılamıyor.  
**Etki:** **0/10** aşım ve on grubun standart sapması, aynı beşliyi yeniden permüte etmenin belirsizliğini vermiyor. Değiştirilebilirlik varsayılsa bile tek yönlü, artı-bir düzeltmeli sıra karşılaştırmasının erişebileceği en küçük değer **1/11 ≈ 0,091**. İki açıklama kaynağı aynı on kontrolü kullandığı için sonuçlar iki bağımsız tekrar da oluşturmuyor. Kayıttaki “0,004 kW fark permütasyon gürültüsü içindedir” ifadesinde gürültünün büyüklüğü ölçülmemiş.  
**Öneri:** “Her iki beşli de önceden tanımlanan §7a ölçütünü karşıladı ve aynı on rastgele grubun tamamını aştı. Grup başına tek permütasyon kullanıldığından iki yöntemin farkına belirsizlik atanmadı.” Bu ifade için yeni model geçişi gerekmiyor.  
**Güven:** yüksek

### R5 — Panel permütasyonu zaman düzenini, hane kimliğini ve girdiler arası tutarlılığı birlikte bozuyor

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** `src/pecan_forecasting/fidelity.py:21–37`, `scripts/fidelity.py:129–135,155–163`, `scripts/explain_shap.py:88–96`, `reports/tables/fidelity.csv:3,15`, `tests/test_fidelity.py:21–41`.  
**Açıklama:** Her seçili sütun, pencerelerin okuduğu tekil panel satırları arasında bağımsız karıştırılıyor. Sütunun değer dağılımı korunuyor, fakat ardışıklık, haneye bağlılık ve diğer sütunlarla ilişkiler bozuluyor. Örneğin `solar_capacity_proxy` aynı hanenin penceresi içinde değişebilir, bağımsız karıştırılan `hour_sin` ve `hour_cos` tek bir saate karşılık gelmeyebilir. VSN sıralamasının val’de kurulup testte denenmesi dönemler arası bir kontrol sağlıyor. SHAP sıralamasının üretildiği 2.000 pencere ise sadakatin ölçüldüğü test kümesinin içinde.  
**Etki:** RMSE artışı, dondurulmuş modelin bu birleşik bozmaya duyarlılığını ölçüyor. Doğal panelde her girdinin fiziksel katkısı veya SHAP sıralamasının bağımsız bir dönemde doğrulanması çıkarılamaz. Model seçimi ya da yeniden eğitim sızıntısına ilişkin bir bulgu yok.  
**Öneri:** Tezde VSN sonucunu **“val sıralamasının test dönemindeki duyarlılık kontrolü”**, SHAP sonucunu **“test dönemi içi duyarlılık kontrolü”** diye adlandırın. Permütasyon testine iki sütunun aynı satır permütasyonunu paylaşmadığını sınayan sentetik bir örnek eklenebilir. Mevcut testler ortak permütasyon hatasını kaçırır.  
**Güven:** yüksek

### R6 — Her çapa saatinde en yüksek attention ağırlığı pencerenin eski ucunda

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** `reports/tables/attention_by_hour.csv` içindeki 24 saat satırı, `reports/tables/attention_profile.csv` k=88–95, `scripts/explain_attention.py:79–90`, `src/pecan_forecasting/models/tft.py:231–245`, `src/pecan_forecasting/models/hybrid.py:92–98`, `experiments/experiment_log.md:121–123`.  
**Açıklama:** Saatlik CSV’de **24 saatin her birinde** en büyük ortalama ağırlık **k=92 veya k=93**. Dolayısıyla çapa saati değişirken baskın tepe pencere içindeki konumunu koruyor. Çapraz bant ikincil bir örüntü olabilir. LSTM durumları geçmişi taşırken tüm pencerenin CNN özeti her konuma veriliyor ve son LSTM durumu attention’ı atlayan artık bağlantıdan da çıktıya ulaşıyor.  
**Etki:** Son sorguyu ve kafa ortalamasını almak mimariye uygun. Ancak ağırlık tek bir ham ölçümün etkisini vermiyor, kafa farklılıklarını gizliyor ve dört ufuk ortak son temsili kullanıyor. Kayıt, kenar etkisini açıkça belirtmekte haklı. “Model gece taban yüküne bakıyor” cümlesi ancak hipotez olarak savunulabilir.  
**Öneri:** “Val döneminde dört ufkun paylaştığı son sorgunun kafa ortalamalı profili, bütün çapa saatlerinde k=92–93’te tepe yaptı. Pencere başlangıcının etkisi ile günlük yük döngüsünün etkisi ayrıştırılmadı.”  
**Güven:** yüksek

### R7 — `cnn_local` seçim ağırlığının girdilere dağılımı mevcut SHAP çıktısından okunamaz

**Önem:** Orta  
**Tür:** belgeleme  
**Kanıt:** `reports/tables/vsn_importance.csv:4`, `src/pecan_forecasting/models/tft.py:127–135`, `src/pecan_forecasting/models/hybrid.py:92–98`, `src/pecan_forecasting/explainability.py:449–463`, `experiments/experiment_log.md:114–116`.  
**Açıklama:** `cnn_local = 0,052595`, VSN’nin CNN temsiline verdiği ortalama seçim ağırlığı. Girdi değiştiğinde hem doğrudan TFT yolu hem CNN yolu hem de seçim ağırlıkları değişebilir. SHAP tüm model üzerinden bu yolların birleşik etkisini kW olarak ölçüyor. XAI-001’deki “öznitelik düzeyindeki dağılımı SHAP ölçer” cümlesi, 0,052595’in girdilere paylaştırıldığı izlenimini veriyor.  
**Etki:** **3/46** sırası ve ilk beşten `cnn_local`’ın çıkarılması doğru. Bu sayıdan CNN’in tahminin yüzde 5,26’sını ürettiği veya hangi girdinin CNN üzerinden kaç kW katkıda bulunduğu çıkarılamaz.  
**Öneri:** “CNN temsiline verilen ortalama VSN ağırlığı 0,0526’dır. Girdi SHAP değerleri doğrudan yol ile CNN yolunun toplam etkisini içerir. Dala özgü katkılar ayrıştırılmamıştır.”  
**Güven:** yüksek

### R8 — Spearman sonucu yeniden üretiliyor; en büyük sıra farkları ve yuvarlama düzeltilmeli

**Önem:** Düşük  
**Tür:** belgeleme  
**Kanıt:** `scripts/explain_shap.py:140–157`, `reports/tables/shap_importance.csv` içindeki `rank` ve `vsn_rank`, `reports/tables/vsn_importance.csv` içindeki 45 `feature` satırı, `experiments/experiment_log.md:127`, ADR-013 §7b.  
**Açıklama:** İki CSV’den bağımsız sıralamada **ρ = 0,6654809**, SciPy p değeri **6,11×10⁻⁷**, h=1 için **ρ = 0,7447958**. Havuz ilk beşinin dört ortak girdisi `lag_1`, `hour_cos`, `hour_sin` ve `solar_normalized_lag_1`. Gerçek en büyük mutlak sıra farkları `temp_lag_24h` **24**, `lag_672` **23**, `month_sin` ve `has_refrigerator1` **22’şer**. Kayıtta örnek verilen `grid_1m_range_lag_1` farkı **5**.  
**Etki:** Betimsel uyum sonucu korunuyor. Kayıttaki **0,666**, tam değerin doğrudan üç ondalığa yuvarlanmasıyla elde edilmiyor. Ayrıca SHAP betiği VSN sırasını dosyadaki satır düzeninden yeniden veriyor. Mevcut CSV doğru sırada, fakat aynı tablo başka sırada kaydedilirse hesap sessizce değişir.  
**Öneri:** Tezde **ρ = 0,6655** ve yukarıdaki mutlak sıra farklarını kullanın. §7b için katsayı betimseldir. Betikte `vsn_rank` üretmeden önce kayıtlı `rank` kolonuna göre sıralamak dosya düzenine bağımlılığı kaldırır.  
**Güven:** yüksek

### R9 — Solar segmenti performans farkını gösteriyor, güneş üretiminin oynaklığını ölçmüyor

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** `scripts/segments.py:43–64`, `src/pecan_forecasting/segments.py:31–42`, `reports/tables/segments_test.csv:142–143,158–159,162–163,178–179`, `experiments/experiment_log.md:135–137`.  
**Açıklama:** h=1’de CNN-TFT eksi LightGBM RMSE farkı solarlı hanelerde **+0,017044**, solarsızlarda **−0,001917 kW**. Dört ufuk havuzlandığında farklar sırasıyla **+0,049729** ve **+0,014231 kW**. Kod 19 solarlı ve 6 solarsız haneyi sahipliğe göre grupluyor. Üretim oynaklığını ölçmüyor ve saat ile sahipliğin ortak etkisini ayırmıyor.  
**Etki:** EVAL-006’nın sayıları destekleniyor. “Güneş üretiminin oynaklığına işaret eder” yorumu mekanizmaya ilişkin bir hipotez olarak kalmalı. Solarsız gruptaki küçük CNN-TFT üstünlüğü yalnız h=1’de görülüyor.  
**Öneri:** “Model farkı solarlı hanelerde daha büyüktü. Bu farkın güneş üretimindeki değişkenlikten kaynaklanıp kaynaklanmadığı segment analiziyle sınanmadı.”  
**Güven:** yüksek

### Kontrol edilip doğru bulunanlar

- **VSN ortalaması:** Zaman ve pencere eksenleri doğru ortalanıyor. Son kısa batch kendi pencere sayısıyla ağırlıklandırılıyor. p10–p90, pencere başına zaman ortalamalarının dağılımı. `cnn_local` dahil CSV toplamı yuvarlama ile **1,000002**. Kanıt: `scripts/explain_vsn.py:91–112`, `tests/test_explainability.py:47–57`.
- **SHAP birimi:** Bir özellik için önce 96 adımdaki işaretli katkıları toplamak, sonra mutlak değer alıp pencereler üzerinden ortalamak **pencere düzeyindeki net katkının büyüklüğünü** verir. Zıt zaman katkıları birbirini götürebilir. Atıf bir fark olduğu için kW’a dönüşümde yalnız hedef ölçeğiyle çarpmak doğru. Kanıt: `src/pecan_forecasting/explainability.py:469–475`, `scripts/explain_shap.py:133–139`, `tests/test_explainability.py:140–147`.
- **Attention hesabı:** Son sorgu satırı, k ekseninin ters çevrilmesi ve Austin yerel **çapa** saatine göre gruplama tutarlı. CSV’den k=0–15 payı **0,181277**, k=88–95 payı **0,190993**. Eşit payı aşan **29** adım var. Kanıt: `scripts/explain_attention.py:81–95`, `reports/tables/attention_profile.csv`.
- **Segment hesabı:** Austin yerel **hedef** saati doğru kullanılıyor. Sentetik DST kontrolünde 4 Kasım’daki iki ayrı UTC anı, iki ayrı gözlem olarak yerel 01:30 ve `00–06` bandına geçti. `solar_owner` eşlemesi train kesiminden sonra kuruluyor ve hane içi sabitlik denetleniyor. Referans RMSE sıfırken beceri doğru biçimde `NaN`. Üç kırılımın her biri **737.340** satıra ulaşıyor. Hane tablosundan CNN-TFT üstünlüğü **h=1’de 4/25, havuzda 1/25** olarak doğrulandı. Kanıt: `scripts/segments.py:43–70`, `src/pecan_forecasting/segments.py:18–41`, `reports/tables/household_rmse_test.csv`.
- **Çalıştırma kapsamı:** Sadakat ve segment dosyalarındaki **10 test geçti**. `test_explainability.py`, Matplotlib salt-okunur ortamda önbellek oluşturamadığı için toplanamadı. Bu dosyanın kontrolleri koddan incelendi. Gerçek veri veya checkpoint açılmadı, dosya değiştirilmedi.