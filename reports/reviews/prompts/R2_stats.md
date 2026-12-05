# Denetim R2 — DM / HLN / Holm istatistiği

AGENTS.md kurallarına uy. Bu oturumda YALNIZ istatistiksel karşılaştırma alanını denetle.

Okunacaklar: `src/pecan_forecasting/metrics.py`, `scripts/{dm_tests,dm_boosting,evaluate_baselines,evaluate_hybrid}.py`,
`tests/{test_dm_tests,test_metrics}.py`, ADR-013 §5 (architecture_decisions.md), `reports/tables/{dm_tests,model_benchmark,horizon_benchmark}.csv`,
`experiments/experiment_log.md` içindeki EVAL-005 ve EVAL-007 kayıtları.

Sorular:
1. DM istatistiği: kayıp farkı yönü, ortalama, uzun dönem varyans (HAC/Newey-West ya da dikdörtgen çekirdek, gecikme h−1) doğru mu? Varyans negatif çıkarsa ne oluyor?
2. HLN düzeltmesi formülü ve t_{n−1} kullanımı Harvey, Leybourne & Newbold (1997) ile uyumlu mu?
3. Zaman damgası başına ortalama alma (25 hane) doğru mu; zaman damgaları modeller arasında hizalı mı; eksik zaman damgası nasıl ele alınıyor? Günlük toplulaştırma kontrolü mantıklı mı?
4. h=1 dışındaki ufuklarda ve 15 dk'lık otokorelasyonlu seride HAC gecikmesi h−1 yeterli mi? Değilse sonuç değişir mi (sınırlılık olarak değerlendir)?
5. Holm: p-değerleri doğru sıralanıp düzeltilmiş mi, monotonluk korunmuş mu? Aileler (families) nasıl tanımlanmış, savunulabilir mi?
6. İki yönlü / tek yönlü test seçimi ve "anlamlı daha kötü" yorumunun işareti doğru mu?
7. `dm_tests.csv`'deki sayılar kodla yeniden üretilebilir mi? Kayıttaki yorumlar (LGB ≈ CatBoost p_holm 0,73; XGB anlamlı kötü; CNN-TFT vs LGB) tabloyla tutarlı mı?

Raporu AGENTS.md biçiminde, son mesaj olarak ver.
