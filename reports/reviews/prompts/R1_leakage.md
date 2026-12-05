# Denetim R1 — Sızıntı, split ve ölçekleme

AGENTS.md kurallarına uy. Bu oturumda YALNIZ sızıntı/split/ölçekleme alanını denetle.

Okunacaklar: `src/pecan_forecasting/{data,features,sequences,multihorizon,trainer}.py`,
`scripts/{reproduce_baseline,train_baseline,train_hybrid,evaluate_hybrid,evaluate_baselines}.py`,
`tests/{test_leakage_guards,test_sequences,test_feature_engineering,test_multihorizon,test_evaluate_hybrid}.py`,
ADR-009, ADR-011, ADR-013 (architecture_decisions.md), `reports/tables/{model_benchmark,horizon_benchmark,eda_feature_catalog}.csv`.

Sorular (her birine açıkça yanıt ver):
1. Split sınırları pencerenin çapasına mı, hedef ufkunun son adımına mı uygulanıyor? h=1..4 hedefleri train/val/test sınırını aşıyor mu? Lookback penceresi önceki bölümden satır okuyor mu, okuyorsa bu sızıntı mı yoksa meşru geçmiş mi?
2. Öznitelik ve hedef scaler'ları yalnız train satırlarına mı fit ediliyor? CNN-TFT ve ağaç modelleri için ayrı ayrı kontrol et.
3. Lag/rolling öznitelikleri hane içinde mi hesaplanıyor; ileriye bakan (shift yönü, center=True, hane sınırını aşan) bir hesap var mı?
4. B_tight setinde, hedefle aynı anda ölçülen (`grid`, `solar` ya da bunlardan türeyen eşzamanlı) bir değişken kalmış mı? `solar_capacity_proxy`, `solar_owner`, `solar_normalized_*` gibi türetilmiş özniteliklerin tüm yıl verisinden (test dahil) hesaplanıp hesaplanmadığına özellikle bak.
5. Model seçimi / erken durdurma / eşik seçimi yalnız val ile mi yapılmış; test herhangi bir karar için kullanılmış mı?
6. Ağaç baseline'ları ile CNN-TFT aynı test satırları üzerinde mi değerlendiriliyor (ortak küme)?
7. `test_leakage_guards.py` testleri bu iddiaları gerçekten sınıyor mu, yoksa boş geçebilir mi?

Raporu AGENTS.md biçiminde, son mesaj olarak ver.
