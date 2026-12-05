# Denetim R6b — ML baseline modelleri (LightGBM, XGBoost, CatBoost, Random Forest, naive)

AGENTS.md kurallarına uy. Bu oturumda YALNIZ ML ve naive baseline'ların uygulamasını denetle.
Kayıtlı modeller `checkpoints/` altında (lgb_B.pkl, xgb_B.ubj, catboost_B.cbm, lgb_direct_h*.pkl); bunları açmana gerek yok, kod ve kayıt üzerinden çalış.

Okunacaklar: `scripts/{train_baseline,reproduce_baseline,evaluate_baselines}.py`, `src/pecan_forecasting/{multihorizon,metrics,data,features}.py`,
`tests/{test_multihorizon,test_metrics,test_feature_engineering}.py`, `checkpoints/reproducibility.md`,
ADR-011 ve ADR-013 (architecture_decisions.md), `reports/tables/{model_benchmark,horizon_benchmark}.csv`,
`experiments/experiment_log.md` içindeki BASE-0xx ve EVAL-002/004/007 kayıtları.

Sorular:
1. **Model kurulumu:** Her model için amaç fonksiyonu (L2?), hiperparametreler, erken durdurma kümesi ve ölçütü, `best_iteration` kullanımı, kategorik değişkenlerin ele alınışı (özellikle `dataid`/hane kimliği) doğru ve tutarlı mı?
2. **Adalet:** Ağaç modelleri ve CNN-TFT aynı öznitelik setini (B_tight) ve karşılaştırılabilir ayar emeğini aldı mı? Bir model ayarlanmış, diğeri varsayılan mı? Bu karşılaştırmayı nasıl etkiler?
3. **Naive baseline'lar:** persistence (y_{t-1}) ve seasonal naive (lag 96) tanımları ufuk h için doğru mu (h adım ileri persistence son gözlenen değeri mi kullanıyor)?
4. **Çok ufuklu LightGBM (direct):** her h için hedef kaydırma ve öznitelik zamanı doğru mu; CNN-TFT ile aynı bilgi kümesi mi?
5. **Yeniden üretilebilirlik:** `reproduce_baseline.py` kayıtlı RMSE'leri gerçekten yeniden üretiyor mu (tolerans ne)? İlk XGBoost / CatBoost / RF eğitimlerinin ayarları hangi dosyada; kodla doğrulanabilir mi, değilse bu nasıl yazılmalı?
6. **Random Forest:** Kayıtta varsa nasıl eğitildi ve neden ana karşılaştırmada yok?

Raporu AGENTS.md biçiminde, son mesaj olarak ver.
