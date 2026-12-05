# Denetim R6a — CNN-TFT mimarisi ve eğitim döngüsü

AGENTS.md kurallarına uy. Bu oturumda YALNIZ derin öğrenme modelinin uygulamasını denetle.
Model dondurulmuş (DL-001): bulgular yeniden eğitim önerisi değil; hata ya da tezde yazılacak sınırlılık/adlandırma olarak raporlanır.
Sentetik tensörle Python çalıştırarak sınayabilirsin (dosya yazmadan, ör. `.venv/bin/python - <<'PY' ... PY`). Gerçek veri ve checkpoint yükleme.

Okunacaklar: `src/pecan_forecasting/models/{hybrid,tft,cnn}.py`, `src/pecan_forecasting/{trainer,sequences}.py`,
`scripts/{train_hybrid,evaluate_hybrid}.py`, `tests/{test_model_shapes,test_train_loop,test_trainer,test_sequences}.py`,
ADR-004 ve ADR-013 (architecture_decisions.md), `experiments/experiment_log.md` içindeki DL-001 / EVAL-001 / EVAL-003 kayıtları.

Sorular:
1. **Literatüre uygunluk:** Lim ve ark. (2021) Temporal Fusion Transformer'ın bileşenleri — değişken seçim ağı (VSN), GRN ve GLU kapıları, statik kovaryat kodlayıcıları ve zenginleştirme, LSTM encoder–decoder, bilinen gelecek girdiler, yorumlanabilir çok başlı attention (başlar arası paylaşılan V), kuantil çıktı katmanı — her biri için tablo ver: "aynı / basitleştirilmiş / farklı / yok". Sonuçta tezde "TFT" mi yoksa "TFT'den esinlenen" mi denmeli, gerekçesiyle söyle.
2. **Nedensellik:** Model, çapa sonrası (gelecek) bir bilgiyi görebiliyor mu? CNN padding'i nedensel mi; attention maskesi var mı ve gerekiyor mu; tahmin neden yalnız `dec_out[:, -1]`'den alınıyor, bu H=4 çıktı için doğru mu? Sentetik girdinin son adımlarını bozup çıktının nasıl değiştiğini ÇALIŞTIRARAK göster.
3. **Kuantil kaybı:** Pinball loss formülü, kuantil sırası ve ölçek (scaled hedef) doğru mu? Kuantillerin eğitim sonrası sıralanması (`sort_quantiles`) neyi değiştiriyor; kuantil kesişmesi raporlanmalı mı?
4. **VSN ve CNN birleşimi:** VSN softmax ağırlıkları doğru eksende mi; CNN çıktısının VSN'e/LSTM'e bağlanışı ADR-004 ile tutarlı mı? Boyutlar ve dropout/normalizasyon yerleşimi mantıklı mı?
5. **Eğitim döngüsü:** seed ve CuDNN determinizmi, optimizer/scheduler, gradyan kırpma, erken durdurma ölçütü (val kuantil kaybı), en iyi checkpoint seçimi, `model.eval()`/`no_grad` kullanımı doğru mu? Küçük bir sentetik batch'e aşırı uyum (overfit) sınaması yap.
6. **Testler:** `test_model_shapes.py` ve eğitim testleri yalnız boyut mu sınıyor; davranışsal (nedensellik, kayıp) güvence var mı?

Raporu AGENTS.md biçiminde, son mesaj olarak ver. Literatüre uygunluk tablosunu ayrıca ekle.
