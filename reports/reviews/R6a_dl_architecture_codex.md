**Tezde modeli “TFT’den esinlenen, çok başlı dikkat kullanan CNN–LSTM hibriti” olarak adlandırın.** Model, Lim ve arkadaşlarının değişken seçimini, kapılı artık ağlarını ve kuantil tahminini uyguluyor. Ancak dört ufuk için ayrı decoder durumları üretmiyor ve makaledeki paylaşılan değer projeksiyonlu attention mekanizmasını kullanmıyor. `dec_out[:, -1]` üzerinden dört ufuk üretmek bu mimari için doğru. [Lim vd. (2021), §§4.1–4.6](https://arxiv.org/html/1912.09363#S4)

**Dondurulmuş DL-001’in checkpoint seçiminde, pinball formülünde veya hedef–ufuk hizalamasında hata bulmadım.** Doğrudan doğruladığım sayısal hata, eğitim günlüğündeki epoch kaybının hesaplanmasında. Seçim için kullanılan doğrulama kaybı bu hatadan etkilenmiyor. Aşağıdaki çalıştırmalar yalnız sentetik CPU tensörleriyle yapıldı. DL-001’e ait sayılar deney kaydı ve sonuç tablosundan alındı.

## Literatüre uygunluk

| Bileşen | Hüküm | DL-001’deki karşılığı |
|---|---|---|
| Değişken seçim ağı (VSN) | **basitleştirilmiş** | Her değişkenin ayrı gömmesi ve GRN’i var. Seçim GRN’i değişkenler üzerinde softmax üretiyor. Hibritte geçmiş pencere için tek VSN çalışıyor ve statik seçim bağlamı verilmiyor. `tft.py:103–135, 176–184, 222–229` |
| GRN | **aynı** | Çekirdek blok doğrusal dönüşüm, isteğe bağlı bağlam, ELU, ikinci doğrusal dönüşüm, dropout, GLU, artık bağlantı ve LayerNorm içeriyor. `tft.py:57–79` |
| GLU kapıları | **basitleştirilmiş** | GLU’nun kendisi doğru. Özgün TFT’nin LSTM ve attention çıkışlarındaki kapılı atlama bağlantılarının tümü uygulanmamış. `tft.py:25–35, 231–241` |
| Statik kovaryat kodlayıcıları | **yok** | Hane özellikleri normal girdi kanallarından geçiyor. VSN seçimi ve LSTM başlangıç durumları için ayrı statik bağlam vektörleri üretilmiyor. `tft.py:176–192, 228–232` |
| Statik zenginleştirme | **yok** | LSTM çıkışı doğrudan attention’a gidiyor. Arada statik bağlamla koşullandırılmış zenginleştirme GRN’i bulunmuyor. `tft.py:231–237` |
| LSTM encoder–decoder | **basitleştirilmiş** | Tek yönlü LSTM geçmiş pencereyi kodluyor. `decoder_grn` her zaman konumuna ayrı uygulanan bir GRN. Gelecek dört adım üzerinde çalışan bir decoder LSTM yok. `tft.py:186–192, 239–246` |
| Bilinen gelecek girdileri | **yok** | Özgün TFT’deki gibi h=1…4 için ayrı bir gelecek girdi dizisi alınmıyor. İlk hedef zamanına ait takvim ve hava bilgisi son girdi satırından erişilebilir. `sequences.py:158–162`, ADR-013 §2 |
| Yorumlanabilir çok başlı attention | **farklı** | Standart `nn.MultiheadAttention` başlara özgü değer projeksiyonları kullanıyor. Kaydedilen baş ortalaması, Lim vd.’nin ortak \(W_V\) üzerinden topladığı baş çıktılarından farklı bir nicelik. `tft.py:194–200, 234–237` |
| Kuantil çıktı katmanı | **farklı** | Özgün TFT, ufka özgü decoder durumuna kuantil başlığı uygular. Hibrit, tek son duruma `Linear(64, 12)` uygulayıp çıktıyı `[B, 4, 3]` biçimine getiriyor. `tft.py:205–206, 243–246` |

### R1 — Attention ağırlıkları dört ufka ayrı zaman açıklaması vermiyor

**Önem:** Yüksek  
**Tür:** belgeleme  
**Kanıt:** [tft.py:234](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/models/tft.py:234), `test_single_feature_attention_weights_recorded`, [Lim vd., §4.4](https://arxiv.org/html/1912.09363#S4.SS4)  
**Açıklama:** Kaydedilen matrisin iki zaman ekseni de 96 satırlık girdi penceresine ait. Tahmin başlığına yalnız son sorgunun temsili ulaşıyor. Dört ufuk farklı doğrusal çıktı katsayıları kullanıyor, ancak hepsi aynı attention sonucunu paylaşıyor.  
**Etki:** Son sorgu satırı ortak temsilin geçmişe nasıl dikkat verdiğini betimleyebilir. Ondan h=1 ve h=4 için ayrı gecikme önemleri ya da tahmine katkı yüzdeleri çıkarılamaz.  
**Öneri:** Tezde “Dört ufuk için ortak son temsilin, başlar üzerinden ortalanmış dikkat ağırlıklarını raporluyoruz” ifadesini kullanın.  
**Güven:** yüksek

### R2 — CNN pencere içinde nedensel değil, tahmin ise çapa sınırını koruyor

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** [cnn.py:73](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/models/cnn.py:73), [hybrid.py:92](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/models/hybrid.py:92), [sequences.py:158](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/sequences.py:158), aşağıdaki sentetik deney  
**Açıklama:** Çekirdek boyutu 5 olan CNN iki yana 2 konum padding uyguluyor. Bütün pencere zaman üzerinde ortalanıyor ve aynı CNN özeti 96 VSN konumuna yayılıyor. Attention maskesiz, ancak başlığa giden son sorgunun sağında bir girdi yok ve attention sonrasındaki GRN zaman konumlarını karıştırmıyor. Bu yüzden çapa tahmini için üçgensel maske gerekmiyor.  
**Etki:** Pencerenin başındaki bir VSN ağırlığı bile pencerenin sonundaki gözlemlere bağlı olabilir. Bu ağırlığı, geçmişte o anda çevrimiçi üretilebilecek bir seçim olarak yorumlamak hatalı olur.  
**Öneri:** “VSN ağırlıkları, tahmin anında tamamı erişilebilir olan 96 satırlık pencereye koşulludur.”  
**Güven:** yüksek

**Çalıştırılan nedensellik deneyi.** Varsayılan DL-001 mimarisini 45 öznitelik ve rastgele başlangıç ağırlıklarıyla, CPU’da `seed=42`, `eval()` ve `no_grad()` altında kullandım. Model 1.323.112 parametre ve `[1, 4, 3]` çıktı verdi. `a` son girdi satırıdır.

| Sentetik müdahale | Ölçülen sonuç |
|---|---|
| `a` sonrasındaki bütün özniteliklere 10, dört hedefe 20 ekledim. | Girdi penceresi aynı kaldı. **12 ham tahmindeki en büyük mutlak fark 0** oldu. |
| Pencere içindeki son dört satırın bütün özniteliklerine 3 ekledim. | Ham q50 değişimleri h=1…4 için **+0,12927 / −0,19514 / +0,07279 / −0,11306** oldu. İlk satırdaki VSN ağırlığının en büyük değişimi **0,0000371** idi. |
| Aynı LSTM çıktısında attention’ı maskeli ve maskesiz karşılaştırdım. | Attention çıktısının en büyük mutlak farkı ilk sorguda **0,02892**, tahminde kullanılan son sorguda **5,6 × 10⁻⁹** oldu. |

### R3 — Tahmin başlangıcında ilk hedef zamanının gerçekleşmiş hava bilgisi kullanılıyor

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** [ADR-013 §2](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/second_brain/second_brain/02_planlama/architecture_decisions.md:358), [sequences.py:3](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/sequences.py:3)  
**Açıklama:** Son ölçülen yük zamanı `t0`, son girdi satırı `a=t0+1`, ilk hedef de `y[a]`. Gecikmeli yük öznitelikleri bu hizalamayla geçmişte kalıyor. ADR-013, `a` anındaki gerçekleşmiş havayı “mükemmel hava tahmini” varsayımıyla erişilebilir kabul ediyor.  
**Etki:** Sentetik deney ve pencere kodu, `a` sonrasındaki satırların modele ulaşmadığını gösteriyor. Operasyonel başarı yorumu ise ilk 15 dakikanın hava bilgisine ilişkin varsayıma bağlı. Ayrıca LightGBM ile ortak olan bilgi kesim zamanı ve öznitelik tanımıdır. Hibrit 96 satır, LightGBM direct tek satır alır.  
**Öneri:** “Son yük ölçümü `t0` anındadır. Her iki model `t0+1` için gerçekleşmiş havayı kusursuz tahmin varsayımıyla kullanır.”  
**Güven:** yüksek

### R4 — Ham kuantiller kesişebiliyor ve sıralama nokta tahminini de değiştirebiliyor

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** [hybrid.py:129](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/models/hybrid.py:129), [metrics.py:161](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/metrics.py:161), [EVAL-001 havuz satırı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/dl_metrics.csv:6), [EVAL-003 havuz satırı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/dl_metrics.csv:11)  
**Açıklama:** Eğitim ve erken durdurma ham q10/q50/q90 kanallarını kullanıyor. Son değerlendirme, her örnek ve ufukta üç değeri sıralıyor. Sentetik `y=0`, ham `(2, −1, 3)` örneğinde raporlanan q50 **−1’den 2’ye** geçti. Üç kuantil üzerindeki ortalama pinball **0,86667’den 0,46667’ye** düştüğü halde q50 mutlak hatası **1’den 2’ye** çıktı.  
**Etki:** Sıralama toplam pinball’ı artırmaz, ancak q50 RMSE/MAE, kapsama, genişlik ve tek tek kuantil kayıpları değişebilir. DL-001’de fark küçük. Havuz RMSE doğrulamada ham **1,030651** ve sıralı **1,030648 kW**, testte ham **0,710740** ve sıralı **0,710737 kW**.  
**Öneri:** Mevcut raporlama kararını tezde koruyun. Ham kesişme oranını paydasıyla verin: doğrulamada **512 / 430.132 (%0,1190)**, testte **49 / 737.344 (%0,00665)** örnek–ufuk çifti. Nokta ve aralık metriklerini “sıralama sonrası” olarak etiketleyin.  
**Güven:** yüksek

### R5 — Eğitim kaybında tek örnekli son batch, tam batch ile aynı ağırlığı alıyor

**Önem:** Düşük  
**Tür:** hata  
**Kanıt:** [trainer.py:232](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/trainer.py:232), [train_hybrid.py:205](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/train_hybrid.py:205), [DL-001 eğitim kaydı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:69)  
**Açıklama:** `train_epoch`, her batch’in skaler ortalamasını alıp bunları eşit ağırlıkla ortalıyor. DL-001’in 552.961 penceresi, 256’lık **2.160 tam batch ve tek pencereli bir son batch** oluşturuyor. Sabit tahminli üç örneği `2+1` böldüğüm sentetik kontrolde kod **1,5** döndürdü, örnek başına ortalama **1,0** idi.  
**Etki:** Günlükteki `0,1123 → 0,0907` dizisi batch ortalamalarını gösteriyor. Doğrulamada bütün tahminler birleştirilerek kayıp hesaplandığı için bu toplama hatası epoch 5 seçimine ve EVAL sonuçlarına taşınmıyor.  
**Öneri:** Eğitim eğrisini “batch kayıplarının ortalaması” olarak etiketleyin.  
**Güven:** yüksek

### R6 — Çıkarım betiği eğitimdeki medyan doldurmayı bütünüyle doğrulamıyor

**Önem:** Düşük  
**Tür:** hata  
**Kanıt:** [train_hybrid.py:147](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/train_hybrid.py:147), [evaluate_hybrid.py:80](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_hybrid.py:80), [evaluate_hybrid.py:173](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_hybrid.py:173)  
**Açıklama:** Eğitim `imputer` nesnesini kaydediyor. Çıkarım paneli yeniden hazırlıyor ve sütun adları ile scaler ortalama ve ölçeklerini karşılaştırıyor. Sentetik iki eğitim panelinde bu değerleri aynı tutup doldurma medyanını **+1’den −1’e** değiştirdim. Kontrol geçti ve aynı eksik doğrulama girdisi **+0,7071** yerine **−0,7071** oldu.  
**Etki:** Kontrolün geçmesi ön işlemenin bütünüyle aynı olduğunu kanıtlamıyor. EVAL-001’de ham q50 RMSE ve kesişmenin eğitim doğrulamasıyla eşleşmesi, kayıtlı koşu lehine ayrıca kanıt sağlıyor.  
**Öneri:** Tezde doğrulanan unsurları “sütun sırası, scaler istatistikleri ve doğrulama metriklerinin yeniden elde edilmesi” olarak belirtin.  
**Güven:** yüksek

### R7 — Mevsim sütunlarının şeması train filtresinden önce kuruluyor

**Önem:** Düşük  
**Tür:** sınırlılık  
**Kanıt:** [sequences.py:59](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/sequences.py:59), `test_scalers_fit_on_train_only`  
**Açıklama:** `get_dummies`, train filtresinden önce tüm panelin `season` sütununa uygulanıyor. Metin türünde mevsim içeren sentetik panelde yalnız train ile `season_summer` üretildi. İlk doğrulama satırı eklendiğinde `season_fall` da modelin girdi şemasına girdi.  
**Etki:** Medyanlar ve ölçekler gerçekten train’e fit ediliyor. Mevsim takvimden önceden bilinebildiği için bu bulgu gelecekteki yükün görülmesine kanıt oluşturmuyor. Kategoriler baştan sabit verilmişse sütun kümesi de değişmez.  
**Öneri:** “Doldurucu ve sayısal scaler’lar train’e fit edildi, mevsim gösterimi takvim kategorilerinden oluşturuldu” ifadesini kullanın.  
**Güven:** yüksek

### R8 — Tek seferlik test koruması kısa test değerlendirmelerini kayda almıyor

**Önem:** Düşük  
**Tür:** hata  
**Kanıt:** [evaluate_hybrid.py:68](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_hybrid.py:68), [evaluate_hybrid.py:197](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_hybrid.py:197), [EVAL-003 kaydı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:87)  
**Açıklama:** Betik önce çıktı CSV’sinde test satırı arıyor. `--split test --confirm-test --max-batches N` yolunda kısmi test metriklerini hesaplayıp ekrana basıyor ve CSV’ye satır yazmadan dönüyor. Böylece ilk tam değerlendirmeden önceki kısmi bir bakış bu kontrolde görünmez.  
**Etki:** EVAL-003 kaydı tek tam koşu bildiriyor. İncelenen kayıtta önceki bir kısmi test koşusuna ilişkin kanıt yok. Sınırlı olan, betiğin tek kullanımı tek başına garanti etme gücü.  
**Öneri:** Tek seferlik değerlendirme iddiasını deney kaydı ve test öncesi dondurma kararına dayandırın.  
**Güven:** yüksek

### R9 — Mevcut testler ters kuantil sırasını veya kopmuş CNN gradyan yolunu kaçırabilir

**Önem:** Düşük  
**Tür:** sınırlılık  
**Kanıt:** [test_model_shapes.py:44](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/tests/test_model_shapes.py:44), [test_model_shapes.py:213](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/tests/test_model_shapes.py:213), [test_train_loop.py:134](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/tests/test_train_loop.py:134)  
**Açıklama:** Bilinen pinball değeri testinde üç tahmin de sıfır ve bütün hatalar `+1`. Bu nedenle q10 ile q90 yer değiştirse de beklenen ortalama yine `0,5`. Hibritin geri yayılım testi herhangi bir parametrede sıfırdan farklı gradyanı yeterli sayıyor. Devam testi de önceden verilmiş kayıp dizisinde erken durdurma kararlarını karşılaştırıyor.  
**Etki:** Testler boyutun ötesine geçiyor, ancak tek başlarına CNN dalının öğrenmeye katıldığını, iki işaret için kuantil kanal sırasını veya kesintiden sonra tüm eğitim yolunun birebir tekrarlandığını göstermiyor. Çapa sonrası müdahale ve tek batch ezberleme deneyleri bu denetimde ayrıca çalıştırıldı.  
**Öneri:** Tezde otomatik test kapsamını, bu oturumdaki davranış deneylerinden ayrı belirtin.  
**Güven:** yüksek

## Kontrol edilen ve doğru bulunanlar

- **VSN ve CNN birleşimi.** Her ham öznitelik ayrı `Linear(1,64)` ile gömülüyor. CNN’in 128 boyutlu özeti 64’e izdüşürülüp 46. değişken olarak ekleniyor. Softmax her örnek ve zaman için 46 değişken üzerinde, ağırlıklı toplam aynı eksende. Sentetik ölçümde ağırlık toplamının 1’den en büyük sapması **1,79 × 10⁻⁷**. LSTM girdisi `[B,96,64]`. Bu akış ADR-004’ün güncel kararıyla uyumlu. CNN’de Conv–BatchNorm–ReLU–Dropout, GRN’de GLU öncesi dropout ve artık toplamdan sonra LayerNorm, iki katmanlı LSTM’de katmanlar arası dropout tutarlı. [ADR-004 uygulama notu](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/second_brain/second_brain/02_planlama/architecture_decisions.md:81)
- **Hedefler, kuantil kaybı ve birimler.** `X` son satır olarak `a`yı, `y` ise `a…a+3` hedeflerini alıyor. Eğitim `e=y−ŷ` için `max(qe,(q−1)e)` değerini örnek, ufuk ve kuantil üzerinde ortalıyor. Kanal sırası `[0.1, 0.5, 0.9]`. Makalenin kuantiller üzerinden toplamına göre yalnız sabit `1/3` çarpanı var. Hedef train istatistikleriyle standardize ediliyor. RMSE ve MAE öncesi hem hedef hem tahmin kW’a geri çevriliyor. [Kayıp](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/models/hybrid.py:129) · [Ters ölçekleme](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_hybrid.py:123)
- **Eğitim ve model seçimi.** DL-001, Adam ve sabit `lr=0,001` kullanıyor. Scheduler ve weight decay yok. Gradyan normu `backward()` sonrasında ve optimizer adımından önce **1,0** ile kırpılıyor. Doğrulama ve son çıkarım `eval()` ve `no_grad()` ile çalışıyor. Yalnız tamamlanan epoch’ların **ham, ölçekli doğrulama pinball kaybı** `best.pt` seçimine giriyor. Sıfır tabanlı epoch **5** en düşük kaybı verdi (**0,1201**). Epoch 6–8 iyileşmeyince eğitim durdu. En düşük ham q50 RMSE’nin epoch **4**’te olması (**1,0104 kW**) seçim kuralıyla tutarlı. [Eğitim adımı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/trainer.py:223) · [Checkpoint seçimi](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/train_hybrid.py:224) · [DL-001 kaydı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:69)
- **Seed ve determinizm.** Python, NumPy ve Torch seed’leri atanıyor. CuDNN için `deterministic=True`, `benchmark=False` kullanılıyor. Eğitim pencereleri `seed+epoch` ile karıştırılıyor. Bunlar kayıtlı tekrarlanabilirlik önlemleri. `PYTHONHASHSEED` süreç başladıktan sonra atanıyor, tüm Torch işlemleri için deterministik algoritma zorlanmıyor ve seed testi yalnız CPU rastgele sayılarını karşılaştırıyor. DL-001 için savunulabilir ifade **“seed 42 ve belirtilen CuDNN ayarlarıyla tek koşu”**. [Seed ayarları](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/trainer.py:28) · [PyTorch tekrarlanabilirlik belgesi](https://docs.pytorch.org/docs/2.15/notes/randomness.html)
- **Tek batch’e aşırı uyum.** Gerçek `train_epoch` ve `evaluate` fonksiyonlarıyla sekiz farklı sentetik pencere ve dört ufuklu rastgele hedefler kullandım. Küçültülmüş hibritte `lookback=16`, `d_model=16`, dropout `0,1`, Adam `lr=0,001` idi. Aynı batch’in `eval()` modundaki ham pinball kaybı başlangıçta **0,44337**, 100. adımda **0,09985**, 200. adımda **0,03426**, 400. adımda **0,01181** oldu. Bu sonuç ileri geçiş, kayıp, geri yayılım ve optimizer’ın birlikte öğrenebildiğini gösteriyor.
- **Test kapsamı.** İstenen dört dosyada **58 test geçti**. Salt okunur çalışma gereği geçici checkpoint yazan **3 testi** kaynak kodundan inceledim. Geçen testler arasında VSN ağırlık toplamı, GRN bağlamına duyarlılık, NaN kaybında durma, RMSE ters ölçeklemesi, erken durdurma sayacı, hane ve zaman boşluğu sınırları ile hedeflerin aynı veri bölümünde kalması bulunuyor.