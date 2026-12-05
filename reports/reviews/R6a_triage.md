# R6a triyaj — CNN-TFT mimarisi ve eğitim döngüsü (Codex gpt-6.2-astra xhigh, 2026-12-05)

Ham rapor: `R6a_dl_architecture_codex.md`. Doğrulama: `tft.py` 194–200 ve 231–246, `cnn.py` 68–80, `trainer.py` 222–240, `sequences.py` 55–62, `evaluate_hybrid.py` 58–80 ve 165–202 Claude tarafından okundu.
Genel sonuç: **gelecek sızıntısı yok.** Çapa sonrası girdiler bozulunca 12 ham tahminin en büyük farkı 0 (sentetik, çalıştırılarak). Checkpoint seçimi, pinball formülü, hedef–ufuk hizası ve kW'a ters ölçekleme doğru. Tek batch'e aşırı uyum geçti (0,443 → 0,012). **Hiçbir raporlanan sayı değişmiyor; yeniden eğitim gerekmiyor.**

**Adlandırma kararı:** Tezde "TFT" değil, **"TFT'den esinlenen, çok başlı dikkat kullanan CNN–LSTM hibriti"**. Gerekçe (literatür tablosu, ham raporda): statik kodlayıcı, statik zenginleştirme ve bilinen-gelecek girdi dizisi yok; decoder LSTM yok; attention standart `nn.MultiheadAttention` (paylaşılan V yok); kuantil başlığı tek son durumdan. GRN aynı; VSN ve GLU basitleştirilmiş.

| Bulgu | Sınıf | Doğrulama | Eylem |
|---|---|---|---|
| R1 Attention ağırlıkları ufuk başına açıklama vermiyor | ⚠️ belgeleme | `tft.py:234,243–246`: dört ufuk tek `dec_out[:, -1]` temsilini paylaşıyor; ağırlıklar 96×96 girdi penceresine ait. | R3 (XAI) turunda ve tezde: "dört ufuk için ortak son temsilin baş-ortalamalı dikkat ağırlıkları". |
| R2 CNN pencere içinde nedensel değil (simetrik padding) | ⚠️ sınırlılık | `cnn.py:77` `padding=kernel_size//2`. Çapa sınırı korunuyor (sentetik fark 0); maske tahmin için gereksiz (son sorguda fark 5,6e-9). | Tezde: "VSN ağırlıkları, tahmin anında tamamı erişilebilir 96 satırlık pencereye koşulludur." |
| R3 `t0+1` gerçekleşmiş hava kullanılıyor | ⚠️ sınırlılık | ADR-013 §2 ile uyumlu (mükemmel hava tahmini varsayımı); LightGBM için de aynı (R6b). | Yöntemde Codex'in önerdiği cümle. |
| R4 Ham kuantil kesişmesi; sıralama q50'yi değiştirebilir | ⚠️ sınırlılık | DL-001'de etki ≈3e-6 kW RMSE. Kesişme: val 512/430.132 (%0,119), test 49/737.344 (%0,0067). | Tezde kesişme oranı paydasıyla; nokta ve aralık metrikleri "sıralama sonrası" etiketli. R7'de çapraz kontrol. |
| R5 Epoch eğitim kaybı batch ağırlıksız ortalama | ✅ gerçek (yalnız log) | `trainer.py:238` `np.mean(losses)`; 2.160 tam batch + 1 tek pencereli batch. Seçim val kaybıyla yapıldığı için etki yok. | Tezde eğri "batch kayıplarının ortalaması" diye etiketlenir. Model donuk; kod düzeltmesi isteğe bağlı (Tur 4'te not). |
| R6 `check_preprocess` imputer medyanlarını sınamıyor | ✅ gerçek (gizli) | `evaluate_hybrid.py:80`: sütun + scaler istatistikleri; imputer yok. EVAL-001 metrik eşleşmesi kayıtlı koşuyu destekliyor. | **Zaten Tur 4 listesinde** (bekleyen 5'ten biri). Tezde doğrulanan unsurlar açıkça sayılır. |
| R7 `season` dummies train filtresinden önce | ⚠️ sınırlılık | `sequences.py:60–61`. Mevsim takvimden bilinir; sızıntı değil. | Tezde: "doldurucu ve scaler train'e fit; mevsim gösterimi takvim kategorilerinden." R6b R8 ile aynı kök (reproducibility.md notu). |
| R8 `--max-batches` ile kısmi test değerlendirmesi kayda geçmiyor | ✅ gerçek (zayıf koruma) | `evaluate_hybrid.py:68–73, 201–202`: test + `--max-batches` CSV yazmadan döner. Kayıtta kısmi test bakışı kanıtı yok. | Kod (Tur 4): test split'inde `--max-batches` reddedilir. Tezde tek kullanım iddiası kayıt + dondurma kararına dayanır. |
| R9 Testler kuantil sırası ve CNN gradyan yolunu kaçırabilir | ⚠️ sınırlılık | `test_model_shapes.py:44,213`. | Tez: otomatik test kapsamı ile denetimdeki davranış deneyleri ayrı yazılır. Tur 4'te isteğe bağlı: asimetrik pinball testi + CNN parametre gradyan testi. |

Doğru bulunanlar (Codex): VSN softmax ekseni (sapma 1,8e-7) ve CNN'in 46. değişken olarak birleşimi ADR-004 ile uyumlu; pinball formülü ve kanal sırası; kW ters ölçekleme; Adam lr=1e-3, gradyan kırpma 1,0 doğru yerde; `eval()`/`no_grad()`; `best.pt` val pinball ile epoch 5 (epoch 4'ün en iyi RMSE olması kurala uygun); seed + CuDNN ayarları ("seed 42 ve belirtilen CuDNN ayarlarıyla tek koşu" ifadesi savunulabilir); 58 test geçti.

Tur 4 kod listesine eklenecek: R8 test + `--max-batches` reddi; isteğe bağlı R5 ağırlıklı epoch kaybı, R9 iki davranış testi.
