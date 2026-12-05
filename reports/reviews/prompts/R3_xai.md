# Denetim R3 — Açıklanabilirlik: sadakat, SHAP, attention, VSN, segment

AGENTS.md kurallarına uy. Bu oturumda YALNIZ açıklanabilirlik ve segment alanını denetle.

Okunacaklar: `src/pecan_forecasting/{explainability,fidelity,segments}.py`, `src/pecan_forecasting/models/{hybrid,tft,cnn}.py`,
`scripts/{fidelity,explain_vsn,explain_attention,explain_shap,explain_shap_local,segments}.py`,
`tests/{test_fidelity,test_explainability,test_segments}.py`, ADR-005 ve ADR-013 §6–7 (architecture_decisions.md),
`reports/tables/{fidelity,shap_importance,shap_local_examples,vsn_importance,attention_profile,attention_by_hour,segments_test,household_rmse_test}.csv`,
`experiments/experiment_log.md` içindeki XAI-001…XAI-006 ve EVAL-006 kayıtları.

Sorular:
1. Sadakat testi: panel çapında sütun permütasyonu neyi bozuyor (zaman yapısı, hane yapısı)? Top-5 ile rastgele 5'li kıyası adil mi (rastgele gruplar top-5'i içerebiliyor; tek permütasyon/çekim; 10 çekim)? "Geçti" kararı istatistiksel olarak ne kadar güçlü?
2. VSN önemi: batch ve zaman üzerinden ortalama, CNN payının ele alınışı doğru mu? Val'de hesaplanıp test sadakatiyle sınanması tutarlı mı?
3. SHAP: GradientExplainer sarmalayıcısı (`_Q50Outputs`) doğru çıktıyı mı açıklıyor? Zaman üzerinden toplayıp mutlak değer alma ve kW'a çevirme doğru mu? Tamlık (completeness) kontrolü ve 0,12 kW yerel açık nasıl yorumlanmalı? 200 train arka planı yeterli/uygun mu?
4. Attention: yalnız son sorgu satırı ve kafa ortalaması kullanılıyor; pencere ucundaki tepe kenar etkisi olabilir mi? Yorumlar kayıtta aşırı iddialı mı?
5. Segmentler: Austin yerel saati, DST, `solar_owner`'ın train satırlarından alınması, beceri skorunda referans RMSE=0 durumu doğru mu?
6. Spearman ρ (SHAP vs VSN) hesabı ve top-5 örtüşmesi tablolarla tutarlı mı?
7. Testler gerçek hataları yakalayacak kadar güçlü mü?

Önceki denetimlerden bilinenler (yeniden raporlama; üzerine inşa et ve tezde nasıl yazılacağını öner):
- R6a: attention ufuk başına değil; dört ufuk ortak son temsili paylaşıyor. Attention yorumları buna göre sınırlanmalı mı?
- R4-R6: "tamlık" 0,992 yalnız korelasyon (`tests/test_explainability.py` `corr > 0.9`); yerel örneklerde base+ΣSHAP−tahmin ≈ ±0,12 kW. Bu sapma örnekleme gürültüsü mü, yöntem kaynaklı mı (ham q50 vs sıralı kuantil medyanı, arka plan boyutu)?
- R4-R7: sadakatte her top-5 için tek permütasyon; SHAP sıralaması test alt örneğinden üretilip test sadakatiyle sınanıyor; kayıttaki "en büyük ayrışmalar" listesi gerçek en büyükler değil. Yeniden eğitim gerektirmeyen en ucuz düzeltme ne?

Raporu AGENTS.md biçiminde, son mesaj olarak ver.
