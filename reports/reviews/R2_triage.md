# R2 triyaj — DM / HLN / Holm (Codex gpt-6.2-astra xhigh, 2026-12-05)

Ham rapor: `R2_stats_codex.md`. Doğrulama: `src/pecan_forecasting/metrics.py` 303–392 Claude tarafından okundu.
Genel sonuç: yayımlanan 19 DM satırı Codex tarafından yeniden üretildi (bağıl fark ≤ 3,5e-16); **hiçbir raporlanan sayı ya da karar değişmiyor.**

| Bulgu | Sınıf | Doğrulama | Eylem |
|---|---|---|---|
| R1 negatif varyans → ±∞, p=0 | ✅ gerçek (gizli) | `metrics.py:317–320`: `var_d <= 0` dalı yorumda "kayıp farkı sabit" varsayıyor; h>1'de dikdörtgen çekirdek sabit olmayan seride de negatif verebilir. 19 satırın hepsi sonlu. | Kod koruması: negatif varyansta `ValueError`; sıfır varyans ayrı. + regresyon testi. Onay bekliyor. |
| R2 h−1 gecikme yeterliliği (h=2–4) | ⚠️ sınırlılık | ADR-013 §5 protokolüyle uyumlu; h=1 günlük kontrolle destekli. | Teze sınırlılık cümlesi (Codex önerisi). |
| R3 damga başına mevcut haneler, günlük ağırlık | ⚠️ sınırlılık / belgeleme | 184.335 < 7.389×25; yön ve büyüklük korunuyor. | Tez yöntem metninde doğru ifade. |
| R4 eksik tahminde farklı hane kümeleri | ✅ gerçek (gizli) | `grouped_dm` iki kayıp sütununu ayrı `groupby().mean()` ile ortalıyor (NaN atlanır). EVAL-005 ortak maske kullanıyor; EVAL-007'de eşleşme RMSE'lerle tutarlı. | Kod: ortak sonlu-satır maskesi + test. Onay bekliyor. |
| R5 Holm NaN'a anlamlılık atıyor | ✅ gerçek (gizli) | `max(running_max, nan)` önceki değeri korur. 19 p-değerinin hepsi sonlu. | Kod: geçersiz p'de `ValueError` + test. Onay bekliyor. |
| R6 `family` sütunu Holm ailesini göstermiyor (EVAL-007) | ⚠️ belgeleme | `dm_boosting.py` aileyi `aggregation` düzeyinde kuruyor. | experiment_log / tablo notuna bir cümle. |

Doğru bulunanlar (Codex): DM ve HLN formülleri, EVAL-005 hizalaması, Holm sırası ve aile seçimi, işaret yorumu; 40 test geçti.
