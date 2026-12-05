# Denetim R4 — Kayıt ↔ kod ↔ tablo tutarlılığı ve tekrarlanabilirlik

AGENTS.md kurallarına uy. Bu oturumda YALNIZ raporlanan sayıların ve iddiaların dayanağını denetle.

Okunacaklar: `experiments/experiment_log.md` (tamamı), `reports/tables/*.csv`, `checkpoints/reproducibility.md`,
`scripts/*.py` (gerektiği kadar), `tests/` (gerektiği kadar), ADR-011 ve ADR-013 (architecture_decisions.md), `README.md`.

Görevler:
1. experiment_log'daki her nihai sayıyı (RMSE, MAE, skill, p-değeri, ρ, Δ, sayılar) ilgili CSV satırıyla eşleştir. Eşleşmeyen, yuvarlaması tutarsız ya da tabloda karşılığı olmayan sayıları listele.
2. Kayıttaki nitel iddiaları ("geçti", "ayırt edilemez", "anlamlı daha kötü", "açık 06–18'de") tablolar destekliyor mu?
3. Çıta tanımı (LightGBM 0.5051, BASE-018) ile CNN-TFT kıyasının aynı küme, aynı hedef, aynı ölçek (kW) üzerinde olduğunu doğrula.
4. Tekrarlanabilirlik: seed'ler, deterministik ayarlar, dondurulmuş model hash kontrolü (`FROZEN_SHA256`), ortam bilgileri kayıtta var mı?
5. Testlerin bu iddiaları gerçekten koruyup korumadığına bak; `.venv/bin/python -m pytest -q` koş ve sonucu bildir.
6. README ve kayıt arasında çelişen ya da eskimiş ifade var mı (ör. eski hedef, eski çıta 0.361)?

Raporu AGENTS.md biçiminde, son mesaj olarak ver.
